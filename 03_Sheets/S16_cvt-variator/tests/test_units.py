"""S16 acceptance tests (SPEC v0.2.2 section 8, RULINGS_2026-11-07_fable.md 192, RULINGS_2026-11-07_round9.md section 194). Run from the sheet folder:
python -m unittest discover -s tests

Expected values come from the SPEC, the cited sources (book ch18 / B7, L03-011 Table 1, L03-097, L03-109 Table A.1, L03-059, RP-1154) and closed forms
written out here, never from the module's own output. The exception is WorkbookAgreement, which compares the module with the LibreOffice-recalculated
workbook by definition; it FAILS (does not skip) without LibreOffice, and then S16 is not built.
"""
import json, math, os, re, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s16_cvt_variator as M  # noqa: E402

RAD = math.radians


class Geometry(unittest.TestCase):
    def test_exact_length_symmetric_hand_value(self):
        # r_p = r_s: phi = 0, L_b = 2 pi r + 2a
        self.assertAlmostEqual(M.belt_length(50.0, 50.0, 150.0), 2 * math.pi * 50 + 300, places=9)

    def test_exact_vs_approximation_under_0p3_percent_for_typical_geometry(self):
        for a, rp, rs in ((173.0, 30.3, 79.7193), (155.0, 28.0, 75.0), (180.0, 35.0, 70.0)):
            self.assertLess(abs(M.belt_length_approx(rp, rs, a) / M.belt_length(rp, rs, a) - 1), 0.003)

    def test_solver_round_trip_and_symmetry(self):
        a, rp, rs = 173.0, 30.3, 79.7193
        L = M.belt_length(rp, rs, a)
        self.assertAlmostEqual(M.solve_r_other(rp, a, L), rs, places=7)
        self.assertAlmostEqual(M.solve_r_other(rs, a, L), rp, places=7)            # L_b is symmetric in the two radii

    def test_ratio_conventions(self):
        st = M.ratio_state(40.0, 173.0, M.belt_length(40.0, 60.0, 173.0), 11.0)
        self.assertAlmostEqual(st["r_g"] * st["i_var"], 1.0, places=12)               # r_g = 1/i_var
        self.assertAlmostEqual(st["r_g"], 40.0 / 60.0, places=6)
        self.assertAlmostEqual(M.slip(0.6667, 2.0 / 3.0), 1 - 0.6667 / (2.0 / 3.0), places=12)
        self.assertEqual(M.slip(1.5, 1.5), 0.0)                                      # r_omega = r_g at zero slip
        self.assertAlmostEqual(st["x_p"], 2 * 40.0 * math.tan(RAD(11.0)), places=9)

    def test_coverage_B7_within_2_percent(self):
        c = M.b7_case()
        rs = c["r_p_min"] * c["i_low"]
        L = M.belt_length(c["r_p_min"], rs, c["a"])
        cov = M.coverage_from_limits(c["a"], L, c["r_p_min"], rs)
        self.assertAlmostEqual(cov["i_max"], 2.631, places=9)
        self.assertLess(abs(cov["coverage"] / 7.0 - 1), 0.02)                         # SPEC section 7(a)
        self.assertAlmostEqual(cov["i_min"], 0.378, delta=0.378 * 0.01)               # published CVT8 minimum
        self.assertTrue(cov["within_limits"])

    def test_deflection_slopes(self):
        self.assertAlmostEqual(M.deflection(0.405, 1e4)["dr_dF"], -7e-7, places=15)     # Low
        self.assertAlmostEqual(M.deflection(2.245, 1e4)["dr_dF"], -7e-6, places=15)     # High
        mid = M.deflection(1.35, 1e4)["dr_dF"]
        self.assertAlmostEqual(mid, -7e-7 + (-7e-6 + 7e-7) * (1.35 - 0.405) / (2.245 - 0.405), places=15)                    # linear in r_g between
        self.assertAlmostEqual(M.deflection(1.35, 1e4)["delta_r_g"], mid * 1e4, places=12)
        self.assertEqual(M.deflection(3.0, 1.0)["dr_dF"], -7e-6)                        # constant outside


class Clamping(unittest.TestCase):
    def test_book_ch18_example_67p2_bar(self):
        # SPEC section 7(b): a 173, T_p 250, Low i_var 2.631, r_s 79.7 mm, beta 11, mu 0.09, A_s 87.04 cm2, S_clamp 1.3: 45.0 kN x 1.3 = 58.5 kN, 67.2 bar +-0.05
        Ts = 250.0 * 2.631
        F = Ts * 1000 * math.cos(RAD(11.0)) / (2 * 0.09 * 30.3 * 2.631)
        self.assertAlmostEqual(F, 45.0e3, delta=0.01e3)
        r = M.run()
        self.assertAlmostEqual(r["F_s_req"], 45.0e3, delta=0.02e3)
        self.assertAlmostEqual(r["F_clamp"], 58.5e3, delta=0.05e3)
        self.assertAlmostEqual(r["p_sec"], 67.2, delta=0.05)

    def test_force_scaling(self):
        base = M.F_ax_req(100.0, 40.0, 0.09, 11.0)
        self.assertAlmostEqual(M.F_ax_req(100.0, 40.0, 0.09, 22.0) / base, math.cos(RAD(22)) / math.cos(RAD(11)), places=12)
        self.assertAlmostEqual(M.F_ax_req(100.0, 40.0, 0.18, 11.0) / base, 0.5, places=12)
        self.assertAlmostEqual(M.F_ax_req(100.0, 80.0, 0.09, 11.0) / base, 0.5, places=12)
        self.assertAlmostEqual(base, 100 * 1000 * math.cos(RAD(11)) / (2 * 0.09 * 40), places=9)

    def test_safety_switch_printed_forms_never_combined(self):
        T, r, mu, b, Tmax = 120.0, 35.0, 0.09, 11.0, 155.0
        rel = M.clamp_force(T, r, mu, b, "relative", S_clamp=1.3)
        self.assertAlmostEqual(rel, 1.3 * T * 1000 * math.cos(RAD(b)) / (2 * mu * r), places=9)
        ab = M.clamp_force(T, r, mu, b, "absolute", T_hat_max=Tmax, alpha_abs=0.3)
        self.assertAlmostEqual(ab, (T + 0.3 * Tmax) * 1000 * math.cos(RAD(b)) / (2 * mu * r), places=9)
        # never combined: the absolute form ignores S_clamp, the relative form ignores alpha_abs and T_hat_max
        self.assertEqual(M.clamp_force(T, r, mu, b, "absolute", S_clamp=9.0, T_hat_max=Tmax), ab)
        self.assertEqual(M.clamp_force(T, r, mu, b, "relative", S_clamp=1.3, alpha_abs=0.9, T_hat_max=999.0), rel)
        with self.assertRaises(ValueError):
            M.clamp_force(T, r, mu, b, "both")
        with self.assertRaises(ValueError):
            M.clamp_force(T, r, mu, b, "absolute")                                       # needs T_hat_max

    def test_secondary_uses_its_own_torque_and_radius(self):
        # Fable 192(c): T_s = T_p/r_g and radius r_s, same absolute form
        rp, rs, T, Tmax, mu, b = 30.3, 79.7193, 250.0, 250.0, 0.09, 11.0
        rg = rp / rs
        got = M.clamp_force_secondary(T, rg, rs, mu, b, "absolute", T_hat_p_max=Tmax)
        want = (T / rg + 0.3 * Tmax / rg) * 1000 * math.cos(RAD(b)) / (2 * mu * rs)
        self.assertAlmostEqual(got, want, places=9)
        rel = M.clamp_force_secondary(T, rg, rs, mu, b, "relative", S_clamp=1.3)
        self.assertAlmostEqual(rel, 1.3 * (T / rg) * 1000 * math.cos(RAD(b)) / (2 * mu * rs), places=9)

    def test_ideal_torque_gives_equal_required_forces_and_margins_pick_the_critical_pulley(self):
        r = M.clamping(250.0, 30.3, 79.7193, 0.09, 11.0, "relative", 1.3)
        self.assertAlmostEqual(r["F_p_req"], r["F_s_req"], delta=1e-6 * r["F_s_req"])    # T_s/r_s = T_p/r_p at the ideal torque
        self.assertAlmostEqual(r["m_p"], 1.3, places=12)
        self.assertEqual(r["critical"], "equal")
        # applied primary force from a thrust ratio below 1 against the secondary: the primary has the lower margin
        m = M.margins(0.8 * r["F_s"], r["F_p_req"], r["F_s"], r["F_s_req"])
        self.assertEqual(m["critical"], "primary")
        self.assertAlmostEqual(m["m_min"], 0.8 * 1.3, places=9)
        m2 = M.margins(1.2 * r["F_s"], r["F_p_req"], r["F_s"], r["F_s_req"])
        self.assertEqual(m2["critical"], "secondary")

    def test_cylinder_force_and_pressure_round_trip(self):
        A, p, c, w, Fsp = 9719.0, 20.0, 0.004169, 628.3, 536.0
        F = M.cylinder_force(A, p, c, w, Fsp)
        self.assertAlmostEqual(F, 0.1 * A * p + c * w ** 2 + Fsp, places=9)
        self.assertAlmostEqual(M.cylinder_pressure(F, A, c, w, Fsp)["p"], p, places=9)

    def test_pressure_floor_and_range(self):
        r = M.cylinder_pressure(500.0, 9719.0)                                           # 0.5 bar raw
        self.assertEqual(r["p"], 2.0)                                                    # CAL_S16_p_min
        self.assertTrue(r["floor_applied"])
        self.assertEqual(M.cylinder_pressure(0.1 * 9719.0 * 60.0, 9719.0)["range_status"], "INFO")      # 60 bar outside 1-50
        self.assertEqual(M.cylinder_pressure(0.1 * 9719.0 * 20.0, 9719.0)["range_status"], "PASS")

    def test_P811_centrifugal_terms_6p3_and_1p7_bar_at_6000_rpm(self):
        p = M.p811_case()
        w = 6000 * 2 * math.pi / 60
        self.assertAlmostEqual(0.345199e-3 * 6000 ** 2 / (0.1 * 19792.0), 6.3, delta=0.1)          # c_p printed as 345.2e-6 N/rpm2
        self.assertAlmostEqual(p["c_p"] * w ** 2 / (0.1 * p["A_p"]), 6.3, delta=0.1)
        self.assertAlmostEqual(p["c_s"] * w ** 2 / (0.1 * p["A_s"]), 1.7, delta=0.05)

    def test_secondary_spring_536N_and_10p4_kN_per_m(self):
        self.assertEqual(M.spring_force_secondary(20.0, 20.0), 536.0)
        self.assertAlmostEqual(M.spring_force_secondary(15.0, 20.0), 536.0 + 10.4 * 5.0, places=9)


class ThrustAndRate(unittest.TestCase):
    def test_kappa_map_is_not_run_until_digitised(self):
        self.assertEqual(M.thrust_ratio(1.0, 0.8), "NOT_RUN")
        self.assertIsNone(M.cal("CAL_S16_kappa_map"))

    def test_synthetic_kappa_and_force(self):
        k = M.thrust_ratio(1.2, 0.77, lambda r, t: 0.57 + 1.18 * min(1.0, r / 2.0))
        self.assertTrue(0.57 <= k <= 1.75)
        self.assertEqual(M.primary_force(1000.0, 1.4), 1400.0)

    def test_torque_ratio_hand_value(self):
        # tau = T cos(beta)/(2 mu R F): at the clamp force S_clamp F_req it is 1/S_clamp
        F = 1.3 * M.F_ax_req(250.0, 30.3, 0.09, 11.0)
        self.assertAlmostEqual(M.torque_ratio(250.0, 30.3, F, 0.09, 11.0), 1 / 1.3, places=12)

    def test_ide_zero_when_balanced_and_proportional_to_speed(self):
        self.assertEqual(M.ratio_rate(1400.0, 1000.0, 1.4, 300.0, 1.0), 0.0)
        a = M.ratio_rate(1500.0, 1000.0, 1.4, 150.0, 1.0)
        self.assertAlmostEqual(M.ratio_rate(1500.0, 1000.0, 1.4, 300.0, 1.0), 2 * a, places=18)
        self.assertAlmostEqual(M.ratio_rate(1500.0, 1000.0, 1.4, -300.0, 1.0), 2 * a, places=18)     # |omega_p|
        self.assertLess(M.ratio_rate(1300.0, 1000.0, 1.4, 300.0, 1.0), 0.0)

    def test_sigma_values_at_band_centres_from_table_2_1(self):
        # L03-096 Table 2.1 (PIV chain): sigma = (c_m r + c_n) x 1e-7; band centres (UD 0.5, edges 0.67, 0.88, 1.02, 1.39, OD 2.0)
        for r, cm, cn in ((0.775, 3.5, -0.83), (0.95, 19.0, -14.0), (1.205, 5.5, -0.76)):
            self.assertAlmostEqual(M.sigma_ide(r), (cm * r + cn) * 1e-7, places=15)
        # 0.5 and 2.0 are band centres, not edges (SPEC v0.2.5, fable-4 273(b)): 0.585 / 1.695 withdrawn
        self.assertAlmostEqual(M.sigma_ide(0.5), (7.8 * 0.5 - 3.7) * 1e-7, places=15)
        self.assertAlmostEqual(M.sigma_ide(2.0), (19.0 * 2.0 - 20.0) * 1e-7, places=15)
        self.assertEqual(M.sigma_centres(), [0.5, 0.775, 0.95, 1.205, 2.0])

    def test_sigma_continuous_across_band_edges_and_constant_beyond_outer_centres(self):
        for edge in (0.67, 0.88, 1.02, 1.39):
            self.assertAlmostEqual(M.sigma_ide(edge - 1e-9), M.sigma_ide(edge + 1e-9), places=13)
        self.assertEqual(M.sigma_ide(0.3), M.sigma_ide(0.5))
        self.assertNotEqual(M.sigma_ide(0.5), M.sigma_ide(0.58))                            # varies between the centre 0.5 and 0.775
        self.assertNotEqual(M.sigma_ide(1.7), M.sigma_ide(2.0))
        self.assertEqual(M.sigma_ide(2.5), M.sigma_ide(3.0))                              # held constant beyond the outermost centre (Fable 192(a))
        r1, r2 = 0.775, 0.95                                                               # linear between centres
        self.assertAlmostEqual(M.sigma_ide(0.5 * (r1 + r2)), 0.5 * (M.sigma_ide(r1) + M.sigma_ide(r2)), places=15)

    def test_shift_flow_units(self):
        # A_pri 19792 mm2, beta 11, dr_p/dt 5 mm/s: mm3/s = 19792 x 2 tan(11) x 5; L/min = x 60/1e6
        self.assertAlmostEqual(M.shift_flow(19792.0, 11.0, 5.0), 19792.0 * 2 * math.tan(RAD(11)) * 5.0 * 60 / 1e6, places=12)

    def test_dr_p_dt_helper_is_the_inverse_of_the_ratio_derivative(self):
        a = 173.0
        L = M.belt_length(30.3, 79.7193, a)
        h = 1e-3
        g = lambda rp: rp / M.solve_r_other(rp, a, L)                                       # noqa: E731
        slope = (g(40.0 + h) - g(40.0 - h)) / (2 * h)
        self.assertAlmostEqual(M.dr_p_dt_from_ratio_rate(0.2, 40.0, a, L), 0.2 / slope, delta=1e-4 * abs(0.2 / slope))


class StressesAndOrders(unittest.TestCase):
    def test_f_1st_1150_hz_at_1450_rpm_L03_011(self):
        # L03-011 Table 1: r 54 mm at ratio 1.0, p 7.14 mm; the highest noise peak 1150 Hz at 1450 rpm
        f = M.pitch_frequency(54.0, 1450.0, 7.14)
        self.assertAlmostEqual(f, 2 * math.pi * 54 * 1450 / (60 * 7.14), places=9)
        self.assertAlmostEqual(f, 1150.0, delta=0.005 * 1150.0)

    def test_polygon_hand_value_and_criterion(self):
        d = M.polygon_delta(30.3, 1.5)
        self.assertAlmostEqual(d["delta_v_pct"], (30.3 - math.sqrt(30.3 ** 2 - 0.75 ** 2)) / 30.3 * 100, places=12)
        self.assertAlmostEqual(d["delta_v_pct"], 0.0306, delta=0.0002)
        self.assertTrue(d["ok"])
        self.assertFalse(M.polygon_delta(10.0, 1.8)["ok"])                                  # 0.4 % > 0.07 %
        self.assertIn("none for the chain", M.chain_orders(54.0, 1450.0, 7.14)["polygon_check"])

    def test_ring_cell_is_empty_without_algorithm_2_3_1(self):
        self.assertEqual(M.ring_tension_max(None, 0.4, 20.0, 0.09, 2.2)["sigma_ring"], "NOT_RUN")
        r = M.ring_tension_max(2000.0, 0.4, 20.0, 0.09, 2.2, 32e-6)
        S = (2000.0 - 0.4 * 400.0) * math.exp(0.09 * 2.2) + 0.4 * 400.0
        self.assertAlmostEqual(r["S_ring_max"], S, places=9)
        self.assertAlmostEqual(r["sigma_ring"], S / 32e-6, places=3)

    def test_chain_and_push_forms(self):
        self.assertEqual(M.link_tension(6000.0, 40), 150.0)
        self.assertAlmostEqual(M.wedge_force(500.0, 0.09, 2.0, 11.0), 500.0 * math.exp(0.09 * 2.0 / math.sin(RAD(11))), places=9)
        self.assertAlmostEqual(M.tension_difference(250.0, 30.3), 250000.0 / 30.3, places=9)
        self.assertAlmostEqual(M.push_force(250.0, 30.3, 9000.0, 1000.0), 250000.0 / 30.3 - 8000.0, places=9)


class Traction(unittest.TestCase):
    def test_peak_points_and_linear_between(self):
        for rg, nu, mu in ((0.45, 3.0, 0.091), (1.0, 2.0, 0.096), (2.25, 1.5, 0.105)):
            self.assertAlmostEqual(M.nu_peak(rg), nu, places=12)
            self.assertAlmostEqual(M.mu_peak(rg), mu, places=12)
        self.assertAlmostEqual(M.nu_peak(0.725), 2.5, places=12)
        self.assertAlmostEqual(M.mu_peak(0.725), 0.0935, places=12)

    def test_c_of_i_linear_in_i_between_LOW_TOP_OD(self):
        # L03-118 Table 2.1: i = 2.47 / 0.6 / 0.445 (r_g 0.405 / 1.667 / 2.245); c 0.0174 / 0.0134 / 0.0176 (L03-118 Table 3.1)
        self.assertAlmostEqual(M.c_of_i(1 / 1.667), 0.0134, places=12)                      # TOP at i = 0.6 (not at i = 1)
        self.assertAlmostEqual(M.c_of_i(1 / 0.405), 0.0174, places=12)
        self.assertAlmostEqual(M.c_of_i(1 / 2.245), 0.0176, places=12)
        i = 1.6
        want = 0.0134 + (0.0174 - 0.0134) * (i - 1 / 1.667) / (1 / 0.405 - 1 / 1.667)
        self.assertAlmostEqual(M.c_of_i(i), want, places=12)
        self.assertEqual(M.c_of_i(5.0), 0.0174)                                             # constant outside
        self.assertEqual(M.c_of_i(0.2), 0.0176)

    def test_fv_line_points_loglog_and_not_run_outside(self):
        for v, f in ((1.2, 610.0), (2.0, 330.0), (4.1, 170.0)):
            self.assertAlmostEqual(M.fv_limit(v, "LOW"), f, places=9)
        for v, f in ((6.3, 165.0), (10.2, 55.0)):
            self.assertAlmostEqual(M.fv_limit(v, "OD"), f, places=9)
        v = 1.6                                                                              # log-log between (1.2, 610) and (2.0, 330)
        want = math.exp(math.log(610) + (math.log(330) - math.log(610)) * (math.log(v) - math.log(1.2)) / (math.log(2.0) - math.log(1.2)))
        self.assertAlmostEqual(M.fv_limit(v, "LOW"), want, places=9)
        self.assertEqual(M.fv_limit(0.5, "LOW"), "NOT_RUN")
        self.assertEqual(M.fv_limit(6.9, "LOW"), "NOT_RUN")                                  # the 60 N no-failure point is not a line point
        self.assertEqual(M.fv_limit(12.0, "OD"), "NOT_RUN")

    def test_traction_point_status(self):
        ok = M.traction_point(0.405, 1.0, 20000.0, 2.0, "LOW")                                # F_N = 0.0174 x 20000 = 348 N vs 330 N -> FAIL
        self.assertAlmostEqual(ok["F_N"], 0.0174 * 20000.0, places=6)
        self.assertEqual(ok["fv_status"], "FAIL")
        self.assertEqual(M.traction_point(0.405, 1.0, 10000.0, 2.0, "LOW")["fv_status"], "PASS")
        self.assertEqual(M.traction_point(0.405, 1.0, 10000.0, 2.0)["fv_status"], "NOT_RUN")  # no line named
        self.assertTrue(M.traction_point(0.405, 1.0, 1.0, 2.0)["slip_ok"])
        self.assertFalse(M.traction_point(0.405, 3.5, 1.0, 2.0)["slip_ok"])


class EfficiencyAndLaunch(unittest.TestCase):
    def test_identity(self):
        rg, Tl, Tp, nu = 0.8, 5.0, 100.0, 0.02
        self.assertAlmostEqual(M.eta_var(rg, Tl, Tp, nu), (1 - rg * Tl / Tp) * (1 - nu), places=12)
        self.assertAlmostEqual(M.eta_var(rg, 0.0, Tp, 0.0), 1.0, places=12)

    def test_empty_t_loss_is_not_run(self):
        self.assertEqual(M.eta_var(0.8, None, 100.0, 0.02), "NOT_RUN")
        self.assertIsNone(M.cal("CAL_S16_eta_map"))

    def test_pump_power(self):
        self.assertAlmostEqual(M.pump_power(60.0, 10.0, 0.6), 60e5 * (10.0 / 60000.0) / 0.6, places=9)

    def test_launch_gear_gives_the_plus_15_percent(self):
        e = M.launch_gear_envelope(0.378, 2.631, 4.0, 1.15 * 2.631, 40.0)
        self.assertAlmostEqual(e["coverage_gain"], 1.15, places=12)
        self.assertAlmostEqual(e["overall_coverage"], 1.15 * 2.631 / 0.378, places=9)
        self.assertAlmostEqual(e["belt_coverage"], 2.631 / 0.378, places=12)
        self.assertEqual(M.launch_gear_envelope(0.378, 2.631, 4.0)["coverage_gain"], 1.0)    # no launch gear


class Toroidal(unittest.TestCase):
    T = dict(r0=36.0, k0=0.444, theta0=50.0)

    def test_tanaka_cavity_numbers(self):
        # SPEC section 8: r_1 20.2, 28.8, 40.9 mm and i_v 2.02, 1.00, 0.49 at phi 28, 50, 72 deg
        for ph, r1, iv in ((28.0, 20.2, 2.02), (50.0, 28.8, 1.00), (72.0, 40.9, 0.49)):
            cv = M.cavity(self.T["r0"], self.T["k0"], self.T["theta0"], ph)
            self.assertAlmostEqual(cv["r_1"], r1, delta=0.06)
            self.assertAlmostEqual(cv["i_v"], iv, delta=0.01)
        c = M.cavity(36.0, 0.444, 50.0, 28.0)
        self.assertAlmostEqual(c["r_1"], 36.0 * (1.444 - math.cos(RAD(28))), places=9)
        self.assertAlmostEqual(c["r_2"], 36.0 * math.sin(RAD(50)), places=9)
        self.assertAlmostEqual(c["r_t"], 36.0 * 1.444, places=9)

    def test_spin_zero_at_the_ends(self):
        for ph in (28.0, 72.0):
            self.assertAlmostEqual(M.cavity(36.0, 0.444, 50.0, ph)["spin_over_w1"], 0.0, delta=0.005)

    def test_eq52_point_0p109(self):
        m = M.mu_max_eq52(1.8, 8.4, 50.0, 1.6, 0.0)
        self.assertAlmostEqual(m["mu_max"], 0.109, delta=0.0005)                              # RP-1154 p.37
        self.assertAlmostEqual(m["mu_max"], 0.1086, delta=0.0001)
        self.assertTrue(m["usable"])
        self.assertFalse(M.mu_max_eq52(0.5, 8.4, 50.0, 1.6)["usable"])                         # sigma_0 outside 1.0-2.5 GPa
        self.assertFalse(M.mu_max_eq52(1.8, 8.4, 50.0, 1.6, 0.1)["usable"])                    # spin outside 0-0.04

    def test_brinell_flag_at_4_gpa(self):
        self.assertTrue(M.brinell_flag(4.01)["flag"])
        self.assertFalse(M.brinell_flag(3.99)["flag"])
        self.assertEqual(M.brinell_flag(3.0)["band"], (3.45, 4.14))

    def test_Q_scales_with_T_and_inversely_with_n_mu_r1(self):
        q = M.Q_required(100.0, 6, 0.08, 28.8)
        self.assertAlmostEqual(q, 100000.0 / (6 * 0.08 * 28.8), places=9)
        self.assertAlmostEqual(M.Q_required(200.0, 6, 0.08, 28.8) / q, 2.0, places=12)
        self.assertAlmostEqual(M.Q_required(100.0, 12, 0.08, 28.8) / q, 0.5, places=12)
        self.assertAlmostEqual(M.Q_required(100.0, 6, 0.16, 28.8) / q, 0.5, places=12)
        self.assertAlmostEqual(M.Q_required(100.0, 6, 0.08, 57.6) / q, 0.5, places=12)

    def test_alpha_star_is_the_minimum_of_psi_for_a_constant_mu(self):
        # psi(phi) = Q_act/Q_req with F_cam fixed and mu constant: proportional to r_1/sin(phi); minimum at cos(phi) = r_0/r_t (L03-059 eq. 31)
        th0, k0 = 50.0, 0.444
        psi = lambda ph: M.Q_applied(1.0, ph, 6) / M.Q_required(1.0, 6, 0.08, 36.0 * (1 + k0 - math.cos(RAD(ph))))   # noqa: E731
        phis = [20.0 + 0.01 * k for k in range(0, 5000)]
        best = min(phis, key=psi)
        self.assertAlmostEqual(th0 - best, M.alpha_star(th0, k0), delta=0.02)
        self.assertAlmostEqual(M.alpha_star(th0, k0), th0 - math.degrees(math.acos(1 / 1.444)), places=12)

    def test_cam_force_and_mu_app(self):
        self.assertAlmostEqual(M.F_cam(100.0, 40.0, 3.0), 100000.0 / (40.0 * math.tan(RAD(3.0))), places=9)
        self.assertAlmostEqual(M.mu_app(3.0, 50.0, 40.0, 28.8), math.tan(RAD(3.0)) * math.sin(RAD(50.0)) * 40.0 / 28.8, places=12)
        self.assertTrue(M.applied_check(0.0557, 0.1086)["ok"])                                  # <= 0.75 x 0.1086
        self.assertFalse(M.applied_check(0.09, 0.1086)["ok"])

    def test_psi_min_default_1p2_and_K4(self):
        self.assertEqual(M.cal("CAL_S16_psi_min"), 1.2)
        self.assertEqual(M.cal("CAL_S16_K4"), 2.32e19)
        self.assertEqual(M.cal("CAL_S16_applied_fraction"), 0.75)

    def test_hertz_not_run_without_tables(self):
        self.assertEqual(M.hertz_pressure(4000.0, 0.03, None, None), "NOT_RUN")
        self.assertAlmostEqual(M.hertz_pressure(1000.0, 0.05, 1.0, 1.0), 8.55e6 * 1000.0 ** (1 / 3) * 0.05 ** (2 / 3) / 1e9, places=9)

    def test_life_one_bin_gives_eq27_and_system_rule(self):
        F = 0.1
        K2 = 4.80e6 * (1 - F) ** -1.37 * (1 + F) ** -5.63
        self.assertAlmostEqual(M.K2_factor(F, 1.6), K2, places=3)
        self.assertEqual(M.K2_factor(F, 25.0), "NOT_RUN")                                       # Fig. 12 outside 1 < k < 20
        Q, rho, R = 4000.0, 0.03, 0.02
        L = 2.32e19 * K2 ** 0.9 * Q ** -3 * rho ** -6.3 * R ** -0.9
        self.assertAlmostEqual(M.L10(Q, rho, R, K2) / L, 1.0, places=12)
        H = M.life_hours(L, 2.0, 3000.0)
        self.assertAlmostEqual(H, L * 1e6 / (2.0 * 3000.0 * 60), places=6)
        self.assertAlmostEqual(M.miner_hours([(1.0, H)]) / H, 1.0, places=12)                  # a one-bin spectrum is the life of eq. 27
        self.assertAlmostEqual(M.miner_hours([(0.5, H), (0.5, 2 * H)]), 1.0 / (0.5 / H + 0.25 / H), places=6)
        self.assertAlmostEqual(M.system_life([H, H]), (2 * H ** (-10 / 9)) ** (-0.9), delta=1e-9 * H)
        self.assertLess(M.system_life([H, H]), H)
        self.assertAlmostEqual(M.curvature_difference(0.02, 0.05, 0.03), (1 / 0.02 - 1 / 0.05) / 0.03, places=9)


class Calibrations(unittest.TestCase):
    def test_marks_of_section_6_exist_with_their_defaults(self):
        c = M.CALIBRATIONS
        for n in ("CAL_S16_mu_eff", "CAL_S16_kappa_map", "CAL_S16_k_ratio", "CAL_S16_eta_map", "CAL_S16_belt_SN", "CAL_S16_S_clamp", "CAL_S16_traction_peak",
                  "CAL_S16_Fv_line", "CAL_S16_dr_dF", "CAL_S16_c_cf", "CAL_S16_F_spring", "CAL_S16_p_min", "CAL_S16_p_range", "CAL_S16_r_p,min", "CAL_S16_mu_max",
                  "CAL_S16_applied_fraction", "CAL_S16_psi_min", "CAL_S16_K4"):
            self.assertIn(n, c)
        self.assertNotIn("CAL_S16_dT_est", c)                                                   # deleted (NS-12)
        self.assertEqual((c["CAL_S16_p_min"].default, c["CAL_S16_r_p,min"].default, c["CAL_S16_p_range"].default), (2.0, 30.3, (1.0, 50.0)))
        self.assertEqual(c["CAL_S16_S_clamp"].default["conventional"], 1.3)
        self.assertEqual(c["CAL_S16_S_clamp"].default["slip_control_OD"], 1.10)
        self.assertEqual(c["CAL_S16_mu_eff"].default["pushbelt"], 0.09)
        self.assertEqual(c["CAL_S16_mu_max"].default["Santotrac-50"][0], 0.0726)
        self.assertEqual(c["CAL_S16_mu_max"].default["TDF-88"][7], -0.443)
        self.assertEqual(c["CAL_S16_ratio_points"].default, {"LOW": 0.405, "TOP": 1.667, "OD": 2.245})   # SPEC v0.2.4 269(a)
        self.assertEqual(c["CAL_S16_ratio_ends"].default, {"UD": 0.5, "OD": 2.0})                          # SPEC v0.2.4 269(b)
        self.assertIn("PIV chain, L03-096 Table 2.1", c["CAL_S16_ratio_ends"].basis)
        self.assertIn("PIV chain, L03-096 Table 2.1", c["CAL_S16_k_ratio"].basis)                  # BACKLOG 283, fable-3 269(b)
        self.assertIn("Low", c["CAL_S16_k_ratio"].basis)
        self.assertNotIn("Fig. 6.5", c["CAL_S16_k_ratio"].basis)
        for n in ("CAL_S16_ratio_points", "CAL_S16_ratio_ends", "CAL_S16_T_s_max"):
            self.assertFalse(c[n].added_by_builder)            # all three are in the SPEC since v0.2.4

    def test_version(self):
        self.assertEqual((M.SHEET, M.VERSION, M.SPEC_VERSION), ("S16", "0.1.2", "0.2.5"))


class Schema(unittest.TestCase):
    def setUp(self):
        self.s = json.load(open(os.path.join(SHEET, "schema.json"), encoding="utf-8"))

    def test_structure(self):
        self.assertTrue(self.s["$schema"].startswith("https://json-schema.org/draft/2020-12"))
        self.assertEqual(set(self.s["properties"]), {"inputs", "outputs"})
        self.assertEqual(self.s["version"], M.VERSION)

    def test_every_output_has_source_and_confidence_and_a_symbol(self):
        for k, v in self.s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", v, k)
            self.assertIn(v["x-confidence"], ("High", "Medium-high", "Medium", "Low"), k)
            self.assertTrue(v.get("x-symbol"), k)
            self.assertIn("description", v, k)

    def test_global_symbol_names_of_round9_section_194(self):
        o, i = self.s["properties"]["outputs"]["properties"], self.s["properties"]["inputs"]["properties"]
        syms = {v["x-symbol"] for v in list(o.values()) + list(i.values())}
        for g in ("S_ring,max", "S_ring,min", "W_ch", "theta_wr", "phi_wr", "F_tor", "F_cl,s", "m_cl,p", "n_pul", "kappa_F", "nu_sl",
                  "nu_sl,peak", "omega_pul,p", "T_pul,p", "c_cf,k", "beta_v", "r_0,tor", "U_tor", "delta_tor", "phi_tor", "K_2,tor", "K_4,tor"):
            self.assertIn(g, syms, g)
        # the bare letters the sheet writes locally must not stand as the global symbol
        for bad in ("S_min", "S_max", "W", "W_0", "U", "delta", "phi", "r_0", "K_2", "K_4", "N", "F_s", "F_p", "m_k", "T_p", "kappa", "nu", "omega_p", "x"):
            self.assertNotIn(bad, syms, bad)
        self.assertEqual(o["U"]["x-local-symbol"], "U")
        self.assertEqual(o["bearing_loads"]["description"][:7], "NOT_RUN")                      # step 8 deleted


def _spec_tabs():
    spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
    line = re.search(r"Workbook: (.*)", spec).group(1)
    return re.findall(r"`([^`]+)`", line)


def _close(a, b, tol=1e-9):
    if isinstance(b, bool) or isinstance(a, bool):
        return bool(a) == bool(b)
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))


class WorkbookAgreement(unittest.TestCase):
    """Module vs the LibreOffice-recalculated workbook; the tab set equals the SPEC 'Workbook:' line. Fails (does not skip) without LibreOffice."""

    @classmethod
    def setUpClass(cls):
        import importlib.util
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        sp = importlib.util.spec_from_file_location("s16_export_workbook_test", os.path.join(SHEET, "export_workbook.py"))
        cls.X = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(cls.X)
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S16.xlsx")
        wbk, cls.R = cls.X.build(cls.path)
        cls.layout = wbk.layout
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S16 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.wf = load_workbook(cls.path)
        cls.c = M.workbook_case()

    def test_benchmark_tab_deviation_and_status_are_live_formulas(self):
        """Fable-2 236(e): the Benchmark tab's deviation and status cells are formulas; the recalculated status equals the recorded one."""
        import importlib.util
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        sp = importlib.util.spec_from_file_location("s16_run_benchmark_test", os.path.join(SHEET, "run_benchmark.py"))
        RB = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(RB)
        es = [RB.b7_ch18(), RB.rig_data(), RB.toroidal()]
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S16b.xlsx")
        self.X.build(path, es)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "r"))
        self.assertIsNotNone(rp, "LibreOffice not available")
        wf, wv = load_workbook(path)["Benchmark"], load_workbook(rp, data_only=True)["Benchmark"]
        recs = [ck for e in es for ck in e["checks"]]
        self.assertGreater(len(recs), 20)
        nform = 0
        for k, ck in enumerate(recs):
            r = 4 + k
            if ck["status"] == "NOT_RUN":
                continue
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(wv.cell(row=r, column=7).value, ck["status"], ck["name"])
            if ck["deviation"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=5).value).startswith("="))
                self.assertAlmostEqual(wv.cell(row=r, column=5).value, ck["deviation"], delta=1e-4)
            nform += 1
        self.assertGreater(nform, 15)
        self.assertIn("FAIL", [ck["status"] for ck in recs])                                     # the toroidal psi check (269(e))

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def agree(self, pairs, tol=1e-9):
        for n, v in pairs:
            got = self.nm(n)
            self.assertTrue(_close(got, v, tol), f"{n}: workbook {got} vs module {v}")

    def test_tab_set_matches_spec(self):
        self.assertEqual(set(self.wf.sheetnames) - {"Imports"}, set(_spec_tabs()))
        self.assertEqual(len(self.wf.sheetnames), 13)
        self.assertEqual(len(self.wf.sheetnames), len(set(self.wf.sheetnames)))

    def test_calculation_tabs_hold_formulas(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        for tab in ("Geometry", "Clamping", "ThrustRatio", "RatioRate", "Stresses", "Orders", "Efficiency", "LaunchGear", "Toroidal"):
            self.assertGreaterEqual(n(tab), 5, tab)
        self.assertEqual(n("Inputs"), 0)                                                         # inputs stay values

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_geometry_tab(self):
        R, c = self.R, self.c
        rs = c["r_p_min"] * c["i_low"]
        self.agree([("rs_low", rs), ("Lb", R["L_b"]), ("Lb_apx", M.belt_length_approx(c["r_p_min"], rs, c["a"])), ("rp_od", R["coverage"]["r_p_od"]),
                    ("imax", R["coverage"]["i_max"]), ("imin", R["coverage"]["i_min"]), ("cov", R["coverage"]["coverage"]), ("rg_low", 1 / c["i_low"])])
        self.assertLess(abs(self.nm("res_od")), 1e-7)
        self.assertLess(abs(self.nm("cov_dev")), 0.02)
        ws, m0 = self.wb["Geometry"], self.layout["map_first"]
        for k, st in enumerate(R["ratio_map"]):
            r = m0 + k
            self.assertLess(abs(ws[f"C{r}"].value), 1e-7, r)                                      # live residual of each root
            for col, key in (("D", "r_g"), ("E", "i_var"), ("F", "phi_wr"), ("G", "L_b_approx")):
                self.assertTrue(_close(ws[f"{col}{r}"].value, st[key], 1e-9), (r, key))
        d0 = self.nm("defl_first")
        self.assertIsNotNone(d0)

    def test_clamping_tab(self):
        R, c = self.R, self.c
        cl = R["clamping"]
        p8 = c["p811"]
        w = c["n_p_rpm"] * M.RPM
        self.agree([("Fs_req", cl["F_s_req"]), ("Fs_clamp", cl["F_s"]), ("p_raw", cl["pressure_s"]["p_raw"]), ("p_sec", cl["p_sec"]), ("p_rng", cl["pressure_s"]["range_status"]),
                    ("Fp_req", cl["F_p_req"]), ("Fp_clamp", cl["F_p"]), ("m_p", cl["m_p"]), ("m_s", cl["m_s"]), ("crit", cl["critical"]),
                    ("F_rel", M.clamp_force(c["T_p"], c["r_p_min"], c["mu"], c["beta"], "relative", c["S_clamp"])),
                    ("F_abs", M.clamp_force(c["T_p"], c["r_p_min"], c["mu"], c["beta"], "absolute", None, 0.3, c["T_hat_p_max"])),
                    ("F_sel", M.clamp_force(c["T_p"], c["r_p_min"], c["mu"], c["beta"], "relative", c["S_clamp"])),
                    ("Fs_abs", M.clamp_force_secondary(c["T_p"], c["r_p_min"] / (c["r_p_min"] * c["i_low"]), c["r_p_min"] * c["i_low"], c["mu"], c["beta"], "absolute", T_hat_p_max=c["T_hat_p_max"])),
                    ("cp_bar", p8["c_p"] * w ** 2 / (0.1 * p8["A_p"])), ("cs_bar", p8["c_s"] * w ** 2 / (0.1 * p8["A_s"])),
                    ("Fsp_s", M.spring_force_secondary(c["x_s"], c["x_s_max"])), ("p_back", 20.0)])
        self.assertAlmostEqual(self.nm("p_sec"), 67.2, delta=0.05)                                # the book ch18 example, from the workbook cells
        ws, p0 = self.wb["Clamping"], self.layout["pmap_first"]
        rmap = R["ratio_map"]
        for k, st in enumerate(rmap):
            for j, T in enumerate((100.0, 175.0, 250.0)):
                Fs = M.clamp_force(T * st["r_s"] / st["r_p"], st["r_s"], c["mu"], c["beta"], "relative", c["S_clamp"])
                want = M.cylinder_pressure(Fs, c["A_s"])["p"]
                self.assertTrue(_close(ws.cell(p0 + k, 2 + j).value, want, 1e-9), (k, j))

    def test_thrust_ratio_tab(self):
        c, cl = self.c, self.R["clamping"]
        Ts = c["T_p"] * c["i_low"]
        self.agree([("tau_s", M.torque_ratio(Ts, c["r_p_min"] * c["i_low"], cl["F_s"], c["mu"], c["beta"])),
                    ("tau_p", M.torque_ratio(c["T_p"], c["r_p_min"], cl["F_p"], c["mu"], c["beta"])),
                    ("kappa_map", "NOT_RUN"), ("F_p_th", M.primary_force(cl["F_s"], c["kappa_syn"])), ("kap_rng", "PASS")])

    def test_ratio_rate_tab(self):
        c, cl = self.c, self.R["clamping"]
        ws, r0 = self.wb["RatioRate"], 11
        for k, x in enumerate((0.4, 0.56, 0.67, 0.775, 0.88, 1.0, 1.2, 1.5, 2.0, 2.5)):
            self.assertTrue(_close(ws[f"B{r0 + k}"].value, M.sigma_ide(x), 1e-9), x)
        kF = c["kappa_syn"] * cl["F_s"]
        w = c["omega_p_rpm"] * M.RPM
        self.agree([("w_p", w), ("sig_at", M.sigma_ide(1.0)), ("drw", M.ratio_rate(1.05 * kF, cl["F_s"], c["kappa_syn"], w, 1.0)),
                    ("Qsh", M.shift_flow(c["A_pri"], c["beta"], c["dr_p_dt"]))], tol=1e-9)
        self.assertEqual(self.nm("drw0"), 0.0)
        self.assertTrue(str(self.nm("cmm")).startswith("NOT_RUN"))

    def test_stresses_and_orders_tabs(self):
        c = self.c
        ch = c["chain"]
        self.agree([("T1T2", M.tension_difference(c["T_p"], c["r_p_min"])), ("Fpush", M.push_force(c["T_p"], c["r_p_min"], 0.8 * c["T_p"] * 1000 / c["r_p_min"], 0.0)),
                    ("Tlink", M.link_tension(ch["T1"], ch["n_par"])), ("Wch", M.wedge_force(ch["W0"], ch["mu"], ch["theta_wr"], c["beta"])),
                    ("f1st", M.pitch_frequency(ch["r"], ch["N"], ch["p"])), ("dv", M.polygon_delta(c["polygon"]["r"], c["polygon"]["b_e"])["delta_v_pct"]),
                    ("f_el", M.pitch_frequency(c["polygon"]["r"], ch["N"], c["polygon"]["b_e"])), ("dv_ok", "PASS")])
        self.assertTrue(str(self.nm("S_rmax")).startswith("NOT_RUN"))
        self.assertEqual(self.nm("sig_ring"), "NOT_RUN")
        self.assertAlmostEqual(self.nm("f1st"), 1150.0, delta=0.005 * 1150.0)

    def test_efficiency_tab(self):
        c = self.c
        rg = 1 / c["i_low"]
        Fs_req = self.R["clamping"]["F_s_req"]
        self.agree([("nu_pk", M.nu_peak(rg)), ("mu_pk", M.mu_peak(rg)), ("slip_ok", "PASS"), ("c_i0", M.c_of_i(1.5)), ("c_Low", M.c_of_i(c["i_low"])),
                    ("FN", M.c_of_i(c["i_low"]) * Fs_req), ("FN_lim", M.fv_limit(c["v_fv"], "LOW")), ("FN_lim_od", M.fv_limit(8.0, "OD")),
                    ("fv_st", M.traction_point(rg, c["nu_pct"], Fs_req, c["v_fv"], "LOW")["fv_status"]),
                    ("eta_id", M.eta_var(rg, 5.0, c["T_p"], 0.01)), ("p_clamp", self.R["p_sec"]),
                    ("P_pump", M.pump_power(self.R["p_sec"], c["pump"]["Q"], c["pump"]["eta"]))])
        self.assertTrue(str(self.nm("eta")).startswith("NOT_RUN"))
        self.assertTrue(str(self.nm("eta_map")).startswith("NOT_RUN"))

    def test_launch_gear_tab(self):
        c, cov = self.c, self.R["coverage"]
        e = M.launch_gear_envelope(cov["i_min"], cov["i_max"], c["i_fd"], c["i_lg_factor"] * cov["i_max"], c["v_switch"])
        self.agree([("belt_lo", e["belt_range"][0]), ("belt_hi", e["belt_range"][1]), ("belt_cov", e["belt_coverage"]), ("g_launch", e["launch_overall"]),
                    ("ov_lo", e["overall_range"][0]), ("ov_hi", e["overall_range"][1]), ("ov_cov", e["overall_coverage"]), ("gain", e["coverage_gain"])])
        self.assertAlmostEqual(self.nm("gain"), 1.15, places=9)

    def test_toroidal_tab(self):
        t = self.c["tor"]
        ws = self.wb["Toroidal"]
        for k, ph in enumerate(t["phis"]):
            r = 3 + k
            cv = M.cavity(t["r0"], t["k0"], t["theta0"], ph)
            fc = M.F_cam(t["T_in"], t["R_cam"], t["theta_cam"])
            n = t["X_c"] * t["X_r"]
            want = {"B": cv["r_1"], "C": cv["r_3"], "D": cv["i_v"], "E": cv["r_2"], "F": cv["spin_over_w1"],
                    "G": M.mu_app(t["theta_cam"], ph, t["R_cam"], cv["r_1"]), "H": M.Q_required(t["T_in"], n, t["mu_design"], cv["r_1"]),
                    "I": fc, "J": M.Q_applied(fc, ph, n)}
            want["K"] = want["J"] / want["H"]
            for col, v in want.items():
                self.assertTrue(_close(ws[f"{col}{r}"].value, v, 1e-9), (col, r))
        K2 = M.K2_factor(t["F_tor"], t["k"])
        L = M.L10(t["Q"], t["rho"], t["R"], K2)
        H = M.life_hours(L, t["v_cycles"], t["n_rpm"])
        self.agree([("a_star", M.alpha_star(t["theta0"], t["k0"])), ("mu_eq52", M.mu_max_eq52(t["sigma0"], t["U"], t["T_C"], t["k"], t["spin_term"])["mu_max"]),
                    ("mu_lim", 0.75 * M.mu_max_eq52(t["sigma0"], t["U"], t["T_C"], t["k"], t["spin_term"])["mu_max"]), ("K2_f", K2), ("L10_M", L), ("H_h", H),
                    ("H_sys", M.system_life([H, H]))], tol=1e-9)
        ang = M.alpha_star(t["theta0"], t["k0"])
        n = t["X_c"] * t["X_r"]
        ph = t["theta0"] - ang
        r1 = t["r0"] * (1 + t["k0"] - math.cos(RAD(ph)))
        psi = M.Q_applied(M.F_cam(t["T_in"], t["R_cam"], t["theta_cam"]), ph, n) / M.Q_required(t["T_in"], n, t["mu_design"], r1)
        self.assertTrue(_close(self.nm("psi_ok"), psi, 1e-9))
        self.assertEqual(t["mu_design"], 0.06)                                                     # L03-059 p.10, constant available coefficient
        self.assertLess(psi, M.cal("CAL_S16_psi_min"))                                             # the check FAILS on the illustrative cavity (SPEC v0.2.4 269(e))
        self.assertAlmostEqual(psi, 1.07, delta=0.01)                                              # lane D batch 10b: psi_min 1.07 at 0.06
        self.assertEqual(self.nm("psi_chk"), "FAIL")
        self.assertTrue(str(self.nm("hertz")).startswith("NOT_RUN"))

    def test_calibrations_tab_lists_every_mark(self):
        ws = self.wf["Calibrations"]
        names = {ws.cell(r, 1).value for r in range(2, ws.max_row + 1)}
        self.assertEqual(names, set(M.CALIBRATIONS))


if __name__ == "__main__":
    unittest.main()
