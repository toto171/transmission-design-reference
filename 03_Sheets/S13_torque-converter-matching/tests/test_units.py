"""S13 acceptance tests (SPEC v0.3.4 §8 + RULINGS round 5 §99, round 6 §140/§125, Fable 216(a)). Run: python3 -m unittest discover -s tests
The LibreOffice agreement test fails, never skips, without LibreOffice."""
import math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s13_torque_converter as M  # noqa: E402
import benchmark_cases as B  # noqa: E402

CH = M.Characteristic([[a, b, c * 1e-3] for a, b, c in M.L01006])


class Spec8(unittest.TestCase):
    def test_K_lambda_round_trip(self):
        for K in (120.0, 166.9, 210.0):
            self.assertAlmostEqual(M.K_from_KT(M.KT_from_K(K)), K, places=9)
            kt = M.KT_from_K(K)
            self.assertAlmostEqual(M.KT_from_lam(M.lam_from_KT(kt, 260), 260), kt, places=15)

    def test_stall_monotone_and_dip(self):
        Te = M.engine_torque([(800, 150), (2000, 250), (4000, 330), (6000, 300)])
        st = M.stall_point(Te, CH)
        self.assertAlmostEqual(Te(st["n_stall"]), CH.KT(0) * (st["n_stall"] * M.W) ** 2, delta=1e-3)
        # curve with a dip: torque falls below the parabola at 1,600 rpm and recovers above it later -> lowest crossing
        Te2 = M.engine_torque([(800, 150), (1500, 160), (1600, 60), (1700, 200), (3500, 500), (6000, 400)])
        st2 = M.stall_point(Te2, CH)
        self.assertLess(st2["n_stall"], 1600)

    def test_eta_tr_sr_and_coupling(self):
        for sr in (0.1, 0.5, 0.8):
            self.assertAlmostEqual(CH.eta(sr), CH.TR(sr) * sr, places=12)
        for sr in (0.9, 0.95):
            self.assertAlmostEqual(CH.eta(sr), sr, places=12)
        self.assertAlmostEqual(M.coupling_point(CH), 0.85, places=9)

    def test_D5_law(self):
        lam = 3.9e-3
        d1 = M.size_diameter(2400, 200, lam)["D_req_mm"]
        d2 = M.size_diameter(4800, 200, lam)["D_req_mm"]          # K_stall doubled
        self.assertAlmostEqual(d2 / d1, 2 ** (-2 / 5), places=9)

    def test_step8_formulas(self):
        F = M.rotation_bias(2000, 1400, 125, 60)
        self.assertGreater(F, 0)                                   # engine faster than turbine -> towards the cover
        self.assertLess(M.rotation_bias(1400, 2000, 125, 60), 0)
        # S13.6 (SPEC v0.3.4): oil at omega_bar = (omega_e + omega_t)/2, datum r_o, (r_o^2 - r_i^2)^2; hand value, rho 850 (CAL_S13_rho)
        wbar, wt = 0.5 * (2000 + 1400) * M.W, 1400 * M.W
        self.assertAlmostEqual(F, math.pi * 850 / 4 * (wbar ** 2 - wt ** 2) * (0.125 ** 2 - 0.06 ** 2) ** 2, places=6)
        A = math.pi * (125 ** 2 - 100 ** 2)
        lu = M.lockup_capacity(1, 0.12, 5.0, A, 125, 100, F)
        self.assertAlmostEqual(lu["T_c"], 0.12 * (0.5 * A + F) * M.S12.mean_radius(125, 100) / 1000, places=9)
        self.assertTrue(M.lockup_at(2000, 0.9, 1, 0.12, 5.0, A, 125, 100, 125, 60)["F_bias_upper_bound"])
        self.assertAlmostEqual(M.k_eff(300, 0.25), 1200.0)
        self.assertEqual(M.pendulum_order(n_order=2)["R_over_r"], 4)
        self.assertAlmostEqual(M.pendulum_order(R_over_r=2.25)["n_order"], 1.5)
        self.assertFalse(M.shudder_screen(0.13, 0.12)["end_point_ok"])

    def test_lb_ft_conversion(self):
        self.assertAlmostEqual(M.lb_ft_K_to_Nm(200.0), 200.0 / math.sqrt(1.3558179), places=9)


class Cases(unittest.TestCase):
    def test_l01054_stall_10pct(self):
        a = B.L01054
        n = M.K_from_KT(M.KT_from_lam(a["lam"], a["D_mm"], a["rho"])) * math.sqrt(a["T_stall"])
        self.assertAlmostEqual(n / a["n_stall"], 1, delta=0.10)

    def test_l01013_K_and_idle(self):
        for n, T, K in B.L01013["stall"]:
            self.assertAlmostEqual(n / math.sqrt(T) / K, 1, delta=0.01)
        Tp = (601 / 185.1) ** 2
        self.assertLessEqual(Tp, 15.8 - 2.1)

    def test_family_peak(self):
        self.assertTrue(0.85 <= M.peak_efficiency(CH)[1] <= 0.90)

    def test_operating_point_balance(self):
        op = M.operating_point(200, 1500, CH)
        self.assertAlmostEqual(CH.KT(op["SR"]) * (op["n_pump"] * M.W) ** 2, 200, delta=1e-6)

    def test_launch_runs(self):
        Te = M.engine_torque(B.STANDIN_ENGINE)
        r = M.launch_sim(Te, CH, {"m": 1600, "r_dyn": 0.33, "eta": 0.9, "A_rl": 150, "C_rl": 0.4, "m_rot_factor": 1.08}, 5.25, 2.8, 60)
        self.assertTrue(2 < r["t_s"] < 15)

    def test_marks(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S13_family_curve", "CAL_S13_KT_stall", "CAL_S13_lockup_slip", "CAL_S13_lockup_schedule"):
            self.assertIn(n, names)
        self.assertNotIn("CAL_S13_lambda_stall", names)
        self.assertTrue(M.kt_in_band(M.cal("CAL_S13_KT_stall")))
        self.assertEqual((round(M.K_from_KT(4.3e-3)), round(M.K_from_KT(3.3e-3))), (146, 166))      # §140

    def test_lambda_per_case(self):
        h = B.HELD_CASES["L01-054"]
        self.assertAlmostEqual(M.lam_from_KT(h["KT"], h["D"], h["rho"]), 3.1e-3, places=12)
        self.assertAlmostEqual(h["KT"], 4.29e-3, delta=0.01e-3)

    def test_lockup_at_speed_ratio(self):
        r = M.lockup_at(2000, 0.9, 1, 0.12, 5.0, math.pi * (125 ** 2 - 100 ** 2), 125, 100, 125, 60)
        self.assertAlmostEqual(r["F_bias"], M.rotation_bias(2000, 1800, 125, 60), places=9)
        wbar, wt = 0.5 * (2000 + 1800) * M.W, 1800 * M.W                        # SR 0.9: omega_bar = 0.95 omega_e
        self.assertAlmostEqual(r["F_bias"], math.pi * 850 / 4 * (wbar ** 2 - wt ** 2) * (0.125 ** 2 - 0.06 ** 2) ** 2, places=6)
        r1 = M.lockup_at(2000, 1.0, 1, 0.12, 5.0, math.pi * (125 ** 2 - 100 ** 2), 125, 100, 125, 60)
        self.assertAlmostEqual(r1["F_bias"], 0.0, places=9)                  # no bias at SR 1
        self.assertGreater(r["T_c"], r1["T_c"])                              # positive bias adds to the apply force


class BiasForm(unittest.TestCase):
    """Fable 216(a), SPEC v0.3.4 S13.6; expected values written out from the form, not from the module."""

    def test_bias_vanishes_at_equal_speeds(self):
        self.assertAlmostEqual(M.rotation_bias(1500, 1500, 125, 60), 0.0, places=12)

    def test_closed_form_and_scaling(self):
        rho, ne, nt, ro, ri = 850.0, 3000.0, 2700.0, 0.130, 0.070
        wbar, wt = (ne + nt) / 2 * 2 * math.pi / 60, nt * 2 * math.pi / 60
        want = math.pi * rho / 4 * (wbar ** 2 - wt ** 2) * (ro ** 2 - ri ** 2) ** 2
        self.assertAlmostEqual(M.rotation_bias(ne, nt, 130, 70, rho=rho), want, delta=1e-9 * want)
        # (r_o^2 - r_i^2)^2 scaling: doubling both radii multiplies by 16; the old (r_o^4 - r_i^4) form scales alike but differs in value
        self.assertAlmostEqual(M.rotation_bias(ne, nt, 260, 140, rho=rho) / M.rotation_bias(ne, nt, 130, 70, rho=rho), 16.0, places=9)
        old = math.pi * rho / 4 * ((ne * 2 * math.pi / 60) ** 2 - wt ** 2) * (ro ** 4 - ri ** 4)
        self.assertNotAlmostEqual(M.rotation_bias(ne, nt, 130, 70, rho=rho), old, delta=0.05 * old)          # the superseded §99(c) form differs

    def test_bias_is_less_than_the_full_chamber_form_it_replaces(self):
        # omega_bar < omega_e and (r_o^2 - r_i^2)^2 < r_o^4 - r_i^4 ... (a - b)^2 <= a^2 - b^2 for a >= b >= 0 with a = r_o^2, b = r_i^2
        for ne, nt in ((2000, 1800), (3000, 2000), (2500, 2450)):
            new = M.rotation_bias(ne, nt, 125, 60)
            old = math.pi * 850 / 4 * ((ne * M.W) ** 2 - (nt * M.W) ** 2) * (0.125 ** 4 - 0.06 ** 4)
            self.assertLess(new, old)


class Backlog213Outputs(unittest.TestCase):
    """BACKLOG 213: the outputs SPEC §4, §9, §10 and step 2 name. Expected values from the spec text and the L01-006 Table 2.1 data."""

    def test_lockup_schedule_default_is_20kmh_2nd_plus(self):
        self.assertTrue(M.lockup_schedule(25.0, 2)["locked"])
        self.assertFalse(M.lockup_schedule(15.0, 3)["locked"])
        self.assertFalse(M.lockup_schedule(25.0, 1)["locked"])
        self.assertFalse(M.lockup_schedule(20.0, 3)["locked"])                  # 'above' 20 km/h
        self.assertTrue(M.lockup_schedule(31.0, 1, {"v_min_kmh": 30.0, "gear_min": 1})["locked"])

    def test_launch_multiplication_below_stall_value(self):
        m = M.launch_multiplication(CH)
        self.assertAlmostEqual(m["TR_stall"], 2.14, places=9)                   # L01-006 Table 2.1
        for sr, tr in ((0.1, 1.99), (0.2, 1.84), (0.3, 1.70)):
            self.assertAlmostEqual(m["at_SR"][sr]["TR"], tr, places=9)
            self.assertLess(m["at_SR"][sr]["TR"], m["TR_stall"])
        self.assertAlmostEqual(m["at_SR"][0.3]["share_of_stall"], 1.70 / 2.14, places=9)

    def test_efficiency_map(self):
        rows = M.efficiency_map(CH, [0.0, 0.5, 0.8, 0.9])
        self.assertEqual([r["SR"] for r in rows], [0.0, 0.5, 0.8, 0.9])
        self.assertAlmostEqual(rows[1]["eta"], 1.43 * 0.5, places=9)           # eta = TR SR
        self.assertAlmostEqual(rows[3]["eta"], 0.9, places=9)                   # eta = SR beyond the coupling point
        self.assertAlmostEqual(rows[0]["eta"], 0.0, places=12)

    def test_stall_in_gear_check(self):
        r = M.stall_in_gear_check(400.0, 4.0, 3.5, 0.33, 20000.0, 0.95)
        self.assertAlmostEqual(r["F_wheel"], 400 * 4 * 3.5 * 0.95 / 0.33, places=6)
        self.assertEqual(r["ok"], r["F_wheel"] <= 20000.0)
        self.assertFalse(M.stall_in_gear_check(400.0, 4.0, 3.5, 0.33, 10000.0)["ok"])

    def test_controlled_slip_energy_to_s12(self):
        r = M.controlled_slip_energy(150.0, 30.0, 10.0, 20000.0)
        P = 150.0 * 30.0 * 2 * math.pi / 60
        self.assertAlmostEqual(r["P_W"], P, places=9)
        self.assertAlmostEqual(r["E_J"], P * 10.0, places=9)
        self.assertAlmostEqual(r["q_W_mm2"], P / 20000.0, places=12)
        self.assertAlmostEqual(r["e_J_mm2"], P * 10.0 / 20000.0, places=12)

    def test_damper_screen_wraps_secant_and_resonance(self):
        r = M.damper_screen(300.0, math.radians(15), 0.15, 0.08, 1200)
        self.assertAlmostEqual(r["k_eff"], 300.0 / math.radians(15), places=9)
        self.assertAlmostEqual(r["f_res_Hz"], math.sqrt(r["k_eff"] * (0.15 + 0.08) / (0.15 * 0.08)) / (2 * math.pi), places=9)

    def test_version(self):
        self.assertEqual(M.VERSION, "0.1.3")


class LaunchTrace(unittest.TestCase):
    """Step 6: the trace option leaves the integration unchanged and each row obeys the wheel-force balance written out here."""
    VEH = {"m": 1600, "r_dyn": 0.33, "eta": 0.9, "A_rl": 150, "B_rl": 0.0, "C_rl": 0.4, "m_rot_factor": 1.08}

    def test_trace_does_not_change_the_result(self):
        Te = M.engine_torque(B.STANDIN_ENGINE)
        a = M.launch_sim(Te, CH, self.VEH, 5.25, 2.8, 100)
        b = M.launch_sim(Te, CH, self.VEH, 5.25, 2.8, 100, trace_every_s=0.5)
        self.assertEqual((a["t_s"], a["v_kmh"]), (b["t_s"], b["v_kmh"]))
        self.assertGreater(len(b["trace"]), 5)

    def test_trace_rows_satisfy_the_force_balance_and_speed_relation(self):
        Te = M.engine_torque(B.STANDIN_ENGINE)
        for d in M.launch_sim(Te, CH, self.VEH, 5.25, 2.8, 100, trace_every_s=0.5)["trace"]:
            self.assertAlmostEqual(d["n_turbine"], d["v"] / 0.33 * d["i"] * 2.8 / M.W, places=6)
            F = d["T_turbine"] * d["i"] * 2.8 * 0.9 / 0.33 - (150 + 0.4 * d["v"] ** 2)
            self.assertAlmostEqual(d["F"], F, places=6)

    def test_start_of_launch_is_stall_torque_ratio(self):
        Te = M.engine_torque(B.STANDIN_ENGINE)
        d = M.launch_sim(Te, CH, self.VEH, 5.25, 2.8, 100, trace_every_s=0.5)["trace"][0]
        st = M.stall_point(Te, CH)
        self.assertAlmostEqual(d["T_turbine"], CH.TR(0.0) * Te(st["n_stall"]), delta=1e-3 * d["T_turbine"])


def _spec_tabs():
    import re
    spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
    line = re.search(r"Workbook: (.*)", spec).group(1)
    return re.findall(r"`([^`]+)`", line)


def _ok(a, b, tol=1e-9):
    if isinstance(b, bool) or isinstance(a, bool):
        return bool(a) == bool(b)
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))


class WorkbookAgreement(unittest.TestCase):
    """Module vs the LibreOffice-recalculated workbook. Fails (does not skip) when LibreOffice is unavailable."""

    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        cls.X = X
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S13.xlsx")
        X.build(cls.path)
        cls.layout = X.build.layout
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S13 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.wf = load_workbook(cls.path)

    def test_tab_list_matches_spec(self):
        self.assertEqual(set(self.wf.sheetnames), set(_spec_tabs()))                # sets, not order (SPEC_CONVENTIONS v0.2, Fable 218)
        self.assertEqual(set(self.wf.sheetnames), {"Cover", "Inputs", "Characteristic", "Stall", "Operating", "Launch", "Lockup", "Damper", "Benchmark", "Calibrations"})

    def test_formula_counts(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        self.assertEqual(n("Inputs"), 0)
        for tab, k in (("Characteristic", 40), ("Stall", 200), ("Operating", 20), ("Launch", 30), ("Lockup", 15), ("Damper", 6), ("Benchmark", 6)):
            self.assertGreater(n(tab), k, tab)

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_characteristic_and_stall(self):
        c = self.wb["Characteristic"]
        for r in range(3, 16):
            self.assertAlmostEqual(c[f"D{r}"].value / c[f"G{r}"].value, 1, delta=1e-9)
        s = self.wb["Stall"]
        self.assertAlmostEqual(s["H2"].value / s["H3"].value, 1, delta=1e-3)       # 50 rpm scan with linear interpolation
        for r in (8, 9, 10):
            self.assertTrue(_ok(s[f"H{r}"].value, s[f"I{r}"].value, 1e-9), r)      # sizing S13.3

    def test_operating_checks(self):
        ws = self.wb["Operating"]
        for r in range(3, ws.max_row + 1):
            if ws[f"B{r}"].value and ws[f"B{r}"].value > 0:
                self.assertTrue(_ok(ws[f"H{r}"].value, ws[f"C{r}"].value, 1e-9), r)
            if isinstance(ws[f"D{r}"].value, (int, float)):
                self.assertTrue(_ok(ws[f"I{r}"].value, ws[f"E{r}"].value, 1e-9), r)

    def _vertical_pairs(self, tab, last, loose=()):
        ws, n = self.wb[tab], 0
        for r in range(2, last + 1):
            if ws[f"D{r}"].value is not None and ws[f"B{r}"].value is not None and ws[f"A{r}"].value:
                self.assertTrue(_ok(ws[f"B{r}"].value, ws[f"D{r}"].value, 1e-3 if r in loose else 1e-9), f"{tab} row {r}: {ws[f'A{r}'].value}")
                n += 1
        return n

    def test_launch_rows_and_trace(self):
        self.assertGreaterEqual(self._vertical_pairs("Launch", 11, loose=(10,)), 5)    # row 10: 50 rpm scan vs the solver
        ws, lay = self.wb["Launch"], self.layout
        for r in range(lay["launch_trace_first"], lay["launch_trace_first"] + lay["launch_trace_n"]):
            self.assertTrue(_ok(ws[f"H{r}"].value, ws[f"D{r}"].value, 1e-9), r)    # n_turbine
            self.assertTrue(_ok(ws[f"I{r}"].value, ws[f"G{r}"].value, 1e-9), r)    # wheel force
        self.assertAlmostEqual(ws["B7"].value / ws["B10"].value, 1.0, delta=1e-3)    # launch-start T_t vs the Stall tab scan (50 rpm grid)

    def test_launch_start_against_stall_solver(self):
        # expected: TR_stall x T_pump at the stall point, here from the module's solver (10 % of the held-case tolerance is not needed)
        Te = M.engine_torque(B.STANDIN_ENGINE)
        st = M.stall_point(Te, CH)
        self.assertAlmostEqual(self.wb["Launch"]["B7"].value / (CH.TR(0.0) * Te(st["n_stall"])), 1.0, delta=1e-3)

    def test_lockup(self):
        self.assertGreaterEqual(self._vertical_pairs("Lockup", 9), 7)
        ws, t0 = self.wb["Lockup"], self.layout["lockup_table_first"]
        for r in range(t0, t0 + 3):
            self.assertTrue(_ok(ws[f"B{r}"].value, ws[f"E{r}"].value, 1e-9), r)
            self.assertTrue(_ok(ws[f"D{r}"].value, ws[f"F{r}"].value, 1e-9), r)
        self.assertAlmostEqual(ws[f"B{t0 + 2}"].value, 0.0, places=9)               # no bias at SR 1 (hand check)

    def test_damper(self):
        self.assertEqual(self._vertical_pairs("Damper", 8), 7)

    def test_benchmark_tab(self):
        """Live rows against the published values (L01-054 stall 2,600 rpm; L01-013 K 185.1) and the module's K band (RULINGS round 6 par. 140)."""
        ws = self.wb["Benchmark"]
        rows = {ws[f"A{r}"].value: (ws[f"B{r}"].value, ws[f"D{r}"].value) for r in range(2, ws.max_row + 1) if ws[f"A{r}"].value}
        v, pub = rows["n_stall = K sqrt(T)"]
        self.assertAlmostEqual(v / pub, 1, delta=0.01)
        v, pub = rows["K = n/sqrt(T)"]
        self.assertAlmostEqual(v / pub, 1, delta=0.001)
        for k in ("K_stall at band high = 9.549/sqrt(K_T)", "K_stall at band low"):
            self.assertAlmostEqual(rows[k][0] / rows[k][1], 1, delta=1e-9)
        self.assertEqual(round(rows["K_stall at band high = 9.549/sqrt(K_T)"][0]), 146)
        self.assertEqual(round(rows["K_stall at band low"][0]), 166)
        self.assertTrue(rows["L01-054 K_T within the band"][0])


if __name__ == "__main__":
    unittest.main()
