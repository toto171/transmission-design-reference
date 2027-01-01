"""S11 acceptance tests (SPEC v0.4.0 §8; Fable §199, §200; round 10 §200; RULINGS round 7 §163, §178) and the LibreOffice agreement test.
Run from the sheet folder: python -m unittest discover -s tests -v
Expected values come from the specification and the cited sources. The agreement test fails, not skips, without LibreOffice."""
import importlib.util, json, math, os, re, sys, tempfile, unittest
SHEET = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s11_dry_clutch_dmf as M  # noqa: E402
import benchmark_cases as B  # noqa: E402

# L06-051 Fig. 3.26: all 15 digitised points except the origin (+-20 N), from benchmark_cases.FIG326
FIG = dict(B.FIG326[1:])
SP = (150.0, 100.0, 4.0, 2.7, 210000.0, 210.0 / 160.0 - 1.0)     # L06-051 Table 3.2, eq. 3.2


class Capacity(unittest.TestCase):
    def test_uniform_wear_radius(self):
        self.assertEqual(M.mean_radius(240.0, 160.0), 100.0)

    def test_uniform_pressure_excess(self):
        for ratio, pct in ((0.65, 1.5), (0.5, 3.7)):                       # SPEC §9
            ex = M.mean_radius(100.0, 100.0 * ratio, "pressure") / M.mean_radius(100.0, 100.0 * ratio) - 1
            self.assertAlmostEqual(100 * ex, pct, delta=0.05)

    def test_capacity_hand_values(self):
        r = M.capacity(200.0, 240.0, 160.0, 2, 5000.0, 4800.0, 4500.0, 0.30, 0.25, 0.27)
        self.assertAlmostEqual(r["T_c_new"], 300.0)                        # 2 x 0.30 x 5,000 N x 100 mm
        self.assertAlmostEqual(r["T_c_hot"], 240.0)
        self.assertAlmostEqual(r["T_c_worn"], 243.0)
        self.assertAlmostEqual(r["S_T_new"], 1.5)
        self.assertTrue(r["S_T_new_in_band"])
        self.assertAlmostEqual(r["p_f"], 5000.0 / (math.pi * (240 ** 2 - 160 ** 2) / 4))

    def test_s_t_band_is_the_ruled_one(self):
        self.assertEqual(M.HELD["S_T_band"], (1.5, 2.5))                   # §163(d), §178(b), L06-096 p. 98
        self.assertFalse(M.capacity(200.0, 240.0, 160.0, 2, 4600.0, 4600.0, 4600.0, 0.30, 0.25, 0.27)["S_T_new_in_band"])   # S_T 1.38

    def test_l09073_example_1(self):
        p = B.L09073
        r = M.uniform_wear_design(550.0, 0.25, 0.5, 125.0)
        self.assertAlmostEqual(r["r_i"], 87.08, delta=0.01)
        self.assertAlmostEqual(r["F_a"] / 10390.28, 1, delta=0.01)
        self.assertAlmostEqual(M.torque(2, 0.25, 10390.28, M.mean_radius(250.0, 174.16)) / 550.0, 1, delta=0.01)
        self.assertEqual(p["T"], 550.0)

    def test_l06012_clamp_load(self):
        r = M.mean_radius(280.0, 170.0, "pressure")
        self.assertAlmostEqual(r, 114.7407, places=3)
        self.assertAlmostEqual(320e3 / (2 * 0.27 * r) / 9.81 / 526.0, 1, delta=0.01)

    def test_twin_plate_trade_off(self):                                   # SPEC §9
        t = M.twin_tradeoff(400.0, 0.3, 100.0, 25000.0, 1.0)
        self.assertAlmostEqual(t["twin"]["p_f"] / t["single"]["p_f"], 0.5)
        self.assertAlmostEqual(t["twin"]["J_disc"] / t["single"]["J_disc"], 2.0)
        self.assertAlmostEqual(t["twin"]["T_drag"] / t["single"]["T_drag"], 2.0)


class Spring(unittest.TestCase):
    def test_K_on_L06012(self):                                            # §163(e): the Almen-Laszlo check as ruled
        self.assertAlmostEqual(M.k_al(1.2208, 1.0)["K_AL"] / 0.3133, 1, delta=0.05)

    def test_s112_as_printed_in_v040(self):                                 # Fable §199(a): no leading t
        d = 1.5
        K = (1 / math.pi) * ((d - 1) / d) ** 2 / ((d + 1) / (d - 1) - 2 / math.log(d))
        h, h0, t, E, nu = 1.0, 4.0, 2.7, 210000.0, SP[5]
        printed = 4 * E * h / ((1 - nu ** 2) * K * 150.0 ** 2) * ((h0 - h) * (h0 - h / 2) * t + t ** 3)
        self.assertAlmostEqual(M.almen_laszlo(h, *SP), printed, places=6)
        self.assertFalse(hasattr(M, "almen_laszlo_source_form"))

    def test_published_curve_within_5_percent(self):                       # SPEC §8, L06-051 Table 3.2 / Fig. 3.26
        self.assertEqual(len(FIG), 15)
        for h, F in FIG.items():
            self.assertAlmostEqual(M.almen_laszlo(h, *SP) / F, 1, delta=0.05, msg=h)

    def test_published_curve_within_1_percent(self):                       # §8: 'fits the 15 digitised points within 0.8 %'
        for h, F in FIG.items():
            self.assertAlmostEqual(M.almen_laszlo(h, *SP) / F, 1, delta=0.01, msg=h)

    def test_case_without_table_uses_s112(self):                           # no spring_table: S11.2 without the leading t
        c = dict(B.REF, spring_table=None)
        sp = M.run(c)["spring"]
        self.assertAlmostEqual(sp["F_n_new"], M.almen_laszlo(4.9, *SP))
        self.assertAlmostEqual(sp["F_n_new"] / 6170.0, 1, delta=0.01)          # Fig. 3.26 at 4.9 mm
        self.assertAlmostEqual(sp["F_n_worn"] / 6200.0, 1, delta=0.01)         # Fig. 3.26 at 2.75 mm

    def test_preload_plateau(self):                                        # L06-051 p. 18: 6.2 kN at the plateau
        for h in (2.75, 4.9):
            self.assertAlmostEqual(M.curve_value(B.FIG326, h) / 6200.0, 1, delta=0.01)

    def test_table_interpolation(self):
        self.assertAlmostEqual(M.curve_value([(0.0, 0.0), (2.0, 100.0), (4.0, 300.0)], 3.0), 200.0)

    def test_sac_holds_the_clamp_load(self):
        F = lambda h: 1000.0 * h
        self.assertEqual(M.spring_points(F, 5.0, 2.0, True)["F_n_worn"], 5000.0)
        self.assertEqual(M.spring_points(F, 5.0, 2.0, False)["F_n_worn"], 3000.0)

    def test_release_curve_lever(self):
        r = M.release_curve(lambda h: 1000.0, 3.0, 4.0, [0.0, 4.0], cushion=0.1)
        self.assertEqual(r[0]["F_release"], 250.0)
        self.assertEqual(r[1]["h"], 4.0)
        self.assertAlmostEqual(r[0]["F_release_hi"], 275.0)
        self.assertAlmostEqual(r[0]["F_release_lo"], 225.0)


class Pedal(unittest.TestCase):
    def test_force_scales_inversely_with_ratio_product(self):
        a = M.pedal_effort(1200.0, 6.0, 1.0, 2.0, 0.8)
        self.assertAlmostEqual(a, 1200.0 / 9.6)
        self.assertAlmostEqual(M.pedal_effort(1200.0, 6.0, 1.0, 4.0, 0.8) / a, 0.5)

    def test_assist_subtracts(self):
        self.assertAlmostEqual(M.pedal_effort(960.0, 10.0, 1.0, 1.0, 0.8, 20.0), 100.0)

    def test_travel_with_ruled_compliance(self):                           # §163(c), §178(b)
        self.assertAlmostEqual(M.pedal_travel(5.0, 6.0, 1.0, 3.0, compliance=0.30), 100.0 / 0.70)
        self.assertAlmostEqual(M.pedal_travel(5.0, 6.0, 1.0, 3.0, compliance=0.55), 100.0 / 0.45)


class Launch(unittest.TestCase):
    def test_energy_integration_vs_closed_form(self):                      # SPEC §7, §8: within 1 %
        T, TL, J, n = 250.0, 60.0, 2.0, 2000.0
        w = n * 2 * math.pi / 60
        ts = J * w / (T - TL)
        r = M.launch_energy(T, TL, J, n, 0.0)
        self.assertAlmostEqual(r["t_slip"] / ts, 1, delta=0.01)
        self.assertAlmostEqual(r["E"] / (0.5 * T * w * ts), 1, delta=0.01)

    def test_load_enters_through_t_slip_only(self):                        # ERRATA 2026-11-01
        for TL in (0.0, 100.0):
            T, J, w = 200.0, 1.5, 200.0
            r = M.launch_energy(T, TL, J, w * 60 / (2 * math.pi), 0.0)
            self.assertAlmostEqual(r["E"] / (0.5 * T * w * J * w / (T - TL)), 1, delta=0.01)

    def test_ramp_integration_vs_piecewise_form(self):                     # §163(a)
        for T, TL in ((222.0, 175.0), (140.0, 6.0)):
            a = M.launch_energy(T, TL, 3.0, 2000.0, 0.3)
            b = M.launch_energy_closed(T, TL, 3.0, 2000.0, 0.3)
            self.assertAlmostEqual(a["E"] / b["E"], 1, delta=0.01)
            self.assertAlmostEqual(a["t_slip"] / b["t_slip"], 1, delta=0.01)

    def test_book_hill_start(self):
        b, p = B.BOOK_HILL, B.BOOK_HILL["printed"]
        q = M.launch_torques(2400.0, 1.1, 0.5, 0.3398, 2.66, 3.73, 0.95, 20.0, 0.010)
        self.assertAlmostEqual(q["T_load"], 174.8, delta=0.1)
        self.assertAlmostEqual(q["T_c_launch"], 222.4, delta=0.1)
        self.assertAlmostEqual(q["J_ref"], 3.26, delta=0.01)
        r = M.launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], 2000.0, 0.0)
        self.assertAlmostEqual(r["t_slip"], 14.3, delta=0.05)
        self.assertAlmostEqual(r["E"] / 334e3, 1, delta=0.002)
        self.assertAlmostEqual(0.5 * r["E"] / (2.5 * 480.0), 139.0, delta=0.5)
        self.assertEqual(p["dT"], 139.0)

    def test_no_lock_up_is_an_error(self):
        with self.assertRaises(ValueError):
            M.launch_energy(100.0, 100.0, 1.0, 2000.0)

    def test_plate_model(self):
        T = M.plate_temperature([1000.0] * 101, 2.5, 480.0, 0.0, 20.0, split=0.5)
        self.assertAlmostEqual(T[-1], 20.0 + 0.5 * 1000.0 * 1.0 / (2.5 * 480.0))        # adiabatic, 1 s
        C = M.plate_temperature([0.0] * 2, 2.5, 480.0, 0.08, 20.0, T_0=120.0, h_conv=40.0)
        self.assertAlmostEqual(C[1], 120.0 - 0.01 * 40.0 * 0.08 * 100.0 / (2.5 * 480.0))

    def test_repeated_launches_stack_below_adiabatic(self):
        P = [5000.0] * 200 + [0.0]
        r = M.repeated_launches(P, 2.5, 480.0, 0.08, 27.0, 5, 60.0)
        one = 0.5 * 5000.0 * 2.0 / (2.5 * 480.0)
        self.assertEqual(r["period"], 12.0)
        self.assertTrue(all(b > a for a, b in zip(r["peaks"], r["peaks"][1:])))
        self.assertLess(r["T_peak"], 27.0 + 5 * one)
        self.assertGreater(r["T_peak"], 27.0 + 3 * one)

    def test_flash_rise_as_S12_4(self):                                     # Fable §200(e)
        E, ts, nf, Af, cp = 10000.0, 1.0, 2, 1.0e4, 480.0
        q = E / (nf * Af * 1e-6 * ts)
        r = M.flash_rise(E, ts, nf, Af, cp)
        self.assertAlmostEqual(r["q"], 5.0e5)
        self.assertAlmostEqual(r["dT_flash"], 2 * q * math.sqrt(ts / (math.pi * 54.0 * 7200.0 * cp)))     # L06-013 p. 96

    def test_surface_temperature_gates(self):
        L = M.run(B.REF)["launch"]
        for k in ("level", "hill", "abuse"):
            q = L[k]
            self.assertAlmostEqual(q["T_surface"], q["T_peak"] + q["dT_flash"])
            self.assertGreater(q["dT_flash"], 0.0)
            self.assertEqual(q["T_ok"], q["T_surface"] <= 300.0)
            self.assertEqual(q["fade"], q["T_surface"] > 250.0)
        self.assertAlmostEqual(L["repeated"]["T_surface"], L["repeated"]["T_peak"] + L["level"]["dT_flash"])

    def test_flash_share_equal_per_face(self):                              # SPEC v0.4.1 254(b)
        for nf in (2, 4):
            r = M.flash_rise(1.0e5, 10.0, nf, 20000.0, 480.0)
            self.assertAlmostEqual(r["q"] * nf * 20000.0e-6 * 10.0, 1.0e5)
        self.assertAlmostEqual(M.flash_rise(1.0e5, 10.0, 4, 20000.0, 480.0)["q"] * 2, M.flash_rise(1.0e5, 10.0, 2, 20000.0, 480.0)["q"])

    def test_area_and_ambient(self):                                        # Fable §200(d)
        L = M.run(B.REF)["launch"]
        self.assertAlmostEqual(L["A_cool"], 3 * math.pi * (250.0 ** 2 - 174.16 ** 2) / 4 * 1e-6)   # 2 pressure-plate faces + flywheel face (SPEC v0.4.1 254(a))
        self.assertEqual(B.REF["T_amb"], 25.0)
        self.assertEqual(L["level"]["trace"]["T_pl"][0], 25.0)

    def test_cases_use_the_spec_conditions(self):
        r = M.run(B.REF)["launch"]
        self.assertEqual(r["hill"]["grade_pct"], 20.0)
        self.assertEqual(r["hill"]["n_launch"], 2000.0)
        self.assertEqual(r["abuse"]["n_launch"], B.REF["n_max"])
        self.assertGreater(r["abuse"]["E_launch"], r["level"]["E_launch"])


class ScreenAndDisc(unittest.TestCase):
    def test_judder_rule_and_info(self):                                   # §178(b)
        self.assertEqual(M.judder_screen(0.001, 300.0, 5.0, 100.0, 10.0)["status"], "PASS")
        j = M.judder_screen(-0.002, 300.0, 5.0, 100.0, 10.0)
        self.assertEqual(j["status"], "INFO")
        self.assertFalse(j["rule_ok"])
        self.assertEqual(M.judder_screen(-0.01, 300.0, 5.0, 100.0, 10.0)["status"], "FAIL")
        self.assertAlmostEqual(j["dT_dx"], 60.0)
        self.assertAlmostEqual(j["dT_dt"], 600.0)

    def test_gradient_mark_reads_L06096(self):                             # p. 36: 500 Nm over the travel gives 1 Nm per 0.01 mm
        self.assertAlmostEqual(500.0 / M.cal("CAL_S11_engage_travel") * 0.01, 1.0)

    def test_pedal_speed_default(self):                                     # Fable §200(c): 100 mm/s
        r = M.run(B.REF)
        self.assertNotIn("v_pedal", B.REF)
        prod = B.REF["i_pedal"] * B.REF["i_hyd"] * B.REF["i_fork"]
        self.assertAlmostEqual(r["judder"]["dT_dt"], r["capacity"]["T_c_new"] / 5.0 * 100.0 / prod)

    def test_disc_inertia(self):
        d = M.disc_inertia(1.0, 100.0, 2)
        self.assertAlmostEqual(d["J_disc"], 0.7 * 1.0 * 0.1 ** 2)          # §163(b)
        self.assertEqual(d["T_drag_released"], 1.0)


class DMF(unittest.TestCase):
    def setUp(self):
        self.r = M.dmf(0.1, 0.05, 500.0, 1000.0, 20.0, 20.0, 700.0, 4, 300.0)

    def test_frequency_and_failed_placement(self):                         # SPEC §8
        self.assertAlmostEqual(self.r["f_res"], 19.5, delta=0.05)
        self.assertAlmostEqual(self.r["f_exc"], 23.3, delta=0.05)
        self.assertAlmostEqual(self.r["f_limit"], 16.5, delta=0.05)
        self.assertFalse(self.r["placement_ok"])

    def test_stiffness_limit(self):                                        # SPEC step 7
        self.assertAlmostEqual(self.r["k_1_max"], 358.0, delta=0.5)
        self.assertAlmostEqual(math.radians(self.r["k_1_max"]), 6.25, delta=0.01)
        self.assertTrue(M.dmf(0.1, 0.05, 350.0, 1000.0, 20.0, 20.0, 700.0, 4, 300.0)["placement_ok"])

    def test_transmissibility(self):
        self.assertAlmostEqual(self.r["T_r_idle_undamped"], 2.3, delta=0.05)    # Book ch10
        self.assertAlmostEqual(self.r["T_r_idle"], 2.1, delta=0.05)
        for z in (0.0, 0.1, 0.3):
            self.assertAlmostEqual(M.transmissibility(math.sqrt(2) * 10.0, 10.0, z), 1.0)   # isolation starts at sqrt 2
        self.assertAlmostEqual(self.r["T_r_res"], math.sqrt(1.04) / 0.2)

    def test_bourgois_neutral_mode(self):                                  # Book ch10 from L06-008 Table 3.5
        self.assertAlmostEqual(M.f_res(20000.0, 1.8, 0.6), 33.55, delta=0.01)

    def test_end_stop_rule(self):                                          # §178(b)
        self.assertAlmostEqual(M.dmf(0.1, 0.05, 300.0, 1000.0, 30.0, 30.0, 700.0, 4, 400.0, limiter=True)["T_end_req"], 520.0)
        self.assertAlmostEqual(M.dmf(0.1, 0.05, 300.0, 1000.0, 30.0, 30.0, 700.0, 4, 400.0, limiter=False)["T_end_req"], 720.0)

    def test_impact_factor_equals_the_S02_mark(self):
        p = [os.path.join(SHEET, "..", "S02_duty-cycle-and-load-spectrum", "s02_duty_cycle_load_spectrum.py")][0]
        sp = importlib.util.spec_from_file_location("s02_for_s11", p)
        m = importlib.util.module_from_spec(sp)
        sys.modules["s02_for_s11"] = m
        sp.loader.exec_module(m)
        self.assertEqual(m.CALIBRATIONS["CAL_S02_impact_factor"].default["manual"], M.HELD["impact_factor_manual"])

    def test_crossing_speed(self):
        self.assertAlmostEqual(self.r["n_res"], 60 * self.r["f_res"] / 2)

    def test_two_stage_torque_and_stage_rate(self):                        # round 10 §200(h): the stage rate, not the secant
        t = math.radians(30.0)
        r = M.dmf(0.1, 0.05, 300.0, 1000.0, 30.0, 30.0, 700.0, 4, 300.0)     # 300 Nm > k_1 theta_1 = 157 Nm: stage 2
        self.assertAlmostEqual(r["T_end"], 1300.0 * t)
        self.assertEqual(r["k_eff"], 1000.0)
        self.assertEqual(M.dmf(0.1, 0.05, 300.0, 1000.0, 30.0, 30.0, 700.0, 4, 150.0)["k_eff"], 300.0)
        self.assertEqual(M.stage_rate(300.0 * t, 300.0, 1000.0, 30.0), 300.0)          # at the breakpoint, stage 1

    def test_window_from_zero(self):                                        # round 10 §200(h)
        self.assertEqual(self.r["n_window_lo"], 0.0)
        self.assertAlmostEqual(self.r["n_window_hi"], math.sqrt(2) * 60 * self.r["f_res"] / 2)
        for k in (200.0, 350.0, 358.0, 500.0):
            r = M.dmf(0.1, 0.05, k, 1000.0, 20.0, 20.0, 700.0, 4, 300.0)
            self.assertEqual(r["window_below_idle"], r["placement_ok"], k)

    def test_in_gear_and_hand_off(self):
        r = M.dmf(0.1, 0.05, 300.0, 1000.0, 30.0, 30.0, 700.0, 4, 300.0, J_driveline=0.15)
        self.assertAlmostEqual(r["f_res_2"], M.f_res(1000.0, 0.1, 0.2))
        self.assertAlmostEqual(r["f_res_eff"], M.f_res(1000.0, 0.1, 0.2))
        self.assertAlmostEqual(r["f_res"], M.f_res(300.0, 0.1, 0.05))          # placement: neutral, stage 1
        self.assertEqual(r["to_S21"], {"k_1": 300.0, "k_2": 1000.0, "J_1": 0.1, "J_2": 0.05, "f_res_2": r["f_res_2"]})
        self.assertIn("to_S21", M.run(B.REF))


class AMT(unittest.TestCase):
    def test_force_speed_power(self):                                      # §163(f)
        c = [{"x": 0.0, "F_release": 1000.0, "F_release_hi": 1000.0}, {"x": 8.0, "F_release": 1200.0, "F_release_hi": 1200.0}]
        a = M.amt_actuator(c, 0.2)
        self.assertEqual(a["F_act"], 1200.0)
        self.assertAlmostEqual(a["v_act"], 40.0)
        self.assertAlmostEqual(a["P_act"], 48.0)
        self.assertAlmostEqual(a["W_act"], 8.8)

    def test_clutch_characteristic(self):
        self.assertEqual(M.clutch_characteristic(500.0, 0.0), 500.0)
        self.assertEqual(M.clutch_characteristic(500.0, 2.5), 250.0)
        self.assertEqual(M.clutch_characteristic(500.0, 6.0), 0.0)


class Marks(unittest.TestCase):
    def test_defaults(self):
        mu = M.cal("CAL_S11_mu")
        self.assertEqual((mu["organic_nom"], mu["organic_hot"], mu["organic_worn"]), (0.30, 0.25, 0.27))
        self.assertNotIn("sintered", mu)                                   # one place for the sintered value
        for n, v in (("CAL_S11_mu_sintered", 0.40), ("CAL_S11_pedal_speed", 100.0), ("CAL_S11_S_T_worn_min", 1.1), ("CAL_S11_T_fade", 250.0),
                     ("CAL_S11_cushion", 0.0), ("CAL_S11_engage_travel", 5.0)):                      # SPEC §6 v0.4.0
            self.assertEqual(M.cal(n), v, n)
        self.assertEqual(M.cal("CAL_S11_plate_props"), {"k": 54.0, "rho": 7200.0})                  # L06-013 p. 96
        for n, v in (("CAL_S11_energy_split", 0.5), ("CAL_S11_h_conv", 40.0), ("CAL_S11_T_drag_rel", 1.0), ("CAL_S11_zeta_DMF", 0.1), ("CAL_S11_ramp_time", 0.3),
                     ("CAL_S11_Jdisc_factor", 0.7), ("CAL_S11_free_play", 10.0), ("CAL_S11_F_assist", 0.0)):
            self.assertEqual(M.cal(n), v, n)
        self.assertEqual(M.cal("CAL_S11_T_limit"), {"organic": 300.0, "sintered": 600.0})
        self.assertEqual(M.cal("CAL_S11_pedal_compliance"), {"cold": 0.30, "warm": 0.55})     # §178(b), not 10 %
        self.assertEqual(M.cal("CAL_S11_pf_max"), {"lo": 0.20, "hi": 0.35})

    def test_list(self):
        self.assertEqual({c.name for c in M.list_calibrations()}, set(M.CALIBRATIONS))


class Schema(unittest.TestCase):
    def setUp(self):
        self.s = json.load(open(os.path.join(SHEET, "schema.json"), encoding="utf8"))

    def test_shape(self):
        self.assertEqual(self.s["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(self.s["version"], M.VERSION)
        for k, p in self.s["properties"]["outputs"]["properties"].items():
            self.assertIn("x-source", p, k)
            self.assertIn("x-confidence", p, k)

    def test_inputs_cover_the_reference_case(self):
        props = self.s["properties"]["inputs"]["properties"]
        for k in B.REF:
            self.assertIn(k, props)

    def test_ruled_names(self):                                            # RULINGS round 7 §159(b), §166
        s = json.dumps(self.s, ensure_ascii=False)
        for name in ("T_r", "η_rel", "m_pf", "T_pl", "δ_k", "D_f,o", "D_f,i"):
            self.assertIn(f'"{name}"', s, name)


class Benchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import run_benchmark as R
        cls.es = R.cases()

    def test_status_by_row(self):
        st = {e["application"]: e["status"] for e in self.es}
        nr = [k for k, v in st.items() if v == "NOT_RUN"]
        self.assertEqual(len(nr), 6)
        self.assertEqual([k for k, v in st.items() if v == "FAIL"], [])
        self.assertEqual(sum(v == "PASS" for v in st.values()), 7)
        fig = [e for e in self.es if "Fig. 3.26" in e["application"]][0]
        self.assertEqual(len(fig["checks"]), 15)
        self.assertEqual(fig["status"], "PASS")

    def test_rows_unique(self):
        k = [(e["benchmark"], e["application"]) for e in self.es]
        self.assertEqual(len(k), len(set(k)))


class WorkbookAgreement(unittest.TestCase):
    """Module against the workbook after a LibreOffice recalculation. This must fail, not skip, without LibreOffice."""
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X, cls.recalc, cls.load = X, staticmethod(recalc_with_libreoffice), staticmethod(load_workbook)
        cls.tmp = tempfile.mkdtemp()
        cls.src = os.path.join(cls.tmp, "S11.xlsx")
        _, cls.pairs = X.build(cls.src)
        out = recalc_with_libreoffice(cls.src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run and S11 is not built")
        cls.wb = load_workbook(out, data_only=True)
        cls.wf = load_workbook(cls.src)

    def test_tab_list_matches_spec(self):
        spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
        line = re.search(r"Workbook: (.+)", spec).group(1)
        self.assertEqual(set(self.wf.sheetnames) - {"Imports"}, set(re.findall(r"`([^`]+)`", line)))         # SPEC_CONVENTIONS: sets

    def test_saved_workbook_has_the_tabs(self):
        w = self.load(self.X.XLSX)
        self.assertEqual(set(w.sheetnames), set(self.wf.sheetnames))

    def test_charts(self):
        for tab in ("Spring_Release", "Launch_Thermal", "DMF"):
            self.assertGreaterEqual(len(self.wf[tab]._charts), 1, tab)

    def test_calculation_tabs_hold_formulas(self):
        count = lambda t: sum(1 for row in self.wf[t].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        for tab, n in (("Capacity", 30), ("Spring_Release", 100), ("Pedal", 40), ("Launch_Thermal", 10000), ("DMF", 150), ("AMT", 40), ("Benchmark", 20)):
            self.assertGreater(count(tab), n, tab)
        self.assertEqual(count("Inputs"), 0)

    def test_no_error_cells(self):
        for ws in self.wb:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")), f"{ws.title} {c.coordinate}: {c.value}")

    def test_every_pair_agrees(self):
        self.assertGreater(len(self.pairs), 9000)
        for tab, cell, mv in self.pairs:
            v = self.wb[tab][cell].value
            self.assertIsNotNone(v, f"{tab} {cell}")
            self.assertLessEqual(abs(v - mv), 1e-9 * max(1.0, abs(mv)), f"{tab} {cell}: {v} against {mv}")

    def test_formulas_are_live(self):
        """Change inputs in the workbook alone: a real recalculation must follow them and match a module rerun."""
        wf = self.load(self.src)
        names = wf.defined_names
        cell = lambda n: names[n].attr_text.split("!")[1].replace("$", "")
        wf["Inputs"][cell("in_T_e_max")] = 2 * B.REF["T_e_max"]
        wf["Inputs"][cell("in_n_hill")] = 2500.0
        p = os.path.join(self.tmp, "S11_changed.xlsx")
        wf.save(p)
        out = self.recalc(p, os.path.join(self.tmp, "out2"))
        self.assertIsNotNone(out, "LibreOffice not available")
        w = self.load(out, data_only=True)
        c = dict(B.REF, T_e_max=2 * B.REF["T_e_max"], n_hill=2500.0)
        r = M.run(c)
        tab = {(t, k): v for t, k, v in self.pairs}
        base = M.run(B.REF)
        found = [k for (t, k), v in tab.items() if t == "Capacity" and v == base["capacity"]["S_T_new"]]
        self.assertEqual(len(found), 1)
        self.assertAlmostEqual(w["Capacity"][found[0]].value, r["capacity"]["S_T_new"], places=9)
        self.assertAlmostEqual(w["Launch_Thermal"]["C5"].value, 2500.0)
        self.assertAlmostEqual(w["Launch_Thermal"]["C10"].value / r["launch"]["hill"]["T_c_launch"], 1, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
