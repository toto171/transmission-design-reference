"""S10 acceptance tests (SPEC v0.2.1 §8, rulings §164, §165, Fable 193(c), 209). Run: python -m unittest discover -s tests -v. Expected values come from the
spec, the rulings and closed forms written out here. The LibreOffice agreement test fails, never skips, without LibreOffice."""
import json, math, os, sys, tempfile, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s10_dog_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402

G, WD = 31.416, 15.708                     # gap and dog width of z_d 6, r_d 45 mm, w/g 0.5


class Spec8(unittest.TestCase):
    def test_window_infinite_at_zero_dw(self):
        w = M.engagement_window(G, 45.0, 0.0, 1.0, WD, v_ax=1.0)
        self.assertTrue(math.isinf(w["t_window_ms"]))
        self.assertTrue(w["ok"])
        self.assertGreater(M.engagement_window(G, 45, 1.0, 1, WD)["t_window_ms"], M.engagement_window(G, 45, 10.0, 1, WD)["t_window_ms"])

    def test_energy_half_J_dw2_for_infinite_road(self):
        r = M.impact(100.0, 0.2, 500.0)
        self.assertAlmostEqual(r["E_imp_J"], 0.5 * 0.2 * 100 ** 2, places=9)
        self.assertAlmostEqual(M.impact(100.0, 0.2, 500.0, J_road=1e12)["E_imp_J"], r["E_imp_J"], delta=1e-6)
        self.assertAlmostEqual(r["T_peak_Nm"] ** 2 / (2 * 500.0), r["E_imp_J"], places=6)       # energy balance

    def test_retention_zero_at_tan_equals_mu(self):
        g = math.degrees(math.atan(0.1))
        self.assertAlmostEqual(M.retention(500, 45, g, mu=0.1)["F_ret_N"], 0.0, places=9)

    def test_barrel_torque_ideal(self):
        self.assertAlmostEqual(M.barrel_torque(800, 30, 30, eta_cam=1.0), 800 * 0.03 * math.tan(math.radians(30)), places=12)


class RuledForms(unittest.TestCase):
    """RULINGS round 7 §164 as the primary forms; B13 figures from SPEC §7 and Fable 209(a)."""

    def test_window_form(self):
        w = M.engagement_window(G, 45.0, 124.7, 1.0, WD)
        self.assertAlmostEqual(w["Phi_rad"], (G - WD) / 45.0, places=12)
        self.assertAlmostEqual(w["t_window_ms"], (G - WD) / 45.0 / 124.7 * 1000, places=9)
        self.assertAlmostEqual(w["v_ax_req_mm_s"], 1.0 / ((G - WD) / 45.0 / 124.7), places=9)

    def test_b13_printed_figures(self):
        r, ro = M.run(B.CASE), M.run(B.CASE_OUT)
        self.assertAlmostEqual(r["window"]["t_window_ms"], 2.80, delta=0.005)
        self.assertAlmostEqual(ro["window"]["t_window_ms"], 4.00, delta=0.005)
        self.assertAlmostEqual(r["window"]["v_ax_req_mm_s"], 357.0, delta=0.5)
        self.assertLessEqual(r["window"]["v_ax_req_mm_s"], 500.0)                # §8: B13 v_ax,req <= 500 mm/s
        self.assertLessEqual(ro["window"]["v_ax_req_mm_s"], 500.0)
        self.assertTrue(r["window"]["design_ok"] and ro["window"]["design_ok"])

    def test_design_check_trips_above_500(self):
        self.assertFalse(M.engagement_window(G, 45.0, 200.0, 1.0, WD)["design_ok"])    # 573 mm/s

    def test_output_side_is_the_same_event(self):
        """dw/i_4, J i_4^2, k/i_fd^2 on the output-side dog shaft: E unchanged, T_peak up by i_4 (§164(c)(d))."""
        r, ro = M.run(B.CASE), M.run(B.CASE_OUT)
        self.assertAlmostEqual(ro["dw_dog"], r["dw_dog"] / 1.429, places=9)
        self.assertAlmostEqual(ro["impact"]["E_imp_J"], r["impact"]["E_imp_J"], places=6)
        self.assertAlmostEqual(ro["impact"]["T_peak_Nm"], r["impact"]["T_peak_Nm"] * 1.429, places=6)

    def test_probability_forms(self):
        p = M.engagement_probability(6, WD, G, 120.0, WD, 45.0)
        self.assertAlmostEqual(p["P_strike"], 2 / 3, places=4)                    # 2 w_d/(w_d + g_d), review D-S10-1: 2/3
        self.assertAlmostEqual(p["attempts_expected"], 3.0, places=3)
        self.assertAlmostEqual(p["P_no_contact"], 1 - p["P_strike"], places=4)    # L08-001 eq. 2: z Phi/2pi
        self.assertAlmostEqual(p["t_pitch_ms"], 2 * math.pi / (6 * 120.0) * 1000, places=9)
        self.assertEqual(p["k95"], 8)                                             # ln 0.05/ln(2/3) = 7.39
        self.assertAlmostEqual(p["delay_p95_ms"], 7 * p["t_pitch_ms"], places=9)

    def test_mating_dog_of_another_width(self):
        p = M.engagement_probability(6, 10.0, 37.124, 120.0, 20.0, 45.0)
        self.assertAlmostEqual(p["P_strike"], 30.0 / 47.124, places=9)
        self.assertAlmostEqual(p["P_no_contact"], 1 - p["P_strike"], places=3)

    def test_retention_is_the_incline_form(self):
        r = M.retention(600.0, 45.0, 7.0, mu=0.10)
        t = math.tan(math.radians(7.0))
        self.assertAlmostEqual(r["F_ret_N"], 600e3 / 45 * (t - 0.1) / (1 + 0.1 * t), places=9)
        self.assertAlmostEqual(r["F_ret_N"], 300.0, delta=0.5)                    # review D-S10-1: 304 N becomes 300 N
        self.assertFalse(M.retention(600.0, 45.0, 5.0, mu=0.10, F_release=1.0)["ok"])   # ok tests the ruled form

    def test_dw_upshift(self):
        self.assertAlmostEqual(M.delta_omega_upshift(6000, 1.25), 6000 * 2 * math.pi / 60 * 0.2, places=9)

    def test_stiffness_reduction(self):
        self.assertAlmostEqual(M.reduce_stiffness(7500.0, 1.429 * 3.1), 7500.0 / (1.429 * 3.1) ** 2, places=9)


class Builder(unittest.TestCase):
    def test_actuator_faster_with_bore(self):
        a = M.pneumatic_actuator(8, 25, 0.8, 10, 150)
        b = M.pneumatic_actuator(8, 32, 0.8, 10, 150)
        self.assertLess(b["t_travel_ms"], a["t_travel_ms"])

    def test_cut_timing(self):
        c = M.cut_timing(15, 18, 5.6, 30)
        self.assertAlmostEqual(c["interruption_ms"], 18 + 5.6 + 30, places=9)

    def test_seamless(self):
        self.assertTrue(M.seamless_check(10, 12)["ok"])
        self.assertFalse(M.seamless_check(14, 12)["ok"])

    def test_seamless_energy_integral(self):
        """E = integral of T dw dt: T and dw both linear to zero over t give T dw t/3."""
        n = 2001
        t = [5.0 * j / (n - 1) for j in range(n)]
        Tp = [600.0 * (1 - j / (n - 1)) for j in range(n)]
        dp = [124.7 * (1 - j / (n - 1)) for j in range(n)]
        e = M.seamless_energy(t, Tp, dp, 1000.0)
        self.assertAlmostEqual(e["E_J"], 600.0 * 124.7 * 0.005 / 3, places=3)
        self.assertTrue(e["within_bound"])
        self.assertFalse(M.seamless_energy(t, Tp, dp, 10.0)["within_bound"])

    def test_bore_selection_hand(self):
        """0.8 kg to 357.3 mm/s over 10 mm: 5.1 N; mu 0.10, 30 Nm, r_d 45: 66.7 N; 150 N resistance; 8 bar: 18.8 mm."""
        r = M.bore_selection(357.3, 0.8, 10.0, 30.0, 45.0, 8.0, 150.0, mu=0.10)
        self.assertAlmostEqual(r["F_acc_N"], 0.8 * 0.3573 ** 2 / 0.02, places=9)
        self.assertAlmostEqual(r["F_friction_N"], 0.1 * 30000 / 45, places=9)
        self.assertAlmostEqual(r["F_f_req_N"], 221.8, delta=0.1)
        self.assertAlmostEqual(r["bore_req_mm"], 18.8, delta=0.05)
        self.assertLessEqual(M.run(B.CASE)["bore"]["bore_req_mm"], 25.0)          # §7: 25-32 mm satisfies

    def test_barrel_index_hand(self):
        """Xtrac 40 deg per shift: 10 mm at r_b 30, track 30 deg needs 10/(30 tan 30) = 0.577 rad = 33.1 deg."""
        r = M.barrel_index(10.0, 30.0, 30.0, 40.0)
        self.assertAlmostEqual(r["theta_ramp_deg"], 33.08, delta=0.01)
        self.assertAlmostEqual(r["dwell_deg"], 40.0 - r["theta_ramp_deg"], places=12)
        self.assertTrue(r["fits"])
        self.assertFalse(M.barrel_index(14.0, 30.0, 30.0, 40.0)["fits"])

    def test_ramp_from_allowable_T_peak(self):
        r = M.ramp_for_T_peak(500.0, 100.0, 400.0, 0.1)
        self.assertAlmostEqual(r["dw_allow"], 500.0 / math.sqrt(40.0), places=9)
        self.assertFalse(r["ok"])                                                 # 632 Nm > 500 Nm

    def test_run_reaches_every_step(self):
        """BACKLOG 210(b): durability, seamless and the step-6 ramp come out of run()."""
        r = M.run(B.CASE)
        self.assertAlmostEqual(r["durability"]["E_life_kJ"], r["impact"]["E_imp_J"] * 50000 / 1000, places=6)
        self.assertTrue(r["durability"]["status"].startswith("NOT_RUN"))
        self.assertTrue(r["seamless"]["ok"])
        self.assertAlmostEqual(r["seamless"]["T_dog_peak_Nm"], 600.0 + r["impact"]["T_peak_Nm"], places=9)     # Fable-2 §237: engine share on
        self.assertAlmostEqual(r["ramp"]["T_allow_Nm"], 1200.0 * 1.5 * 45.0 * 30.0 / 1000, places=9)
        self.assertTrue(r["ramp"]["ok"])
        self.assertAlmostEqual(r["t_shift_ms"], r["actuator"]["t_travel_ms"] + r["window"]["t_window_ms"] + 30.0, places=9)
        self.assertIn("bore", r)

    def test_seamless_engine_share_hand(self):
        """Fable-2 §237, SPEC §7: B13 peak 1,544 Nm with T_e 600 Nm kept on (944 torque-off); lane B (Book RevB ch 31): E = 1/2 J dw^2 +
        T_e dw/omega_n = 2,649 J (1,167 J torque-off). Hand: dw = 7000 (2 pi/60)(1 - 1.429/1.722), k = 7500/(1.429 x 3.1)^2, J 0.15."""
        dw = 7000 * 2 * math.pi / 60 * (1 - 1.429 / 1.722)
        k, J = 7500.0 / (1.429 * 3.1) ** 2, 0.15
        wn = math.sqrt(k / J)
        sw = M.run(B.CASE)["seamless"]
        self.assertAlmostEqual(sw["T_dog_peak_Nm"], 600.0 + dw * math.sqrt(k * J), places=6)
        self.assertAlmostEqual(sw["T_dog_peak_Nm"], 1544.0, delta=1.0)
        self.assertAlmostEqual(sw["E_closed_J"], 0.5 * J * dw ** 2 + 600.0 * dw / wn, places=6)
        self.assertAlmostEqual(sw["E_closed_J"], 2649.0, delta=2.0)
        self.assertAlmostEqual(sw["E_torque_off_J"], 1167.0, delta=1.0)
        self.assertAlmostEqual(sw["E_J"] / sw["E_closed_J"], 1.0, delta=0.005)          # trapezoids on 21 samples
        self.assertGreater(sw["T_dog_peak_Nm"], 2 * 610.0)                              # BACKLOG 237: exceeds 2 T_rating

    def test_marks(self):
        names = {c.name for c in M.list_calibrations()}
        self.assertIn("CAL_S10_ramp_EV", names)
        self.assertIsNone(M.CALIBRATIONS["CAL_S10_ramp_EV"].default)                   # round 10 §202(d): no default
        for n in ("CAL_S10_zd_eff", "CAL_S10_sigma_impact", "CAL_S10_mu_dog", "CAL_S10_k_path", "CAL_S10_cut_profile", "CAL_S10_wear_law"):
            self.assertIn(n, names)
        self.assertNotIn("CAL_S10_kt_driveline", names)                           # §164(d) name
        self.assertNotIn("CAL_S10_t_apply", names)                                # BACKLOG 210(b): was never read


class MotorSync(unittest.TestCase):
    """SPEC v0.2.1 step 9; bounds Fable 193(c) with the symbols of RULINGS round 9; Piracha INFO, Fable 209(b)."""
    W = 2 * math.pi / 60

    def case(self, dn=-10.0, J=0.02, k=1000.0, T_m=250.0, P=100.0, dn_sync=1000.0, **kw):
        return M.motor_sync_case(dn * self.W, 0.0, J, G, 45.0, 1.0, k, 6, 30.0, WD, T_m, P, dn_sync * self.W, 300.0, **kw)

    def test_window_is_S10_1_at_the_residual_speed(self):
        r = self.case(-10.0)
        dw = 10.0 * self.W
        self.assertAlmostEqual(r["window"]["t_window_ms"], (G - WD) / 45.0 / dw * 1000, places=9)
        self.assertAlmostEqual(r["window"]["v_ax_req_mm_s"], 1.0 / (r["window"]["t_window_ms"] / 1000), places=9)
        self.assertTrue(r["window"]["ok"])

    def test_zero_residual(self):
        """§8 and BACKLOG 210(c): with dw_res = 0 the impact energy is zero and t_window is infinite."""
        r = self.case(0.0)
        self.assertTrue(math.isinf(r["window"]["t_window_ms"]))
        self.assertEqual(r["impact"]["E_imp_J"], 0.0)
        self.assertEqual(r["impact"]["T_peak_Nm"], 0.0)

    def test_impact_uses_the_rotor_inertia(self):
        r = self.case(-10.0, J=0.02, k=1000.0)
        dw = 10.0 * self.W
        self.assertAlmostEqual(r["impact"]["T_peak_Nm"], dw * math.sqrt(1000.0 * 0.02), places=9)         # S10.2, L08-001 eq. 1
        self.assertAlmostEqual(r["impact"]["E_imp_J"], 0.5 * 0.02 * dw ** 2, places=12)
        self.assertEqual(r["J_free"], 0.02)

    def test_bounds_hand(self):
        """0.02 kg m^2, Delta omega_sync 1,000 rpm = 104.72 rad/s, 250 Nm, 100 kW, eta_m 0.9 (S17 default; Fable-2 §220):
        torque 8.38 ms, power 1/2 J dw^2/(eta_m P) = 1.22 ms; torque governs."""
        b = self.case()["t_sync"]
        dw = 1000.0 * self.W
        self.assertAlmostEqual(b["t_sync_torque_ms"], 0.02 * dw / 250.0 * 1000, places=9)
        self.assertAlmostEqual(b["t_sync_power_ms"], 0.5 * 0.02 * dw ** 2 / (0.9 * 100e3) * 1000, places=9)
        self.assertAlmostEqual(b["t_sync_torque_ms"], 8.38, delta=0.01)
        self.assertAlmostEqual(b["t_sync_power_ms"], 1.22, delta=0.01)
        self.assertEqual(b["eta_m"], 0.9)
        self.assertAlmostEqual(self.case(eta_m=0.8)["t_sync"]["t_sync_power_ms"], 0.5 * 0.02 * dw ** 2 / (0.8 * 100e3) * 1000, places=9)
        self.assertEqual(b["governs"], "torque")
        self.assertEqual(b["t_sync_min_ms"], b["t_sync_torque_ms"])

    def test_power_bound_governs_at_a_large_speed_change(self):
        b = self.case(T_m=250.0, P=10.0, dn_sync=3000.0)["t_sync"]              # torque 25.1 ms, power 109.7 ms
        self.assertEqual(b["governs"], "power")
        self.assertEqual(b["t_sync_min_ms"], b["t_sync_power_ms"])

    def test_missing_input_is_not_run(self):
        r = M.motor_sync_case(-1.0, 0.0, 0.02, G, 45.0, 1.0, 1000.0, w_mating=WD)
        self.assertTrue(r["t_sync"].startswith("NOT_RUN"))

    def test_piracha_is_info_not_a_check(self):
        r = self.case()
        self.assertEqual(r["piracha_info_rpm"], (-20.0, 5.0))
        self.assertNotIn("no_clonk_ok", r)

    def test_phi_res_defined_and_alignment_not_run(self):
        """Round 10 §202: phi_res echoed with its definition and the eq. 17 rule; the alignment test against phi_res* NOT_RUN."""
        r = self.case()
        self.assertEqual(r["phi_res"], 0.0)
        self.assertIn("eqs. 3-4", r["phi_res_definition"])
        self.assertIn("eq. 17", r["engagement_rule"])
        self.assertTrue(r["phi_res_alignment"].startswith("NOT_RUN") and "2019-01-1303" in r["phi_res_alignment"])

    def test_five_phases_not_run_names_the_missing_terms(self):
        """Round 10 §202(f): without x_end and CAL_S10_ramp_EV, t_shift is NOT_RUN naming them; the phases it can compute are reported."""
        act = dict(p_bar=8.0, bore_mm=25.0, m_moving_kg=0.8, stroke_mm=10.0, F_resist=150.0)
        ph = self.case(actuator=act)["phases"]
        self.assertTrue(ph["t_shift_ms"].startswith("NOT_RUN"))
        for name in ("t_rd", "t_ru", "x_end"):
            self.assertIn(name, ph["t_shift_ms"])
        self.assertNotIn("t_neutral", ph["t_shift_ms"])
        self.assertGreater(ph["t_neutral_ms"], 0)
        self.assertAlmostEqual(ph["t_sync_ms"], self.case()["t_sync"]["t_sync_min_ms"], places=12)
        self.assertTrue(self.case()["phases"]["t_shift_ms"].startswith("NOT_RUN"))      # no actuator: t_neutral missing too

    def test_five_phases_sum_when_complete(self):
        """t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru; the ring phases from the step-5 actuator over half the stroke and over
        half the stroke + x_end (builder reading); the ramps are user values of CAL_S10_ramp_EV here (illustrative)."""
        act = dict(p_bar=8.0, bore_mm=25.0, m_moving_kg=0.8, stroke_mm=10.0, F_resist=150.0)
        ph = self.case(actuator=act, t_rd_ms=20.0, t_ru_ms=30.0, x_end_mm=2.0)["phases"]
        tn = M.pneumatic_actuator(8.0, 25.0, 0.8, 5.0, 150.0)["t_travel_ms"]
        te = M.pneumatic_actuator(8.0, 25.0, 0.8, 7.0, 150.0)["t_travel_ms"]
        self.assertAlmostEqual(ph["t_neutral_ms"], tn, places=9)
        self.assertAlmostEqual(ph["t_engage_ms"], te, places=9)
        self.assertGreater(te, tn)
        self.assertAlmostEqual(ph["t_shift_ms"], 20.0 + tn + ph["t_sync_ms"] + te + 30.0, places=9)
        self.assertEqual(ph["missing"], [])

    def test_run_carries_the_case(self):
        r = M.run(B.CASE_MS)
        self.assertIn("motor_sync", r)
        self.assertNotIn("motor_sync", M.run(B.CASE))
        self.assertEqual((M.VERSION, M.SPEC_VERSION), ("0.2.0", "0.3.0"))


class Schema(unittest.TestCase):
    def test_every_output_has_source_and_confidence(self):
        with open(os.path.join(SHEET, "schema.json"), encoding="utf-8") as f:
            sc = json.load(f)
        self.assertEqual(sc["version"], M.VERSION)
        for k, v in sc["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)


def _spec_tabs():
    import re
    with open(os.path.join(SHEET, "SPEC.md"), encoding="utf8") as f:
        spec = f.read()
    return set(re.findall(r"`([^`]+)`", re.search(r"Workbook: (.*)", spec).group(1)))


def _ok(a, b, tol=1e-9):
    if isinstance(b, bool) or isinstance(a, bool):
        return bool(a) == bool(b)
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))


def recalc_or_fail(x, out):
    """A skipped agreement test is not a pass: no LibreOffice is a failure."""
    from sheetkit import recalc_with_libreoffice
    rp = recalc_with_libreoffice(x, out)
    if rp is None:
        raise AssertionError("LibreOffice not available: the agreement test cannot run, so S10 is not built")
    return rp


class NoLibreOffice(unittest.TestCase):
    def test_none_from_recalc_is_a_failure(self):
        with mock.patch("sheetkit.recalc_with_libreoffice", return_value=None):
            with self.assertRaises(AssertionError):
                recalc_or_fail("x.xlsx", "out")


class WorkbookAgreement(unittest.TestCase):
    """Module vs the LibreOffice-recalculated workbook. Fails (does not skip) when LibreOffice is unavailable."""

    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S10.xlsx")
        X.build(cls.path)
        cls.layout = X.build.layout
        cls.wb = load_workbook(recalc_or_fail(cls.path, os.path.join(tmp, "r")), data_only=True)
        cls.wf = load_workbook(cls.path)

    def rows(self, sheet):
        ws = self.wb[sheet]
        return {str(ws[f"A{x}"].value): ws[f"B{x}"].value for x in range(2, ws.max_row + 1) if ws[f"A{x}"].value}

    def test_tab_set_matches_spec(self):
        """SPEC_CONVENTIONS v0.2: compared as sets of tab names, not in order."""
        self.assertEqual(set(self.wf.sheetnames), _spec_tabs())
        self.assertEqual(len(_spec_tabs()), 8)

    def test_formula_counts(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        self.assertEqual(n("Inputs"), 0)
        for tab, k in (("Engagement", 35), ("Impact", 20), ("Barrel_Actuator", 12), ("CutTiming", 25), ("Benchmark", 10)):
            self.assertGreater(n(tab), k, tab)

    def test_charts(self):
        self.assertGreaterEqual(len(self.wf["CutTiming"]._charts), 1)            # 'CutTiming (timeline chart)'

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_module_values_agree_on_every_tab(self):
        n = 0
        for sh in ("Engagement", "Impact", "Barrel_Actuator", "CutTiming"):
            ws = self.wb[sh]
            for r in range(2, ws.max_row + 1):
                if sh == "CutTiming" and self.layout["seamless_table"][0] <= r <= self.layout["seamless_table"][1]:
                    continue                                                     # the overlap table's columns are not value / module pairs
                b, d = ws[f"B{r}"].value, ws[f"D{r}"].value
                if d is not None and isinstance(b, (int, float)) and isinstance(d, (int, float)):
                    self.assertTrue(_ok(b, d), f"{sh} row {r}: {ws[f'A{r}'].value}: {b} vs {d}")
                    n += 1
        self.assertGreaterEqual(n, 50)

    def test_inputs_feed_the_tabs(self):
        # the dog window from the Inputs values by the closed form of S10.1 (expected value written out here)
        wi = {self.wb["Inputs"][f"A{r}"].value: self.wb["Inputs"][f"B{r}"].value for r in range(2, self.wb["Inputs"].max_row + 1)}
        pitch = 2 * math.pi * wi["in_rd"] / wi["in_z"]
        w = pitch * wi["in_wg"] / (1 + wi["in_wg"])
        phi = wi["in_i3"] / wi["in_i4"]
        dw = wi["in_n"] * 2 * math.pi / 60 * (1 - 1 / phi) / wi["in_idog"]
        t = (pitch - w - w) / wi["in_rd"] / dw * 1000
        rows = self.rows("Engagement")
        self.assertAlmostEqual(rows["t_window = Phi/dw_dog (S10.1; reported, no band)"] / t, 1.0, delta=1e-9)

    def test_b13_on_the_workbook(self):
        rows = self.rows("Engagement")
        self.assertAlmostEqual(rows["t_window = Phi/dw_dog (S10.1; reported, no band)"], 2.80, delta=0.005)
        self.assertAlmostEqual(rows["t_window on that shaft (reported, no band)"], 4.00, delta=0.005)
        self.assertAlmostEqual(rows["v_ax,req = h_lead/t_window"], 357.0, delta=0.5)
        self.assertTrue(rows["design check v_ax,req <= 500 mm/s (Fable 209(a))"])

    def test_delay_on_the_workbook(self):
        r = M.run(B.CASE)["probability"]
        self.assertTrue(_ok(self.rows("Engagement")["95th-percentile engagement delay (k95 - 1) t_pitch"], r["delay_p95_ms"]))

    def test_motor_sync_block(self):
        r = M.run(B.CASE_MS)["motor_sync"]
        rows = self.rows("Engagement")
        self.assertTrue(_ok(rows["t_window at dw_res (S10.1 with dw = dw_res)"], r["window"]["t_window_ms"]))
        self.assertTrue(_ok(rows["t_sync >= J_dog Delta omega_sync/T_m,max (torque, Fable 193)"], r["t_sync"]["t_sync_torque_ms"]))
        self.assertTrue(_ok(rows["t_sync >= 1/2 J_dog Delta omega_sync^2/(eta_m P_batt,max) (power, Fable-2 §220)"], r["t_sync"]["t_sync_power_ms"]))
        self.assertTrue(_ok(rows["t_sync lower bound, the larger governs"], r["t_sync"]["t_sync_min_ms"]))
        self.assertTrue(_ok(rows["phase 3, t_sync = the governing bound"], r["phases"]["t_sync_ms"]))
        self.assertTrue(str(rows["phase 1, t_rd: ramp down to zero motor torque before the ring moves (CAL_S10_ramp_EV)"]).startswith("NOT_RUN"))
        self.assertTrue(str(rows["t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru, only when every phase is present (round 10 §202(f))"]).startswith("NOT_RUN"))
        self.assertTrue(any(str(k).startswith("phi_res alignment test") and str(v).startswith("NOT_RUN") for k, v in rows.items()))

    def test_seamless_block(self):
        r = M.run(B.CASE)["seamless"]
        ws, q = self.wb["CutTiming"], self.layout["seamless_row"]
        self.assertTrue(_ok(ws[f"B{q}"].value, r["E_J"]))
        self.assertFalse(ws[f"B{q + 1}"].value)                                  # 1,544 Nm is above 2 T_rating 1,220 (BACKLOG 237)

    def test_benchmark_tab_is_live_and_passes(self):
        ws = self.wb["Benchmark"]
        st = {ws[f"A{r}"].value: ws[f"D{r}"].value for r in range(3, ws.max_row + 1)}
        for k, v in st.items():
            self.assertIn(v, ("PASS", "INFO"), k)
        self.assertEqual(sum(v == "PASS" for v in st.values()), 7)
        self.assertNotIn("t_window > 5 ms", st)                                  # Fable 209(a): no band


if __name__ == "__main__":
    unittest.main()
