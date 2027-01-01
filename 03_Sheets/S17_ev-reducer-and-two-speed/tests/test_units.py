"""S17 acceptance tests (SPEC v0.2.3 section 8, RULINGS round 8 s182, fable s193, fable-2 s220). Run from the sheet folder: python -m unittest discover -s tests

Expected values come from the SPEC, the cited sources (book ch22/ch23 worked examples, L10-017, L10-018, L04-058) and closed forms written out here, never from the
module's own output. The exception is WorkbookAgreement, which compares the module with the LibreOffice-recalculated workbook by definition; it FAILS (does not skip)
without LibreOffice, and then S17 is not built.
"""
import math, os, re, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s17_ev_reducer as M  # noqa: E402

PI = math.pi


class RatioWindow(unittest.TestCase):
    def test_upper_bound_by_hand(self):
        # 2 pi r n/(60 v): r 0.368, 16 000 rpm, 260 km/h -> 8.54 (SPEC section 7, ch23 notes item 1)
        self.assertAlmostEqual(M.top_speed_bound(0.368, 16000, 260), 2 * PI * 0.368 * 16000 / (60 * 260 / 3.6), places=12)
        self.assertAlmostEqual(M.top_speed_bound(0.368, 16000, 260), 8.54, delta=0.005)
        self.assertAlmostEqual(M.top_speed_bound(0.368, 14000, 260), 7.47, delta=0.005)             # ch23 VII-23.130

    def test_lower_bound_by_hand(self):
        th = math.atan(0.3)
        hand = 0.368 * 2359 * 9.81 * (math.sin(th) + (228 / (2359 * 9.81)) * math.cos(th)) / (610 * 0.96)
        self.assertAlmostEqual(M.grade_bound(0.368, 2359, 0.3, 228 / (2359 * 9.81), 610, 0.96), hand, places=12)

    def test_b10_window_4p32_to_8p54(self):
        w = M.ratio_window(0.368, 2359, 0.30, 228 / (2359 * 9.81), 610, 0.96, 16000, 260)
        self.assertFalse(w["empty"])
        self.assertAlmostEqual(w["i_min"], 4.32, delta=0.0216)           # 0.5 %: the spec's f_0 cos th form gives 4.316, the book's flat F_0 form 4.321
        self.assertAlmostEqual(w["i_max"], 8.54, delta=0.0054)
        self.assertIn("window", w["message"])

    def test_b9_window_contains_target(self):
        r = 2.040 / (2 * PI)
        TE = 3669 / 9.04
        lo = M.grade_bound(r, 2449, 0.30, 0.010, TE, 1.0)
        hi = M.top_speed_bound(r, 18100, 245)
        self.assertAlmostEqual(lo, 5.71, delta=0.03)                     # book VII-22.10
        self.assertLessEqual(lo, 9.04)
        self.assertGreaterEqual(hi * 1.001, 9.04)                        # 245 km/h is 18 100 rpm through 9.04 read the other way

    def test_empty_window_prints_conflict(self):
        w = M.ratio_window(0.33, 2400, 0.30, 0.01, 100.0, 0.95, 18000, 300)
        self.assertTrue(w["empty"])
        self.assertIn("two-speed or a larger motor", w["message"])

    def test_power_check_hand(self):
        # S17.1b: 176 kW at 18 100 rpm, 9.04, eta 0.96, r 0.3247: ~2480 N against 1790 N (book VII-22.19)
        T = 176000 / (18100 * 2 * PI / 60)
        c = M.road_load_power_check(T, 9.04, 0.96, 2.040 / (2 * PI), 1790.0)
        self.assertAlmostEqual(c["F_wheel"], 2480.0, delta=10.0)
        self.assertTrue(c["ok"])
        self.assertFalse(M.road_load_power_check(T, 9.04, 0.96, 2.040 / (2 * PI), 3000.0)["ok"])

    def test_traction_is_a_flag_band_not_a_cap(self):
        # book VII-22.12: the static limit gives i = 6.21, below the production 9.04: flagged, window not cut
        r = 2.040 / (2 * PI)
        F = 0.9 * 0.5 * 3875 * 0.45359237 * 9.81                         # 7760 N, book VII-22.14
        t = M.traction_flag(r, 0.9, 0.5 * 3875 * 0.45359237 * 9.81, 3669 / 9.04, 1.0, 9.0426, 9.04)
        self.assertAlmostEqual(F, 7760, delta=5)
        self.assertAlmostEqual(t["i_trac"], 6.21, delta=0.02)
        self.assertTrue(t["flag"])
        self.assertAlmostEqual(t["ratio_force_over_limit"], 1.46, delta=0.01)       # VII-22.15
        w = M.ratio_window(r, 2449, 0.3, 0.01, 3669 / 9.04, 1.0, 18100, 245, i_cand=9.04, mu=0.9, Fz_drive_N=0.5 * 3875 * 0.45359237 * 9.81)
        self.assertGreater(w["i_max"], t["i_trac"])                       # traction does not lower i_max
        self.assertIsNone(w["i_min_accel"])                               # acceleration bound is NOT_RUN

    def test_b10_ratios_by_teeth(self):
        t = M.planetary_two_speed(82, 29, 101, 35, 49, 103)
        self.assertAlmostEqual(t["i_2"], (82 / 29) * (101 / 35), places=12)
        self.assertAlmostEqual(t["i_2"], 8.160, delta=0.0005)
        self.assertAlmostEqual(t["i_1"], 15.56, delta=0.005)
        self.assertAlmostEqual(t["phi"], 103 / 54, places=12)
        self.assertAlmostEqual(t["phi"], 1.907, delta=0.0005)
        w = M.ratio_window(0.368, 2359, 0.30, 228 / (2359 * 9.81), 610, 0.96, 16000, 260)
        g = M.two_speed_gain(t["i_1"], t["i_2"], w["i_max"], w["i_min"])
        self.assertTrue(g["i2_inside"])
        self.assertTrue(g["i1_above"])


class StageSplit(unittest.TestCase):
    def test_enumeration_respects_tooth_constraints(self):
        sp = M.stage_split(9.04, tol=0.002, m_n_mm=1.0, n_motor_rpm=15000)
        self.assertGreater(len(sp), 0)
        for s in sp:
            z1, z2, z3, z4 = s["z"]
            self.assertGreaterEqual(min(z1, z3), 17)
            self.assertLessEqual(z2 / z1, 4.0)
            self.assertEqual(math.gcd(z1, z2), 1)
            self.assertEqual(math.gcd(z3, z4), 1)
            self.assertLessEqual(abs(s["i"] / 9.04 - 1), 0.002)
            self.assertAlmostEqual(s["i"], (z2 / z1) * (z4 / z3), places=12)

    def test_ranked_by_first_stage_vt(self):
        sp = M.stage_split(9.04, tol=0.002, m_n_mm=1.0, n_motor_rpm=15000)
        vts = [s["v_t1"] for s in sp]
        self.assertEqual(vts, sorted(vts))

    def test_motor_side_ratio_below_output_side_and_in_held_band_spec_v023_section7(self):
        # SPEC v0.2.3 section 7: motor-side stage ratio below the output-side one, inside 2.3-2.7 (Tesla 2.613, Marano 2.304).
        sp = M.stage_split(9.0363, tol=0.002, m_n_mm=1.0, n_motor_rpm=15000)
        self.assertLess(sp[0]["i_a"], sp[0]["i_b"])
        self.assertTrue(2.3 <= sp[0]["i_a"] <= 2.7)

    def test_ia_not_above_ib_for_every_split(self):
        # BACKLOG 288(a): the order holds by the filter, not by loop order; mirror splits (17,58,17,45) are excluded.
        for tol in (0.002, 0.005):
            sp = M.stage_split(9.04, tol=tol, m_n_mm=1.0, n_motor_rpm=15000)
            self.assertTrue(sp)
            self.assertTrue(all(s["i_a"] <= s["i_b"] for s in sp))
        self.assertNotIn((17, 58, 17, 45), [s["z"] for s in M.stage_split(9.04, tol=0.002)])
        self.assertIn((17, 45, 17, 58), [s["z"] for s in M.stage_split(9.04, tol=0.002)])

    def test_stage_split_override_is_the_user_choice_of_ia(self):
        # CAL_S17_stage_split / i_a_override: splits near the chosen i_a only; the i_a <= i_b filter is lifted for the user's choice.
        sp = M.stage_split(9.04, tol=0.002, i_a_override=3.4)
        self.assertTrue(sp)
        self.assertTrue(all(abs(s["i_a"] / 3.4 - 1) <= 0.002 for s in sp))
        self.assertTrue(any(s["i_a"] > s["i_b"] for s in sp))
        self.assertIsNone(M.cal("CAL_S17_stage_split"))

    def test_b9_teeth_exact(self):
        self.assertAlmostEqual((81 / 31) * (83 / 24), 9.0363, delta=0.00005)
        self.assertEqual(math.gcd(31, 81), 1)
        self.assertEqual(math.gcd(24, 83), 1)
        sp = M.stage_split(9.0363, tol=0.001, ia_max=4.0, z_max=40, m_n_mm=1.0, n_motor_rpm=15000)
        self.assertIn((31, 81, 24, 83), [s["z"] for s in sp])
        self.assertAlmostEqual(M.split_ratio((31, 81, 24, 83)), 9.0363, delta=0.00005)

    def test_ia_cap_and_pinion_floor(self):
        self.assertEqual([s for s in M.stage_split(9.04, tol=0.01, ia_max=2.5) if s["i_a"] > 2.5], [])
        self.assertEqual([s for s in M.stage_split(9.04, tol=0.01, z_min=25) if min(s["z"][0], s["z"][2]) < 25], [])


class HighSpeed(unittest.TestCase):
    def test_pitch_line_velocity(self):
        self.assertAlmostEqual(M.pitch_line_velocity(50.0, 15000.0), PI * 50 * 15000 / 60000, places=12)    # 39.27 m/s
        self.assertAlmostEqual(M.pitch_line_velocity(100.0, 6000.0), 31.4159, places=3)

    def test_planetary_n_rel(self):
        # Ueberbacher 29/46/121, sun 16 000 rpm, ring fixed: n_c = 16 000/(1 + 121/29), n_rel = |n_s - n_c|
        nc = 16000 / (1 + 121 / 29)
        self.assertAlmostEqual(M.planetary_carrier_speed(16000, 29, 121), nc, places=9)
        self.assertAlmostEqual(M.planetary_n_rel(16000, nc), 16000 - nc, places=9)
        self.assertAlmostEqual(M.planetary_n_rel(100.0, 250.0), 150.0)                   # absolute value
        self.assertAlmostEqual(M.planetary_n_rel(250.0, 100.0), 150.0)

    def test_limits_from_marks(self):
        self.assertEqual(M.cal("CAL_S17_ndm_limit")["conventional"], 1.8e6)
        self.assertEqual(M.cal("CAL_S17_ndm_limit")["EV_steel_ball"], 2.1e6)
        self.assertIsNone(M.cal("CAL_S17_ndm_limit")["hybrid"])                            # no held figure
        self.assertEqual(M.cal("CAL_S17_vt_limit"), {"splash": 35.0, "jet": 50.0})
        h = M.high_speed_checks(50.0, 15000.0, 40.0, "EV_steel_ball", "splash", 30.0)
        self.assertFalse(h["v_t_ok"])                                                      # 39.3 > 35
        self.assertTrue(M.high_speed_checks(50.0, 15000.0, 40.0, "EV_steel_ball", "jet")["v_t_ok"])
        self.assertEqual(h["ndm"], 600000.0)
        self.assertTrue(h["ndm_ok"])
        self.assertAlmostEqual(h["seal_speed"], PI * 30 * 15000 / 60000, places=12)
        self.assertIsNone(M.high_speed_checks(50.0, 15000.0, 40.0, "hybrid")["ndm_ok"])

    def test_nvh_choices(self):
        n = M.nvh_choices(25.0, 2.6, 1.25, 31, 24, 81 / 31, [18.0, 54.0], [3000.0, 6000.0])
        self.assertTrue(n["helix_ok"] and n["eps_gamma_ok"] and n["module_ok"])
        self.assertFalse(M.nvh_choices(15.0, 2.0, 2.0, 31, 24, 2.6, [], [])["helix_ok"])       # held NVH design 15 deg is stage 2, band is first stage only
        self.assertAlmostEqual(n["mesh_freq_Hz"]["stage1"][0], 31 * 3000 / 60, places=9)
        self.assertEqual(M.nvh_choices(25.0, 2.6, 1.25, 31, 24, 2.6, [31.0], [1000.0])["coincidences"][0][:2], ("stage1", 31.0))


class TwoSpeed(unittest.TestCase):
    def test_base_speed_and_upshift(self):
        nb = M.base_speed_rpm(370e3, 610.0)
        self.assertAlmostEqual(nb, 60 * 370e3 / (2 * PI * 610), places=9)
        self.assertAlmostEqual(M.upshift_motor_speed_rpm(103 / 54, nb), 11050.0, delta=15.0)          # ch23: equal-axle-torque upshift at phi n_base (11 050 rpm)
        self.assertAlmostEqual(M.upshift_motor_speed_rpm(1.907, nb) / 1.907, nb, places=9)
        # speed conversion round trip
        v = M.motor_to_vehicle_kmh(11050.0, 15.564, 0.368)
        self.assertAlmostEqual(M.vehicle_to_motor_rpm(v, 15.564, 0.368), 11050.0, places=6)

    @staticmethod
    def _loss_two_regimes(i, Tw, v):
        # hand-made: gear 2 is cheaper above 60 km/h, gear 1 below, independent of torque
        return 1.0 if (i == 15.0) == (v < 60.0) else 2.0

    def test_picks_lower_loss_gear(self):
        L = self._loss_two_regimes
        self.assertEqual(M.shift_gear(30.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=0.0), 1)
        self.assertEqual(M.shift_gear(90.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=0.0), 2)
        self.assertEqual(M.shift_gear(90.0, 100.0, 2, L, 15.0, 8.0, hyst_kmh=0.0), 2)
        self.assertEqual(M.shift_gear(30.0, 100.0, 2, L, 15.0, 8.0, hyst_kmh=0.0), 1)

    def test_hysteresis_band(self):
        L = self._loss_two_regimes                     # crossover at 60 km/h; band 21 km/h: upshift above 70.5, downshift below 49.5
        self.assertEqual(M.shift_gear(65.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=21.0), 1)
        self.assertEqual(M.shift_gear(72.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=21.0), 2)
        self.assertEqual(M.shift_gear(55.0, 100.0, 2, L, 15.0, 8.0, hyst_kmh=21.0), 2)
        self.assertEqual(M.shift_gear(48.0, 100.0, 2, L, 15.0, 8.0, hyst_kmh=21.0), 1)
        self.assertEqual(M.cal("CAL_S17_shift_hyst")["band_kmh"], 21.0)
        self.assertEqual(M.cal("CAL_S17_shift_hyst")["up_kmh"] - M.cal("CAL_S17_shift_hyst")["down_kmh"], 21.0)

    def test_no_downshift_under_braking(self):
        L = self._loss_two_regimes
        self.assertEqual(M.shift_gear(30.0, 100.0, 2, L, 15.0, 8.0, hyst_kmh=0.0), 1)           # driving: downshifts
        self.assertEqual(M.shift_gear(30.0, -100.0, 2, L, 15.0, 8.0, hyst_kmh=0.0), 2)          # braking: held

    def test_gear_one_forbidden_above_motor_limit(self):
        L = lambda i, T, v: 0.0 if i == 15.0 else 1.0                      # gear 1 is always cheaper
        self.assertEqual(M.shift_gear(150.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=0.0, r_dyn_m=0.368, n_max_rpm=16000.0), 2)
        self.assertEqual(M.shift_gear(30.0, 100.0, 1, L, 15.0, 8.0, hyst_kmh=0.0, r_dyn_m=0.368, n_max_rpm=16000.0), 1)

    def test_shift_count(self):
        L = self._loss_two_regimes
        pts = [(30.0, 50.0), (80.0, 50.0), (85.0, 50.0), (20.0, 50.0), (20.0, 50.0), (90.0, 50.0)]
        s = M.shift_schedule(pts, L, 15.0, 8.0, hyst_kmh=0.0)
        self.assertEqual(s["gears"], [1, 2, 2, 1, 1, 2])
        self.assertEqual(s["shifts"], 3)
        sb = M.shift_schedule([(80.0, 50.0), (20.0, -50.0), (20.0, -50.0)], L, 15.0, 8.0, start=2, hyst_kmh=0.0)
        self.assertEqual(sb["gears"], [2, 2, 2])
        self.assertEqual(sb["shifts"], 0)

    def test_net_benefit(self):
        self.assertAlmostEqual(M.net_benefit(3.0, 1.2), 1.8)


class Efficiency(unittest.TestCase):
    def test_dc_link_closure_motoring_and_regen(self):
        for T, n in ((100.0, 4000.0), (-80.0, 3000.0)):
            P = T * n * 2 * PI / 60 / 1000
            L = M.synthetic_loss(T, n)
            self.assertAlmostEqual(M.p_dc(P, L), P + L, places=12)
            self.assertAlmostEqual(M.p_dc(P, L) - P, L, places=12)          # P_loss,mot+inv = P_DC - P_shaft
        self.assertGreater(M.p_dc(-10.0, 1.0), -10.0)                       # regeneration: the loss adds, less power returns

    def test_eta_el_both_directions(self):
        P = 100.0 * 4000 * 2 * PI / 60 / 1000
        L = M.synthetic_loss(100.0, 4000.0)
        self.assertAlmostEqual(M.eta_el(100.0, 4000.0, M.synthetic_loss), P / (P + L), places=12)
        Pr = -80.0 * 3000 * 2 * PI / 60 / 1000
        Lr = M.synthetic_loss(-80.0, 3000.0)
        self.assertAlmostEqual(M.eta_el(-80.0, 3000.0, M.synthetic_loss), (Pr + Lr) / Pr, places=12)
        self.assertIsNone(M.eta_el(0.0, 3000.0, M.synthetic_loss))

    def test_eta_unit_S17_6(self):
        self.assertAlmostEqual(M.eta_unit(40.0, 3.0, 2.0), 40.0 / 45.0, places=12)

    def test_constant_efficiency_cycle_exact(self):
        eta = 0.92
        # constant-efficiency map: motoring loss P(1/eta - 1), regeneration |P|(1 - eta) returned less
        def loss(T, n):
            P = T * n * 2 * PI / 60 / 1000
            return P * (1 / eta - 1) if P >= 0 else -P * (1 - eta) / eta * eta   # |P|(1 - eta)
        pts = [(100.0, 3000.0, 30.0), (50.0, 6000.0, 20.0), (-60.0, 4000.0, 10.0)]
        E = 0.0
        for T, n, t in pts:
            P = T * n * 2 * PI / 60 / 1000
            E += (P / eta if P >= 0 else P * eta) * t
        out = M.cycle_energy(pts, loss, 0.8)
        self.assertAlmostEqual(out["E_DC_Wh"], E / 3.6, places=9)
        self.assertAlmostEqual(out["Wh_per_km"], E / 3.6 / 0.8, places=9)

    def test_cycle_energy_closes_with_shaft_plus_loss(self):
        pts = [(100.0, 4000.0, 20.0), (-80.0, 3000.0, 10.0)]
        o = M.cycle_energy(pts, M.synthetic_loss, 1.0)
        Ll = sum(M.synthetic_loss(T, n) * t for T, n, t in pts) / 3.6
        self.assertAlmostEqual(o["E_DC_Wh"] - o["E_shaft_Wh"], Ll, places=9)

    def test_b9_map_not_held(self):
        self.assertIsNone(M.cal("CAL_S17_motor_loss_map"))


class Rating(unittest.TestCase):
    def test_overload_and_b9_value(self):
        self.assertEqual(M.cal("CAL_S17_overload"), 1.2)
        self.assertAlmostEqual(M.rating_torque(416.0), 499.2, places=9)                 # book VII-22.76: 499 N m
        self.assertAlmostEqual(M.rating_torque(416.0, 1.1), 457.6, places=9)

    def test_negative_bins_kept(self):
        sp = M.rating_spectrum([(2000.0, 300.0, 1000.0), (-1200.0, 500.0, 2000.0)], 9.04, 0.96)
        self.assertAlmostEqual(sp[0][0], 2000.0 / (9.04 * 0.96), places=9)
        self.assertAlmostEqual(sp[1][0], -1200.0 * 0.96 / 9.04, places=9)
        self.assertLess(sp[1][0], 0)
        self.assertAlmostEqual(sp[1][1], 500.0 * 9.04, places=9)
        self.assertEqual(sp[1][2], 2000.0)


class ParkLock(unittest.TestCase):
    def test_ratchet_speed_cell_empty(self):
        self.assertIsNone(M.cal("CAL_S17_ratchet_speed"))
        d = M.disconnect_parklock(2449.0, 0.30, 0.3247, 83 / 24, 416.0)
        self.assertIsNone(d["ratchet_speed_kmh"])
        self.assertFalse(d["ratchet_speed_set"])
        self.assertIsNone(d["pawl_stress"])
        self.assertIsNone(d["engagement_window"])

    def test_park_torque_hand(self):
        th = math.atan(0.30)
        Tw = 2449.0 * 9.81 * math.sin(th) * 0.3247
        p = M.park_torque(2449.0, 0.30, 0.3247, 83 / 24)
        self.assertAlmostEqual(p["T_wheel"], Tw, places=9)
        self.assertAlmostEqual(p["T_pawl"], Tw / (83 / 24), places=9)
        self.assertGreater(p["T_wheel"], M.park_torque(2449.0, 0.10, 0.3247, 83 / 24)["T_wheel"])    # 30 % holds more than FMVSS 10 %

    def test_fmvss_values(self):
        d = M.disconnect_parklock(2449.0, 0.30, 0.3247, 1.0, 416.0)
        self.assertEqual(d["rollback_limit_mm"], 150.0)
        self.assertAlmostEqual(d["fmvss_114"]["T_wheel"], 2449.0 * 9.81 * math.sin(math.atan(0.10)) * 0.3247, places=9)
        self.assertAlmostEqual(d["disconnect_carry_Nm"], 416.0 * 1.2, places=9)
        self.assertTrue(M.disconnect_parklock(2449.0, 0.3, 0.3247, 1.0, 416.0, ratchet_speed_kmh=4.0)["ratchet_speed_set"])


class DHT(unittest.TestCase):
    def test_four_equations_by_hand(self):
        k1, k2, kf, TI, TW, PW = 2.0, 3.0, 3.0, 150.0, 3000.0, 150.0
        T2 = 3000 / (3 * 3) - 3 * 150 / (2 * 3)                    # 333.333 - 75 = 258.333
        d = M.dht_planetary(k1, k2, kf, TI, TW, PW)
        self.assertAlmostEqual(T2, 258.3333333, places=6)
        self.assertAlmostEqual(d["T_MG2"], T2, places=9)
        self.assertAlmostEqual(d["P_MG2"], 3 * 3 * T2 * 150 / 3000, places=9)           # 116.25
        self.assertAlmostEqual(d["P_MG2"], 116.25, places=9)
        self.assertAlmostEqual(d["T_MG1"], 75.0, places=9)
        self.assertAlmostEqual(d["P_MG1"], (2 + 3 + 1) * 150 / ((3 + 1) * (2 + 1)), places=9)   # 75
        self.assertAlmostEqual(d["k_G2"], 2 * 3 / (3 + 1), places=9)

    def test_series_parallel(self):
        self.assertTrue(M.dht_series_parallel(80.0, 90.0, 5000.0, 0.33, 10.0)["generator_ok"])
        self.assertFalse(M.dht_series_parallel(80.0, 70.0, 5000.0, 0.33, 10.0)["generator_ok"])
        self.assertAlmostEqual(M.dht_series_parallel(80.0, 90.0, 5000.0, 0.33, 10.0)["T_traction_Nm"], 165.0)


class Marks(unittest.TestCase):
    def test_eta_m_export(self):
        self.assertEqual(M.eta_m(), 0.9)
        self.assertEqual(M.CALIBRATIONS["CAL_S17_eta_m"].default, 0.9)
        self.assertIn("CAL_S17_eta_m", [c.name for c in M.list_calibrations()])

    def test_deleted_and_unfilled_marks(self):
        self.assertNotIn("CAL_S17_T_design_NVH", M.CALIBRATIONS)                        # deleted by s182(m)
        self.assertIsNone(M.cal("CAL_S17_ratchet_speed"))
        self.assertEqual(M.SPEC_VERSION, "0.2.3")
        self.assertIn("CAL_S17_stage_split", M.CALIBRATIONS)
        self.assertEqual(len(M.CALIBRATIONS), 8)                                          # SPEC section 6 lists 8 marks

    def test_module_has_no_import_of_other_engines(self):
        src = open(os.path.join(SHEET, "s17_ev_reducer.py"), encoding="utf8").read()
        self.assertIsNone(re.search(r"^\s*(import|from)\s+s(0[1-9]|1[0-9]|2[0-7])_", src, re.M))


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
        sp = importlib.util.spec_from_file_location("s17_export_workbook_test", os.path.join(SHEET, "export_workbook.py"))
        cls.X = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(cls.X)
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S17.xlsx")
        wbk, cls.R = cls.X.build(cls.path)
        cls.layout = wbk.layout
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S17 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.wf = load_workbook(cls.path)

    def test_benchmark_tab_deviation_and_status_are_live_formulas(self):
        """Fable-2 236(e): deviation and status cells on Benchmark are formulas; the recalculated status equals the recorded one."""
        import importlib.util
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        sp = importlib.util.spec_from_file_location("s17_run_benchmark_test", os.path.join(SHEET, "run_benchmark.py"))
        RB = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(RB)
        es = [RB.b10(), RB.b9()]
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "S17b.xlsx")
        self.X.build(path, es)
        rp = recalc_with_libreoffice(path, os.path.join(tmp, "r"))
        self.assertIsNotNone(rp, "LibreOffice not available")
        wf, wv = load_workbook(path)["Benchmark"], load_workbook(rp, data_only=True)["Benchmark"]
        recs = [ck for e in es for ck in e["checks"]]
        nform = 0
        for k, ck in enumerate(recs):
            r = 4 + k
            if ck["status"] in ("NOT_RUN", "INFO"):
                continue
            self.assertTrue(str(wf.cell(row=r, column=7).value).startswith("="), ck["name"])
            self.assertEqual(wv.cell(row=r, column=7).value, ck["status"], ck["name"])
            if ck["deviation"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=5).value).startswith("="))
                self.assertAlmostEqual(wv.cell(row=r, column=5).value, ck["deviation"], delta=1e-4)
            nform += 1
        self.assertGreater(nform, 8)

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def agree(self, pairs, tol=1e-9):
        for n, v in pairs:
            got = self.nm(n)
            self.assertTrue(_close(got, v, tol), f"{n}: workbook {got} vs module {v}")

    def test_tab_set_matches_spec(self):
        self.assertEqual(set(self.wf.sheetnames), set(_spec_tabs()))
        self.assertEqual(len(self.wf.sheetnames), 13)
        self.assertEqual(len(self.wf.sheetnames), len(set(self.wf.sheetnames)))

    def test_no_imports_tab(self):
        self.assertNotIn("Imports", self.wf.sheetnames)                                 # S17 imports nothing; the Workbook line has no Imports tab

    def test_calculation_tabs_hold_formulas(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        for tab in ("Motor", "RatioWindow", "StageSplit", "HighSpeed", "TwoSpeed", "Efficiency", "Spectrum", "ParkLock", "DHT"):
            self.assertGreaterEqual(n(tab), 5, tab)
        self.assertEqual(n("Inputs"), 0)

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_ratio_window(self):
        R = self.R
        self.agree([("b9_imin", R["w9"]["i_min"]), ("b9_imax", R["w9"]["i_max"]), ("b9_itrac", R["w9"]["traction"]["i_trac"]),
                    ("b9_tover", R["w9"]["traction"]["ratio_force_over_limit"]), ("b9_Fw", R["pw9"]["F_wheel"]), ("b10_imin", R["w10"]["i_min"]),
                    ("b10_imax", R["w10"]["i_max"]), ("b10_imax14", R["w10_14k"])])
        self.assertTrue(self.nm("b9_in") and self.nm("b9_tflag") and self.nm("b9_pwok"))
        self.assertFalse(self.nm("b9_empty") or self.nm("b10_empty"))

    def test_motor_stage_highspeed(self):
        self.agree([("b9_nb", M.base_speed_rpm(202e3, 416.0)), ("b10_nb", M.base_speed_rpm(370e3, 610.0)), ("s_i", M.split_ratio((31, 81, 24, 83))),
                    ("h_vt", M.pitch_line_velocity(50.0, 15000.0)), ("h_ndm", 600000.0), ("h_seal", M.pitch_line_velocity(30.0, 15000.0)),
                    ("h_nc", M.planetary_carrier_speed(16000, 29, 121)), ("h_nrel", M.planetary_n_rel(16000, M.planetary_carrier_speed(16000, 29, 121)))])
        self.assertFalse(self.nm("h_vt_ok"))
        self.assertTrue(self.nm("h_ndm_ok") and self.nm("s_hunt"))

    def test_two_speed(self):
        t = self.R["teeth10"]
        nb = M.base_speed_rpm(370e3, 610.0)
        self.agree([("t_i2", t["i_2"]), ("t_i1", t["i_1"]), ("t_phi", t["phi"]), ("t_nup", M.upshift_motor_speed_rpm(t["phi"], nb)),
                    ("t_vup", M.motor_to_vehicle_kmh(M.upshift_motor_speed_rpm(t["phi"], nb), t["i_1"], 0.368)), ("t_h", 21.0)])
        self.assertTrue(self.nm("t_win_in") and self.nm("t_above"))

    def test_shift_line_matches_module(self):
        X = self.X
        t = self.R["teeth10"]
        c = lambda i, Tw, v: M.synthetic_loss(Tw / (i * X.ETA_GEAR_FIXTURE) if Tw >= 0 else Tw * X.ETA_GEAR_FIXTURE / i, v / 3.6 / 0.368 * 60 / (2 * PI) * i)
        s = M.shift_schedule(X.CYCLE, c, t["i_1"], t["i_2"], start=1, hyst_kmh=21.0, r_dyn_m=0.368, n_max_rpm=16000.0)
        ws, r0 = self.wb["TwoSpeed"], self.layout["cyc_first"]
        got = [ws[f"G{r0 + k}"].value for k in range(self.layout["cyc_n"])]
        self.assertEqual(got, s["gears"])
        self.assertEqual(self.nm("t_shifts"), s["shifts"])
        self.assertIn(2, got)
        self.assertIn(1, got)

    def test_efficiency_dc_link(self):
        T, n = 100.0, 4000.0
        P = T * n * 2 * PI / 60 / 1000
        L = M.synthetic_loss(T, n)
        self.agree([("e_P", P), ("e_L", L), ("e_Pdc", M.p_dc(P, L)), ("e_eta", M.eta_el(T, n, M.synthetic_loss)), ("e_unit", M.eta_unit(P, L, 1.5)),
                    ("eff_11", M.eta_el(50.0, 2000.0, M.synthetic_loss)), ("eff_34", M.eta_el(300.0, 12000.0, M.synthetic_loss))])
        self.assertAlmostEqual(self.nm("e_closure"), 0.0, places=9)
        co = M.cycle_energy(self.X.EFF_POINTS, M.synthetic_loss, 0.5)
        self.agree([("e_E", co["E_DC_Wh"]), ("e_whkm", co["Wh_per_km"])])
        self.assertTrue(str(self.nm("e_B9")).startswith("NOT_RUN"))

    def test_spectrum_and_rating(self):
        self.agree([("sp_Tdes", M.rating_torque(416.0))])
        ws, r0 = self.wb["Spectrum"], self.layout["sp_first"]
        sp = M.rating_spectrum(self.X.SPEC_BINS, 9.04, 0.96)
        for k, (Tm, nm_, c) in enumerate(sp):
            self.assertTrue(_close(ws[f"D{r0 + k}"].value, Tm), k)
            self.assertTrue(_close(ws[f"E{r0 + k}"].value, nm_), k)
        self.assertLess(ws[f"D{r0 + 3}"].value, 0)

    def test_parklock_empty_cell_and_values(self):
        p = M.disconnect_parklock(2449.0, 0.30, 2.040 / (2 * PI), 83 / 24, 416.0)
        self.agree([("pk_Tw", p["park"]["T_wheel"]), ("pk_Tp", p["park"]["T_pawl"]), ("pk_Tf", p["fmvss_114"]["T_wheel"]), ("pk_disc", p["disconnect_carry_Nm"])])
        self.assertIsNone(self.nm("ratchet_speed"))                                      # the visible empty cell
        self.assertEqual(self.nm("pk_rs"), "EMPTY")
        sh, ref = list(self.wf.defined_names["ratchet_speed"].destinations)[0]
        self.assertIsNone(self.wf[sh][ref.replace("$", "")].value)

    def test_dht(self):
        d = M.dht_planetary(2.0, 3.0, 3.0, 150.0, 3000.0, 150.0)
        self.agree([("d_T2", d["T_MG2"]), ("d_P2", d["P_MG2"]), ("d_T1", d["T_MG1"]), ("d_P1", d["P_MG1"]), ("d_kG2", d["k_G2"])])
        self.assertTrue(self.nm("d_gok"))

    def test_calibration_tab_lists_every_mark(self):
        names = [r[0] for r in self.wf["Calibrations"].iter_rows(min_row=2, values_only=True) if r[0]]
        self.assertEqual(set(names), set(M.CALIBRATIONS))


if __name__ == "__main__":
    unittest.main()
