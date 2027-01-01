"""S08 acceptance tests (SPEC v0.1.3 §7/§8, RULINGS round 7 §162, round 8 §187/§188, Fable 188(d), round 9 §196/§198). Run from the sheet folder:
python -m unittest discover -s tests -v

Expected values come from the SPEC, the cited sources (L09-032 Table 4.2.1, L09-034, L07-097) and closed forms written out
here, never from the module's own output. The one exception is TestWorkbookAgreement, which compares the module with the
LibreOffice-recalculated workbook by definition. Lines with no held data are skipped with a reason starting 'NOT_RUN:'.
The agreement test fails (does not skip) when LibreOffice is not available: a skipped agreement test is not a pass.
"""
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s08_final_drive_differential as M  # noqa: E402

# L09-032 p. 54 Table 4.2.1, FZG hypoid test set G31.75
G = {"z1": 9, "z2": 34, "a": 31.75, "m_mn": 3.988, "beta_m1": 44.932, "beta_m2": 20.975, "delta1": 24.822, "delta2": 63.155,
     "R_m1": 60.387, "R_m2": 81.381, "b1": 31.132, "b2": 26.0}


def rel(a, b):
    return a / b - 1.0


class TestPitchCones(unittest.TestCase):
    """§8: with δ_2 given, δ_1, β_m2, R_m1, R_m2 reproduce L09-032 Table 4.2.1."""

    @classmethod
    def setUpClass(cls):
        t = G
        cls.chk = M.hypoid_geometry(t["z1"], t["z2"], t["a"], t["beta_m1"], t["delta2"], m_mn=t["m_mn"], beta_m2=t["beta_m2"], b2=t["b2"])
        cls.des = M.hypoid_geometry(t["z1"], t["z2"], t["a"], t["beta_m1"], t["delta2"], m_mn=t["m_mn"], b2=t["b2"], b1=t["b1"])

    def test_check_mode_at_printed_angles(self):
        self.assertLessEqual(abs(rel(self.chk["delta1"], G["delta1"])), 0.001)
        self.assertLessEqual(abs(rel(self.chk["R_m1"], G["R_m1"])), 0.001)
        self.assertLessEqual(abs(rel(self.chk["R_m2"], G["R_m2"])), 0.001)
        # r_1 is a small difference of large terms: 1 % in a moves r_1 by 7 %, so the offset is held to 2 %
        self.assertLessEqual(abs(rel(self.chk["a_implied"], G["a"])), 0.02)

    def test_design_mode_solves_beta_m2(self):
        self.assertLessEqual(abs(rel(self.des["beta_m2"], G["beta_m2"])), 0.02)
        self.assertLessEqual(abs(rel(self.des["delta1"], G["delta1"])), 0.005)
        self.assertLessEqual(abs(rel(self.des["R_m1"], G["R_m1"])), 0.005)
        self.assertLessEqual(abs(rel(self.des["R_m2"], G["R_m2"])), 0.005)

    def test_delta2_is_an_input_not_recomputed(self):
        self.assertEqual(self.des["delta2"], G["delta2"])


class TestZeroOffset(unittest.TestCase):
    """§8: zero-offset start tan δ_2 = u gives δ_1 = 90° − δ_2 and β_m2 = β_m1."""

    def test_start_value(self):
        d2 = M.delta2_start(9, 34)
        self.assertAlmostEqual(math.tan(math.radians(d2)), 34 / 9, places=12)

    def test_spiral_bevel_branch(self):
        d2 = M.delta2_start(9, 34)
        g = M.hypoid_geometry(9, 34, 0.0, 35.0, d2, m_mn=4.0)
        self.assertAlmostEqual(g["delta1"], 90.0 - d2, places=9)
        self.assertAlmostEqual(g["beta_m2"], 35.0, places=12)
        self.assertAlmostEqual(g["delta2"], d2, places=9)


class TestForces(unittest.TestCase):
    """§8: spiral-bevel textbook limit; force equilibrium between pinion and gear including the offset moment."""

    def test_spiral_bevel_textbook_formulas(self):
        z1, z2, beta, an, T1 = 13, 40, 35.0, 20.0, 500.0
        geo = M.hypoid_geometry(z1, z2, 0.0, beta, M.delta2_start(z1, z2), m_mn=4.0)
        d1, b, a = math.radians(geo["delta1"]), math.radians(beta), math.radians(an)
        dm1 = 4.0 * z1 / math.cos(b)                      # d_m = m_mn z / cos β_m (equal normal pitch)
        Ft = 2000 * T1 / dm1
        for flank, s in (("concave", 1), ("convex", -1)):
            f = M.hypoid_forces(T1, geo, an, flank)
            self.assertAlmostEqual(f["F_t1"], Ft, places=6)
            self.assertAlmostEqual(f["F_a1"], Ft / math.cos(b) * (math.tan(a) * math.sin(d1) + s * math.sin(b) * math.cos(d1)), places=6)
            self.assertAlmostEqual(f["F_r1"], Ft / math.cos(b) * (math.tan(a) * math.cos(d1) - s * math.sin(b) * math.sin(d1)), places=6)
            # Σ = 90°: pinion axial = gear radial, pinion radial = gear axial (textbook)
            self.assertAlmostEqual(f["F_a2"], f["F_r1"], places=6)
            self.assertAlmostEqual(f["F_r2"], f["F_a1"], places=6)
            self.assertAlmostEqual(f["F_t2"], Ft, places=6)

    def test_pinion_axial_flips_between_drive_and_coast(self):
        geo = M.hypoid_geometry(13, 40, 0.0, 35.0, M.delta2_start(13, 40), m_mn=4.0)
        fd, fc = M.hypoid_forces(500.0, geo, 20.0, "concave"), M.hypoid_forces(500.0, geo, 20.0, "convex")
        self.assertGreater(fd["F_a1"], 0)
        self.assertTrue(fd["pinion_out_of_mesh"])
        self.assertLess(fc["F_a1"], fd["F_a1"])

    def test_moment_equilibrium_with_offset(self):
        geo = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"], b2=G["b2"])
        f = M.hypoid_forces(400.0, geo, 20.0)
        self.assertAlmostEqual(f["T2_over_T1"], G["z2"] / G["z1"], places=9)         # frictionless: T_2/T_1 = z_2/z_1
        self.assertAlmostEqual(f["F_t2"] * geo["d_m2"] / 2000.0, 400.0 * G["z2"] / G["z1"], places=6)

    def test_3d_force_vector_closes_the_moments(self):
        geo = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"], b2=G["b2"])
        for o in M.force_vector_check(geo, 400.0, 20.0)["orientations"]:
            self.assertAlmostEqual(o["T2_over_T1"], G["z2"] / G["z1"], places=9)
            self.assertAlmostEqual(o["angle_trace_g1_deg"], G["beta_m1"], places=6)


class TestForceVectorMagnitudes(unittest.TestCase):
    """BACKLOG 206(d): F_a1, F_r1 of force_vector_check agree in magnitude with S08.2 (hypoid_forces) to 0.1 N for the two flanks."""

    def test_pinion_axial_and_radial_match_S08_2(self):
        geo = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"], b2=G["b2"])
        vec = M.force_vector_check(geo, 400.0, 20.0)["orientations"]
        s82 = [M.hypoid_forces(400.0, geo, 20.0, fl) for fl in ("concave", "convex")]
        pairs = sorted((abs(f["F_a1"]), abs(f["F_r1"])) for f in s82)
        got = sorted((o["F_a1"], o["F_r1"]) for o in vec)
        for (a1, r1), (a2, r2) in zip(pairs, got):
            self.assertAlmostEqual(a1, a2, delta=0.1)
            self.assertAlmostEqual(r1, r2, delta=0.1)


class TestDifferential(unittest.TestCase):
    """§8: open differential, side-gear torques equal, pin force consistent with T_case; §162(d)."""

    def setUp(self):
        self.T, self.n, self.r, self.d, self.span = 4000.0, 2, 40.0, 20.0, 12.0
        self.Do, self.Di, self.al, self.dp = 55.0, 33.0, 22.5, 31.4
        self.o = M.differential_open(self.T, self.n, self.r, self.d, self.al, self.dp, self.span, self.Do, self.Di, 700.0)

    def test_side_gear_torques_and_pin_force(self):
        self.assertEqual(self.o["T_side"], self.T / 2)
        self.assertAlmostEqual(self.o["F_pin"] * self.n * self.r, 1000 * self.T, places=6)

    def test_pin_shear_is_half_force_on_pin_area(self):
        tau = (self.o["F_pin"] / 2) / (math.pi * self.d ** 2 / 4)
        self.assertAlmostEqual(self.o["tau_pin"], tau, places=9)

    def test_bending_lever_is_half_the_free_span(self):
        self.assertEqual(self.o["lever"], self.span / 2)
        self.assertAlmostEqual(self.o["sigma_b_pin"], 32 * self.o["F_pin"] * (self.span / 2) / (math.pi * self.d ** 3), places=9)

    def test_washer_annulus(self):
        A = math.pi / 4 * (self.Do ** 2 - self.Di ** 2)
        self.assertAlmostEqual(self.o["A_washer_side"], A, places=9)
        Fa = self.n * (self.o["F_pin"] / 2) * math.tan(math.radians(self.al)) * math.cos(math.radians(self.dp))
        self.assertAlmostEqual(self.o["F_a_side"], Fa, places=6)
        self.assertAlmostEqual(self.o["p_washer_side"], Fa / A, places=9)

    def test_no_annulus_no_pressure(self):
        self.assertIsNone(M.differential_open(self.T, self.n, self.r, self.d)["p_washer_side"])

    def test_static_check_uses_the_named_calibration(self):
        r = M.diff_gear_rating(self.T, 2, 18, 11, 4.0, 18.0, 22.5)
        self.assertEqual(r["S_F_static_min"], 1.2)
        self.assertEqual(r["static_status"], "PASS" if min(r["S_F_static"]) >= 1.2 else "FAIL")


class TestLSD(unittest.TestCase):
    """§8 TBR lines (RULINGS round 8 §188; Fable 188(d)); L09-034 worked values. The preload lines hold for both arrangements;
    TestPreloadArrangement separates the sum (between_gears) from the maximum (grounded)."""

    def test_tbr_closed_form(self):
        T, th, nf, rm, rr, mu = 1000.0, 45.0, 4, 50.0, 45.0, 0.1
        Tc = nf * mu * rm * T / (2 * rr * math.tan(math.radians(th)))                  # per pack
        r = M.lsd_clutch(T, th, nf, rm, rr, mu=mu)
        self.assertAlmostEqual(r["T_c"], Tc, places=9)
        self.assertAlmostEqual(r["T_ramp"], 2 * Tc, places=9)                          # two packs
        self.assertAlmostEqual(r["TBR"], (T + 2 * Tc) / (T - 2 * Tc), places=9)

    def test_tbr_is_one_at_zero_clutch_torque_and_zero_preload(self):
        self.assertEqual(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0)["TBR"], 1.0)
        self.assertEqual(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=0.0)["TBR_with_preload"], 1.0)

    def test_tbr_to_infinity_as_2Tc_reaches_T_case(self):
        # 2 T_c/T_case = n_f mu r_m/(r_ramp tan theta): equal to 1 when n_f mu r_m/r_ramp = tan theta
        tt = math.tan(math.radians(30.0))
        self.assertTrue(math.isinf(M.lsd_clutch(1000.0, 30.0, 1, 1.0001 * tt, 1.0, mu=1.0)["TBR"]))
        self.assertAlmostEqual(M.lsd_clutch(1000.0, 30.0, 1, 0.9999 * tt, 1.0, mu=1.0)["TBR"], (1 + 0.9999) / (1 - 0.9999), delta=1.0)

    def test_tbr_form_from_a_given_lock_torque(self):
        # TBR(T_case) = (T_case + T_lock)/(T_case - T_lock): T_lock given by the preload alone (no clutch torque)
        for T, Tp in ((1000.0, 60.0), (5811.0, 50.0), (2800.0, 300.0)):
            r = M.lsd_clutch(T, 45.0, 0, 50.0, 45.0, T_pre=Tp)
            self.assertAlmostEqual(r["TBR_with_preload"], (T + Tp) / (T - Tp), places=12)

    def test_lock_torque_is_preload_at_zero_ramp_torque(self):
        r = M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=60.0)
        self.assertEqual(r["T_lock"], 60.0)
        self.assertAlmostEqual(r["TBR_with_preload"], (1000 + 60) / (1000 - 60), places=12)

    def test_lock_torque_is_2Tc_at_zero_preload(self):
        T, th, nf, rm, rr, mu = 1000.0, 45.0, 4, 50.0, 45.0, 0.1
        Tc = nf * mu * rm * T / (2 * rr * math.tan(math.radians(th)))
        r = M.lsd_clutch(T, th, nf, rm, rr, mu=mu, T_pre=0.0)
        self.assertAlmostEqual(r["T_lock"], 2 * Tc, places=9)
        self.assertAlmostEqual(r["TBR_with_preload"], r["TBR"], places=12)

    def test_lock_torque_at_or_above_T_case_spools(self):
        self.assertTrue(math.isinf(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=1000.0)["TBR_with_preload"]))
        self.assertTrue(math.isinf(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=1500.0)["TBR_with_preload"]))
        self.assertTrue(math.isfinite(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=999.0)["TBR_with_preload"]))

    def test_locking_percent_and_tbr_pairs_L09034(self):
        # (TBR - 1)/(TBR + 1) is the locking fraction: 42 % at TBR 2.45, 73 % at 6.34 (L09-034 eqs. 34-38, printed pairs)
        self.assertAlmostEqual((2.45 - 1) / (2.45 + 1), 0.42, delta=0.005)
        self.assertAlmostEqual((6.34 - 1) / (6.34 + 1), 0.73, delta=0.005)
        # and through the sheet's TBR form with T_lock = 0.42 T_case (T_pre = 0, so T_lock = 2 T_c)
        self.assertAlmostEqual((1000 + 420.0) / (1000 - 420.0), 2.45, delta=0.0245)

    def test_L09034_locking_to_bias_ratio(self):
        # L09-034 eqs. 33, 36: TB = (1 + L)/(1 - L); printed pairs 42 % -> 2.45 (on power), 73 % -> 6.34 (off power; 72.75 % exactly)
        self.assertAlmostEqual(M.tbr_from_locking(0.42), 2.45, delta=0.0245)
        self.assertAlmostEqual(M.tbr_from_locking(0.7275), 6.34, delta=0.0634)

    def test_L09034_ramp_unit_on_power_bias(self):
        TB_off = 6.34                                       # L09-034 eq. 35
        L_off = (TB_off - 1) / (TB_off + 1)                 # = 2 T_c/T_case at theta = 30 deg (S08.4, T_c per pack, two packs)
        K = L_off * math.tan(math.radians(30))
        self.assertAlmostEqual(M.lsd_clutch(1000.0, 45.0, 1, K, 1.0, mu=1.0)["TBR"], 2.45, delta=0.0245)

    def test_split_mu_traction(self):
        self.assertAlmostEqual(M.split_mu_traction(0.2, 4000.0, 3.0), 0.2 * 4000.0 * 4.0, places=9)


class TestSheetkitShared(unittest.TestCase):
    """BACKLOG 211(a), 195: sheetkit.check prints tolerances in significant figures; run_id lives in sheetkit."""

    def test_tolerance_significant_figures(self):
        from sheetkit import check
        for tol, txt in ((0.001, "±0.1 %"), (0.005, "±0.5 %"), (0.02, "±2 %"), (0.0634, "±6.34 %"), (0.2, "±20 %"), (0.015, "±1.5 %")):
            self.assertEqual(check("x", 1.0, 1.0, tol=tol)["tolerance"], txt)

    def test_run_id_is_sheetkits(self):
        import sheetkit
        self.assertIs(M.run_id, sheetkit.run_id)


class TestPreloadArrangement(unittest.TestCase):
    """Fable 188(d), SPEC §3/§7/§8. Expected values: the L09-034 Fig. 14 case (C_m 2800 Nm, P 300 Nm, ramp 42 %) as the SPEC §8 prints it:
    grounded T_lock 1176 Nm, TBR 2.45 (the printed point); between_gears 1476 Nm, TBR 3.23 (the spec owner's form, no printed point)."""

    def unit(self, arr, T=2800.0, Tpre=300.0, x=0.42):
        # n_f mu r_m/(r_ramp tan theta) = x at theta 45 deg, n_f = 1, mu = 1, r_ramp = 1  ->  2 T_c = x T_case
        return M.lsd_clutch(T, 45.0, 1, x, 1.0, mu=1.0, T_pre=Tpre, preload_arrangement=arr)

    def test_fig14_grounded(self):
        r = self.unit("grounded")
        self.assertAlmostEqual(r["T_lock"], 1176.0, places=6)
        self.assertAlmostEqual(r["TBR_with_preload"], 2.45, delta=0.005)

    def test_fig14_between_gears(self):
        r = self.unit("between_gears")
        self.assertAlmostEqual(r["T_lock"], 1476.0, places=6)
        self.assertAlmostEqual(r["TBR_with_preload"], (2800 + 1476.0) / (2800 - 1476.0), places=9)
        self.assertAlmostEqual(r["TBR_with_preload"], 3.23, delta=0.005)

    def test_both_reported_whichever_is_selected(self):
        for arr in ("between_gears", "grounded"):
            r = self.unit(arr)
            self.assertAlmostEqual(r["T_lock_grounded"], 1176.0, places=6)
            self.assertAlmostEqual(r["T_lock_between_gears"], 1476.0, places=6)
            self.assertAlmostEqual(r["TBR_grounded"], 2.45, delta=0.005)
            self.assertAlmostEqual(r["TBR_between_gears"], 3.23, delta=0.005)
            self.assertEqual(r["preload_arrangement"], arr)

    def test_default_is_between_gears(self):
        r = M.lsd_clutch(2800.0, 45.0, 1, 0.42, 1.0, mu=1.0, T_pre=300.0)
        self.assertAlmostEqual(r["T_lock"], 1476.0, places=6)

    def test_zero_ramp_and_zero_preload_lines_hold_for_both(self):
        for arr in ("between_gears", "grounded"):
            self.assertEqual(M.lsd_clutch(1000.0, 45.0, 0, 50.0, 45.0, T_pre=60.0, preload_arrangement=arr)["T_lock"], 60.0)
            T, th, nf, rm, rr, mu = 1000.0, 45.0, 4, 50.0, 45.0, 0.1
            Tc = nf * mu * rm * T / (2 * rr * math.tan(math.radians(th)))
            self.assertAlmostEqual(M.lsd_clutch(T, th, nf, rm, rr, mu=mu, T_pre=0.0, preload_arrangement=arr)["T_lock"], 2 * Tc, places=9)

    def test_grounded_is_max_between_is_sum_in_general(self):
        for Tpre, x in ((50.0, 0.3), (900.0, 0.3), (400.0, 0.4)):
            r = self.unit("grounded", T=1000.0, Tpre=Tpre, x=x)
            self.assertAlmostEqual(r["T_lock"], max(Tpre, x * 1000.0), places=9)
            self.assertAlmostEqual(r["T_lock_between_gears"], Tpre + x * 1000.0, places=9)

    def test_invalid_arrangement_raises(self):
        with self.assertRaises(ValueError):
            M.lsd_clutch(1000.0, 45.0, 1, 0.1, 1.0, mu=1.0, preload_arrangement="floating")

    def test_clutch_mean_radius_uniform_pressure(self):
        # L09-034 eq. 28: r_m = (2/3)(R_o^3 - r_i^3)/(R_o^2 - r_i^2); hand value for R_o 60, r_i 38 mm
        self.assertAlmostEqual(M.clutch_r_m(60.0, 38.0), (2 / 3) * (216000 - 54872) / (3600 - 1444), places=9)
        self.assertAlmostEqual(M.clutch_r_m(60.0, 38.0), 49.8, delta=0.05)
        self.assertAlmostEqual(M.clutch_r_m(51.0, 49.0), 50.0, delta=0.01)          # thin annulus: the mean radius


class TestHypoidOilFlag(unittest.TestCase):
    """RULINGS round 9 §196(c): E > 0.05 d_e2 -> additives required (L09-016 p. 56); 0 < E <= 0.05 d_e2 -> INFO (L09-013 p. 71)."""

    def test_above_five_percent(self):
        f = M.hypoid_oil_flag(10.0, 168.4)                                  # 5.94 %
        self.assertEqual(f["level"], "FLAG")
        self.assertIn("additives required", f["flag"])

    def test_at_or_below_five_percent_is_info(self):
        f = M.hypoid_oil_flag(0.05 * 200.0, 200.0)
        self.assertEqual(f["level"], "INFO")
        self.assertNotIn("additives required", f["flag"])

    def test_spiral_bevel_no_flag(self):
        self.assertNotIn("additives required", M.hypoid_oil_flag(0.0, 200.0)["flag"])

    def test_G3175_offset_ratio_is_18p9_percent(self):
        # SPEC §3 step 3: d_e2 168.4 mm from R_e2 94.381 mm, delta_2 63.155 deg; a = 31.75 mm -> 18.9 %
        d_e2 = 2 * 94.381 * math.sin(math.radians(63.155))
        self.assertAlmostEqual(d_e2, 168.4, delta=0.05)
        f = M.hypoid_oil_flag(31.75, d_e2)
        self.assertAlmostEqual(f["E_over_de2"], 0.189, delta=0.001)
        self.assertEqual(f["level"], "FLAG")


class TestRunLevel(unittest.TestCase):
    """BACKLOG 206(a): run() passed t_B1, t_B2 positionally into settings(geo, backlash, t_B1, t_B2). Expected values are the inputs
    and the SPEC §6 backlash default 0.10 mm (L07-097), not module output."""

    def test_both_mounting_distances_set(self):
        c = M.illustrative_case()
        c["t_B1"], c["t_B2"] = 101.5, 55.0
        s = M.run(c)["settings"]
        self.assertEqual((s["t_B1"], s["t_B2"]), (101.5, 55.0))
        self.assertEqual(s["backlash"], 0.10)                                 # not 101.5 mm
        self.assertTrue(s["backlash_in_held_range"])

    def test_neither_set_is_not_run(self):
        c = M.illustrative_case()
        c.pop("t_B1"); c.pop("t_B2")
        s = M.run(c)["settings"]
        self.assertTrue(s["t_B1"].startswith("NOT_RUN") and s["t_B2"].startswith("NOT_RUN"))
        self.assertEqual(s["backlash"], 0.10)

    def test_only_t_B2_set(self):
        c = M.illustrative_case()
        c.pop("t_B1"); c["t_B2"] = 55.0
        s = M.run(c)["settings"]
        self.assertTrue(s["t_B1"].startswith("NOT_RUN"))
        self.assertEqual(s["t_B2"], 55.0)

    def test_illustrative_pressure_angles_are_20_20(self):
        c = M.illustrative_case()                                             # L09-016 p. 56 (RULINGS round 9 §196(b))
        self.assertEqual((c["alpha_nD"], c["alpha_nC"]), (20.0, 20.0))

    def test_literals_are_case_inputs_with_marks(self):
        c = M.illustrative_case()
        self.assertEqual((c["rate_frac"], c["coast_frac"], c["corner_frac"], c["life_h"]), (0.35, 0.3, 0.2, 5000.0))
        for n in ("CAL_S08_rate_frac", "CAL_S08_coast_frac", "CAL_S08_corner_frac", "CAL_S08_life_h"):
            self.assertIn(n, M.CALIBRATIONS)
            self.assertTrue(M.CALIBRATIONS[n].added_by_builder)

    def test_case_inputs_drive_the_run(self):
        c = M.illustrative_case(); c["coast_frac"] = 0.6
        R = M.run(c)
        self.assertAlmostEqual(R["forces_coast"]["F_t1"] / R["forces_drive"]["F_t1"], 0.6, places=9)

    def test_run_reports_both_preload_arrangements_and_oil_flag(self):
        R = M.run()
        for k in ("lsd_drive", "lsd_coast"):
            self.assertIn("T_lock_grounded", R[k])
            self.assertIn("T_lock_between_gears", R[k])
        self.assertEqual(R["lsd_drive"]["preload_arrangement"], "between_gears")
        self.assertIn("E_over_de2", R["oil"])
        # E = 30 mm on a ring of about 0.15-0.2 m: above 5 %
        self.assertEqual(R["oil"]["level"], "FLAG")

    def test_split_mu_uses_the_no_preload_tbr(self):
        R = M.run()
        c = R["case"]
        self.assertAlmostEqual(R["traction_split_mu"], c["mu_low"] * c["W_low"] * (1 + R["lsd_drive"]["TBR"]), places=9)


class TestPresizeConvergence(unittest.TestCase):
    """BACKLOG 206(d): presize_de2 flags (strict: raises) when max_iter ends unconverged."""

    def test_converged_flag(self):
        ps = M.presize_de2(5800.0, 1320.0, 0.16, 9, 34, 30.0, 45.0, 65.0, 20.0)
        self.assertTrue(ps["converged"])

    def test_one_iteration_is_not_converged(self):
        ps = M.presize_de2(5800.0, 1320.0, 0.16, 9, 34, 30.0, 45.0, 65.0, 20.0, tol=1e-12, max_iter=1)
        self.assertFalse(ps["converged"])
        with self.assertRaises(RuntimeError):
            M.presize_de2(5800.0, 1320.0, 0.16, 9, 34, 30.0, 45.0, 65.0, 20.0, tol=1e-12, max_iter=1, strict=True)


class TestVirtualFallback(unittest.TestCase):
    def test_face_width_fallback_is_0p33_Rm2(self):
        geo = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"])    # no b2
        self.assertIsNone(geo["b2"])
        _, v = M.virtual_cylindrical(geo, 20.0)
        self.assertAlmostEqual(v["b_v"], 0.33 * 81.381, delta=0.01 * 0.33 * 81.381)       # L09-016 p. 55; G31.75 R_m2 (Table 4.2.1)
        self.assertAlmostEqual(v["b_v"] / geo["R_m2"], 0.33, places=12)


class TestStep1AndPresize(unittest.TestCase):
    def test_tooth_counts_rule(self):
        i = 3.73
        brute = sorted([(abs(z2 / z1 / i - 1), z1, z2) for z1 in range(7, 14) for z2 in [round(i * z1)]
                        if math.gcd(z1, z2) == 1 and abs(z2 / z1 / i - 1) <= 0.01 and 35 <= z2 <= 47])
        c = M.choose_teeth(i)
        self.assertEqual([(x["z1"], x["z2"]) for x in c], [(z1, z2) for _, z1, z2 in brute])
        for x in c:
            self.assertEqual(math.gcd(x["z1"], x["z2"]), 1)
            self.assertAlmostEqual(x["i_actual"], x["z2"] / x["z1"], places=12)

    def test_presize_AGMA_form(self):
        T2, sHP, psi, ZE, K, ZI = 5000.0, 1320.0, 0.16, 189.8, 1.6, 0.12
        d = (2000 * T2 * K * (ZE / sHP) ** 2 / (psi * ZI)) ** (1 / 3)
        self.assertAlmostEqual(M.presize_de2_agma(T2, sHP, psi, ZE, K, ZI), d, places=9)

    def test_presize_agma_cubic_scaling(self):
        self.assertAlmostEqual(M.presize_de2_agma(8000.0, 1320.0) / M.presize_de2_agma(1000.0, 1320.0), 2.0, places=9)


def _zprod(beta_v_deg, alpha_n_deg):
    """Z_E Z_H Z_eps Z_beta from the S03 functions (CAL_S08_presize_factors: eps (1.5, 1.0), Z_E steel), written out here."""
    S03 = M._load("S03_gear-macro-geometry/s03_gear_macro_geometry.py", "s03_for_s08")
    be, an = math.radians(beta_v_deg), math.radians(alpha_n_deg)
    at = math.atan(math.tan(an) / math.cos(be))
    bb = math.asin(math.sin(be) * math.cos(an))
    return 189.8 * S03.Z_H(bb, at, at) * math.sqrt(1 / 1.5) / math.sqrt(math.cos(be))


class TestPresizeISO(unittest.TestCase):
    """RULINGS round 8 §187(c), SPEC §8: S08.1b reproduces the forward S08.1 stress on the solved geometry to 1e-6; the zero-offset
    form as hand check. Expected values: the input sigma_HP and closed forms written out here."""
    T2, sHP, psi, an, K = 5800.0, 1320.0, 0.16, 20.0, 1.6

    def test_forward_stress_equals_sigma_HP(self):
        for z1, z2, a, b1, d2 in ((9, 34, 30.0, 45.0, 65.0), (9, 34, 20.0, 45.0, 66.0), (11, 41, 25.0, 48.0, 70.0)):
            ps = M.presize_de2(self.T2, self.sHP, self.psi, z1, z2, a, b1, d2, self.an, tol=1e-10)
            geo = M.hypoid_geometry(z1, z2, a, b1, d2, d_e2=ps["d_e2"], b2=self.psi * ps["d_e2"])
            d_v1 = geo["d_m1"] / math.cos(math.radians(geo["delta1"]))
            d_v2 = geo["d_m2"] / math.cos(math.radians(geo["delta2"]))
            u_v = d_v2 / d_v1
            bv = 0.5 * (geo["beta_m1"] + geo["beta_m2"])
            F_mt1 = 2000 * self.T2 / geo["d_m2"] * math.cos(math.radians(geo["beta_m1"])) / math.cos(math.radians(geo["beta_m2"]))
            b_v = self.psi * ps["d_e2"]
            sigma = _zprod(bv, self.an) * math.sqrt(self.K * F_mt1 * (u_v + 1) / (d_v1 * b_v * u_v))   # S08.1 on the virtual pair
            self.assertAlmostEqual(sigma / self.sHP, 1.0, delta=1e-6, msg=(z1, z2, a))

    def test_loop_default_tolerance_is_spec_0p1_mm(self):
        a = M.presize_de2(self.T2, self.sHP, self.psi, 9, 34, 30.0, 45.0, 65.0, self.an)
        b = M.presize_de2(self.T2, self.sHP, self.psi, 9, 34, 30.0, 45.0, 65.0, self.an, tol=1e-10)
        self.assertLess(abs(a["d_e2"] - b["d_e2"]), 0.1)

    def test_u_v_far_from_u_squared_with_offset(self):
        ps = M.presize_de2(self.T2, self.sHP, self.psi, 9, 34, 30.0, 45.0, 65.0, self.an)
        self.assertLess(ps["u_v"], 0.7 * (34 / 9) ** 2)                     # RULINGS §187(c): u_v is far from u^2 with offset

    def test_zero_offset_hand_check(self):
        z1, z2, beta = 13, 40, 35.0
        u = z2 / z1
        d2 = math.atan(u)
        ps = M.presize_de2(self.T2, self.sHP, self.psi, z1, z2, 0.0, beta, math.degrees(d2), self.an, tol=1e-10)
        Z = _zprod(beta, self.an)                                           # beta_m2 = beta_m1, so beta_v = beta_m1
        d = (2 * self.T2 * 1000 * self.K * Z ** 2 / (self.psi * (1 - self.psi * math.sin(d2)) ** 2 * math.cos(d2) * self.sHP ** 2)) ** (1 / 3)
        self.assertAlmostEqual(ps["d_e2"], d, delta=1e-6 * d)
        self.assertAlmostEqual(ps["u_v"], u * u, delta=1e-9)                # u_v = u^2 at zero offset
        self.assertAlmostEqual(ps["beta_m2"], beta, places=9)
        # the classic bevel term: (u_v + 1) cos(delta_2) = sqrt(u^2 + 1) = 1/cos(delta_2)
        self.assertAlmostEqual((u * u + 1) * math.cos(d2), 1 / math.cos(d2), places=12)

    def test_cubic_scaling_in_torque_at_zero_offset(self):
        a = M.presize_de2(8000.0, self.sHP, self.psi, 13, 40, 0.0, 35.0, math.degrees(math.atan(40 / 13)), self.an, tol=1e-10)
        b = M.presize_de2(1000.0, self.sHP, self.psi, 13, 40, 0.0, 35.0, math.degrees(math.atan(40 / 13)), self.an, tol=1e-10)
        self.assertAlmostEqual(a["d_e2"] / b["d_e2"], 2.0, places=6)


class TestVirtualPair(unittest.TestCase):
    def test_virtual_diameters_and_helix(self):
        geo = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"], b2=G["b2"])
        p, v = M.virtual_cylindrical(geo, 20.0)
        self.assertAlmostEqual(v["d_v1"], geo["d_m1"] / math.cos(math.radians(geo["delta1"])), places=9)   # L09-032 p. 9
        self.assertAlmostEqual(v["d_v2"], geo["d_m2"] / math.cos(math.radians(geo["delta2"])), places=9)
        self.assertAlmostEqual(v["beta_v"], (geo["beta_m1"] + geo["beta_m2"]) / 2, places=12)           # CAL_S08_beta_v
        self.assertAlmostEqual(v["z_v1"], v["d_v1"] * math.cos(math.radians(v["beta_v"])) / geo["m_mn"], places=9)
        self.assertAlmostEqual(v["T_factor"] * v["n_factor"], 1.0, places=12)                           # power is conserved

    def test_rating_derate_only_with_offset(self):
        hyp = M.hypoid_geometry(G["z1"], G["z2"], G["a"], G["beta_m1"], G["delta2"], m_mn=G["m_mn"], b2=G["b2"])
        sb = M.hypoid_geometry(13, 40, 0.0, 35.0, M.delta2_start(13, 40), m_mn=4.0, b2=30.0)
        self.assertEqual(M.rate_hypoid(hyp, 100.0, 3000.0, 20.0)["derate"], 0.88)
        self.assertEqual(M.rate_hypoid(sb, 100.0, 3000.0, 20.0)["derate"], 1.0)


class TestCalibrations(unittest.TestCase):
    def test_names_and_defaults_of_spec_section_6(self):
        c = M.CALIBRATIONS
        for n in ("CAL_S08_ZI_fit", "CAL_S08_J_fit", "CAL_S08_beta_v", "CAL_S08_SF_static", "CAL_S08_hypoid_derate",
                  "CAL_S08_KHbe", "CAL_S08_diff_spectrum", "CAL_S08_mu_LSD", "CAL_S08_backlash"):
            self.assertIn(n, c)
        self.assertNotIn("CAL_S08_SF_static_min", c)
        self.assertEqual((c["CAL_S08_ZI_fit"].default, c["CAL_S08_SF_static"].default, c["CAL_S08_hypoid_derate"].default,
                          c["CAL_S08_KHbe"].default, c["CAL_S08_mu_LSD"].default, c["CAL_S08_backlash"].default),
                         (0.12, 1.2, 0.88, 1.25, 0.10, 0.10))
        self.assertIsNone(c["CAL_S08_J_fit"].default)                                  # no held chart: AGMA route NOT_RUN
        self.assertEqual(c["CAL_S08_diff_spectrum"].default, {"share_of_life": 0.05, "d_n_rpm": 30.0, "split_mu_events": 100})
        self.assertIn("unverified", c["CAL_S08_beta_v"].basis)
        self.assertIn("CAL_S08_presize_factors", c)
        self.assertIn("no held source", c["CAL_S08_diff_spectrum"].basis)                      # §187(g): not 'typical'
        self.assertNotIn("typical", c["CAL_S08_diff_spectrum"].basis)
        self.assertIn("unverified", c["CAL_S08_KHbe"].basis)
        self.assertIn("Low", c["CAL_S08_KHbe"].basis)

    def test_version(self):
        self.assertEqual((M.VERSION, M.SPEC_VERSION), ("0.1.3", "0.1.3"))


class TestSettings(unittest.TestCase):
    def test_held_ranges_L07_097(self):
        s = M.settings({"wheel_apex_above_P": 0, "pinion_apex_from_P_foot": 0})
        self.assertAlmostEqual(s["backlash_L07_097_mm"][0], 0.0762, places=4)       # 0.003 in
        self.assertAlmostEqual(s["backlash_L07_097_mm"][1], 0.127, places=4)        # 0.005 in
        self.assertAlmostEqual(s["pinion_preload_new_Nm"][0], 1.7, delta=0.02)      # items 10-11: 1.7-3.4 N m, +0.56-1.13 N m
        self.assertAlmostEqual(s["pinion_preload_new_Nm"][1], 3.4, delta=0.02)
        self.assertAlmostEqual(s["carrier_preload_add_at_pinion_Nm"][0], 0.56, delta=0.01)
        self.assertAlmostEqual(s["carrier_preload_add_at_pinion_Nm"][1], 1.13, delta=0.01)

    def test_backlash_default_inside_held_AAM_range(self):
        # L07-097 item 3: 0.003 to 0.005 in; item 7: set to 0.004 in = 0.1016 mm. RULINGS round 8 §187(f): default 0.10 mm.
        s = M.settings({"wheel_apex_above_P": 0, "pinion_apex_from_P_foot": 0})
        self.assertTrue(0.0762 <= s["backlash"] <= 0.127)
        self.assertAlmostEqual(s["backlash"], 0.004 * 25.4, delta=0.0016)           # within 0.0016 mm of item 7's 0.004 in
        self.assertTrue(s["backlash_in_held_range"])

    def test_mounting_distance_echo_or_not_run(self):
        geo = {"wheel_apex_above_P": 0, "pinion_apex_from_P_foot": 0}
        s = M.settings(geo)
        self.assertTrue(s["t_B1"].startswith("NOT_RUN") and s["t_B2"].startswith("NOT_RUN"))
        s = M.settings(geo, t_B1=101.5, t_B2=55.0)
        self.assertEqual((s["t_B1"], s["t_B2"]), (101.5, 55.0))                      # echoed from the input


class TestNotRun(unittest.TestCase):
    """Lines with no held data (BACKLOG 187 item i and the unruled methods). Visible as skips, never as passes."""

    @unittest.skip("NOT_RUN: published ISO 10300 / AGMA 2003 example within 2 % (SPEC §7, §8): no held document prints a bevel/hypoid stress example with its inputs (BACKLOG 187 i)")
    def test_published_example_2pct(self):
        pass

    @unittest.skip("NOT_RUN: B1 ratio from the pack's tooth counts (SPEC §7): pack B1 prints the axle ratio 3.73 only, no ring size or tooth counts (BACKLOG 187 i)")
    def test_b1_tooth_counts(self):
        pass

    @unittest.skip("NOT_RUN: B1 S_H at the spectrum in 1.0-1.6 (SPEC §7): no ring-gear size, offset or spiral angle in pack B1; S02 axle spectrum not linked (BACKLOG 187 i)")
    def test_b1_SH_band(self):
        pass

    @unittest.skip("NOT_RUN: B1 drive-side axial force out of mesh vs the production locating bearing (SPEC §7): arrangement not in the pack")
    def test_b1_axial_direction(self):
        pass

    @unittest.skip("NOT_RUN: B6 transverse final drive (SPEC §7): pack prints ratios only; the helical pair belongs to S03/S04")
    def test_b6_transverse(self):
        pass

    @unittest.skip("NOT_RUN: LSD TBR within 20 % of a pack's published TBR (SPEC §7): no pack prints a TBR or clutch LSD description (BACKLOG 187 i)")
    def test_lsd_pack_tbr(self):
        pass

    @unittest.skip("NOT_RUN: AGMA 2003 I/J route (CAL_S08_ZI_fit, CAL_S08_J_fit): no held chart (§162(b))")
    def test_agma_route(self):
        pass

    @unittest.skip("NOT_RUN: helical (Torsen-type) TBR relation (step 7): unfinished, measured TBR is an input (BACKLOG 162(e))")
    def test_helical_lsd(self):
        pass

    @unittest.skip("NOT_RUN: pinion mounting distance formula (step 8): L09-032 Table 1.2.3 gives none; the sheet echoes t_B1, t_B2 (RULINGS §187(h))")
    def test_mounting_distance(self):
        pass


def _load_export():
    sp = importlib.util.spec_from_file_location("s08_export_workbook_test", os.path.join(SHEET, "export_workbook.py"))
    x = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(x)
    return x


def _close(a, b, tol=1e-6):
    if isinstance(b, bool) or isinstance(a, bool):
        return bool(a) == bool(b)
    if isinstance(b, str) or isinstance(a, str):
        return a == b or (isinstance(b, float) and math.isinf(b) and a == "spool")
    if isinstance(b, float) and math.isinf(b):
        return a in ("spool",) or (isinstance(a, float) and math.isinf(a))
    return abs(a - b) <= tol * max(1.0, abs(b))


class TestWorkbookAgreement(unittest.TestCase):
    """Module vs the LibreOffice-recalculated workbook; the tab list equals the SPEC 'Workbook:' line (§10)."""

    @classmethod
    def setUpClass(cls):
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = _load_export()
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S08_test.xlsx")
        _, cls.R = cls.X.save(cls.path)
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S08 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.wf = load_workbook(cls.path)                        # formulas

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def agree(self, pairs):
        for n, v in pairs:
            got = self.nm(n)
            self.assertTrue(_close(got, v), f"{n}: workbook {got} vs module {v}")

    def test_tab_list_matches_spec(self):
        spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
        line = re.search(r"Workbook: ((?:`[^`]+`(?:, )?)+)", spec).group(1)
        self.assertEqual(set(self.wf.sheetnames), set(re.findall(r"`([^`]+)`", line)))      # sets, not order (SPEC_CONVENTIONS v0.2; Fable 218)
        self.assertEqual(len(self.wf.sheetnames), len(set(self.wf.sheetnames)))

    def test_calculation_tabs_hold_formulas(self):
        for tab in ("Geometry", "Forces", "Rating", "Differential", "LSD", "Settings"):
            n = sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreater(n, 5, tab)
        n_in = sum(1 for row in self.wf["Inputs"].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        self.assertEqual(n_in, 0)                                # Inputs stay values
        n_im = sum(1 for row in self.wf["Imports"].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        self.assertEqual(n_im, 0)                                # Imports are plain numbers (a third cell category)

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_geometry(self):
        R, g = self.R, self.R["geometry"]
        self.agree([("T_2g", R["T2"]), ("de2_pre", R["d_e2_presize"]), ("Zprod_pre", R["presize"]["factors"]["Z_prod"]),
                    ("ZH_pre", R["presize"]["factors"]["Z_H"]), ("Zeps_pre", R["presize"]["factors"]["Z_eps"]),
                    ("Zbeta_pre", R["presize"]["factors"]["Z_beta"]), ("bv_pre", R["presize"]["beta_v"]), ("delta_1", g["delta1"]), ("Rcone_m1", g["R_m1"]),
                    ("Rcone_m2", g["R_m2"]), ("d_e2", g["d_e2"]), ("d_m1", g["d_m1"]), ("d_m2", g["d_m2"]),
                    ("zeta_mp", g["zeta_mp"]), ("phi_ax", g["phi"])])
        self.assertLess(abs(self.nm("res_r1")), 1e-6)

    def test_forces(self):
        ws = self.wb["Forces"]
        for r, f in ((4, self.R["forces_drive"]), (5, self.R["forces_coast"])):
            for col, k in zip("EFGHIJK", ("F_t1", "F_a1", "F_r1", "F_t2", "F_a2", "F_r2", "T2_over_T1")):
                self.assertTrue(_close(ws[f"{col}{r}"].value, f[k]), f"{col}{r} {k}")
            self.assertEqual(ws[f"L{r}"].value == "yes", f["pinion_out_of_mesh"])

    def test_rating_virtual_pair(self):
        v, rt = self.R["rating"]["virtual"], self.R["rating"]
        T_rate = self.R["T1"] * 0.35                  # CAL_S08_rate_frac, SPEC-independent literal here
        self.agree([("d_v1", v["d_v1"]), ("d_v2", v["d_v2"]), ("beta_v", v["beta_v"]), ("z_v1", v["z_v1"]), ("z_v2", v["z_v2"]),
                    ("b_v", v["b_v"]), ("T_factor", v["T_factor"]), ("n_factor", v["n_factor"]), ("T_v1", T_rate * v["T_factor"]),
                    ("n_v1", self.R["case"]["n1_rating"] * v["n_factor"]), ("sHlim_used", rt["sigma_Hlim_used"])])

    def test_differential(self):
        o = self.R["diff"]
        self.agree([("T_case", self.R["T2"]), ("F_pin", o["F_pin"]), ("tau_pin", o["tau_pin"]), ("sigb_pin", o["sigma_b_pin"]),
                    ("l_pin", o["lever"]), ("Fa_side", o["F_a_side"]), ("Fa_pg", o["F_a_pinion_gear"]), ("A_ws", o["A_washer_side"]),
                    ("p_ws", o["p_washer_side"]), ("p_wp", o["p_washer_pin"])])

    def test_lsd(self):
        for tag, r in (("drive", self.R["lsd_drive"]), ("coast", self.R["lsd_coast"])):
            self.agree([(f"Tc_{tag}", r["T_c"]), (f"Tramp_{tag}", r["T_ramp"]), (f"TBR_{tag}", r["TBR"]), (f"Tlock_{tag}", r["T_lock"]),
                        (f"TBRpre_{tag}", r["TBR_with_preload"]), (f"TlockBG_{tag}", r["T_lock_between_gears"]),
                        (f"TBRBG_{tag}", r["TBR_between_gears"]), (f"TlockGR_{tag}", r["T_lock_grounded"]), (f"TBRGR_{tag}", r["TBR_grounded"])])
        self.agree([("F_splitmu", self.R["traction_split_mu"]), ("r_mc", self.R["r_m_clutch"])])

    def test_oil_flag_and_offset_ratio(self):
        self.agree([("E_ratio", self.R["oil"]["E_over_de2"]), ("oil_flag", self.R["oil"]["flag"])])

    def test_mounting_distances_both_set(self):
        self.assertEqual((self.R["settings"]["t_B1"], self.R["settings"]["t_B2"]), (101.5, 55.0))
        self.agree([("set_tB1", 101.5), ("set_tB2", 55.0), ("set_backlash", 0.10)])

    def test_settings(self):
        s = self.R["settings"]
        self.agree([("set_backlash", s["backlash"]), ("set_bl_lo", s["backlash_L07_097_mm"][0]), ("set_bl_hi", s["backlash_L07_097_mm"][1]),
                    ("set_bl_ok", s["backlash_in_held_range"]), ("set_pre_lo", s["pinion_preload_new_Nm"][0]),
                    ("set_pre_hi", s["pinion_preload_new_Nm"][1]), ("set_car_lo", s["carrier_preload_add_at_pinion_Nm"][0]),
                    ("set_car_hi", s["carrier_preload_add_at_pinion_Nm"][1]), ("set_apex_w", s["wheel_apex_above_P_mm"]),
                    ("set_apex_p", s["pinion_apex_from_P_foot_mm"]), ("set_tB1", s["t_B1"]), ("set_tB2", s["t_B2"])])

    def test_imports_tab(self):
        ws, wf = self.wb["Imports"], self.wf["Imports"]
        self.assertEqual([c.value for c in wf[1]], ["Value name", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by"])
        rc, dc = self.R["rating"]["s04_call"], self.R["diff_gears"]["s04_call"]
        rows = {r[0].value: [c.value for c in r] for r in ws.iter_rows(min_row=2, max_row=13) if r[0].value}
        names = {"S_H1 (Rating)": ("S_H1", rc), "S_H2 (Rating)": ("S_H2", rc), "S_F1 (Rating)": ("S_F1", rc), "S_F2 (Rating)": ("S_F2", rc),
                 "sigma_H1 (Rating)": ("sigma_H1", rc), "sigma_F1 (Rating)": ("sigma_F1", rc), "sigma_F2 (Rating)": ("sigma_F2", rc),
                 "K_v (Rating)": ("K_v", rc), "S_F static, pinion gear (Differential)": ("S_F_static_pinion_gear", dc),
                 "S_F static, side gear (Differential)": ("S_F_static_side_gear", dc),
                 "S_F fatigue, pinion gear (Differential)": ("S_F_fatigue_pinion_gear", dc),
                 "S_F fatigue, side gear (Differential)": ("S_F_fatigue_side_gear", dc)}
        self.assertEqual(set(rows), set(names))
        for lab, (key, rec) in names.items():
            v = rows[lab]
            self.assertTrue(_close(v[1], rec["outputs"][key]), lab)
            self.assertEqual((v[3], v[4], v[7]), ("S04", rec["sheet_version"], "S08"))
            # run id recomputed here from the ruling's recipe (RULINGS round 8, 'Imported results' (c)), not from the module's helper
            h8 = hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
            self.assertEqual(v[5], f"S04-{h8}")
            self.assertRegex(str(v[6]), r"^\d{4}-\d{2}-\d{2}$")

    def test_run_id_excludes_run_date_and_changes_with_inputs(self):
        rec = self.R["rating"]["s04_call"]
        self.assertEqual(M.run_id({**rec, "run_date": "2020-01-01"}), M.run_id({**rec, "run_date": "2030-01-01"}))
        changed = {**rec, "outputs": {**rec["outputs"], "S_H1": rec["outputs"]["S_H1"] * 1.0001}}
        self.assertNotEqual(M.run_id(changed), M.run_id(rec))
        self.assertEqual(set(rec), {"sheet", "sheet_version", "called_by", "inputs", "outputs"})
        self.assertEqual((rec["sheet"], rec["called_by"]), ("S04", "S08"))

    def test_rating_and_differential_cells_link_to_imports(self):
        wr, wd = self.wf["Rating"], self.wf["Differential"]
        links = [c.value for row in wr.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=imp_")]
        self.assertEqual(len(links), 8)
        self.assertEqual([wd[x].value for x in ("B17", "C17", "B19", "C19")], ["=imp_SFs_pin", "=imp_SFs_side", "=imp_SFf_pin", "=imp_SFf_side"])
        # the linked cells carry the imported numbers
        rc = self.R["rating"]["s04_call"]["outputs"]
        got = [c.value for row in self.wb["Rating"].iter_rows() for c in row]
        for k in ("S_H1", "S_F2", "K_v"):
            self.assertTrue(any(isinstance(v, float) and _close(v, rc[k]) for v in got), k)


class TestWorkbookAgreementGrounded(unittest.TestCase):
    """The same agreement with preload_arrangement = grounded (module vs LibreOffice)."""

    @classmethod
    def setUpClass(cls):
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.X = _load_export()
        orig = cls.X.M.illustrative_case

        def patched():
            c = orig()
            c["lsd"] = {**c["lsd"], "preload_arrangement": "grounded", "T_pre": 400.0}
            return c
        cls.X.M.illustrative_case = patched
        try:
            tmp = tempfile.mkdtemp()
            cls.path = os.path.join(tmp, "S08_grounded.xlsx")
            _, cls.R = cls.X.save(cls.path)
        finally:
            cls.X.M.illustrative_case = orig
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S08 is not built")
        cls.wb = load_workbook(rp, data_only=True)

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def test_selected_is_grounded(self):
        for tag, r in (("drive", self.R["lsd_drive"]), ("coast", self.R["lsd_coast"])):
            self.assertEqual(r["preload_arrangement"], "grounded")
            self.assertAlmostEqual(r["T_lock"], max(400.0, r["T_ramp"]), places=9)          # SPEC §7: max(T_pre, sum T_c)
            for n, v in ((f"Tlock_{tag}", r["T_lock"]), (f"TBRpre_{tag}", r["TBR_with_preload"]), (f"TlockBG_{tag}", r["T_lock_between_gears"]),
                         (f"TBRBG_{tag}", r["TBR_between_gears"])):
                self.assertTrue(_close(self.nm(n), v), f"{n}: workbook {self.nm(n)} vs module {v}")


if __name__ == "__main__":
    unittest.main()
