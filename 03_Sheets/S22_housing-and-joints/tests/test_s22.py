"""S22 acceptance tests (SPEC v0.5.0 §8), benchmark rows and module/workbook agreement. Run: python -m unittest discover -s tests -v
Expected values come from L07-081 §6 (pdf pp. 12–15), L07-068, L07-014 and hand evaluations of the spec's equations, never from the module.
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
import s22_housing_joints as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402

J = M.l07081_joint()
E_S = 205e3


class BoreStiffness(unittest.TestCase):
    def test_k_bore_hand_value(self):
        # 72 000 MPa × 6 mm × 40 mm /(4 × 80 mm) = 54 000 N/mm = 54 N/µm
        self.assertAlmostEqual(M.bore_stiffness(72000, 6, 40, 80, 4), 54.0, places=10)

    def test_s22_1_hand_value(self):
        # δ1 = 6000/50 = 120 µm, δ2 = 4000/40 = 100 µm; f = 20 × 20/170
        r = M.bore_misalignment(6000, 50, 4000, 40, 20, 170)
        self.assertAlmostEqual(r["f_housing"], 20 * 20 / 170, places=12)

    def test_magnesium_raises_misalignment_by_about_55_percent(self):
        # SPEC §9: E 70 → 45 GPa at equal geometry raises the bore misalignment by ~55 %
        def f(E):
            k1, k2 = M.bore_stiffness(E, 5, 30, 80), M.bore_stiffness(E, 5, 30, 72)
            return M.bore_misalignment(6000, k1, 4000, k2, 20, 170)["f_housing"]
        self.assertAlmostEqual(f(45000) / f(70000) - 1, 0.55, delta=0.01)


class Rules(unittest.TestCase):
    G = {"walls": [4.0, 4.5, 5.0, 4.5], "t_rib": 3.0, "h_rib": 14.0, "draft_deg": 1.5, "fillet": 3.0, "boss_wall": 13.0,
         "d_bolt": 8.0, "panel_max": 90.0, "engagement": 16.0}

    def status(self, g, rule_start):
        return next(r["status"] for r in M.wall_rib_check(g) if r["rule"].startswith(rule_start))

    def test_flag_fires_on_thin_wall(self):
        # CAL_S22_wall_rules (R12 §276(k)): FAIL < 3.0, WARN 3.0–3.5, PASS above
        self.assertEqual(self.status(dict(self.G, walls=[2.5, 2.6, 2.7]), "minimum wall"), "FAIL")
        self.assertEqual(self.status(dict(self.G, walls=[3.2, 3.3, 3.4]), "minimum wall"), "WARN")
        self.assertEqual(self.status(self.G, "minimum wall"), "PASS")

    def test_fillet_band(self):
        self.assertEqual(self.status(dict(self.G, fillet=1.8), "fillet"), "FAIL")
        self.assertEqual(self.status(dict(self.G, fillet=2.5), "fillet"), "WARN")

    def test_wall_rules_mark(self):
        self.assertEqual(M.CALS["CAL_S22_wall_rules"].default, {"wall_fail": 3.0, "wall_warn": 3.5, "fillet_fail": 2.0, "fillet_warn": 3.0})

    def test_nadca_rows_are_info(self):
        info = [r for r in M.wall_rib_check(self.G) if r["status"] == "INFO"]
        self.assertEqual(len(info), 2)
        self.assertTrue(any("L07-094 pdf p. 6" in r["rule"] and "1.0–5.1" in r["rule"] for r in info))
        self.assertTrue(any("L07-094 pdf p. 25" in r["rule"] and "1.5 mm" in r["rule"] for r in info))

    def test_engagement_and_panel_flags(self):
        self.assertEqual(self.status(dict(self.G, engagement=12.0), "thread engagement"), "FAIL")
        self.assertEqual(self.status(dict(self.G, panel_max=120.0), "unsupported"), "FAIL")


class Resilience(unittest.TestCase):
    def test_bolt_resilience_hand(self):
        # L07-081 pdf p. 13: δ_K + δ_1 + δ_3 + δ_G + δ_M with l_G = 6, l_M = 4.8 mm
        h = (0.4 * 12 / (E_S * 113) + 24 / (E_S * 113) + 18 / (E_S * 76.2) + 6 / (E_S * 76.2) + 4.8 / (E_S * 113))
        r = M.bolt_resilience(12, 113, 76.2, E_S, [(24, 113), (18, 76.2)])
        self.assertAlmostEqual(r["delta_S"] / h, 1, places=12)
        self.assertAlmostEqual(r["delta_S"] / 2.99e-6, 1, delta=0.01)     # printed 2.99e-6 mm/N

    def test_clamped_resilience_hand(self):
        # L07-081 pdf p. 14: D_A = d_W + l_K = 59.23; x = ∛(42 × 17.23/59.23²)
        D = 17.23 + 42
        x = (42 * 17.23 / D ** 2) ** (1 / 3)
        A = math.pi / 4 * (17.23 ** 2 - 13.5 ** 2) + math.pi / 8 * 17.23 * 42 * ((x + 1) ** 2 - 1)
        r = M.clamped_resilience(17.23, 13.5, 42, 80, E_S)
        self.assertAlmostEqual(r["delta_P"] / (42 / (A * E_S)), 1, places=12)
        self.assertAlmostEqual(r["delta_P"] / 0.39e-6, 1, delta=0.01)     # printed 0.39e-6 mm/N

    def test_narrow_clamped_part_needs_delta_P(self):
        with self.assertRaises(ValueError):
            M.clamped_resilience(17.23, 13.5, 42, 50, E_S)
        r = M.vdi2230_joint(dict(J, D_A=50.0, delta_P=0.5e-6))           # override accepted
        self.assertEqual(r["delta_P"], 0.5e-6)

    def test_n_is_required(self):
        j = dict(J)
        j.pop("n")
        with self.assertRaises(ValueError):
            M.vdi2230_joint(j)


class Joint(unittest.TestCase):
    def test_phi_n_to_zero_for_very_stiff_clamped_part(self):
        self.assertLess(M.load_factor(3e-6, 1e-15, 1.0), 1e-8)
        self.assertAlmostEqual(M.load_factor(3e-6, 1e-6, 1.0), 0.25, places=12)

    def test_clamp_load_clause_fable4(self):
        # fable-4 §276 hand values: F_K,Q = 1200/0.12 = 10 000; F_K,P = 1.0 × 4000/4 = 1000; F_K,A 0 (concentric); F_K,req 10 000;
        # Φ_n = 1 × 0.4/4 = 0.1; F_Z = 0.006/4e-6 = 1500; F_M,min = 10 000 + 0.9 × 2000 + 1500 = 13 300 (working-load terms once)
        j = dict(J, F_Q=1200.0, mu_T=0.12, p_seal=1.0, A_seal=4000.0, n_bolts=4, F_KA=0.0, F_A=2000.0, n=1.0, delta_S=3.6e-6,
                 delta_P=0.4e-6, f_Z=6.0)
        r = M.vdi2230_joint(j)
        self.assertAlmostEqual(r["F_Kreq"], 10000.0, places=6)
        self.assertAlmostEqual(r["F_Mmin"], 13300.0, places=6)
        self.assertAlmostEqual(r["F_Mmax"], 1.6 * 13300.0, places=6)                 # the example's α_A 1.6

    def test_vdi2015_form_info_beside(self):
        # BACKLOG 291: F_K,A 2000, F_K,P 1500, F_K,Q 2500 → max of three 2500; 2015 form max(3500, 2500) = 3500
        j = dict(J, F_Q=300.0, mu_T=0.12, p_seal=1.0, A_seal=1500.0, n_bolts=1, F_KA=2000.0)
        r = M.vdi2230_joint(j)
        self.assertAlmostEqual(r["F_Kreq"], 2500.0, places=6)
        self.assertAlmostEqual(r["F_Kreq_2015"], 3500.0, places=6)

    def test_thermal_loss_positive_and_governing(self):
        # R12 §290(a): ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P): (12e-6 − 23e-6) × (−60) × 30/4e-6 = +4950 N (loss cold);
        # +100 K: −8250 N (gain, not credited); F_M,min = ambient + 4950; F_S,max carries the gain 8250
        j = dict(J, alpha_P=23e-6, alpha_S=12e-6, l_K=30.0, delta_S=3.6e-6, delta_P=0.4e-6, f_Z=6.0, F_A=2000.0, n=1.0,
                 thermal_cases=[{"name": "cold", "dT": -60.0, "working_load": True}, {"name": "hot", "dT": 100.0, "working_load": True}])
        r = M.vdi2230_joint(j)
        amb = 1000.0 + 0.9 * 2000.0 + 1500.0
        self.assertAlmostEqual(r["thermal"][1]["dF_Vth"], 4950.0, places=6)
        self.assertAlmostEqual(r["thermal"][2]["dF_Vth"], -8250.0, places=6)
        self.assertAlmostEqual(r["F_Mmin"], amb + 4950.0, places=6)
        self.assertEqual(r["governing_case"], "cold")
        self.assertAlmostEqual(r["F_Smax"], J["F_M_zul"] + 0.1 * 2000.0 + 8250.0, places=6)

    def test_gain_not_credited_unless_load_only_there(self):
        base = dict(J, alpha_P=23e-6, alpha_S=12e-6, l_K=30.0, delta_S=3.6e-6, delta_P=0.4e-6, f_Z=6.0, F_A=2000.0, n=1.0)
        amb = 1000.0 + 0.9 * 2000.0 + 1500.0
        r = M.vdi2230_joint(dict(base, thermal_cases=[{"name": "hot", "dT": 100.0, "working_load": True}]))
        self.assertAlmostEqual(r["F_Mmin"], amb, places=6)                       # ambient governs, the gain is not credited
        r = M.vdi2230_joint(dict(base, thermal_cases=[{"name": "hot", "dT": 100.0, "working_load": True, "load_only_here": True}]))
        self.assertAlmostEqual(r["F_Mmin"], amb - 8250.0, places=6)              # the user states the load acts only hot
        r = M.vdi2230_joint(dict(base, thermal_cases=[{"name": "cold", "dT": -60.0, "working_load": False}]))
        self.assertAlmostEqual(r["F_Mmin"], amb, places=6)                       # no working load cold: not a case
        self.assertEqual(r["gain_to_F_Smax"], 0.0)                               # a loss is zeroed in F_S,max

    def test_s22_3_hand_value_and_terms(self):
        # 20 000 N × (0.16 × 1.25 + 0.58 × 7.188 × 0.12 + 0.5 × 11.5 × 0.12) /1000
        ma = 20000 * (0.2 + 0.58 * 7.188 * 0.12 + 0.5 * 11.5 * 0.12) / 1000
        self.assertAlmostEqual(M.tightening_torque(20000, 1.25, 7.188, 11.5, 0.12, 0.12), ma, places=10)
        t = M.torque_terms(1.25, 7.188, 11.5, 0.12, 0.12)
        self.assertAlmostEqual(t["pitch"], 0.2, places=12)
        self.assertAlmostEqual(t["head"], 0.69, places=12)

    def test_thread_endurance_forms(self):
        self.assertAlmostEqual(M.sigma_AS_vdi2015(12)[0], 48.875, places=10)
        self.assertAlmostEqual(M.sigma_AS_vdi2015(12, 0.8)[1], 1.2 * 48.875, places=10)
        self.assertIsNone(M.sigma_AS_vdi2015(12)[1])                             # σ_ASG only with F_Sm/F_0.2min (R12 §276(e))
        self.assertAlmostEqual(M.sigma_AS_L07068(12), 50.25, places=10)
        # SPEC step 4: for M12 the L07-068 form is 54 % above the VDI 2230:2015 value when both are at 2e6 (Basquin k = 4 → ×5^0.25)
        self.assertAlmostEqual(M.sigma_AS_L07068(12) * 5 ** 0.25 / M.sigma_AS_vdi2015(12)[0] - 1, 0.54, delta=0.005)

    def test_calibration_defaults(self):
        self.assertEqual(M.CALS["CAL_S22_alpha_A"].default, 2.0)
        self.assertEqual(M.CALS["CAL_S22_S_slip"].default, 1.5)
        self.assertFalse(M.CALS["CAL_S22_S_slip"].added_by_builder)             # spec mark since v0.5.0 (R12 §276(g))
        self.assertEqual(M.NU_DEFAULT, 0.9)


class RingGear(unittest.TestCase):
    def test_transverse_load_hand_value(self):
        self.assertAlmostEqual(M.ring_gear_bolts(3000, 200, 10, 40000)["F_Q"], 2 * 3000e3 / (200 * 10), places=9)

    def test_safety_scales_with_clamp_load(self):
        s1 = M.ring_gear_bolts(3000, 200, 10, 20000)["S_slip"]
        s2 = M.ring_gear_bolts(3000, 200, 10, 40000)["S_slip"]
        self.assertAlmostEqual(s2 / s1, 2.0, places=12)
        self.assertAlmostEqual(s1, 20000 * 0.12 / 3000, places=12)


class ThermalModesMass(unittest.TestCase):
    def test_thermal_fit_hand_check_exact(self):
        self.assertAlmostEqual(M.thermal_fit(80.0, 120.0)["delta_d_fit"], 88.0, places=9)
        r = M.thermal_fit(80.0, 120.0, interference_20=20.0)
        self.assertEqual(r["state"], "clearance")
        self.assertEqual(M.thermal_fit(80.0, -40.0, interference_20=20.0)["state"], "interference")

    def test_plate_mode_hand_value(self):
        # Navier simply supported plate: a = b = 0.1 m, h = 0.004 m, E 70 GPa, ν 0.3, ρ 2700
        D = 70e9 * 0.004 ** 3 / (12 * (1 - 0.09))
        f = math.pi / 2 * (2 / 0.01) * math.sqrt(D / (2700 * 0.004))
        self.assertAlmostEqual(M.mode_estimate(100, 100, 4, 70000, 0.3, 2700) / f, 1, places=12)

    def test_mass_hand_value(self):
        self.assertAlmostEqual(M.mass_estimate(1e5, 4, 1e4, [(100, 10, 3)], 2700), 2700 * (4e5 + 1e4 + 3e3) * 1e-9, places=12)


class BenchmarkL07081(unittest.TestCase):
    """L07-081 §6: R-steps within 1 % (SPEC §7(a); fable-4 §276), two-figure printed values within 2 %."""
    R = M.vdi2230_joint(J)

    def test_resiliences(self):
        self.assertAlmostEqual(self.R["delta_S"] / 2.99e-6, 1, delta=0.01)
        self.assertAlmostEqual(self.R["delta_P"] / 0.39e-6, 1, delta=0.01)
        self.assertAlmostEqual(self.R["Phi_K"] / 0.115, 1, delta=0.01)

    def test_load_factor(self):
        self.assertAlmostEqual(self.R["Phi_n"] / 0.035, 1, delta=0.02)          # printed to two figures

    def test_embedding_loss(self):
        self.assertAlmostEqual(self.R["F_Z"] / 1.48e3, 1, delta=0.01)

    def test_required_clamp_load(self):
        self.assertAlmostEqual(self.R["F_Kreq"] / 1.0e3, 1, delta=0.01)         # R3: F_Kerf = F_KR = 1 kN
        self.assertAlmostEqual(self.R["F_Kreq_2015"] / 1.0e3, 1, delta=0.01)    # both forms agree here (BACKLOG 291)

    def test_F_Mmin(self):
        self.assertAlmostEqual(self.R["F_Mmin"] / (42.4e3 / 1.6), 1, delta=0.01)

    def test_F_Mmax(self):
        self.assertAlmostEqual(self.R["F_Mmax"] / 42.4e3, 1, delta=0.01)
        self.assertTrue(self.R["preload_ok"])                                   # 42.4 kN < 56 kN, R6

    @unittest.expectedFailure
    def test_tightening_torque(self):
        """ERRATA 2026-11-07: S22.3 with the printed d_W 17.23 / d_h 13.5 gives 108.1 Nm against the printed 104 Nm (+3.9 %);
        not tuned; lane D names the term (fable-4 §276)."""
        self.assertAlmostEqual(self.R["M_A_zul"] / 104.0, 1, delta=0.01)

    def test_R7_additional_bolt_load(self):
        self.assertAlmostEqual(self.R["F_SA_add"] / 872.0, 1, delta=0.02)
        self.assertAlmostEqual(self.R["F_SA_add_lim"] / 7924.0, 1, delta=0.01)
        self.assertTrue(self.R["R7_ok"])

    def test_fatigue(self):
        sa = 0.035 * 24.9e3 / (2 * 76.2)
        self.assertAlmostEqual(self.R["sigma_a"] / sa, 1, delta=0.02)

    def test_recorded_entries(self):
        es = BC.all_cases()
        st = {e["application"][:10]: e["status"] for e in es}
        self.assertEqual(st["SPEC §7(c)"], "PASS")
        self.assertEqual(st["SPEC §7(b)"], "NOT_RUN")
        fails = {c["name"] for c in es[0]["checks"] if c["status"] == "FAIL"}
        self.assertEqual(fails, BC.EXPECTED_MISS)
        info = {c["name"] for c in es[0]["checks"] if c["status"] == "INFO"}
        self.assertTrue(any("51" in n for n in info))                           # σ_A 51 comparison is INFO (R12 §276(e))


class Imports(unittest.TestCase):
    def test_run_id_resolves_to_the_S06_row(self):
        from sheetkit import run_id
        with open(BC.S06_RESULTS, encoding="utf-8") as fh:
            runs = json.load(fh)["runs"]
        im = BC.s06_imports()
        ids = {run_id(r): r for r in runs}
        row = ids[im[0]["run_id"]]
        self.assertTrue(row["application"].startswith("L07-054 NTN example 4"))
        # L07-054 p. A-46 prints F_r,I 5980 N, F_r,II 4180 N
        self.assertAlmostEqual(im[0]["value"] / 5980, 1, delta=0.01)
        self.assertAlmostEqual(im[1]["value"] / 4180, 1, delta=0.01)


class Schema(unittest.TestCase):
    def test_schema_outputs_carry_source_and_confidence(self):
        with open(os.path.join(HERE, "schema.json"), encoding="utf-8") as f:
            s = json.load(f)
        self.assertEqual(s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(s["version"], M.VERSION)
        for k, v in s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)


def spec_tabs():
    """The first 'Workbook:' line inside SPEC §10 (header change lines and other sections ignored)."""
    with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    sec = re.search(r"^## 10\b.*?(?=^## |\Z)", text, re.S | re.M).group(0)
    line = re.search(r"Workbook:([^\n]*)", sec).group(1)
    return set(re.findall(r"`([^`]+)`", line)) - {"Imports"}


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = X
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S22_housing-and-joints.xlsx")
        cls.B, cls.R = X.build(path=src)
        cls.formulas = load_workbook(src)
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S22 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Tab sets (fable 218); Joint_<name> instantiated per joint; Imports ignored (fable-3 §B)."""
        self.assertIn("Joint_<name>", spec_tabs())
        self.assertIn("Mass", spec_tabs())
        want = spec_tabs() - {"Joint_<name>"} | {f"Joint_{k}" for k in self.X.JOINT_TABS}
        self.assertEqual(set(self.formulas.sheetnames) - {"Imports"}, want)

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
            if isinstance(exp, str):
                self.assertEqual(got, exp, (tab, coord))
            else:
                self.assertIsInstance(got, (int, float), (tab, coord, got))
                if exp == 0:
                    self.assertAlmostEqual(got, 0, places=12, msg=(tab, coord))
                else:
                    self.assertAlmostEqual(got / exp, 1, delta=1e-9, msg=(tab, coord, got, exp))
            n += 1
        self.assertGreater(n, 200)

    def test_live_tabs_hold_formulas(self):
        for t, k in self.X.formula_counts(self.B).items():
            if t not in ("Cover", "Inputs", "Calibrations", "Imports"):
                self.assertGreater(k, 0, t)

    def test_thermal_case_governs_on_the_split_line(self):
        ws = self.wb["Joint_SplitLine"]
        got = {ws.cell(row=r, column=1).value: ws.cell(row=r, column=2).value for r in range(1, ws.max_row + 1)}
        self.assertEqual(got["governing case"], "cold −40 °C")

    def test_benchmark_live_row_status_matches_record(self):
        b = self.wb["Benchmark"]
        recs = {ch["name"]: ch["status"] for e in BC.all_cases() for ch in e["checks"]}
        for i in range(self.B.live_rows):
            self.assertEqual(b.cell(4 + i, 6).value, recs[b.cell(4 + i, 1).value], b.cell(4 + i, 1).value)


if __name__ == "__main__":
    unittest.main()
