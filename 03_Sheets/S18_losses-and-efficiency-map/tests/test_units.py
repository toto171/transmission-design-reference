"""S18 tests (SPEC v0.3.4 §8). Expected values are hand evaluations of the SPEC equations, SPEC/§6 statements or source pages,
never the module's own output. The workbook tests rebuild the workbook, recalculate it in LibreOffice and compare with the module;
without LibreOffice they fail (the sheet is then not built)."""
import json, os, re, sys, tempfile, unittest
from math import pi
SHEET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s18_losses as M  # noqa: E402
from sheetkit import run_id  # noqa: E402


class TestMesh(unittest.TestCase):
    def test_HV_spur_half_split(self):
        """§8: H_V for a spur pair with ε_1 = ε_2 = ε_α/2: π (u+1)/(z1 u) (1 − ε_α + ε_α²/2) by hand."""
        self.assertAlmostEqual(M.gear_loss_factor(20, 2.0, 0.0, 1.6, 0.8, 0.8), 3 * pi / 40 * 0.68, places=12)

    def test_HV_helix(self):
        """S18.1: 1/cos β_b; β_b 0.4 rad, z1 14, u 3, ε 1.4 = 0.7 + 0.7, by hand."""
        self.assertAlmostEqual(M.gear_loss_factor(14, 3.0, 0.4, 1.4, 0.7, 0.7), pi * 4 / (42 * 0.9210609940028851) * 0.58, places=12)

    def test_mu_load_exponent(self):
        """§8: double the load → ×2^0.2 ≈ 1.15."""
        self.assertAlmostEqual(M.mu_mz(200, 10, 8, 12, 0.5) / M.mu_mz(100, 10, 8, 12, 0.5), 2 ** 0.2, places=12)

    def test_mu_hand(self):
        """S18.2 by hand: 0.048 (300/(5·10))^0.2 · 10^−0.05 · 0.5^0.25 · 0.85."""
        self.assertAlmostEqual(M.mu_mz(300, 5, 10, 10, 0.5, 0.85), 0.048 * 6 ** 0.2 * 10 ** -0.05 * 0.5 ** 0.25 * 0.85, places=14)

    def test_approach_recess_sum(self):
        """ε_1 + ε_2 equals S03's ε_α for the case pairs (S03 engine)."""
        for g in M.illustrative_case()["gears"].values():
            self.assertAlmostEqual(sum(M.approach_recess(g["geo"])), g["geo"]["eps_alpha"], places=9)

    def test_zero_torque_no_load_loss(self):
        g = M.illustrative_case()["gears"]["1"]
        self.assertEqual(M.mesh_loss(g["pair"], g["geo"], 0.0, 3000.0, 12.0)["P_kW"], 0.0)


class TestChurning(unittest.TestCase):
    def test_re_boundary_continuous(self):
        """L09-105 eqs. 39-42: 0.812·4000^−0.21 = 0.1423 vs 0.142; 22.29·4000^−0.21 = 3.906; continuous within the 3-figure rounding."""
        for hi in (False, True):
            a = M.churn_regime_cm(0.3, 10.0, 100.0, 3999.999, 0.3, hi)
            b = M.churn_regime_cm(0.3, 10.0, 100.0, 4000.001, 0.3, hi)
            self.assertAlmostEqual(a / b, 1.0, delta=0.005)

    def test_eq39_hand(self):
        """Eq. 39 by hand: h/R 0.5, V0/R³ 8, Fr 20, Re_c 1000, b/R 0.4."""
        v = 0.812 * 0.5 ** 0.45 * 8 ** 0.1 * 20 ** -0.6 * 1000 ** -0.21 * 0.4 ** 0.21
        self.assertAlmostEqual(M.churn_regime_cm(0.5, 8, 20, 1000, 0.4, False), v, places=14)

    def test_eq42_hand(self):
        v = 3.906 * 0.5 ** 0.1 * 8 ** -0.35 * 2000 ** -0.88 * 0.4 ** 0.85
        self.assertAlmostEqual(M.churn_regime_cm(0.5, 8, 2000, 9000, 0.4, True), v, places=14)

    def test_torque_definition(self):
        """S18.3: T_ch = ½ ρ ω² S_m R_p³ C_m with S_m, θ by eqs. 35/36 (hand, low γ)."""
        from math import acos, sin, cos, radians
        w = {"R_p": 0.05, "b": 0.02, "m": 0.002, "Z": 48, "H_dent": 0.0045, "alpha_deg": 20, "beta_deg": 0, "h": 0.02, "V0": 1e-3}
        n = 600.0
        om = n * 2 * pi / 60
        th = 2 * acos((0.05 - 0.02) / 0.05)
        Sm = 0.05 ** 2 * (th - sin(th)) + 0.05 * th * 0.02 + 2 * 0.0045 * 0.02 * 48 / (cos(radians(20))) * th / (2 * pi)
        Re = om * 0.05 * 0.02 / 12e-6
        Fr = om ** 2 * 0.05 / 9.81
        self.assertLess(om ** 2 * (0.05 * 0.02 * 0.002) ** (1 / 3), 750)
        Cm = (0.812 * Re ** -0.21 if Re < 4000 else 0.142) * 0.4 ** 0.45 * (1e-3 / 0.05 ** 3) ** 0.1 * Fr ** -0.6 * 0.4 ** 0.21
        self.assertAlmostEqual(M.churning(w, n, 12.0, 850.0)["T_Nm"], 0.5 * 850 * om ** 2 * Sm * 0.05 ** 3 * Cm, places=12)

    def test_windage_off_below_30(self):
        self.assertEqual(M.windage(25.0)["P_kW"], 0.0)
        self.assertIsNone(M.windage(35.0)["P_kW"])


class TestBearingSealElements(unittest.TestCase):
    def test_bearing_four_term(self):
        """S18.4 by hand: M_rr = 0.02 (12·3000)^0.6, M_sl = 5·0.05, φ = 1 (builder marks), P = ω 1e-3 M."""
        r = M.bearing_friction_skf(0.02, 5.0, 0.05, 12.0, 3000.0, M_seal=1.0, M_drag=2.0)
        Mh = 0.02 * 36000 ** 0.6 + 0.25 + 3.0
        self.assertAlmostEqual(r["M_Nmm"], Mh, places=12)
        self.assertAlmostEqual(r["P_kW"], 3000 * 2 * pi / 60 * 1e-3 * Mh / 1000, places=15)

    def test_seal(self):
        """S18.5: 7.69e-6 · 40² · 3000 = 36.912 W; PTFE half (SPEC step 4)."""
        self.assertAlmostEqual(M.seal_loss(40, 3000) * 1000, 36.912, places=9)
        self.assertAlmostEqual(M.seal_loss(40, 3000, "PTFE") * 1000, 18.456, places=9)

    def test_pump_var_and_electrical(self):
        """S18.6 with η_pump read from S15 (0.95 · 0.85 at 2,000 rpm, S15 SPEC §6); P_el (1 − η_el)."""
        imp = M.eta_pump_import(2000.0, 700.0)
        self.assertAlmostEqual(imp["outputs"]["eta_pump"], 0.95 * 0.85, places=12)
        self.assertAlmostEqual(M.pump_power_var(67.2, 2.0, imp["outputs"]["eta_pump"]), 67.2 * 2 / (600 * 0.8075), places=12)
        e = M.element_losses(60.0, eta_var=0.9, electrical=[(20.0, 0.92), (10.0, 0.9)], clutch_drag=[(2.0, 1000.0)], eta_TC=0.95)
        self.assertAlmostEqual(e["electrical"], 1.6 + 1.0, places=12)
        self.assertAlmostEqual(e["clutch_drag"], 2.0 * 1000 * 2 * pi / 60 / 1000, places=12)
        self.assertAlmostEqual(e["converter"], 3.0, places=12)
        self.assertAlmostEqual(e["variator"], 6.0, places=12)

    def test_reaction_loss_empty(self):
        """Round 8 §183: CAL_S18_reaction_loss is an empty cell; it is reported and not summed."""
        self.assertIsNone(M.cal("CAL_S18_reaction_loss"))
        s = M.sum_losses({"a": 1.0, "reaction_loss": None})
        self.assertEqual(s["total"], 1.0)
        self.assertEqual(s["unsummed"], ["reaction_loss"])

    def test_import_run_ids(self):
        """RULINGS round 8 'Imported results' (c): record carries sheet, version, called_by; run id '<sheet>-<h8>'."""
        rec = M.eta_pump_import(2000.0, 700.0)
        self.assertEqual((rec["sheet"], rec["called_by"]), ("S15", "S18"))
        self.assertRegex(run_id(rec), r"^S15-[0-9a-f]{8}$")


class TestCycleLevers(unittest.TestCase):
    def test_constant_loss_exact(self):
        """§8: a constant-loss case integrates to the cycle energy exactly: 2 kW × 300 s = 600 kJ."""
        c = M.cycle_energy([{"t_s": 100.0}, {"t_s": 200.0}], lambda b: M.sum_losses({"x": 2.0}))
        self.assertEqual(c["E_kJ"], 600.0)

    def test_lever_baseline_matches_cycle(self):
        """§8: lever table consistent with the map: the baseline E equals the cycle E; shares sum to 1."""
        r = M.run()
        self.assertAlmostEqual(r["levers"][0]["E_kJ"], r["cycle"]["E_kJ"], places=9)
        self.assertAlmostEqual(sum(r["cycle"]["share"].values()), 1.0, places=12)

    def test_XL_lever_scales_mesh_only(self):
        """X_L 0.85 scales the mesh share by 0.85 (μ ∝ X_L): ΔE = −0.15 × mesh share."""
        r = M.run()
        xl = next(x for x in r["levers"] if x["lever"].startswith("X_L"))
        self.assertAlmostEqual(xl["dE_pct"], -15.0 * r["cycle"]["share"]["mesh"], places=9)

    def test_fuel_rule(self):
        """Step 7: 0.8 % fuel per 1 % efficiency (CAL_S18_fuel_sens): Δη 2 % on 6 L/100 km → 0.096 L/100 km."""
        self.assertAlmostEqual(M.fuel_impact(2.0, 6.0), 0.096, places=12)

    def test_thermal_coupling(self):
        """Step 6: S18 → S19 → S18 until |ΔT_oil| < 2 K; linear stand-ins: P = 1 − 0.005 (T − 90), T = 40 + 50 P → fixed point 90 °C."""
        r = M.thermal_coupling(lambda T: 1 - 0.005 * (T - 90), lambda P: 40 + 50 * P, 60.0)
        self.assertTrue(r["converged"])
        self.assertAlmostEqual(r["T_oil"], 90.0, delta=2.0)


def spec_tabs():
    """Tab set of the SPEC §10 'Workbook:' line with Map_<gear> instantiated for the case (gears 1, 2)."""
    with open(os.path.join(SHEET, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    line = re.search(r"Workbook:([^\n]*)", text).group(1)
    tabs = set(re.findall(r"`([^`]+)`", line))
    return (tabs - {"Map_<gear>"}) | {"Map_1", "Map_2"}


class TestWorkbook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S18.xlsx")
        X.build(path)
        cls.formulas = load_workbook(path)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "out"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S18 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.res = M.run()
        cls.case = M.illustrative_case()

    def test_tab_list_matches_spec(self):
        """SPEC_CONVENTIONS 'Built means' (sets; Fable §218): workbook tab set equals the SPEC 'Workbook:' line. Fails while the line lacks
        `Imports` (BACKLOG row to lane E)."""
        self.assertEqual(set(self.formulas.sheetnames), spec_tabs())

    def test_spec_version_stamp(self):
        self.assertEqual(M.SPEC_VERSION, "0.3.4")

    def test_benchmark_tab_deviation_and_status_are_live_formulas(self):
        """Fable-2 236(e): deviation and status cells on Benchmark are formulas; the recalculated status equals the recorded one."""
        import importlib.util
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        sp = importlib.util.spec_from_file_location("s18_run_benchmark_test", os.path.join(SHEET, "run_benchmark.py"))
        RB = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(RB)
        es = [RB.method_case()] + RB.not_run()
        tmp = tempfile.mkdtemp()
        import export_workbook as X
        path = os.path.join(tmp, "S18b.xlsx")
        X.build(path, es)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "r"))
        self.assertIsNotNone(rp, "LibreOffice not available")
        wf, wv = load_workbook(path)["Benchmark"], load_workbook(rp, data_only=True)["Benchmark"]
        recs = [ck for e in es for ck in e["checks"]]
        nform = 0
        for k, ck in enumerate(recs):
            r = 2 + k
            if ck["status"] in ("NOT_RUN", "INFO"):
                continue
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(wv.cell(row=r, column=7).value, ck["status"], ck["name"])
            if ck["deviation"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=5).value).startswith("="))
                self.assertAlmostEqual(wv.cell(row=r, column=5).value, ck["deviation"], delta=1e-4)
            nform += 1
        self.assertGreater(nform, 5)

    def test_no_error_cells(self):
        bad = [(ws.title, c.coordinate) for ws in self.wb for row in ws.iter_rows() for c in row
               if isinstance(c.value, str) and c.value.startswith(("#", "Err:"))]
        self.assertEqual(bad, [])

    def test_live_formulas(self):
        for t in ("Mesh", "Churning", "Bearings", "Seals", "Elements_Pump", "Map_1", "Map_2", "NoLoad", "Cycle", "Levers"):
            n = sum(1 for row in self.formulas[t].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreater(n, 5, t)

    def test_agreement_map(self):
        for g, rows in self.res["maps"].items():
            ws = self.wb[f"Map_{g}"]
            nT, nn = len(self.case["T_grid"]), len(self.case["n_grid"])
            for k, x in enumerate(rows):
                i, j = k // nn, k % nn
                self.assertAlmostEqual(ws.cell(row=3 + i, column=2 + j).value, x["total"], delta=1e-9 + 1e-9 * x["total"])
                eta = ws.cell(row=2 + nT + 3 + 1 + i, column=2 + j).value
                if x["eta"] is None:
                    self.assertIn(eta, (None, ""))
                else:
                    self.assertAlmostEqual(eta, x["eta"], places=9)

    def test_agreement_noload_cycle_levers_elements(self):
        nl = self.wb["NoLoad"]
        r = 1
        for g in self.case["gears"]:
            for i, x in enumerate(self.res["noload"][g]):
                self.assertAlmostEqual(nl.cell(row=r + 2 + i, column=23).value, x["T0_Nm"], places=9)
            r += len(self.case["n_grid"]) + 4
        cy = self.wb["Cycle"]
        rS = 1 + len(self.case["bins"]) + 3
        for k, s in enumerate(("mesh", "churning", "bearings", "seals"), rS + 1):
            self.assertAlmostEqual(cy.cell(row=k, column=2).value, self.res["cycle"]["by_source_kJ"][s], places=7)
        self.assertAlmostEqual(cy.cell(row=rS + 5, column=2).value, self.res["cycle"]["E_kJ"], places=7)
        lv = self.wb["Levers"]
        for k, x in enumerate(self.res["levers"][:7], 2):
            self.assertEqual(lv.cell(row=k, column=1).value, x["lever"])
            self.assertAlmostEqual(lv.cell(row=k, column=3).value, x["dE_pct"], places=7)
        ep = self.wb["Elements_Pump"]
        self.assertAlmostEqual(ep["B8"].value, self.res["step5"]["elements"]["pump_var"], places=12)
        self.assertAlmostEqual(ep["B13"].value, self.res["step5"]["sum"]["total"], places=12)
        self.assertIn(ep["B12"].value, (None, ""))

    def test_agreement_mesh(self):
        ms = self.wb["Mesh"]
        for i, (g, gd) in enumerate(self.case["gears"].items(), 2):
            ml = M.mesh_loss(gd["pair"], gd["geo"], 100.0, 3000.0, self.case["oil"]["nu"])
            self.assertAlmostEqual(ms.cell(row=i, column=8).value, ml["H_V"], places=12)
            self.assertAlmostEqual(ms.cell(row=i, column=13).value, ml["mu_mz"], places=12)
            self.assertAlmostEqual(ms.cell(row=i, column=15).value, ml["P_kW"], places=12)


if __name__ == "__main__":
    unittest.main()
