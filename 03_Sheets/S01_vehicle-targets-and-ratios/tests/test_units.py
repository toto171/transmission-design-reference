"""S01 acceptance tests (SPEC §8) other than the benchmark case. Run: python3 -m unittest discover -s tests"""
import math
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s01_vehicle_targets_ratios as M  # noqa: E402


def synthetic_case():
    """Illustrative full input set (spec §3 typical ranges) used only to exercise every formula."""
    veh = M.Vehicle(m_kerb=1500, m_gvw=2000, m_tow=1500, tyre="225/45R17", CdA=0.70, xi=0.6,
                    J_wheels=4.0, layout="FWD transverse", wheelbase_mm=2700)
    eng = M.Engine(n_rpm=[1000, 1500, 2000, 3000, 4000, 5000, 6000, 6500],
                   T_Nm=[180, 250, 320, 340, 340, 320, 290, 260], n_idle=800, n_max=6500, n_launch=1500,
                   J_e=0.15)
    tg = M.Targets(v_max_kmh=230, grade_pct=30, grade_tow_pct=12, n_cruise_rpm=2200, v_cruise_kmh=120,
                   n_gears=6, phi2=1.05, i_fd=3.6)
    return veh, eng, tg


def performance_case():
    """Illustrative performance-class input set (RWD, S01.5b governs) used only to exercise the formulas."""
    veh = M.Vehicle(m_kerb=1700, m_gvw=2000, tyre="305/30R20", CdA=0.75, xi=0.46, J_wheels=5.0,
                    layout="RWD longitudinal", vehicle_class="performance", wheelbase_mm=2810, lf_L=0.46)
    eng = M.Engine(n_rpm=[1000, 2000, 3600, 5000, 6400, 6600], T_Nm=[500, 750, 880, 840, 720, 700],
                   n_idle=800, n_max=6600, n_launch=3500, J_e=0.25)
    tg = M.Targets(v_max_kmh=300, grade_pct=30, n_cruise_rpm=1900, v_cruise_kmh=120, n_gears=6, phi2=1.05, i_fd=3.73)
    return veh, eng, tg


DATA = os.path.join(SHEET, "..", "..", "02_Library", "_data")


class TestMethod(unittest.TestCase):
    def test_rdyn_formula_three_sizes(self):
        # S01.1 by hand: k (12.7 D + 0.01 W AR)
        for tyre, W, AR, D in (("205/55R16", 205, 55, 16), ("P215/65R17", 215, 65, 17), ("305/30ZR20", 305, 30, 20)):
            self.assertAlmostEqual(M.r_dyn(*M.parse_tyre(tyre)), 0.97 * (12.7 * D + 0.01 * W * AR), places=9)

    def test_rdyn_against_epa_nv(self):
        # Real-world check in place of ETRTO rev/km (not in the library yet): EPA N/V 22 rpm/mph,
        # Charger 845RE top 0.67 x axle 2.65, P215/65R17 (pack B3, sources B3-S02, B3-S08)
        r = M.r_dyn(*M.parse_tyre("P215/65R17")) / 1000
        nv = M.engine_speed_rpm(0.44704, 0.67 * 2.65, r)
        self.assertAlmostEqual(nv / 22.0, 1.0, delta=0.01)

    def test_rdyn_against_maker_rev_per_km(self):
        """S01.1 with k_dyn 0.97 against maker rolling circumference (02_Library/_data, Continental 2015 data book;
        not ETRTO, which is paywalled): within 1 % for three sizes (observed -0.12 / -0.20 / -0.25 %)."""
        import csv
        rows = {r[0]: r for r in csv.reader(open(os.path.join(DATA, "tyre_revs_per_km_continental-2015.csv")))}
        for size in ("205/55R16", "215/65R17", "305/30R20"):
            ref = M.r_dyn_from_rev_per_km(float(rows[size][2]))
            self.assertAlmostEqual(M.r_dyn(*M.parse_tyre(size)) / ref, 1.0, delta=0.01, msg=size)

    def test_road_load_against_epa_coastdown(self):
        """F_road at 100 km/h from physical parameters (Cd 0.304, A 2.39 m2 from B3-S15; ETW 4250 lb; f0 0.010
        CALIBRATE) against the EPA target coefficients of test vehicle L2LDD7713 (2014-23 Charger SXT RWD,
        02_Library/_data/epa_test_car_list): within 5 % (observed -2.2 %). Also checks the A, B, C form."""
        import csv
        rows = list(csv.reader(open(os.path.join(DATA, "epa_test_car_list", "reference_vehicles_MY2016-2023.csv"),
                                    encoding="utf-8", errors="replace")))
        h = rows[0]
        r = next(r for r in rows[1:] if r[h.index("Test Vehicle ID")] == "L2LDD7713")
        A, B, C = (float(r[h.index(k)]) for k in ("Target Coef A (lbf)", "Target Coef B (lbf/mph)", "Target Coef C (lbf/mph**2)"))
        m = float(r[h.index("Equivalent Test Weight (lbs.)")]) * 0.45359237
        lbf, mph = 4.4482216152605, 0.44704
        abc = (A * lbf, B * lbf / mph, C * lbf / mph ** 2)
        v = 100 / 3.6
        F_epa = M.road_load(v, m, 0.0, M.Vehicle(m_kerb=m, m_gvw=m, ABC_rl=abc))
        mphv = v / mph
        self.assertAlmostEqual(F_epa, (A + B * mphv + C * mphv ** 2) * lbf, places=6)
        F_phys = M.road_load(v, m, 0.0, M.Vehicle(m_kerb=m, m_gvw=m, CdA=0.304 * 2.39))
        self.assertAlmostEqual(F_phys / F_epa, 1.0, delta=0.05)

    def test_dynamic_axle_load(self):
        veh = M.Vehicle(m_kerb=1000, m_gvw=1000, wheelbase_mm=2500, h_cg=0.5, lf_L=0.5, mu_max=1.0, layout="RWD")
        self.assertAlmostEqual(M.drive_axle_load(veh, 1000), 1000 * 9.81 * 0.5 / (1 - 0.2), places=9)
        veh.drive = "FWD"
        self.assertAlmostEqual(M.drive_axle_load(veh, 1000), 1000 * 9.81 * 0.5 / (1 + 0.2), places=9)
        veh.drive = "AWD"
        self.assertAlmostEqual(M.drive_axle_load(veh, 1000), 9810.0, places=9)

    def test_v03_ceiling_mass_and_subclass(self):
        veh, eng, tg = performance_case()
        f = M.first_gear_overall(veh, eng, tg, M.vehicle_r_dyn_mm(veh) / 1000, 0.95)
        self.assertEqual(f["traction_mass_kg"], veh.m_kerb + 75.0)
        self.assertEqual(f["subclass"], "muscle/GT")          # 880 Nm, RWD
        self.assertEqual(f["v1_target_kmh"], 95.0)
        self.assertEqual(f["chosen"], f["first_gear_speed"])  # performance: reported, not capped
        veh2, eng2, tg2 = synthetic_case()
        f2 = M.first_gear_overall(veh2, eng2, tg2, M.vehicle_r_dyn_mm(veh2) / 1000, 0.95)
        self.assertEqual(f2["traction_mass_kg"], veh2.m_kerb + 75.0)
        self.assertLessEqual(f2["chosen"], f2["ceiling"] + 1e-12)

    def test_at8_progression_steps_1_to_3(self):
        sc = M.step_criteria([4.71, 3.14, 2.1, 1.67, 1.29, 1.0, 0.84, 0.67], 2.65, "AT")
        self.assertTrue(sc["progression_ok"])
        self.assertEqual(sc["progression_info_increases"], [3])
        self.assertFalse(M.step_criteria([2.66, 1.78, 1.3, 1.0, 0.74, 0.5], 3.73, "manual")["progression_ok"] is False)

    def test_step_kinds(self):
        self.assertEqual(M.step_kinds([2.66, 1.78, 1.3, 1.0, 0.74, 0.5]),
                         ["progression", "progression", "progression", "overdrive", "overdrive"])
        self.assertEqual(M.step_kinds([4.7, 3.1, 2.1, 1.7, 1.3, 1.0, 0.8, 0.67], "AT")[-2:], ["overdrive", "overdrive"])

    def test_road_load_and_grade_inverse(self):
        veh = M.Vehicle(m_kerb=1500, m_gvw=2000, tyre="205/55R16", CdA=0.65, f0=0.011, f1=0.0001)
        v, m = 100 / 3.6, 2000
        th = math.atan(0.12)
        F = M.road_load(v, m, th, veh)
        aero = 0.5 * 1.2 * 0.65 * v * v
        self.assertAlmostEqual(M.grade_from_surplus(F - aero, m, 0.011 + 0.0001 * v), 12.0, places=8)
        self.assertAlmostEqual(M.road_load(v, m, 0.0, veh), m * 9.81 * (0.011 + 0.0001 * v) + aero, places=9)

    def test_geometric_progression_hand(self):
        r, phi = M.progression(4.0, 1.0, 6, 1.0)
        for a, b in zip(r, [4.0, 3.03143, 2.29740, 1.74110, 1.31951, 1.0]):
            self.assertAlmostEqual(a, b, places=4)
        self.assertAlmostEqual(phi, 1.31951, places=5)

    def test_progressive_progression_hand(self):
        # i_k = 0.8 * 1.25^(6-k) * 1.1^(0.5 (6-k)(5-k)), hand-computed
        r, phi = M.progression(6.3324, 0.8, 6, 1.1)
        for a, b in zip(r, [6.3324, 3.4601, 2.0797, 1.3750, 1.0000, 0.8]):
            self.assertAlmostEqual(a, b, places=3)
        self.assertAlmostEqual(phi, 1.25, places=4)

    def test_step_flags(self):
        self.assertEqual(M.step_flags([1.5, 1.3, 1.4, 1.7]), ["", "", "larger than step below",
                                                              ">1.6; larger than step below"])

    def test_calibrations_listed(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S01_kdyn", "CAL_S01_f0_f1", "CAL_S01_mu_max", "CAL_S01_eta_dl", "CAL_S01_shift_hyst"):
            self.assertIn(n, names)

    def test_full_run_synthetic(self):
        veh, eng, tg = synthetic_case()
        out = M.run(veh, eng, tg)
        ev = out["evaluation"]
        self.assertTrue(ev["v_max_kmh"] and ev["t_0_100_s"])
        self.assertEqual(len(ev["shift_map"]), 5)


def _sig(a, b, sf=4):
    if a is None or b is None or isinstance(a, str) or isinstance(b, str):
        return a == b or (a in (None, "", "n/a") and b in (None, "", "n/a"))
    if isinstance(a, bool) or isinstance(b, bool):
        return bool(a) == bool(b)
    if a == b:
        return True
    return abs(a - b) <= 0.5 * 10 ** (-(sf - 1)) * max(abs(a), abs(b))


class TestWorkbookAgreement(unittest.TestCase):
    """Every output cell is a formula, and the workbook agrees with the module to 4 s.f. (SPEC §8)."""

    case = staticmethod(synthetic_case)

    @classmethod
    def setUpClass(cls):
        from export_workbook import export
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.tmp = tempfile.mkdtemp()
        veh, eng, tg = cls.case()
        cls.out = M.run(veh, eng, tg)
        p = export(veh, eng, tg, None, "manual", os.path.join(cls.tmp, "S01_test.xlsx"), "synthetic test case")
        cls.wb_f = load_workbook(p)
        rp = recalc_with_libreoffice(p, os.path.join(cls.tmp, "recalc"))
        if rp is None:
            raise unittest.SkipTest("LibreOffice not available to recalculate")
        cls.wb = load_workbook(rp, data_only=True)

    def name(self, nm):
        dn = self.wb.defined_names[nm]
        sheet, ref = list(dn.destinations)[0]
        return self.wb[sheet][ref.replace("$", "")].value

    def test_outputs_are_formulas(self):
        for sh in ("Targets", "Ratios", "TractiveForce", "ShiftMap", "Accel"):
            ws = self.wb_f[sh]
            for row in ws.iter_rows(min_row=2, min_col=2, max_col=min(ws.max_column, 12)):
                for c in row:
                    if isinstance(c.value, (int, float)) and sh not in ("TractiveForce",):
                        self.fail(f"pasted value in {sh}!{c.coordinate}")

    def test_no_error_cells(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), f"{ws.title}: {v}")

    def test_synthesis_agrees(self):
        s = self.out["synthesis"]
        self.assertTrue(_sig(self.name("r_dyn_mm"), self.out["evaluation"]["r_dyn_mm"]))
        self.assertTrue(_sig(self.name("top_ov"), s["i_n_i_fd"]))
        self.assertTrue(_sig(self.name("pm_ov"), s["i_n_i_fd_power_matched"]))
        self.assertTrue(_sig(self.name("c_grade"), s["first"]["grade"]))
        self.assertTrue(_sig(self.name("c_start"), s["first"]["startability"]))
        self.assertTrue(_sig(self.name("c_traction"), s["first"]["traction"]))
        self.assertTrue(_sig(self.name("c_trac_dyn"), s["first"]["traction_dynamic"]))
        self.assertTrue(_sig(self.name("ceiling"), s["first"]["ceiling"]))
        self.assertTrue(_sig(self.name("c_v1"), s["first"]["first_gear_speed"] or ""))
        self.assertTrue(_sig(self.name("m_tr"), s["first"]["traction_mass_kg"]))
        self.assertTrue(_sig(self.name("i1_ov"), s["first"]["chosen"]))
        self.assertTrue(_sig(self.name("i1_ov"), s["first"]["chosen"]))
        self.assertTrue(_sig(self.name("phi_1"), s["phi1"]))
        ws = self.wb["Ratios"]
        for k, ik in enumerate(s["ratios"]):
            self.assertTrue(_sig(ws.cell(row=k + 2, column=2).value, ik), f"gear {k+1}")

    def test_evaluation_agrees(self):
        ev = self.out["evaluation"]
        ws = self.wb["Ratios"]
        for k, o in enumerate(ev["overall"]):
            self.assertTrue(_sig(ws.cell(row=k + 2, column=4).value, o))
            self.assertTrue(_sig(ws.cell(row=k + 2, column=7).value, ev["v_at_nmax_kmh"][k]))
            self.assertTrue(_sig(ws.cell(row=k + 2, column=9).value, ev["grade_max_by_gear_GVW_pct"][k]), f"grade {k+1}")
            self.assertTrue(_sig(ws.cell(row=k + 2, column=10).value, ev["grade_max_by_gear_tow_pct"][k]))
        for k, (p, f) in enumerate(zip(ev["steps"], ev["step_flags"])):
            self.assertTrue(_sig(ws.cell(row=k + 2, column=5).value, p))
            self.assertEqual(ws.cell(row=k + 2, column=6).value or "", f)
        pairs = [("spread", ev["spread"]), ("n_at_v_cruise", ev["n_at_v_cruise_rpm"]),
                 ("grade_launch_GVW", ev["grade_launch"]["GVW"]["engine_limited_pct"]),
                 ("grade_launch_GVW_trac", ev["grade_launch"]["GVW"]["traction_limited_pct"]),
                 ("grade_launch_tow", ev["grade_launch"]["GVW+tow"]["engine_limited_pct"]),
                 ("grade_launch_tow_trac", ev["grade_launch"]["GVW+tow"]["traction_limited_pct"]),
                 ("v_max", ev["v_max_kmh"]), ("gear_vmax", ev["gear_vmax"]), ("n_vmax", ev["n_vmax_rpm"]),
                 ("vmax_in_range", ev["vmax_in_engine_range"]), ("t_0_100", ev["t_0_100_s"]),
                 ("t_80_120", ev["t_80_120_s"]), ("T_in_max", ev["T_in_max_Nm"]), ("n_in_max", ev["n_in_max_rpm"])]
        for nm, v in pairs:
            self.assertTrue(_sig(self.name(nm), v), f"{nm}: workbook {self.name(nm)} module {v}")

    def test_shift_map_agrees(self):
        ws = self.wb["ShiftMap"]
        for k, row in enumerate(self.out["evaluation"]["shift_map"]):
            r = k + 2
            self.assertTrue(_sig(ws.cell(row=r, column=4).value, row["v_up_full_kmh"]))
            self.assertTrue(_sig(ws.cell(row=r, column=5).value, row["v_up_eco_kmh"]))
            for q, p in enumerate((0, 25, 50, 75, 100)):
                self.assertTrue(_sig(ws.cell(row=r, column=6 + q).value, row[f"up_{p}"]))
                self.assertTrue(_sig(ws.cell(row=r, column=11 + q).value, row[f"down_{p}"]))


class TestWorkbookAgreementPerformance(TestWorkbookAgreement):
    """Same agreement checks on the performance-class path (S01.5b governs)."""
    case = staticmethod(performance_case)


if __name__ == "__main__":
    unittest.main()
