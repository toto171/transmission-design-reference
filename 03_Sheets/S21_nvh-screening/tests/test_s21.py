"""S21 acceptance tests (SPEC v0.5.0 §8; RULINGS_2026-11-08_round12.md §275), benchmark rows and module/workbook agreement.
Run: python -m unittest discover -s tests -v
Expected values are hand values of the spec's equations, the ruling's figures and the sources' printed values (L11-045 pp. 16–17, 74–75),
never the module's output.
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
import s21_nvh as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402


class Orders(unittest.TestCase):
    def test_layshaft_z_n_over_60(self):
        self.assertAlmostEqual(M.orders(23, 3000)[1], 1150.0, places=9)
        self.assertAlmostEqual(M.orders(23, 3000)[3], 3450.0, places=9)

    def test_planetary_reduces_at_carrier_zero(self):
        self.assertAlmostEqual(M.planetary_mesh(30, 78, 1200, 0, 0)["f_mesh_sun"], 30 * 1200 / 60, places=9)

    def test_planetary_two_forms_agree_ring_held(self):
        p = M.planetary_mesh(30, 78, 1200, 0, 1200 * 30 / 108)
        self.assertAlmostEqual(p["f_mesh_ring"], p["f_mesh_sun"], places=9)
        self.assertAlmostEqual(p["f_mesh_sun"], 30 * (1200 - 1200 * 30 / 108) / 60, places=9)

    def test_planted_crossing(self):
        co = M.coincidences([{"name": "q20", "q": 20.0}], [{"name": "1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}], (1000, 5000))
        self.assertEqual(len(co), 1)
        self.assertAlmostEqual(co[0]["n_lo"], 2700.0, places=9)
        self.assertAlmostEqual(co[0]["n_hi"], 3300.0, places=9)

    def test_severity_order_w_time_harmonic_crossing_speed(self):
        """§275(b): w_time descending, harmonic ascending, crossing speed ascending. Hand n_cross = 60 000/q."""
        lines = [{"name": "A", "q": 20.0, "harmonic": 1, "w_time": 0.5}, {"name": "B", "q": 40.0, "harmonic": 2, "w_time": 1.0},
                 {"name": "C", "q": 20.0, "harmonic": 1, "w_time": 1.0}, {"name": "D", "q": 25.0, "harmonic": 1, "w_time": 1.0}]
        co = M.coincidences(lines, [{"name": "1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}], (1000, 5000))
        self.assertEqual([c["order"] for c in co], ["D", "C", "B", "A"])
        self.assertEqual([c["severity_rank"] for c in co], [1, 2, 3, 4])
        self.assertAlmostEqual(co[0]["n_cross"], 2400.0, places=9)

    def test_crossing_outside_used_range_or_zero_time_not_flagged(self):
        m = [{"name": "1 kHz", "f_lo": 1000.0, "f_hi": 1000.0}]
        self.assertEqual(M.coincidences([{"name": "q20", "q": 20.0}], m, (4000, 5000)), [])
        self.assertEqual(M.coincidences([{"name": "q20", "q": 20.0, "w_time": 0.0}], m, (1000, 5000)), [])

    def test_campbell_svg_with_mode_lines(self):
        svg = M.campbell([{"name": "q20", "q": 20.0}], [{"name": "m", "f_lo": 1000.0, "f_hi": 1000.0}, {"name": "b", "f_lo": 40.0, "f_hi": 80.0}], (1000, 5000))
        self.assertTrue(svg.startswith("<svg") and svg.rstrip().endswith("</svg>"))
        self.assertEqual(svg.count('class="mode"'), 3)


class Whine(unittest.TestCase):
    def test_eps_beta_rule(self):
        self.assertFalse(M.eps_beta_rule(1.5))
        self.assertTrue(M.eps_beta_rule(1.98))

    def test_F_dyn_and_rank(self):
        w = M.whine_rules([{"name": "a", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.6, "eps_beta": 1.98, "eps_gamma": 3.58, "z_1": 23, "z_2": 41},
                           {"name": "b", "TE_pp": 2.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.6, "eps_beta": 1.5, "eps_gamma": 3.1, "z_1": 20, "z_2": 40}])
        self.assertAlmostEqual(w[0]["F_dyn"], 400.0, places=9)
        self.assertEqual(w[1]["rank"], 1)
        self.assertTrue(w[0]["hunting"]); self.assertFalse(w[1]["hunting"])
        self.assertTrue(w[0]["contact_ok"]); self.assertFalse(w[1]["contact_ok"])

    def test_eps_alpha_tol_is_the_spec_mark(self):
        """§275(a): CAL_S21_eps_alpha_tol 0.1, a spec mark now (not builder-added); 1.95 meets ε_α ≈ 2.0, 1.85 does not."""
        c = M.CALIBRATIONS["CAL_S21_eps_alpha_tol"]
        self.assertEqual(c.default, 0.1)
        self.assertFalse(c.added_by_builder)
        w = M.whine_rules([{"name": "in", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.95, "eps_beta": 1.5, "eps_gamma": 3.45, "z_1": 23, "z_2": 41},
                           {"name": "out", "TE_pp": 1.0, "c_gamma": 20.0, "b": 20.0, "eps_alpha": 1.85, "eps_beta": 1.5, "eps_gamma": 3.35, "z_1": 23, "z_2": 41}])
        self.assertTrue(w[0]["eps_alpha_2"]); self.assertFalse(w[1]["eps_alpha_2"])


class Rattle(unittest.TestCase):
    def test_doubling_drag_doubles_margin(self):
        a = M.rattle_screen([{"name": "g", "J": 1e-3, "T_drag": 0.2}], 100.0)[0]
        b = M.rattle_screen([{"name": "g", "J": 1e-3, "T_drag": 0.4}], 100.0)[0]
        self.assertAlmostEqual(a["M_r"], 2.0, places=12)
        self.assertAlmostEqual(b["M_r"] / a["M_r"], 2.0, places=12)

    def test_idle_and_coast_conditions(self):
        self.assertTrue(M.rattle_condition(1000)["in_coast_range"])
        self.assertTrue(M.rattle_condition(2000)["in_coast_range"])
        self.assertFalse(M.rattle_condition(800)["in_coast_range"])
        self.assertTrue(M.rattle_condition(800, idle=True)["idle"])

    def test_theta_ddot(self):
        self.assertAlmostEqual(M.theta_ddot(46.0, 1e-3), (2 * math.pi * 46.0) ** 2 * 1e-3, places=9)

    def test_novak_condition_in_coast_range(self):
        self.assertTrue(M.rattle_condition(1400)["in_coast_range"])          # L11-045 p. 74: 1,400 rpm
        self.assertAlmostEqual(M.engine_order(2, 1400), 46.6666666667, places=6)

    def test_order_half_planted(self):
        s = M.subharmonic(46.0, [{"name": "in", "f": 23.0}, {"name": "out", "f": 23.0 * 1.15}, {"name": "edge", "f": 23.0 * 1.10}])
        self.assertTrue(s[0]["flag"]); self.assertFalse(s[1]["flag"]); self.assertTrue(s[2]["flag"])
        self.assertEqual({x["n"] for x in s}, {2})                              # §275(d): n = 2 only
        self.assertNotIn("f_exc/n", M.CALIBRATIONS["CAL_S21_subharmonic"].basis)


class Excitation(unittest.TestCase):
    """§275(c): θ̈ at the gearbox input, CAL_S21_engine_irreg 500 / 1,000 rad/s² (L11-045 pp. 16–17), routes θ̂ and TR θ̈_1, route stated."""

    def test_cal_default_values_and_unit(self):
        c = M.CALIBRATIONS["CAL_S21_engine_irreg"]
        self.assertEqual(c.default, {"petrol": 500.0, "diesel": 1000.0})
        self.assertEqual(c.unit, "rad/s²")
        self.assertIn("L11-045 pp. 16–17", c.basis)
        self.assertIn("withdrawn", c.basis)

    def test_default_route(self):
        e = M.rattle_excitation()
        self.assertEqual((e["th_ddot"], e["route"]), (500.0, "CAL_S21_engine_irreg (petrol)"))
        e = M.rattle_excitation("diesel")
        self.assertEqual((e["th_ddot"], e["route"]), (1000.0, "CAL_S21_engine_irreg (diesel)"))

    def test_theta_hat_route(self):
        e = M.rattle_excitation(theta_hat=2e-3, f_e=40.0)
        self.assertAlmostEqual(e["th_ddot"], (2 * math.pi * 40.0) ** 2 * 2e-3, places=9)
        self.assertEqual(e["route"], M.ROUTE_THETA_HAT)

    def test_TR_route(self):
        e = M.rattle_excitation(th_ddot_1=1200.0, TR=0.4)
        self.assertAlmostEqual(e["th_ddot"], 480.0, places=12)
        self.assertEqual(e["route"], M.ROUTE_TR)

    def test_input_route_and_precedence(self):
        e = M.rattle_excitation(th_ddot=280.0, theta_hat=1e-3, f_e=46.0)
        self.assertEqual((e["th_ddot"], e["route"]), (280.0, M.ROUTE_INPUT))
        self.assertEqual(e["not_used"], ["theta_hat"])

    def test_TR_import_is_S11_engine(self):
        """TR(f_e) from S11's transmissibility at S11's f_res (S11 §8 case: f_res 19.49 Hz); hand undamped-limit check at ζ = 0 not used,
        so compare with S11's own function form: √((1 + (2ζr)²)/((1 − r²)² + (2ζr)²))."""
        f_e = M.engine_order(2.0, 1400.0)
        imp = M.imports_s11("2026-11-08", f_e)
        f_r = math.sqrt(500 * 0.15 / (0.1 * 0.05)) / (2 * math.pi)
        M11 = sys.modules["s21_import_s11"]
        z = M11.cal("CAL_S11_zeta_DMF")
        r = f_e / f_r
        self.assertAlmostEqual(imp["values"]["TR_fe"], math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r ** 2) ** 2 + (2 * z * r) ** 2)), places=12)


class ShuffleClunk(unittest.TestCase):
    def test_S21_4_planted_value(self):
        # hand: J_ref = 0.5·20² = 200; J_veh = 1000·0.4² + 40 = 200; J_eq = 100; k_ds = (2π·5)²·100 -> 5 Hz
        k = (2 * math.pi * 5) ** 2 * 100
        sh = M.shuffle(0.4, 0.1, 5.0, 4.0, 1000.0, 0.4, 40.0, [], k)
        self.assertAlmostEqual(sh["J_eq"], 100.0, places=9)
        self.assertAlmostEqual(sh["f_shuffle"], 5.0, places=9)
        self.assertTrue(sh["in_band"])

    def test_series_stiffness(self):
        sh = M.shuffle(0.4, 0.1, 5.0, 4.0, 1000.0, 0.4, 40.0, [2000.0], 2000.0)
        self.assertAlmostEqual(sh["k_ds"], 1000.0, places=9)

    def test_shuffle_engine_order_half_planted(self):
        """§275(d): engine order ½, f = n_e/120; ruling figures 5.8 Hz at 700 rpm, 10 Hz at 1,200 rpm; flag INFO, speed reported."""
        self.assertAlmostEqual(M.engine_order_half(1200.0), 10.0, places=12)
        self.assertAlmostEqual(M.engine_order_half(700.0), 5.8333333333, places=9)
        c = M.shuffle_check(10.0, 700.0, 6000.0)
        self.assertTrue(c["flag"]); self.assertEqual(c["severity"], "INFO")
        self.assertAlmostEqual(c["n_report"], 1200.0, places=9)
        self.assertAlmostEqual(c["n_lo"], 1200.0 / 1.1, places=9); self.assertAlmostEqual(c["n_hi"], 1200.0 / 0.9, places=9)
        idle = M.shuffle_check(700.0 / 120.0, 700.0, 6000.0)              # coincidence at idle itself
        self.assertTrue(idle["flag"]); self.assertAlmostEqual(idle["n_report"], 700.0, places=9)
        self.assertFalse(M.shuffle_check(2.0, 700.0, 6000.0)["flag"])     # 240 rpm, below idle
        self.assertFalse(M.shuffle_check(10.0, 700.0, 1000.0)["flag"])    # 1,091 rpm window low end above the range

    def test_f_exc_half_never_in_shuffle_band_from_idle(self):
        """§275(d): step 3's f_exc/2 for a four-cylinder is n_e/60, 11.7 Hz at a 700 rpm idle, above the 2–10 Hz band."""
        self.assertAlmostEqual(M.engine_order(2.0, 700.0) / 2, 11.6666666667, places=9)
        self.assertGreater(M.engine_order(2.0, 700.0) / 2, M.BANDS["shuffle_Hz"][1])

    def test_bands_separate(self):
        self.assertEqual(M.BANDS["shuffle_Hz"], [2, 10]); self.assertEqual(M.BANDS["driveline_Hz"], [40, 80])

    def test_J_e_sum_flag_and_never_both(self):
        """§275(i): J_e = J_crank + J_1 + J_2; blank J_crank: J_1 + J_2 and the flag; S01 J_eng alone, never with J_crank."""
        self.assertAlmostEqual(M.J_engine_side(0.1, 0.05, 0.2)["J_e"], 0.35, places=12)
        self.assertEqual(M.J_engine_side(0.1, 0.05, 0.2)["flag"], "")
        b = M.J_engine_side(0.1, 0.05)
        self.assertAlmostEqual(b["J_e"], 0.15, places=12)
        self.assertEqual(b["flag"], "crank train not included, f_shuffle high")
        self.assertEqual(M.J_engine_side(0.1, 0.05, J_eng=0.3)["J_e"], 0.3)
        with self.assertRaises(ValueError):
            M.J_engine_side(0.1, 0.05, 0.2, 0.3)

    def test_shuffle_info_line(self):
        self.assertIn("not a substitute for the multi-mass model", M.shuffle(0.4, 0.1, 5, 4, 1000, 0.4, 40, [], None)["info"])
        self.assertIn("L06-082 Fig. 18", M.SHUFFLE_INFO)

    def test_k_tyre_no_default(self):
        self.assertIsNone(M.CALIBRATIONS["CAL_S21_k_tyre"].default)
        self.assertIsNone(M.shuffle(0.4, 0.1, 5, 4, 1000, 0.4, 40, [], None)["f_shuffle"])

    def test_clunk(self):
        c = M.clunk_screen([{"lash_deg": 1.4, "i_to_wheel": 7.0}, {"lash_deg": 0.3, "i_to_wheel": 1.0}], 0.2, 4.0)
        self.assertAlmostEqual(c["lash_wheel_deg"], 0.5, places=12)
        self.assertAlmostEqual(c["E_impact"], 1.6, places=12)


class EDriveHousing(unittest.TestCase):
    def test_order_sep_default_and_reference(self):
        self.assertEqual(M.CALIBRATIONS["CAL_S21_order_sep"].default, 0.03)     # L09-026 p. 61
        self.assertEqual(M.UPPER_ORDER_SEP, 0.071)                              # L10-024 p. 14

    def test_ev_flags(self):
        ev = {r["mesh"]: r for r in M.ev_screen([{"name": "a", "q": 24.6}, {"name": "b", "q": 25.0}], [{"name": "6p", "q": 24.0}])}
        self.assertTrue(ev["a"]["flag"]); self.assertFalse(ev["b"]["flag"]); self.assertTrue(ev["b"]["within_upper_ref"])

    def test_plate_ss_square_frequency_parameter(self):
        h = M.housing_estimate(200, 200, 4, 70, 0.3, 2700)
        self.assertAlmostEqual(h["D"], 70e9 * 0.004 ** 3 / (12 * 0.91), places=6)
        self.assertAlmostEqual(2 * math.pi * h["f_1"] * 0.04 * math.sqrt(2700 * 0.004 / h["D"]), 2 * math.pi ** 2, places=9)


class BenchmarkRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.E = {e["benchmark"]: e for e in BC.all_cases()}

    def test_acceptance_row_passes(self):
        self.assertEqual(self.E["acceptance"]["status"], "PASS")

    def test_novak_partial_not_tuned(self):
        """§275(f): PARTIAL; the onset θ̈ values enter as inputs (route stated); M_r NOT_RUN; no back-solved J or INFO threshold row."""
        e = self.E["L11-045"]
        self.assertEqual(e["status"], "PARTIAL")
        pubs = {c["public"] for c in e["checks"] if c["status"] == "NOT_RUN"}
        self.assertEqual(pubs, {280.0, 275.0})
        self.assertEqual([c["status"] for c in e["checks"] if "enters as the excitation input" in c["name"]], ["PASS", "PASS"])
        self.assertFalse([c for c in e["checks"] if c["status"] == "INFO"])

    def test_b3_order_map(self):
        self.assertEqual(self.E["B3"]["status"], "PASS")

    def test_osu_not_run(self):
        e = self.E["collection 11 (OSU)"]
        self.assertEqual(e["status"], "NOT_RUN")
        self.assertIn("L05-072", e["checks"][0]["note"])

    def test_imports_have_run_ids(self):
        s11 = M.imports_s11("2026-11-07")
        self.assertTrue(s11["run_id"].startswith("S11-"))
        self.assertEqual(set(s11["values"]) >= {"k_1", "k_2", "J_1", "J_2", "f_res_2"}, True)
        self.assertAlmostEqual(s11["values"]["f_res"], math.sqrt(500 * 0.15 / (0.1 * 0.05)) / (2 * math.pi), places=9)   # S11 §8, 19.5 Hz printed


class Version(unittest.TestCase):
    def test_spec_version(self):
        self.assertEqual(M.SPEC_VERSION, "0.5.0")


class Schema(unittest.TestCase):
    def test_schema(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k); self.assertIn("x-confidence", v, k)


def spec_tabs():
    """The first 'Workbook:' line inside SPEC §10 (header change lines and other sections ignored; BACKLOG 285, RULINGS round 12 §290(c))."""
    with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as f:
        txt = f.read()
    sec10 = re.search(r"^## 10\b.*?(?=^## |\Z)", txt, re.S | re.M).group(0)
    line = re.search(r"Workbook:([^\n]*)", sec10).group(1)
    return set(re.findall(r"`([^`]+)`", line)) - {"Imports"}


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = X
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S21_nvh-screening.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S21 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Sets of tab names; Imports is ignored (SPEC_CONVENTIONS 'Built means', 2026-11-07)."""
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, spec_tabs())
        self.assertIn("Imports", self.formulas.sheetnames)

    def test_no_error_cells(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")), f"{ws.title}!{c.coordinate} = {c.value}")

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
                if abs(exp) < 1e-12:                                            # zero and round-off deviations: absolute
                    self.assertAlmostEqual(got, exp, places=12, msg=(tab, coord))
                else:
                    self.assertAlmostEqual(got / exp, 1, delta=1e-9, msg=(tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 300)

    def test_live_tabs_hold_formulas(self):
        for t, k in self.X.formula_counts(self.B).items():
            if t not in ("Cover", "Calibrations", "Imports", "Inputs"):
                self.assertGreater(k, 0, t)

    def test_benchmark_live_rows_pass(self):
        for c in ("D3", "D4", "D5"):
            self.assertEqual(self.wb["Benchmark"][c].value, "PASS", c)

    def test_benchmark_record_status_cells_live(self):
        """Fable-2 §236(e): the run record's deviation and status cells are formulas; recalculated, each equals the recorded status."""
        ws_f, ws_v = self.formulas["Benchmark"], self.wb["Benchmark"]
        recs = [ck for e in BC.all_cases() for ck in e["checks"]]
        n = 0
        for k, ck in enumerate(recs):
            r = 8 + k
            self.assertEqual(ws_f.cell(row=r, column=2).value, ck["name"])
            if ck["status"] in ("NOT_RUN", "INFO"):
                self.assertEqual(ws_v.cell(row=r, column=7).value, ck["status"])
                continue
            self.assertTrue(str(ws_f.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(ws_v.cell(row=r, column=7).value, ck["status"], ck["name"])
            n += 1
        self.assertGreater(n, 40)

    def test_rattle_route_stated(self):
        self.assertEqual(self.wb["Rattle"]["B8"].value, "CAL_S21_engine_irreg (petrol)")
        self.assertAlmostEqual(self.wb["Rattle"]["B7"].value, 500.0, places=9)


if __name__ == "__main__":
    unittest.main()
