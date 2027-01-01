"""S12 acceptance tests (SPEC v0.6.0 §8; Fable-2 §222, §240-§243; RULINGS round 5 §98/§112/§113, round 7 §157(c), round 8 §183, Fable §193/§203/§218). Run:
python -m unittest discover -s tests. The agreement class fails, and does not skip, when LibreOffice is absent. Expected values are hand
values from the spec and the sources; each docstring shows the sum."""
import math, os, re, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s12_wet_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402


class Spec8(unittest.TestCase):
    def test_rm_pressure_vs_wear_at_07(self):
        d = M.mean_radius(100, 70) / M.mean_radius(100, 70, "wear") - 1
        self.assertAlmostEqual(d, 0.0098, delta=0.002)       # about 1 %

    def test_fcf_integral_vs_closed_form(self):
        for rf in (None, 20, 50, 60, 80, 95):
            self.assertAlmostEqual(M.centrifugal(400, 90, 50, rf), M.centrifugal_integral(400, 90, 50, rf), delta=1e-4 * max(1, M.centrifugal(400, 90, 50, rf)))

    def test_fcf_one_line_branches(self):
        w, ro, ri = 400, 90, 50
        k = math.pi * 850 * w * w / 4
        self.assertAlmostEqual(M.centrifugal(w, ro, ri), k * ((ro / 1e3) ** 2 - (ri / 1e3) ** 2) ** 2, places=6)
        self.assertAlmostEqual(M.centrifugal(w, ro, ri, 70), k * ((ro / 1e3) ** 2 - 0.07 ** 2) ** 2, places=6)   # r_fill >= r_i,p
        self.assertGreater(M.centrifugal(w, ro, ri, 20), M.centrifugal(w, ro, ri))                             # oil inward of the piston

    def test_linear_slip_ramp_energy(self):
        T, dw, ts, n = 300.0, 150.0, 0.8, 20000
        E = sum(T * dw * (1 - (k + 0.5) / n) * ts / n for k in range(n))
        self.assertAlmostEqual(M.slip_energy(T, dw, ts) / E, 1, delta=1e-6)

    def test_drag_tends_to_viscous_at_low_speed(self):
        r = M.drag_torque(6, 0.01, 0.0, 5.0, 80, 60, 0.25, 3.0)
        self.assertAlmostEqual(r["T_drag"] / r["T_viscous_full_gap"], 1, delta=1e-9)
        hi = M.drag_torque(6, 0.01, 0.0, 600.0, 80, 60, 0.25, 3.0)
        self.assertLess(hi["T_drag"], hi["T_viscous_full_gap"])

    def test_guide_example_1pct(self):
        g, p = B.GUIDE, B.GUIDE["printed"]
        r = M.required(1600, 20, 0.09, 75, 55, 1, 0, 0, None, "wear")
        self.assertAlmostEqual(r["F_a_req"] / p["F_a"], 1, delta=0.01)
        c = M.capacity(20, 0.15, r["F_a_req"], 75, 55, None, "wear")
        self.assertAlmostEqual(c["T_c"] / p["T_mu015"], 1, delta=0.01)
        self.assertAlmostEqual(M.lumped_heating(800 * 21.1, 5, 1720) / p["dT_5s"], 1, delta=0.01)
        self.assertAlmostEqual(M.drag_torque(20, 1.0, 0, 2.03, 75, 55, 0.10)["T_drag"] / p["drag_cold_turn"], 1, delta=0.01)


class Rulings(unittest.TestCase):
    def test_end_point_test_l02024(self):
        for k, (muC, mus, pos) in B.BARR_T57.items():
            self.assertEqual(M.friction_slope_check(mus, muC)["end_point_ok"], pos, k)

    def test_slope_screen_reported_when_not_monotonic(self):
        curve = [(0, 0.12), (1, 0.125), (2, 0.122), (3, 0.13)]
        r = M.friction_slope_check(0.12, 0.13, curve)
        self.assertTrue(r["end_point_ok"])
        self.assertTrue(r["slope_screen_reported"])
        self.assertFalse(r["slope_screen_ok"])

    def test_02e_kiss_pressures_appendix_c(self):
        """D-S12-7, L02-024 Appendix C: K1 2,700 N on 4,500 mm2 is 6.0 bar; K2 1,330 N on 6,000 mm2 is 2.2 bar (2.217)."""
        self.assertAlmostEqual(M.kiss_fill(4500.0, 8, 0.25, F_spring=2700.0)["p_kiss_bar"], 6.0, places=9)
        self.assertAlmostEqual(M.kiss_fill(6000.0, 10, 0.25, F_spring=1330.0)["p_kiss_bar"], 2.2, delta=0.05)
        self.assertEqual((B.K1_02E["F_spring"], B.K1_02E["A_p"], B.K1_02E["p_kiss"]), (2700.0, 4500.0, 6.0))
        self.assertEqual((B.K2_02E["F_spring"], B.K2_02E["A_p"], B.K2_02E["p_kiss"]), (1330.0, 6000.0, 2.2))

    def test_parked_clutch_check(self):
        """§8, L02-057 p. 92, p_park 1.5 bar. A full chamber has p_cf = rho w^2 A/(4 pi), so w_kiss^2 = (p_kiss - p_park) 4 pi/(rho A):
        K1 (6.0 bar, 4.5e-3 m2): 1,215.9 rad/s = 11,611 rpm; K2 (2.2 bar, 6e-3 m2): 415.3 rad/s = 3,966 rpm. p_cf(K1, 314.16 rad/s) = 0.3004 bar."""
        a1, a2 = B.chamber(96.5, 4500.0), B.chamber(96.5, 6000.0)
        r = M.parked_clutch_check(1.5, 6.0, 4500.0, 314.16, a1)
        self.assertTrue(r["ok"])
        self.assertAlmostEqual(r["p_cf_bar"], 0.3004, delta=0.0005)
        self.assertAlmostEqual(r["n_kiss_rpm"], 11611, delta=2)
        r2 = M.parked_clutch_check(1.5, 2.2, 6000.0, 680.7, a2)
        self.assertFalse(r2["ok"])
        self.assertAlmostEqual(r2["n_kiss_rpm"], 3966, delta=2)
        self.assertTrue(M.parked_clutch_check(1.5, 2.2, 6000.0, 680.7, a2, a2)["ok"])

    def test_shift_event_jerk_bound(self):
        """§124(b), §137(f), S12.8 with (t_tp + t_ip). Hand values on T_e 300 Nm, J_in 0.2, i 2.0 to 1.4, 2,000 rpm output, 1,500 kg, r_dyn 0.32 m,
        i_fd 3.5, eta 0.95: dw = 209.44 x 0.6 = 125.66 rad/s, t_tp = 598.5/(8 x 1500 x 0.32) = 0.15586 s, t_ip = 0.4 s, T_c = 300 + 0.2 x 125.66/0.4
        = 362.83 Nm, E = 1/2 x 362.83 x 125.66 x 0.55586 = 12,672 J (review D-S12-4; the superseded form gave 9,119 J)."""
        se = M.shift_event(300, 0.2, 2.0, 1.4, 2000, 1500, 0.32, 3.5, 0.95)
        self.assertAlmostEqual(se["d_omega"], 125.664, delta=0.001)
        self.assertAlmostEqual(se["t_tp"], 0.15586, delta=0.00001)
        self.assertAlmostEqual(se["t_ip"], 0.4, places=12)
        self.assertAlmostEqual(se["T_c"], 362.83, delta=0.01)
        self.assertAlmostEqual(se["E"], 12672, delta=1)
        self.assertAlmostEqual(se["jerk_torque_phase"], 8.0, places=9)
        self.assertEqual(se["jerk_acceptance"], "S12.7")

    def test_s12_9_s12_10_synthetic_shift(self):
        """§8: S12.9 and S12.10 on a synthetic shift, within 1 % of the closed forms. t_ip = 0.2 x 125.66/(350 - 200) = 0.16755 s.
        j = 5e5 x 8e-3 x 8 x 0.12 x 0.07 x 2.0 x 3.5 x 0.95/(1500 x 0.32) = 3.7240 m/s3; dp/dt at 8 m/s3 = 5 x 8/3.7240 = 10.741 bar/s."""
        g = M.shift_event(300, 0.2, 2.0, 1.4, 2000, 1500, 0.32, 3.5, 0.95, T_e_red=200.0, T_c_ip=350.0)
        self.assertAlmostEqual(g["t_ip"] / 0.16755, 1, delta=0.01)
        r = M.shift_event(300, 0.2, 2.0, 1.4, 2000, 1500, 0.32, 3.5, 0.95, ramp={"A_p": 8000.0, "n_f": 8, "mu": 0.12, "r_m": 70.0, "dpdt_bar_s": 5.0})
        self.assertAlmostEqual(r["jerk_ramp"] / 3.7240, 1, delta=0.01)
        self.assertAlmostEqual(r["dpdt_max_bar_s"] / 10.741, 1, delta=0.01)
        self.assertTrue(r["jerk_ramp_ok"])

    def test_t_shift_ev_dht(self):
        """Fable 193(a): EV/DHT default 0.15 s inside 0.10-0.21; automatic 0.4 s inside 0.3-0.6."""
        ts = M.cal("CAL_S12_t_shift")
        self.assertEqual((ts["automatic"], ts["ev_dht"]), (0.4, 0.15))
        se = M.shift_event(300, 0.2, 2.0, 1.4, 2000, 1500, 0.32, 3.5, 0.95, application="ev_dht")
        self.assertAlmostEqual(se["t_ip"], 0.15, places=12)

    def test_s12_8_within_12pct_of_l10017(self):
        """§7: S12.8 on L10-017 Table 1 (96 % SOC). 370 kW, 82/29, i_0 103/49: T_c dw = P/i_0 = 176.02 kW for every speed, so
        E = 88.01 kW x (0.15 + t_ip) = 22.00, 27.28, 31.68 kJ against 21, 31, 34 kJ. The middle row is -11.99 %."""
        for n, t_ip, e in B.TAYCAN["rows"]:
            w = n * 2 * math.pi / 60
            E = M.slip_energy(370e3 / w * 82 / 29, w / (82 / 29 * 103 / 49), 0.15 + t_ip) / 1000
            self.assertAlmostEqual(E, 370 / (103 / 49) / 2 * (0.15 + t_ip), places=9)
            self.assertLessEqual(abs(E / e - 1), 0.12, n)

    def test_owc_demand(self):
        """Step 10: Taycan B1 reacts 1565 Nm at 610 Nm (610 x 82/29 over 103/49 - 1; L10-017 R = 2.57 gives 1,568). NOT_RUN without a rating."""
        d = M.owc_reaction_double_star(610 * 82 / 29, 103 / 49)
        self.assertAlmostEqual(d / 1565, 1, delta=0.001)
        self.assertEqual(M.owc_demand(d)["status"], "NOT_RUN")
        self.assertEqual(M.owc_demand(d, 2000.0)["status"], "PASS")
        self.assertEqual(M.owc_demand(d, 1500.0)["status"], "FAIL")

    def test_awd_step_decides_nothing(self):
        """Step 11: inputs without default, NOT_RUN in v1.0 even with every input entered (Fable-2 §222); limits are the coupling role."""
        self.assertEqual(M.awd_coupling()["status"], "NOT_RUN")
        r = M.awd_coupling(1000.0, 5.0, {"T1": 120.0})
        self.assertEqual(r["status"], "NOT_RUN")
        self.assertEqual((r["pf_max_modulating"], r["pf_max_locked"]), (1.2, 2.0))
        self.assertEqual(M.awd_coupling()["G"], None)
        self.assertFalse([c.name for c in M.list_calibrations() if "awd" in c.name.lower() or "_G" in c.name])
        self.assertIn("ch28_notes.md", r["reason"])

    # ---- SPEC v0.6.0 (Fable-2 §243): N_p plates input, n_f = 2 N_p derived, S12.1 on n_f ------------------------------------------
    def test_faces_derived_from_plates(self):
        """Steel/friction stack with both faces lined: n_f = 2 N_p (SPEC §3, §9: 5 plates double-sided = 10 faces)."""
        self.assertEqual(M.faces_from_plates(5), 10)
        self.assertEqual(M.faces_from_plates(5, faces_per_plate=1), 5)          # another stack states its own count
        el = M.Element("x", 96.5, 81.5, 4, 4500.0, 2700.0, 96.5, 88.9)
        self.assertEqual((el.N_p, el.n_f), (4, 8))
        self.assertIn("n_f = 2 N_p", M.STACK_CONVENTION)

    def test_s12_1_uses_n_f(self):
        """S12.1 T_c = n_f mu F_a r_m: 4 plates = 8 faces, mu 0.10, F_a 10 kN, r_m 2/3 (96.5^3 - 81.5^3)/(96.5^2 - 81.5^2) = 89.27 mm:
        8 x 0.10 x 10,000 x 0.08927 = 714.2 Nm, twice what 4 faces give."""
        rm = 2 / 3 * (96.5 ** 3 - 81.5 ** 3) / (96.5 ** 2 - 81.5 ** 2)
        el = M.Element("x", 96.5, 81.5, 4, 4500.0, 0.0, 96.5, 88.9)
        r = M.run(el, 300.0, 10000.0 / 4500.0 / M.BAR, 0.0)
        self.assertEqual(r["n_f"], 8)
        self.assertAlmostEqual(r["capacity"]["T_c"], 8 * M.cal("CAL_S12_S_T_rule")["mu"] * 10000.0 * rm / 1000, places=6)
        self.assertAlmostEqual(r["kiss_fill"]["s_kiss_mm"], 8 * el.h_gap, places=12)
        self.assertIn("stack_convention", r)

    def test_k1_stand_in_is_four_plates(self):
        """L02-024 writes N_p for the friction interfaces (pdf p. 75, eq. 3.59): its N_p,1 8 is 8 faces, so 4 plates in S12's convention."""
        self.assertEqual((B.K1_02E["N_p"], M.faces_from_plates(B.K1_02E["N_p"])), (4, 8))
        self.assertEqual(M.faces_from_plates(B.TAYCAN["N_p"]), 12)                  # C1 12 faces (L10-017 p. 8)

    def test_c1_demand_and_capacity_fable2_241(self):
        """Fable-2 §241: demand 610 x 82/29 = 1,724.8 Nm; capacity by S12.1 on 12 faces, 6.00 kN, r_m 101.0 mm: about 1,600 Nm at mu 0.22,
        727 Nm at mu 0.10, ratio exactly 0.10/0.22; at mu 0.22 the capacity is about 7 % below the demand (INFO)."""
        t = B.TAYCAN
        rm = 2 / 3 * (104.8 ** 3 - 97.2 ** 3) / (104.8 ** 2 - 97.2 ** 2)
        dem = 610 * 82 / 29
        self.assertAlmostEqual(dem, 1725.0, delta=0.5)
        self.assertEqual(M.HELD["C1_demand_Nm"][0], 1725.0)
        c22 = M.capacity(M.faces_from_plates(t["N_p"]), 0.22, 6000.0, 104.8, 97.2)["T_c"]
        c10 = M.capacity(M.faces_from_plates(t["N_p"]), 0.10, 6000.0, 104.8, 97.2)["T_c"]
        self.assertAlmostEqual(c22, 12 * 0.22 * 6000.0 * rm / 1000, places=6)
        self.assertAlmostEqual(c22 / 1600.0, 1.0, delta=0.01)
        self.assertAlmostEqual(c10 / 727.0, 1.0, delta=0.005)
        self.assertAlmostEqual(c10 / c22, 0.10 / 0.22, places=12)
        self.assertAlmostEqual(1 - c22 / dem, 0.07, delta=0.01)

    def test_c1_capacity_rows_are_info_identity(self):
        """SPEC v0.6.1 (a), fable-3 271: the C1 capacity rows at mu 0.22 and 0.10 and their ratio are identities (the book back-solves the
        clamp from 1,600 Nm): INFO, citing L10-017 p. 12; the demand row 610 x 82/29 stays a numeric check."""
        import run_benchmark as R
        rows = {c["name"]: c for c in R.owc_c1()["checks"]}
        ident = [c for n, c in rows.items() if "identity" in n]
        self.assertEqual(len(ident), 3)
        for c in ident:
            self.assertEqual(c["status"], "INFO")
            self.assertIn("L10-017 p. 12", c["note"])
        dem = [c for n, c in rows.items() if n.startswith("C1 demand")][0]
        self.assertEqual(dem["status"], "PASS")

    def test_pf_max_roles(self):
        self.assertEqual(M.cal("CAL_S12_pf_max"), {"slipping": 1.0, "static": 2.5, "coupling_modulating": 1.2, "coupling_locked": 2.0})

    def test_end_point_on_synthetic_table(self):
        """§157(c): end-point thresholds on a synthetic mu(v) table: 1.0 pass, 0.97 INFO, 0.9 FAIL."""
        for ratio, want in ((1.0, "PASS"), (0.97, "INFO"), (0.9, "FAIL")):
            t = [(0.0, 0.12), (1.5, 0.12), (3.0, 0.12 * ratio)]
            self.assertEqual(M.end_point_from_table(t)["end_point_status"], want, ratio)
        self.assertEqual(M.end_point_from_table([(0.0, 0.12), (1.0, 0.10), (3.0, 0.13)], window=(0.0, 1.0))["end_point_status"], "FAIL")

    def test_stribeck_threshold_and_stick(self):
        """Eq. 3.72 as printed (D-S12-2), w_rel 0.0513 rad/s (p. 209): mu_s at or below w_rel. At w = 1: (0.8669 x 0.9487)^0.503 = 0.90635,
        exp(-0.90635) = 0.40399, mu = 0.1558 - 0.0366 x 0.40399 = 0.14101."""
        p = B.BARR_T53
        f = lambda v: M.stribeck_mu(v, p["mu_C"], p["mu_s"], p["c_s"], p["delta"])  # noqa: E731
        self.assertEqual(M.HELD["omega_rel_rad_s"][0], 0.0513)
        self.assertEqual(p["omega_rel"], 0.0513)
        self.assertEqual(f(0.0), 0.1192)
        self.assertEqual(f(0.05), 0.1192)
        self.assertAlmostEqual(f(0.0514), 0.1192, delta=0.002)         # continuous at the threshold
        self.assertAlmostEqual(f(1.0), 0.14101, delta=0.00002)
        self.assertAlmostEqual(f(-1.0), f(1.0), places=12)

    def test_release_time(self):
        """Step 8: 2,700 N on 4,500 mm2 is 6 bar; Q = 0.65 x 1.76715e-6 x sqrt(2 x 6e5/850) = 4.3157e-5 m3/s = 2.5894 L/min;
        A_p s = 4.5e-3 x 2e-3 m3, t = 0.20855 s. Residual head stays under 6 bar at 6,500 rpm: p_cf = 850 x 680.68^2 x 4.5e-3/(4 pi) = 1.410 bar."""
        r = M.release_time(4500.0, 2.0, 2700.0, 1.5, 0.65)
        self.assertAlmostEqual(r["p_spring_bar"], 6.0, places=9)
        self.assertAlmostEqual(r["Q_ex_Lmin"], 2.5894, delta=0.0005)
        self.assertAlmostEqual(r["t_release_s"], 0.20855, delta=0.0001)
        t = M.residual_trap_check(4500.0, 2700.0, 680.68, B.chamber(96.5, 4500.0))
        self.assertAlmostEqual(t["p_cf_bar"], 1.410, delta=0.001)
        self.assertTrue(t["ok"])

    def test_cumulative_energy(self):
        """Step 4: 300,000 launches (S02 typical, the mark's stand-in) x 10 kJ = 3 GJ."""
        self.assertEqual(M.cumulative_energy(10000.0)["E_cum_J"], 3.0e9)

    def test_f_bias_in_the_balance(self):
        """§125(c): F_a,eff = F_a + F_bias: 10 bar on 1,000 mm2 less 200 N plus 50 N of bias = 850 N."""
        self.assertAlmostEqual(M.apply_force(10.0, 1000.0, 200.0, 0.0, 50.0), 850.0, places=9)

    def test_friction_data_has_a_source_per_pair(self):
        for k, v in M.friction_pairs().items():
            self.assertTrue(v["source"].startswith("L02-024"), k)

    def test_plate_checks(self):
        """Step 7: p = 2T/(d_m h L z phi): 2 x 500,000/(120 x 1.5 x 15 x 40 x 0.5) = 18.519 MPa; coning 120 K fails the 100 K screen."""
        r = M.plate_checks(500.0, 120.0, 1.5, 15.0, 40, 120.0)
        self.assertAlmostEqual(r["p_spline"], 18.519, delta=0.001)
        self.assertFalse(r["coning_ok"])

    def test_end_point_status_bands(self):
        self.assertEqual(M.friction_slope_check(0.12, 0.121)["end_point_status"], "PASS")
        self.assertEqual(M.friction_slope_check(0.12, 0.116)["end_point_status"], "INFO")
        self.assertEqual(M.friction_slope_check(0.12, 0.110)["end_point_status"], "FAIL")

    def test_qstar_mark_drives_the_locator(self):
        """§157(b): the peak speed is where Q* = CAL_S12_Qstar_crit (default pi/20); Omega scales as Q*^-1/2. L02-052: 1,684 rpm at pi/20 (lane D)."""
        self.assertAlmostEqual(M.cal("CAL_S12_Qstar_crit"), math.pi / 20, places=12)
        d = B.L02052
        mu = d["rho"] * d["nu"]
        r = M.drag_peak(mu, d["rho"], d["Q_Lmin"], d["h"], d["r_o"])
        self.assertAlmostEqual(r["n_crit_leister_rpm"], 1684, delta=1)
        self.assertAlmostEqual(M.q_star(d["Q_Lmin"], d["nu"], r["omega_crit_leister"], d["r_o"], d["h"]), math.pi / 20, places=9)
        r2 = M.drag_peak(mu, d["rho"], d["Q_Lmin"], d["h"], d["r_o"], q_crit=math.pi / 5)
        self.assertAlmostEqual(r2["omega_crit_leister"], r["omega_crit_leister"] / 2, places=9)

    def _leister(self):
        d = B.L02052
        mu = d["rho"] * d["nu"]
        r = M.drag_peak(mu, d["rho"], d["Q_Lmin"], d["h"], d["r_o"])
        return d, r, M.drag_torque(1, mu, 0.0, r["omega_crit_leister"], d["r_o"], d["r_i"], d["h"], d["Q_Lmin"], d["rho"])["T_drag"]

    def test_leister_locator_fig5_peak(self):
        """§157(c), ±30 %, against Fig. 5's 1,400 rpm point: h 0.20 mm, the case that supplies the 0.249 Nm (2026-11-03_L02-052-digitised.md)."""
        self.assertLessEqual(abs(self._leister()[1]["n_crit_leister_rpm"] / 1400 - 1), 0.30)

    @unittest.expectedFailure
    def test_leister_locator_fig3_peak(self):
        """§157(c), ±30 %, against Fig. 3's 1,200 rpm: +40 %. A real miss, ERRATA 2026-11-07; not tuned (L02-052 implies Q* 0.23-0.31)."""
        self.assertLessEqual(abs(self._leister()[1]["n_crit_leister_rpm"] / 1200 - 1), 0.30)

    @unittest.expectedFailure
    def test_leister_locator_peak_torque(self):
        """§157(c), ±30 %, on the torque reading: S12.5 at the locator against the digitised 0.249 Nm: +49 %. A real miss, ERRATA 2026-11-07."""
        self.assertLessEqual(abs(self._leister()[2] / 0.249 - 1), 0.30)

    def test_drag_peak_locators_coincide_at_rest(self):
        r = M.drag_peak(0.036, 870.0, 0.2, 0.2, 59.5)
        self.assertAlmostEqual(r["dw_peak_yuan"], r["omega_crit_leister"], places=9)
        self.assertAlmostEqual(r["Q_star_crit"], math.pi / 20)
        d = M.drag_torque(1, 0.036, 0.0, r["dw_peak_yuan"], 59.5, 47.5, 0.2, 0.2, 870.0)
        self.assertAlmostEqual(d["R_star_mm"], 59.5, places=6)

    def test_parked_check_idle_fallback(self):
        r = M.parked_clutch_check_idle(1.5, 2.2, 3000.0, 600.0, (60.0, 45.0, None))
        self.assertAlmostEqual(r["omega_idle"], 120.0)
        self.assertIn("0.2 n_e", r["omega_idle_basis"])

    def test_spring_band_info(self):
        self.assertTrue(M.return_spring_check(1330)["in_band"])
        self.assertFalse(M.return_spring_check(3000)["in_band"])

    def test_marks_present(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S12_mu_d", "CAL_S12_mu_v_table", "CAL_S12_dmu_dv_min", "CAL_S12_pf_max", "CAL_S12_e_q_limits", "CAL_S12_eta_steel", "CAL_S12_h_oil",
                  "CAL_S12_drag_coeffs", "CAL_S12_S_T_rule", "CAL_S12_T_steel_max", "CAL_S12_launches_life", "CAL_S12_Qstar_crit", "CAL_S12_buckling",
                  "CAL_S12_jerk_max", "CAL_S12_t_shift"):
            self.assertIn(n, names)
        self.assertEqual(M.cal("CAL_S12_T_steel_max"), 250.0)
        self.assertEqual(M.cal("CAL_S12_buckling"), 100.0)

    def test_repeated_events_cool(self):
        r = M.repeated_events(20000, 10, 12, 575, 0.08)
        self.assertGreater(r["T_peak"], 90)
        self.assertLess(r["T_after_event"][-1], 90 + 10 * 0.9 * 20000 / 575)


def spec_tabs():
    """Tab set from the SPEC §10 'Workbook:' line, with the per-item tab instantiated for the benchmark case."""
    with open(os.path.join(SHEET, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    line = re.search(r"Workbook:(.*?)\. The tab list", text).group(1)
    return {t.replace("Element_<name>", "Element_K1") for t in re.findall(r"`([^`]+)`", line)}


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        cls.X = X
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S12.xlsx")
        _, cls.rows = X.build(path)
        cls.formulas = load_workbook(path)
        os.environ["APPDATA"] = tmp                    # a private LibreOffice profile: other lanes may be running it
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "out"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S12 is not built")
        cls.wb = load_workbook(rp, data_only=True)

    def near(self, a, b, msg, rel=1e-9):
        if b == 0:
            self.assertAlmostEqual(a, 0.0, delta=1e-12, msg=msg)
        else:
            self.assertAlmostEqual(a / b, 1, delta=rel, msg=msg)

    def test_tab_list_matches_spec(self):
        """Fable 218, sets: the workbook's tab set equals the SPEC 'Workbook:' line (`Imports` added by BACKLOG 239)."""
        self.assertEqual(set(self.formulas.sheetnames), spec_tabs())

    def test_no_error_cells(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")), f"{ws.title}!{c.coordinate} = {c.value}")

    def test_imports_tab(self):
        """Round 8 'Imported results' (c): value, unit, source sheet, version, run id, date, called by; run id = S09-<h8>."""
        i = self.wb["Imports"]
        self.assertEqual(i["D2"].value, "S09")
        self.assertRegex(i["F2"].value, r"^S09-[0-9a-f]{8}$")
        self.assertEqual(i["H2"].value, "S12")
        self.assertAlmostEqual(i["B2"].value, 0.2 * 6500 * 2 * math.pi / 60, places=9)      # S09 fallback 0.2 n_e, no drag laws wired

    def test_parked_check_reads_the_import(self):
        f = self.formulas["Element_K1"]
        rows = {f.cell(r, 1).value: f.cell(r, 2).value for r in range(2, f.max_row + 1)}
        self.assertEqual(rows["omega_idle shaft (S09, Imports tab)"], "=imp_omega_idle")

    def test_element_and_shift_agree(self):
        n = 0
        for sh in ("Element_K1", "ShiftEvent"):
            ws = self.wb[sh]
            for r in range(2, ws.max_row + 1):
                if ws[f"D{r}"].value is not None:
                    self.near(ws[f"B{r}"].value, ws[f"D{r}"].value, f"{sh} row {r}")
                    n += 1
        self.assertGreaterEqual(n, 30)

    def test_thermal_and_drag_agree(self):
        t = self.wb["Thermal"]
        self.near(t["B3"].value, t["D3"].value, "tau")
        for r in range(5, 15):
            self.near(t[f"B{r}"].value, t[f"D{r}"].value, f"Thermal row {r}")
        d = self.wb["Drag"]
        for r in range(4, 44):
            self.near(d[f"G{r}"].value, d[f"H{r}"].value, f"Drag row {r}")
        for r in (47, 48, 49):
            self.near(d[f"B{r}"].value, d[f"C{r}"].value, f"Drag row {r}")

    def test_friction_slope_agrees(self):
        f = self.wb["FrictionSlope"]
        for r in range(3, 9):
            self.near(f[f"D{r}"].value, f[f"G{r}"].value, f"FrictionSlope row {r}")
            self.assertEqual(f[f"E{r}"].value, f[f"H{r}"].value, f"FrictionSlope row {r}")
        n = 0
        for r in range(11, f.max_row + 1):
            if isinstance(f[f"E{r}"].value, (int, float)):
                self.near(f[f"B{r}"].value, f[f"E{r}"].value, f"FrictionSlope row {r}")
                n += 1
        self.assertEqual(n, 41)

    def test_benchmark_agrees(self):
        b = self.wb["Benchmark"]
        n = 0
        for r in range(3, 19):
            if b[f"E{r}"].value is not None:
                self.near(b[f"B{r}"].value, b[f"E{r}"].value, f"Benchmark row {r}")
                n += 1
        self.assertGreaterEqual(n, 9)
        for i in range(3):
            r = self.rows["l10"] + i
            self.near(b[f"F{r}"].value, b[f"J{r}"].value, f"Benchmark row {r}")
            self.assertEqual(b[f"I{r}"].value, "PASS")
        o = self.rows["owc"]
        for r in (o, o + 1, o + 3, o + 4, o + 5):
            self.near(b[f"B{r}"].value, b[f"E{r}"].value, f"Benchmark row {r}")
        self.assertEqual(b[f"B{o + 2}"].value, "NOT_RUN")
        self.assertEqual(b[f"B{self.rows['awd']}"].value, "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
