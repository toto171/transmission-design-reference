"""S20 acceptance tests (SPEC v0.4.4 §8), benchmark rows and module/workbook agreement. Run: python -m unittest discover -s tests -v
Expected values come from the sources (RP-1255 = L05-080, L05-095) and from hand values of the spec's equations, never from the module.
The agreement class fails, and does not skip, when LibreOffice is absent: a sheet whose agreement test cannot run is not built."""
import json
import math
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s20_lubrication as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402


class Viscosity(unittest.TestCase):
    def test_d341_returns_nu40_nu100_exactly(self):
        for n40, n100 in ((30.0, 6.0), (55.0, 8.5), (12.0, 3.2)):
            A, B = M.walther_fit(n40, n100)
            self.assertAlmostEqual(M.viscosity(40, A, B), n40, places=10)
            self.assertAlmostEqual(M.viscosity(100, A, B), n100, places=10)

    def test_d341_hand_value(self):
        # hand: y = log10 log10(ν+0.7); B = (y40 − y100)/(log 373.15 − log 313.15); ν(0 °C) from the same line
        y40, y100 = math.log10(math.log10(30.7)), math.log10(math.log10(6.7))
        B = (y40 - y100) / (math.log10(373.15) - math.log10(313.15))
        nu0 = 10 ** (10 ** (y40 + B * math.log10(313.15) - B * math.log10(273.15))) - 0.7
        A2, B2 = M.walther_fit(30, 6)
        self.assertAlmostEqual(B2, B, places=12)
        self.assertAlmostEqual(M.viscosity(0, A2, B2) / nu0, 1, places=10)

    def test_density(self):
        self.assertAlmostEqual(M.density(850, 115), 850 * (1 - 0.07), places=9)

    def test_cold_start_screen(self):
        cs = M.cold_start(30, 6, 850, -40)
        self.assertEqual(cs["limit_mPas"], 150000)
        self.assertEqual(cs["ok"], cs["eta_mPas"] <= 150000)


class EHL(unittest.TestCase):
    """Hamrock–Dowson exponents and k-dependence against RP-1255 (L05-080) worked examples, printed values."""
    def test_point_ball_examples(self):
        # §24.12.2: U, G, W printed; H_min printed 1.09e-4 (inner, k 9.42) and 0.876e-4 (outer, k 7.09)
        self.assertAlmostEqual(M.ehl_point(2.227e-10, 5055, 7.863e-4, 9.42)["H_min"] / 1.09e-4, 1, delta=0.01)
        self.assertAlmostEqual(M.ehl_point(1.499e-10, 5055, 3.564e-4, 7.09)["H_min"] / 0.876e-4, 1, delta=0.01)

    def test_k_dependence(self):
        self.assertAlmostEqual(M.ehl_point(1e-10, 5000, 1e-4, 9.42)["k_factor"], 0.9983, delta=1e-4)
        self.assertAlmostEqual(M.ehl_point(1e-10, 5000, 1e-4, 7.09)["k_factor"], 0.9919, delta=1e-4)
        self.assertEqual(M.ehl_point(1e-10, 5000, 1e-4)["k_factor"], 1.0)

    def test_point_roller_and_gear_k_inf(self):
        self.assertAlmostEqual(M.ehl_point(6.895e-11, 5016, 5.140e-4)["H_min"] / 50.5e-6, 1, delta=0.01)
        self.assertAlmostEqual(M.ehl_point(4.597e-11, 5016, 2.284e-4)["H_min"] / 40.7e-6, 1, delta=0.01)
        self.assertAlmostEqual(M.ehl_point(1.731e-10, 5005, 9.395e-4)["H_min"] / 0.903e-4, 1, delta=0.01)

    def test_exponents(self):
        # doubling U alone scales H by 2^0.68 (point), 2^0.7 (D-H), 2^0.694 (H-J); doubling W by 2^-0.073, 2^-0.13, 2^-0.128
        p0, p1 = M.ehl_point(1e-10, 5000, 1e-4)["H_min"], M.ehl_point(2e-10, 5000, 1e-4)["H_min"]
        self.assertAlmostEqual(p1 / p0, 2 ** 0.68, places=12)
        self.assertAlmostEqual(M.ehl_point(1e-10, 5000, 2e-4)["H_min"] / p0, 2 ** -0.073, places=12)
        self.assertAlmostEqual(M.ehl_point(1e-10, 10000, 1e-4)["H_min"] / p0, 2 ** 0.49, places=12)
        l0, l1 = M.ehl_line(1e-10, 5000, 1e-4), M.ehl_line(2e-10, 5000, 2e-4)
        self.assertAlmostEqual(l1["H_min"] / l0["H_min"], 2 ** 0.7 * 2 ** -0.13, places=12)
        self.assertAlmostEqual(l1["H_min_HJ"] / l0["H_min_HJ"], 2 ** 0.694 * 2 ** -0.128, places=12)

    def test_hamrock_jacobson_against_rp1255_corrected(self):
        # §25.1 prints W' 6.426e-4 and H 0.638e-4 evaluated with 1.174; eq. (21-59) prints 1.714
        H = M.ehl_line(1.731e-10, 5005, 6.426e-4)["H_min_HJ"]
        self.assertAlmostEqual(H / (0.638e-4 * 1.714 / 1.174), 1, delta=0.01)

    def test_groups_gear_251(self):
        U, G, W = M.groups(0.075, 5.387, 2.275e11, 0.01026, 2.2e-8, 22500, "point")
        self.assertAlmostEqual(U / 1.731e-10, 1, delta=0.002)
        self.assertAlmostEqual(G / 5005, 1, delta=0.001)
        self.assertAlmostEqual(W / 9.395e-4, 1, delta=0.002)
        self.assertAlmostEqual(M.e_prime(2.075e11, 0.3) / 2.28e11, 1, delta=0.001)

    def test_lambda_regime_boundaries(self):
        self.assertEqual(M.regime(0.999), "boundary")
        self.assertEqual(M.regime(1.0), "mixed")
        self.assertEqual(M.regime(3.0), "mixed")
        self.assertEqual(M.regime(3.001), "full film")
        L, reg = M.film_parameter(0.557e-6, 0.175e-6, 0.0625e-6)    # RP-1255 §24.12.2 printed Λ 3.00
        self.assertAlmostEqual(L, 3.00, delta=0.01)

    def test_rq_from_ra(self):
        self.assertAlmostEqual(M.rq_from_ra(0.4), 0.5, places=12)


class Corrections(unittest.TestCase):
    def test_roelands_reduces_to_eta0(self):
        self.assertAlmostEqual(M.roelands(0.05, 0.0, 350.0, 350.0, 0.6, 1.1), 0.05, places=15)
        # hand: η = η0 exp{(ln η0 + 9.67)[−1 + (1 + 5.1e-9 p)^Z]} at T = T0, p 1 GPa, Z 0.6
        h = 0.05 * math.exp((math.log(0.05) + 9.67) * (-1 + (1 + 5.1) ** 0.6))
        self.assertAlmostEqual(M.roelands(0.05, 1e9, 350.0, 350.0, 0.6, 1.1) / h, 1, places=12)
        with self.assertRaises(ValueError):
            M.roelands(0.05, 1e9, 350, 350, None, None)

    def test_thermal_factor(self):
        self.assertAlmostEqual(M.thermal_factor(0.01, 1e-12, 0.0), 1.0, places=4)
        hand = (1 - 13.2 * 0.0101 * 1.0) / (1 + 0.213 * (1 + 2.23 * 0.5 ** 0.83))
        self.assertAlmostEqual(M.thermal_factor(0.0101, 1.0, 0.5), hand, places=12)

    def test_starvation(self):
        # RP-1255 eq. 22-30: at (m − 1)/(m* − 1) = 0.5 the minimum film keeps 0.5^0.25 = 0.84 (ERRATA 2026-11-01 row on §2.9.2)
        self.assertAlmostEqual(M.starved(1.0, 1.5, 2.0), 0.5 ** 0.25, places=12)
        self.assertAlmostEqual(M.starved(1.0, 1.5, 2.0, "central"), 0.5 ** 0.29, places=12)
        self.assertEqual(M.starved(1.0, 2.5, 2.0), 1.0)
        self.assertAlmostEqual(M.m_star(1e-4, 0.01, 0.001), 1 + 3.34 * (400 * 1e-4) ** 0.56, places=12)

    def test_line_hertz_and_spike(self):
        hz = M.line_hertz(1.5e6, 0.01026, 2.275e11)
        self.assertAlmostEqual(hz["b"], 0.01026 * math.sqrt(8 * hz["W"] / math.pi), places=15)
        self.assertAlmostEqual(hz["W"] / 6.426e-4, 1, delta=0.001)    # RP-1255 §25.1 printed W'
        self.assertAlmostEqual(M.pressure_spike(1e-4, 1e-10, 5000), 0.648 * 1e-4 ** 0.185 * 1e-10 ** 0.275 * 5000 ** 0.391, places=15)

    def test_jet_rule(self):
        # L05-095 pdf p. 12: 500 ft/s (152.4 m/s) about 1014 N/cm² (1480 psi)
        self.assertAlmostEqual(M.jet_dp(M.jet_velocity(152.4)) / 1014, 1, delta=0.01)
        self.assertAlmostEqual(M.jet_dp_english(500) / 1480, 1, delta=0.01)
        self.assertEqual(M.cal("CAL_S20_jet_ratio"), 1.0)


class LevelAndSelection(unittest.TestCase):
    def test_rectangular_sump_level_analytic(self):
        self.assertAlmostEqual(M.oil_level(1.8, 0.30, 0.12), 1.8e-3 / 0.036, places=12)
        self.assertAlmostEqual(M.volume_for_level(0.05, 0.30, 0.12), 1.8, places=12)

    def test_tilt_conserves_volume(self):
        # integrate the depth over the floor length: ∫ depth dx × W must return V (plane surface and wedge cases, both signs)
        for V_L, ang in ((1.8, 16.7), (1.8, -30), (0.5, 30), (0.5, -20), (0.5, 0)):
            n = 20000
            L, W = 0.30, 0.12
            s = sum(M.tilt_depth(V_L, L, W, ang, -L / 2 + (i + 0.5) * L / n) for i in range(n)) * L / n * W
            self.assertAlmostEqual(s * 1e3 / V_L, 1, delta=1e-4, msg=(V_L, ang))

    def test_tilt_plane_hand(self):
        # plane case: depth = h0 − x tan θ
        h0 = 1.8e-3 / 0.036
        self.assertAlmostEqual(M.tilt_depth(1.8, 0.3, 0.12, 10, 0.1), h0 - 0.1 * math.tan(math.radians(10)), places=12)

    def test_gl5_brass_flag_fires(self):
        s = M.select_fluid("manual", {"api": "GL-5"}, {"brass_synchro": True})
        self.assertTrue(s["hard"])
        self.assertTrue(s["fired"]["gl5_brass"])
        self.assertFalse(M.select_fluid("manual", {"api": "GL-4"}, {"brass_synchro": True})["hard"])

    def test_ev_flags(self):
        s = M.select_fluid("EV", {"class": "e-fluid"})
        self.assertTrue(s["fired"]["cu_d130"] and s["fired"]["ev_cond"])


class BenchmarkRows(unittest.TestCase):
    def test_rp1255_rows(self):
        e = BC.rp1255_case()
        st = {c["name"]: c["status"] for c in e["checks"]}
        for name, *_ in BC.LIVE:
            self.assertEqual(st[name], "PASS", name)
        self.assertEqual(e["status"], "PASS")

    def test_jet_row(self):
        self.assertEqual(BC.jet_case()["status"], "PASS")

    def test_not_run_rows_name_the_missing_input(self):
        for e in BC.not_run():
            self.assertEqual(e["status"], "NOT_RUN")
            self.assertTrue(e["checks"][0]["note"])


class Schema(unittest.TestCase):
    def test_outputs_carry_source_and_confidence(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)
        syms = {v.get("x-symbol") for v in s["properties"]["outputs"]["properties"].values()}
        self.assertTrue({"U_EHL", "W_EHL", "α_p", "V_oil"} <= syms)


def spec_tabs():
    """Tab set from the SPEC §10 'Workbook:' line (to the end of that line); names are the back-quoted items."""
    with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    section = re.search(r"^## 10\b.*?(?=^## |\Z)", text, re.M | re.S).group(0)  # §10 only, never the header
    line = re.search(r"Workbook:([^\n]*)", section).group(1)
    return set(re.findall(r"`([^`]+)`", line)) - {"Imports"}  # Imports never needs listing (SPEC_CONVENTIONS)


class Fable3Marks(unittest.TestCase):
    """RULINGS fable-3 section 261 / fable-4 283-288: unsourced values are CAL marks, basis practice."""

    def test_marks_exist_with_practice_basis(self):
        for n in ("CAL_S20_rho_T", "CAL_S20_fill", "CAL_S20_Rq_Ra", "CAL_S20_fluid_typical", "CAL_S20_FZG_stage", "CAL_S20_Lambda_target"):
            self.assertEqual(M.CALS[n].basis, "practice", n)
        self.assertEqual(M.cal("CAL_S20_rho_T"), 0.0007)

    def test_no_bare_density_constant(self):
        for f in ("s20_lubrication.py", "export_workbook.py"):
            src = open(os.path.join(HERE, f), encoding="utf-8").read()
            self.assertNotIn("0.0007*", src.replace(" ", ""), f)
            self.assertFalse(hasattr(M, "RHO_COEF"))

    def test_density_follows_the_mark(self):
        self.assertAlmostEqual(M.density(850.0, 115.0), 850.0 * (1 - 0.0007 * 100), places=9)


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = X
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S20_lubrication.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S20 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Fable 218: tab lists compare as sets; Film_<contact> is instantiated per RP-1255 contact."""
        want = spec_tabs() - {"Film_<contact>"} | {f"Film_{k}" for k in self.X.FILM_TABS}
        self.assertIn("Film_<contact>", spec_tabs())
        self.assertEqual(set(self.formulas.sheetnames), want)

    def test_no_error_cells(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")),
                                     f"{ws.title}!{c.coordinate} = {c.value}")

    def test_every_formula_cell_agrees_with_the_module(self):
        n = 0
        for (tab, coord), exp in self.B.expect.items():
            self.assertTrue(isinstance(self.formulas[tab][coord].value, str) and self.formulas[tab][coord].value.startswith("="), (tab, coord))
            got = self.wb[tab][coord].value
            if exp is None or exp == "":
                self.assertIn(got, (None, ""), (tab, coord))
            elif isinstance(exp, str):
                self.assertEqual(got, exp, (tab, coord))
            else:
                self.assertIsInstance(got, (int, float), (tab, coord, got))
                if exp == 0:
                    self.assertAlmostEqual(got, 0, places=12, msg=(tab, coord))
                else:
                    self.assertAlmostEqual(got / exp, 1, delta=1e-9, msg=(tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 250)

    def test_live_tabs_hold_formulas(self):
        counts = self.X.formula_counts(self.B)
        for t, k in counts.items():
            if t not in ("Cover", "Fluids", "Calibrations"):
                self.assertGreater(k, 0, t)

    def test_benchmark_live_rows_pass(self):
        b = self.wb["Benchmark"]
        for i in range(len(BC.LIVE)):
            self.assertEqual(b.cell(4 + i, 6).value, "PASS", b.cell(4 + i, 1).value)


if __name__ == "__main__":
    unittest.main()
