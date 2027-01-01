"""S14 acceptance tests (SPEC v0.5.1 §8, rulings §100, §216(b), Fable-3 §266, §255, §267). Run: python -m unittest discover -s tests -v. Expected values are hand values
from the specs and sources, written out here. The agreement tests fail, never skip, without LibreOffice."""
import json, math, os, re, subprocess, sys, tempfile, unittest
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s14_planetary as M  # noqa: E402
import benchmark_cases as B  # noqa: E402


def simple(kind="single", zs=30, zr=72, zp=21, **kw):
    st = M.PSet("P", "S", "R", "C", kind, zs, zr, zp, **kw)
    return st


class TestSimpleSet(unittest.TestCase):
    def _arch(self, st, held, inp, out):
        return M.Architecture("t", [st], {"H": ("brake", held)}, inp, out)

    def test_three_fixed_cases(self):
        st = simple()
        zs, zr = 30, 72
        k = M.kinematics(self._arch(st, "C", "S", "R"), "H")
        self.assertAlmostEqual(1 / k["ratio"], -zs / zr, places=12)                  # carrier fixed: w_r/w_s = -zs/zr
        k = M.kinematics(self._arch(st, "S", "R", "C"), "H")
        self.assertAlmostEqual(k["ratio"], 1 + zs / zr, places=12)                   # sun fixed: w_r/w_c = 1 + zs/zr
        k = M.kinematics(self._arch(st, "R", "S", "C"), "H")
        self.assertAlmostEqual(k["ratio"], 1 + zr / zs, places=12)                   # ring fixed: w_s/w_c = 1 + zr/zs

    def test_signed_i0_and_torque_ratio(self):
        s1 = simple()
        d = M.PSet("D", "S", "R", "C", "double", 30, 72, z_p1=17, z_p2=19)
        self.assertAlmostEqual(s1.i0(), -72 / 30)
        self.assertAlmostEqual(d.i0(), +72 / 30)
        for st in (s1, d):
            a = M.Architecture("t", [st], {"H": ("brake", "C")}, "S", "R")
            s = M.statics(a, "H", 1.0)
            T = s["members"][st.name]
            i0 = st.i0()
            self.assertAlmostEqual(T["T_r"] / T["T_s"], -i0, places=12)
            self.assertAlmostEqual(T["T_c"] / T["T_s"], i0 - 1, places=12)


class TestBalances(unittest.TestCase):
    def _check(self, arch, gears):
        for g, ap in gears.items():
            k = M.kinematics(arch, ap)
            self.assertEqual(k["status"], "ok", (arch.name, g))
            s = M.statics(arch, ap, 100.0)
            om = k["omega"]
            housing = sum(v for e, v in s["elements"].items() if e in arch.grounded or arch.elements.get(e, ("x",))[0] == "brake")
            tot = 100.0 - s["T_out"] + housing
            self.assertAlmostEqual(tot, 0.0, places=8)                                 # sum T = 0 (incl. housing)
            P = 100.0 * om[arch.input] - s["T_out"] * om[arch.output]
            self.assertAlmostEqual(P, 0.0, places=8)                                   # lossless power balance
            for st in arch.sets:
                T = s["members"][st.name]
                self.assertAlmostEqual(T["T_s"] * om[st.s] + T["T_r"] * om[st.r] + T["T_c"] * om[st.c], 0.0, places=8)

    def test_simpson_and_ravigneaux(self):
        """Ruling round 6 §143(c): the Ravigneaux balance test uses L01-037's 6HP26 Ravigneaux set; Part IV ch 13 names
        no numeric Simpson example, so the Simpson test (illustrative counts) is INFO."""
        self._check(*B.ravigneaux_6hp26())
        self._check(*B.simpson())          # INFO case

    def test_ravigneaux_book_formulas(self):
        """Book ch 13 eq. plnrav on the 6HP26 Ravigneaux set (i_0,2 single-star, i_0,3 double-star)."""
        arch, gears = B.ravigneaux_6hp26()
        i02, i03 = arch.sets[0].i0(), arch.sets[1].i0()
        exp = {"1": i03, "2": (i03 - i02) / (1 - i02), "3": 1.0, "4": i02 / (i02 - 1), "R": i02}
        for g, ap in gears.items():
            self.assertAlmostEqual(M.kinematics(arch, ap)["ratio"], exp[g], places=12, msg=g)


class TestBenchmarks(unittest.TestCase):
    def test_6hp26_tables_4_to_7(self):
        A = B.lepelletier_6hp26(True)
        for g, ap in B.GEARS_6HP.items():
            pf = M.power_flow(A, ap, 400.0, 4500.0, 0.97, 0.99)
            self.assertLessEqual(abs(pf["ratio"] - B.L01037_TABLE4[g]), 0.0005, g)
            st = pf["torques_lossless"]
            tq = [st["members"][s]["T_" + m] for s, m in B.TABLE_COLS]
            for a, b in zip(tq, B.L01037_TABLE6[g]):
                self.assertAlmostEqual(a, b, delta=0.1)
            om = M.kinematics(A, ap)["omega"]
            for n, b in zip(B.NODE_COLS, B.L01037_TABLE5[g]):
                self.assertAlmostEqual(om[n] * 4500, b, delta=1.0)
            self.assertAlmostEqual(pf["eta"], B.L01037_TABLE7[g], delta=1e-4)
            self.assertTrue(pf["agree"], g)

    def test_standing_ratio_relation_and_eta_definition(self):
        A = B.lepelletier_6hp26(True)
        pf = M.power_flow(A, "AD", 400.0, 4500.0, 0.97, 0.99)
        s = pf["torques_losses"]
        om = s["omega"]
        for st in A.sets:
            T = s["members"][st.name]
            d = om[st.s] - om[st.c]
            w = 0 if abs(d) < 1e-12 else (1 if T["T_s"] * d > 0 else -1)
            self.assertEqual(w, pf["w"][st.name])
            self.assertAlmostEqual(T["T_r"], -st.i0() * M.eta0_of(st, 0.97, 0.99) ** w * T["T_s"], places=9)
            self.assertAlmostEqual(T["T_c"], -(T["T_s"] + T["T_r"]), places=9)
        self.assertAlmostEqual(pf["eta"], s["T_out"] * om[A.output] / (400.0 * om[A.input]), places=12)

    def test_lepelletier_7_of_10(self):
        en = M.enumerate_gears(B.lepelletier_6hp26(), 2)
        self.assertEqual((len(en), sum(e["status"] == "ok" for e in en)), (10, 7))

    def test_8hp_enumeration_and_patent_ratios(self):
        A = B.zf8hp()
        en = M.enumerate_gears(A, 3)
        ok = [e for e in en if e["status"] == "ok"]
        self.assertEqual((len(en), len(ok), sum(e["ratio"] > 0 for e in ok)), (10, 9, 8))
        exp = {"1": 4.700, "2": 3.133, "3": 2.143, "4": 1.700, "5": 1.298, "6": 1.000, "7": 0.839, "8": 0.667, "R": -3.28}
        for g, ap in B.GEARS_8HP.items():
            self.assertAlmostEqual(M.kinematics(A, ap)["ratio"], exp[g], delta=0.0005)

    def test_lenco_cs2(self):
        for r in B.b12()["planetary_set_options_CS2"]["value"]:
            i = (M.lenco_section_ratio(r["sun"], r["ring"]) if r["layout"].startswith("single")
                 else M.lenco_section_ratio(r["sun"], r["ring"], r["planets"][1], r["planets"][0]))
            self.assertLessEqual(abs(i - r["stated"]), 0.006 + 1e-12)

    def test_synthesis_8hp70(self):
        v = B.b3()
        tp = {str(k + 1): r for k, r in enumerate(v["ratios_8HP70_icct"]["value"])}
        tp["R"] = -v["reverse_ratio_8HP70_icct"]["value"]
        s = M.synthesise(B.zf8hp(), B.GEARS_8HP, tp, keep=4, top=1)
        self.assertLessEqual(s["best"][0]["max_abs_error"], 0.005)


class TestConditions(unittest.TestCase):
    def test_assembly_rejections(self):
        self.assertTrue(M.conditions(simple(zs=30, zr=72, zp=21, n_p=3))["assembly"])        # 102/3
        self.assertFalse(M.conditions(simple(zs=31, zr=73, zp=21, n_p=3))["assembly"])       # 104/3
        d_ok = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3)          # 54/3
        d_bad = M.PSet("D", "S", "R", "C", "double", 31, 86, z_p1=28, z_p2=23, n_p=3)         # 55/3
        self.assertTrue(M.conditions(d_ok)["assembly"])
        self.assertFalse(M.conditions(d_bad)["assembly"])
        self.assertTrue(M.conditions(d_ok)["coaxial"])                                        # triangle closes (6HP26 P3)
        large = M.PSet("Ls", "S", "R", "C", "single", 38, 85, 23, n_p=3)                      # 123/3
        self.assertTrue(M.ravigneaux_conditions(d_ok, large)["pass"])
        self.assertFalse(M.ravigneaux_conditions(d_bad, large)["pass"])

    def test_ths_flag(self):
        st = M.PSet("PS", "MG1", "RING", "ENG", "single", 30, 78, 23, n_p=4)
        c = M.conditions(st)
        self.assertFalse(c["coaxial"])
        self.assertEqual(c["coaxial_diff_teeth"], 2)

    def test_eta0_double_three_meshes(self):
        d = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23)
        self.assertAlmostEqual(M.eta0_of(d, 0.98, 0.99, 0.97), 0.98 * 0.97 * 0.99, places=15)
        self.assertAlmostEqual(M.eta0_of(simple(), 0.98, 0.99, 0.97), 0.98 * 0.99, places=15)

    def test_stepped_assembly_L10064(self):
        """L10-064 p. 20 form k = z_r(1 - 1/R)/n + p z_r/(R z_s) integer for some integer p equals the gcd form."""
        for zs, za, zb, n in ((22, 36, 21, 3), (24, 30, 21, 3), (23, 31, 26, 4), (20, 30, 18, 3)):
            zr = zs + za + zb
            st = M.PSet("St", "S", "R", "C", "stepped", zs, zr, z_a=za, z_b=zb, n_p=n)
            R = -(zr * za) / (zb * zs)
            brute = any(abs((zr * (1 - 1 / R) / n + p * zr / (R * zs)) - round(zr * (1 - 1 / R) / n + p * zr / (R * zs))) < 1e-9
                        for p in range(-200, 201))
            self.assertEqual(M.conditions(st)["assembly"], brute, (zs, za, zb, n))

    def test_profile_shift_closure_b8(self):
        c = M.conditions(M.PSet("PS", "MG1", "RING", "ENG", "single", 30, 78, 23, n_p=4), allow_unequal_shift=True)
        self.assertTrue(c["coaxial"])
        self.assertAlmostEqual(c["x_sum_sun_planet"], 1.13, delta=0.05)

    def test_power_split_recirculation_flag(self):
        st = M.PSet("PS", "MG1", "RING", "ENG", "single", 30, 78, 23, n_p=4)
        self.assertFalse(M.power_split(st, 2000.0, 1500.0, 100.0)["recirculation"])
        self.assertTrue(M.power_split(st, 2000.0, 3500.0, 100.0)["recirculation"])

    def test_compound_synthesis_flag(self):
        c = M.candidates("double", 2.74, window=0.01, zs=(29, 33), keep=3)
        self.assertTrue(c and all(M.conditions(M.PSet("x", "s", "r", "c", "double", k["z_s"], k["z_r"], z_p1=k["z_p1"],
                                                          z_p2=k["z_p2"], n_p=k["n_p"]))["pass"] for k in c))
        arch, gears = B.ravigneaux_6hp26()
        tg = {g: M.kinematics(arch, ap)["ratio"] for g, ap in gears.items()}
        held = M.synthesise(arch, gears, tg, keep=2, top=1)
        self.assertTrue(held["candidates"]["P3"][0].get("held"))
        st = M.candidates("stepped", -(79 * 36) / (22 * 21), window=0.005, zs=(20, 24), keep=3)
        self.assertTrue(st)

    def test_lever_svg(self):
        svg = M.lever_svg(B.lepelletier_6hp26(), "AD")
        self.assertTrue(svg.startswith("<svg") and "i = 4.1671" in svg)


def ring_held(st, T=100.0):
    return M.Architecture("t", [st], {"H": ("brake", st.r)}, st.s, st.c)


class TestMeshLoads(unittest.TestCase):
    """S14.4 by set kind (SPEC v0.4.1; RULINGS_2026-11-07_fable.md §216(b))."""

    def test_single_star_hand(self):
        st = M.PSet("P", "S", "R", "C", "single", 30, 72, 21, n_p=3, m_n=2.0, m_planet_kg=0.5)
        row = M.mesh_loads(ring_held(st), "H", 100.0, 3000.0)[0]
        F = 2000 * 100.0 / (3 * 60.0)                                     # d_s = 60 mm, K_gamma 1.0 at n_p 3
        self.assertAlmostEqual(row["F_t_sp"], F, places=9)
        self.assertAlmostEqual(row["F_t_pr"], F, places=9)               # single-star: same tangential force
        n_c = 3000.0 / (1 + 72 / 30)                                      # 882.35 rpm
        self.assertAlmostEqual(row["n_carrier"], n_c, places=6)
        Fcf = 0.5 * (n_c * 2 * math.pi / 60) ** 2 * 0.051                 # r_c = (60 + 42)/2 mm
        self.assertAlmostEqual(row["F_centrifugal"], Fcf, places=6)
        self.assertAlmostEqual(row["F_r_planet"], math.hypot(2 * F, Fcf), places=6)      # vector sum: 2,232.9 N
        self.assertAlmostEqual(row["F_r_planet"], 2232.9, delta=0.1)
        self.assertLess(row["F_r_planet"], 2 * F + Fcf - 200)              # the scalar sum, 2,439.9 N, is not what is reported

    def test_k_gamma_scales_the_force(self):
        st = M.PSet("P", "S", "R", "C", "single", 30, 72, 21, n_p=4, m_n=2.0)
        row = M.mesh_loads(ring_held(st), "H", 100.0, 3000.0)[0]
        self.assertAlmostEqual(row["F_t_sp"], 2000 * 100.0 * 1.15 / (4 * 60.0), places=9)    # CAL_S14_Kgamma 1.15 at n_p 4

    def test_helix_enters_through_d_s(self):
        st = M.PSet("P", "S", "R", "C", "single", 30, 72, 21, n_p=3, m_n=2.0, beta=20.0)
        row = M.mesh_loads(ring_held(st), "H", 100.0, 3000.0)[0]
        self.assertAlmostEqual(row["d_s"], 60.0 / math.cos(math.radians(20.0)), places=9)

    def test_lenco_cs2_hand_values(self):
        """ERRATA 2026-11-07, review D-S14-3: 22/[21, 36]/79, n_p 3, module 2, 1,000 Nm on the ring, sun held: 2,461, 4,219, 6,681 N."""
        arch, gears = B.lenco_cs2_section()
        k = M.kinematics(arch, gears["1"])
        self.assertLessEqual(abs(k["ratio"] - 1.16), 0.006)                # stated ratio
        row = M.mesh_loads(arch, gears["1"], 1000.0, 1000.0)[0]
        self.assertAlmostEqual(row["F_t_sp"], 2461.0, delta=0.5)
        self.assertAlmostEqual(row["F_t_pr"], 4219.0, delta=0.5)
        self.assertAlmostEqual(row["F_t_pr"] / row["F_t_sp"], 36 / 21, places=12)    # 1.71
        self.assertAlmostEqual(row["planets"][0]["F_mesh_tangential"], 6681.0, delta=0.5)   # the ERRATA value: tangential-only reading
        # SPEC v0.5.0 (Fable-2 §236(a)): F_r = F_t tan 20 deg per mesh; hand hypot(6,681, (4,219 - 2,461) tan 20 deg) = 6,711.6 N
        self.assertAlmostEqual(row["F_r_planet"], math.hypot(6681.0, (4219.0 - 2461.0) * math.tan(math.radians(20.0))), delta=1.0)
        self.assertAlmostEqual(row["F_r_planet"], 6711.6, delta=1.0)
        self.assertIsNone(row["F_t_pp"])

    def test_stepped_force_gives_the_ring_torque_back(self):
        arch, gears = B.lenco_cs2_section()
        row = M.mesh_loads(arch, gears["1"], 1000.0, 1000.0)[0]
        self.assertAlmostEqual(3 * row["F_t_pr"] * (79 * 2.0) / 2000, 1000.0, places=6)     # n_p F_pr d_r/2 = T_r

    def test_pack_bracket_is_z_b_z_a(self):
        """BACKLOG 225(b): every compound row of B12 fits its stated ratio with the second-listed planet on the sun, and misses it with the first."""
        rows = [r for r in B.b12()["planetary_set_options_CS2"]["value"] if r["layout"].startswith("compound")]
        self.assertEqual(len(rows), 7)
        for r in rows:
            first, second = r["planets"]
            ok = 1 + (r["sun"] * first) / (second * r["ring"])                   # written out, not through the module
            swapped = 1 + (r["sun"] * second) / (first * r["ring"])
            self.assertLessEqual(abs(ok - r["stated"]), 0.006 + 1e-12, r)
            self.assertGreater(abs(swapped - r["stated"]), 0.05, r)
            self.assertAlmostEqual(M.lenco_section_ratio(r["sun"], r["ring"], second, first), ok, places=12)

    def test_double_star_equal_forces(self):
        st = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0)
        f = M.mesh_forces(st, 100.0)
        F = 2000 * 100.0 / (3 * 62.0)                                     # 1,075.27 N
        self.assertAlmostEqual(f["F_t_sp"], F, places=9)
        self.assertEqual(f["F_t_sp"], f["F_t_pp"])
        self.assertEqual(f["F_t_sp"], f["F_t_pr"])
        self.assertAlmostEqual(3 * F * (85 * 2.0) / 2000, 100.0 * 85 / 31, places=9)      # T_r/T_s = z_r/z_s through F_pr

    def test_double_star_bearing_hand(self):
        """Triangle 29.5, 25.5, 31 modules; A_1 68.17 deg at planet 1, A_2 62.05 deg at planet 2. Two equal tangential forces on an idler:
        planet 1 contacts at the interior angle A_1, so 2 F sin(A_1/2); planet 2 contacts at 180 deg - A_2, so 2 F cos(A_2/2)."""
        st = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, **ALPHA0)        # tangential parts only
        a1, a12, a2 = 29.5, 25.5, 31.0
        A1 = math.acos((a1 ** 2 + a12 ** 2 - a2 ** 2) / (2 * a1 * a12))
        A2 = math.acos((a2 ** 2 + a12 ** 2 - a1 ** 2) / (2 * a2 * a12))
        self.assertAlmostEqual(math.degrees(A1), 68.17, delta=0.01)
        self.assertAlmostEqual(math.degrees(A2), 62.05, delta=0.01)
        F = 2000 * 100.0 / (3 * 62.0)
        p1, p2 = M.planet_bearing_loads(st, 100.0, 0.0)
        self.assertAlmostEqual(p1["F_mesh_sum"], 2 * F * math.sin(A1 / 2), places=8)     # 1,205.2 N
        self.assertAlmostEqual(p2["F_mesh_sum"], 2 * F * math.cos(A2 / 2), places=8)     # 1,842.9 N
        self.assertAlmostEqual(p1["F_mesh_sum"], 1205.2, delta=0.1)
        self.assertAlmostEqual(p2["F_mesh_sum"], 1842.9, delta=0.1)
        self.assertLess(p1["F_mesh_sum"], 2 * F)                          # 2 F_t is wrong for a double-star planet (D-S14-3)

    def test_double_star_torque_on_each_planet_balances(self):
        st = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0)
        g = M.double_star_coefficients(st)
        # planet 1 takes +perp(-e_s) and +perp(e_12): components of the two unit forces must rebuild the sum (1 + e_x, e_y sign) of length 2 sin(A_1/2)
        self.assertAlmostEqual(math.hypot(g["r1"], g["t1"]), 2 * math.sin(math.acos(0.37189) / 2), delta=1e-4)
        self.assertAlmostEqual(math.hypot(g["r2"], g["t2"]), 2 * math.cos(math.acos(0.46869) / 2), delta=1e-4)
        self.assertGreater(g["t1"], 0)                                     # the sum acts in the sense of T_s on planet 1

    def test_double_star_centrifugal_vector_sum(self):
        """|F_mesh + F_cf|^2 = F_mesh^2 + F_cf^2 + 2 F_cf F_radial, with F_radial -F e_y on planet 1, e_y = a_2 sin(theta)/a_12."""
        st = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, m_planet_kg=0.3, **ALPHA0)
        a1, a12, a2 = 29.5, 25.5, 31.0
        th = math.acos((a1 ** 2 + a2 ** 2 - a12 ** 2) / (2 * a1 * a2))
        F = 2000 * 100.0 / (3 * 62.0)
        Fr = -F * a2 * math.sin(th) / a12
        A1 = math.acos((a1 ** 2 + a12 ** 2 - a2 ** 2) / (2 * a1 * a12))
        Fm = 2 * F * math.sin(A1 / 2)
        n_c = 3000.0
        Fcf = 0.3 * (n_c * 2 * math.pi / 60) ** 2 * (a1 * 2.0 / 1000)
        p1 = M.planet_bearing_loads(st, 100.0, n_c)[0]
        self.assertAlmostEqual(p1["F_centrifugal"], Fcf, places=8)
        self.assertAlmostEqual(p1["F_bearing"], math.sqrt(Fm ** 2 + Fcf ** 2 + 2 * Fcf * Fr), places=7)

    def test_double_star_sign_and_side(self):
        st = M.PSet("D", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, **ALPHA0)
        pos, neg = M.planet_bearing_loads(st, 100.0, 0.0), M.planet_bearing_loads(st, -100.0, 0.0)
        self.assertAlmostEqual(pos[0]["F_mesh_radial"], -neg[0]["F_mesh_radial"], places=9)
        st.pp_side = -1
        mir = M.planet_bearing_loads(st, 100.0, 0.0)
        self.assertAlmostEqual(mir[0]["F_mesh_radial"], -pos[0]["F_mesh_radial"], places=9)
        self.assertAlmostEqual(mir[0]["F_mesh_sum"], pos[0]["F_mesh_sum"], places=9)

    # ---- SPEC v0.5.0 / Fable-2 §236(a): full mesh forces (F_t and F_r = F_t tan alpha_wt) -------------------------------------
    def test_6hp26_p3_full_vector_sum_hand(self):
        """6HP26 P3 31/[28, 23]/85, n_p 3, module 2, T_s +-100 Nm, alpha_wt 20 deg: hand values along the lines of action
        (_hand_double_star below, independent of the module): +100 Nm p1 556.9 N, p2 1,439.4 N; -100 Nm p1 1,853.5 N, p2 2,246.3 N.
        Tangential-only (v0.4.0): p1 1,205.2 N, p2 1,842.9 N."""
        for sg, key in ((1, "+"), (-1, "-")):
            st = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0)
            p1, p2 = M.planet_bearing_loads(st, sg * 100.0, 0.0)
            h1, h2 = _hand_double_star(29.5, 25.5, 31.0, 2000 * 100.0 / (3 * 62.0), 20.0, sg)
            self.assertAlmostEqual(p1["F_bearing"], h1, places=6)
            self.assertAlmostEqual(p2["F_bearing"], h2, places=6)
            self.assertAlmostEqual(p1["F_bearing"], B.P3_HAND["full"][key]["p1"], delta=0.06)
            self.assertAlmostEqual(p2["F_bearing"], B.P3_HAND["full"][key]["p2"], delta=0.06)
            self.assertFalse(p1["provisional"] or p2["provisional"])

    def test_separating_part_keeps_its_direction_when_torque_reverses(self):
        st = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0)
        t = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, **ALPHA0)
        for j in (0, 1):
            pos, neg = M.planet_bearing_loads(st, 100.0, 0.0)[j], M.planet_bearing_loads(st, -100.0, 0.0)[j]
            tp = M.planet_bearing_loads(t, 100.0, 0.0)[j]
            # half the sum of the two senses is the separating part, which is the full minus the tangential part
            self.assertAlmostEqual((pos["F_mesh_radial"] + neg["F_mesh_radial"]) / 2, pos["F_mesh_radial"] - tp["F_mesh_radial"], places=9)

    def test_pp_side_mirror(self):
        """A -1 set is the mirror image: at +T_s it carries the loads of the +1 set at -T_s (Fable-2 §236(b) note)."""
        a = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0)
        b = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, pp_side=-1)
        self.assertEqual(M.PSet("x", "S", "R", "C").pp_side, 1)                      # default +1
        for j in (0, 1):
            self.assertAlmostEqual(M.planet_bearing_loads(b, 100.0, 0.0)[j]["F_bearing"], M.planet_bearing_loads(a, -100.0, 0.0)[j]["F_bearing"], places=9)
        self.assertGreater(abs(M.planet_bearing_loads(b, 100.0, 0.0)[0]["F_bearing"] - M.planet_bearing_loads(a, 100.0, 0.0)[0]["F_bearing"]), 1000.0)

    def test_single_star_is_the_collinear_case(self):
        """Same code: equal angles cancel the separating parts (2 F_t exactly, radial 0); unequal angles leave F (tan a_sp - tan a_pr) outward."""
        st = M.PSet("S", "S", "R", "C", "single", 30, 72, 21, n_p=3, m_n=2.0)
        F = 2000 * 100.0 / (3 * 60.0)
        p = M.planet_bearing_loads(st, 100.0, 0.0)[0]
        self.assertAlmostEqual(p["F_bearing"], 2 * F, places=9)
        self.assertAlmostEqual(p["F_mesh_radial"], 0.0, places=9)
        st.alpha_wt_sp, st.alpha_wt_pr = 22.0, 20.0
        p = M.planet_bearing_loads(st, -100.0, 0.0)[0]
        r = F * (math.tan(math.radians(22.0)) - math.tan(math.radians(20.0)))
        self.assertAlmostEqual(p["F_mesh_radial"], r, places=9)
        self.assertAlmostEqual(p["F_mesh_tangential"], -2 * F, places=9)
        self.assertAlmostEqual(p["F_bearing"], math.hypot(2 * F, r), places=9)

    def test_alpha_wt_fallback_is_alpha_t(self):
        """No alpha_wt given: standard centres, alpha_wt = alpha_t = atan(tan alpha_n/cos beta) (S03 step 3)."""
        st = M.PSet("S", "S", "R", "C", "single", 30, 72, 21, beta=30.0)
        self.assertAlmostEqual(st.alpha_wt("sp"), math.degrees(math.atan(math.tan(math.radians(20.0)) / math.cos(math.radians(30.0)))), places=12)
        st.alpha_wt_pr = 21.5
        self.assertEqual(st.alpha_wt("pr"), 21.5)

    def test_provisional_flag(self):
        """BACKLOG 252: 'provisional' is True only on a double-star planet whose sum lacks the radial mesh components."""
        d = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, alpha_n=None)
        self.assertTrue(all(p["provisional"] for p in M.planet_bearing_loads(d, 100.0, 0.0)))
        s = M.PSet("S", "S", "R", "C", "single", 30, 72, 21, n_p=3, m_n=2.0, alpha_n=None)
        self.assertFalse(M.planet_bearing_loads(s, 100.0, 0.0)[0]["provisional"])
        arch, gears, T, n, _ = B.workbook_case()
        row = [r for r in M.mesh_loads(arch, gears["1"], T, n) if r["set"] == "P3"][0]
        self.assertFalse(row["planet_loads_provisional"])
        self.assertTrue(M.FULL_MESH_FORCE_SUM)

    def test_cycles_per_output_revolution_hand(self):
        """Ring held, sun in, carrier out: omega_c 1/3.4; per output revolution the sun passes z_r/z_s = 2.4 relative turns."""
        st = M.PSet("P", "S", "R", "C", "single", 30, 72, 21, n_p=3)
        row = M.mesh_loads(ring_held(st), "H", 100.0, 3000.0)[0]
        self.assertAlmostEqual(row["sun_mesh_cycles_per_output_rev"], 2.4 * 3, places=9)
        self.assertAlmostEqual(row["ring_mesh_cycles_per_output_rev"], 1.0 * 3, places=9)
        self.assertAlmostEqual(row["planet_tooth_cycles_per_output_rev"], 2.4 * 30 / 21, places=9)
        self.assertNotIn("F_t_sp", row)                                    # no module, no force

    def test_per_mesh_rows_by_kind(self):
        arch, gears = B.lenco_cs2_section()
        self.assertEqual([m["mesh"] for m in M.mesh_loads(arch, gears["1"], 1000.0, 1000.0)[0]["meshes"]], ["sun-planet", "planet-ring"])
        a, g, T, n, _ = B.workbook_case()
        rows = M.mesh_loads(a, g["1"], T, n)
        # Fable-3 §266: the long pinion is one row (in P2) and the common ring contact one 'meshes' row (in P2); P3 keeps its short pinion
        self.assertEqual([m["mesh"] for m in rows[2]["meshes"]], ["sun-planet", "planet-planet"])
        self.assertEqual([p["planet"] for p in rows[2]["planets"]], ["p1"])
        self.assertEqual([p["planet"] for p in rows[1]["planets"]], ["P2.p+P3.p2"])
        self.assertEqual([m["mesh"] for m in rows[1]["meshes"]], ["sun-planet", "planet-ring"])


class TestStep4(unittest.TestCase):
    """1- and 2-DOF combinations kept and labelled (L04-050 Tables 2-4; round 8 §183)."""

    def test_l04050_table3(self):
        en = {tuple(e["elements"]): e for e in M.enumerate_gears(B.mm_dht_two_pgs())}
        self.assertEqual(len(en), 8)
        self.assertEqual((en[("B",)]["mode"], en[("B",)]["dof"]), ("eCVT", 1))        # eCVT 1st
        self.assertEqual((en[("B", "C")]["mode"], en[("B", "C")]["dof"]), ("fixed", 0))   # parallel mode
        self.assertEqual((en[("C",)]["mode"], en[("C",)]["dof"]), ("eCVT", 1))        # eCVT 2nd
        self.assertEqual((en[("B", "OWC")]["mode"], en[("B", "OWC")]["dof"]), ("electric", 1))   # electric 1st
        self.assertTrue(en[("B",)]["electric_possible"])                              # electric 2nd: B with the engine off
        self.assertFalse(en[("B", "C")]["electric_possible"])
        self.assertEqual(en[("B", "C", "OWC")]["mode"], "locked")

    def test_two_dof_is_kept_and_flagged(self):
        en = {tuple(e["elements"]): e for e in M.enumerate_gears(B.mm_dht_two_pgs())}
        self.assertEqual((en[()]["dof"], en[()]["mode"]), (2, "eCVT"))
        self.assertTrue(en[()]["flagged"])
        self.assertIsNone(en[()]["ratio"])

    def test_ths_and_dht_templates(self):
        t = {tuple(e["elements"]): e["mode"] for e in M.enumerate_gears(B.ths())}
        self.assertEqual(t, {(): "eCVT", ("OWC",): "electric"})
        d = {tuple(e["elements"]): e["mode"] for e in M.enumerate_gears(B.accord())}
        self.assertEqual(d, {(): "electric", ("K",): "fixed"})                        # L10-071 p. 17: series, then overdrive clutch

    def test_automatics_are_not_relabelled(self):
        en = M.enumerate_gears(B.zf8hp(), 3)
        self.assertEqual(sum(e["mode"] == "fixed" for e in en), 9)
        self.assertFalse(any(e["flagged"] for e in en))


class TestSteps9And10(unittest.TestCase):
    def test_dht_template_as_printed(self):
        """L10-071 p. 17: 8.38 motor to axle, about 2.75 engine to axle, generator 1.94 x engine; 14,000 rpm ~ 128 mph, 60 mph ~ 6,500 rpm, 4,000 rpm ~ 112 mph, axle 13 rpm/mph."""
        a = B.accord()
        v = M.solve_speeds(a, ("K",), {"AXLE": 1.0})["speeds_rpm"]
        self.assertAlmostEqual(v["MOT"], 8.38, delta=0.005)
        self.assertAlmostEqual(v["ENG"], 2.75, delta=0.005)
        self.assertAlmostEqual(abs(v["GEN"] / v["ENG"]), 1.94, delta=0.005)
        self.assertAlmostEqual(M.solve_speeds(a, ("K",), {"AXLE": 13.0 * 60})["speeds_rpm"]["MOT"], 6500.0, delta=50.0)
        self.assertAlmostEqual(M.solve_speeds(a, ("K",), {"ENG": 4000.0})["speeds_rpm"]["AXLE"] / 13.0, 112.0, delta=0.5)
        self.assertAlmostEqual(M.solve_speeds(a, ("K",), {"MOT": 14000.0})["speeds_rpm"]["AXLE"] / 13.0, 128.0, delta=1.0)

    def test_dht_clutch_closing_swing_hand(self):
        """60 mph, axle 780 rpm; K open at 2,000 rpm engine; K closed 780 (49/61)(65/19) = 2,143.5 rpm."""
        r = M.mode_change_check(B.accord(), (), ("K",), {"AXLE": 780.0, "ENG": 2000.0}, T_in=200.0)
        n1 = 780.0 * (49 / 61) * (65 / 19)
        self.assertAlmostEqual(n1, 2143.5, delta=0.1)
        self.assertAlmostEqual(r["swing"]["ENG"]["swing_rpm"], n1 - 2000.0, places=6)
        self.assertAlmostEqual(r["swing"]["GEN"]["swing_rpm"], -(66 / 34) * (n1 - 2000.0), places=6)
        self.assertAlmostEqual(r["swing"]["MOT"]["swing_rpm"], 0.0, places=6)         # fixed motor ratio: no swing
        self.assertEqual(r["oncoming"], ["K"])
        self.assertAlmostEqual(r["to_S12"]["K"]["dw_0_rad_s"], (n1 - 2000.0) * 2 * math.pi / 60, places=6)
        self.assertAlmostEqual(r["to_S12"]["K"]["T_c_Nm"], 200.0, places=6)           # the clutch carries the engine torque

    def test_change_into_a_non_fixed_mode_leaves_T_c_open(self):
        a = B.mm_dht_two_pgs()
        r = M.mode_change_check(a, ("B", "C"), ("B",), {"OUT": 1000.0}, {"OUT": 1000.0, "ICE": 2000.0}, T_in=100.0)
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["offgoing"], ["C"])
        self.assertAlmostEqual(r["swing"]["EM2"]["swing_rpm"], 0.0, places=6)         # EM2 stays tied to the output while B holds
        self.assertTrue(math.isnan(M.solve_speeds(a, ("B",), {"OUT": 1000.0})["speeds_rpm"]["ICE"]))

    def test_mechanical_point_hand(self):
        """i_0 = -78/30: MG1 stands still at n_r/n_e = (1 - i_0)/(-i_0) = 1 + 30/78 (D-S14-2: 1.385)."""
        a = M.ths_single_mode(30, 23, 78, 4)
        self.assertAlmostEqual(M.mechanical_point(a, (), "MG1"), 1 + 30 / 78, places=9)

    def test_lenco_stack_rule(self):
        """B12 gear_ratio_rule: 1.37, 1.37, 1.31 gives 2.459, 1.795, 1.31, 1.00."""
        arch, gears = B.lenco_example()
        got = [M.kinematics(arch, ap)["ratio"] for ap in gears.values()]
        for a, b in zip(got, (2.459, 1.795, 1.31, 1.0)):
            self.assertAlmostEqual(a, b, delta=0.0005)

    def test_predefined_names(self):
        for n in ("Simpson", "Ravigneaux", "Lepelletier", "8HP", "THS", "Lenco", "DHT"):
            self.assertIsNotNone(M.predefined(n))
        with self.assertRaises(NotImplementedError):
            M.predefined("10R80")                                                     # no layout held, BACKLOG 142

    def test_template_gear_pairs_carry_no_mesh_row(self):
        self.assertEqual(M.mesh_loads(B.accord(), ("K",), 100.0, 1000.0), [])


def two_gear_set():
    st = M.PSet("P", "S", "R", "C", "single", 30, 72, 21, n_p=3)
    return M.Architecture("t", [st], {"H": ("brake", "R"), "L": ("clutch", "S", "C")}, "S", "C")


class TestSynthesisRejections(unittest.TestCase):
    """Step 5(c)-(f), review D-S14-7."""

    def test_ratio_tolerance(self):
        a = two_gear_set()
        r = M.synthesise(a, {"1": "H"}, {"1": 3.4137})
        self.assertEqual(r["ratio_tol"], 0.01)                                        # CAL_S14_ratio_tol
        self.assertTrue(r["best"] and all(b["max_abs_error"] <= 0.01 for b in r["best"]))
        t = M.synthesise(a, {"1": "H"}, {"1": 3.4137}, ratio_tol=1e-7)
        self.assertGreater(t["n_rejected"]["ratio_tol"], 0)
        self.assertEqual(t["best"], [])

    def test_ratios_must_fall_gear_by_gear(self):
        a = two_gear_set()
        good = M.synthesise(a, {"1": "H", "2": "L"}, {"1": 3.4, "2": 1.0})
        bad = M.synthesise(a, {"1": "L", "2": "H"}, {"1": 1.0, "2": 3.4})
        self.assertTrue(good["best"])
        self.assertEqual(good["n_rejected"]["monotone"], 0)
        self.assertEqual(bad["best"], [])
        self.assertGreater(bad["n_rejected"]["monotone"], 0)

    def test_steps_rule_is_s01s(self):
        """Fable-2 §236(c): non-increasing progression steps, overdrive steps exempt (S01 §7 v0.2), 8+-speed AT steps 1-3 only (v0.3)."""
        hp8 = [4.714, 3.143, 2.106, 1.667, 1.285, 1.0, 0.839, 0.667]                  # 8HP70 (B3): steps 1.50, 1.49, 1.26, 1.30, ...
        r = M.steps_rule(hp8)
        self.assertTrue(r["pass"])
        self.assertEqual(r["info_increases"], [3])                                    # step 3 -> 4 (1.26 -> 1.30) INFO, as S01 says of the 8HP
        self.assertFalse(M.steps_rule([4.0, 3.0, 2.0, 1.5, 1.2, 1.0])["pass"])         # step 2 (1.50) above step 1 (1.33)
        self.assertTrue(M.steps_rule([3.0, 2.0, 1.5, 1.2, 0.8])["pass"])              # last step 1.50 into an overdrive gear: exempt
        self.assertFalse(M.steps_rule([1.0, 3.4])["pass"])                            # ratios must fall
        sys.path.insert(0, os.path.join(SHEET, "..", "S01_vehicle-targets-and-ratios"))
        import s01_vehicle_targets_ratios as S01                                      # S01's own rule as the oracle
        for rs in (hp8, [4.0, 3.0, 2.0, 1.5, 1.2, 1.0], [3.0, 2.0, 1.5, 1.2, 0.8]):
            self.assertEqual(M.steps_rule(rs)["pass"], S01.step_criteria(rs, 3.0, arch="AT")["progression_ok"], rs)

    def test_synthesis_rejects_on_the_steps_rule(self):
        a = two_gear_set()
        bad = M.synthesise(a, {"1": "L", "2": "H"}, {"1": 1.0, "2": 3.4})
        self.assertGreater(bad["n_rejected"]["monotone"], 0)

    def test_handover_ends_at_t_ip(self):
        mc = M.mode_change_check(B.accord(), (), ("K",), {"AXLE": 780.0, "ENG": 2000.0}, T_in=200.0)
        self.assertIn("t_ip", mc["to_S12"]["K"]["handover_end"])

    def test_package_limit_on_the_ring(self):
        a = two_gear_set()
        free = M.synthesise(a, {"1": "H"}, {"1": 3.4})
        self.assertEqual(free["package"], "not set")
        ring = min(c["z_r"] for b in free["best"] for c in b["sets"].values())
        over = M.synthesise(a, {"1": "H"}, {"1": 3.4}, m_n=2.0, d_ring_max=2.0 * ring - 1)
        self.assertEqual(over["best"], [])
        self.assertGreater(over["n_rejected"]["package"], 0)

    def test_neighbour_margin_two_teeth(self):
        """18/30/78, n_p 4: 48 sin 45 deg - 32 = 1.94 modules: clear of the neighbour, inside the margin of step 5(c)."""
        st = M.PSet("P", "S", "R", "C", "single", 18, 78, 30, n_p=4)
        c = M.conditions(st)
        self.assertAlmostEqual(c["neighbour_clearance_modules"], 48 * math.sin(math.pi / 4) - 32, places=12)
        self.assertTrue(c["neighbour"])
        self.assertFalse(c["neighbour_margin_ok"])
        got = M.candidates("single", -78 / 18, window=1e-6, zs=(18, 18), keep=20)
        self.assertFalse(any(k["z_p"] == 30 and k["n_p"] == 4 for k in got))

    def test_planets_stop_at_40(self):
        got = M.candidates("single", -5.6, window=0.05, zs=(17, 30), keep=200)
        self.assertTrue(got)
        self.assertLessEqual(max(k["z_p"] for k in got), 40)


class TestRunAndSchema(unittest.TestCase):
    def test_conditions_cover_sets_given_by_i0(self):
        a, g, T, n, _ = B.workbook_case()
        r = M.run(a, g, T, n, eta_ext=0.97, eta_int=0.99)
        self.assertEqual([c["set"] for c in r["conditions"]], ["P1", "P2", "P3"])       # D-S14 tabs: Planets was empty
        self.assertEqual(r["conditions"][1]["coaxial_diff_teeth"], 85 - 38 - 2 * 23)

    def test_b8_note_names_both_points(self):
        src = open(os.path.join(SHEET, "run_benchmark.py"), encoding="utf-8").read()
        self.assertIn("ring/engine 0.75", src)
        self.assertIn("ring/engine 1.75", src)

    def test_schema_outputs_carry_source_and_confidence(self):
        sc = json.load(open(os.path.join(SHEET, "schema.json"), encoding="utf-8"))
        self.assertEqual(sc["version"], M.VERSION)
        outs = sc["properties"]["outputs"]["properties"]
        for k in ("speeds", "member_torques", "element_torques", "open_element_dn", "mesh_loads", "conditions"):
            self.assertIn(k, outs)
        for k, v in outs.items():
            self.assertIn("x-source", v, k)
            self.assertIn("x-confidence", v, k)


ALPHA0 = {"alpha_wt_sp": 0.0, "alpha_wt_pp": 0.0, "alpha_wt_pr": 0.0}


def _hand_double_star(a1, a12, a2, F, alpha_deg, sg):
    """Hand construction for the tests: planet 1 at (a1, 0), planet 2 at a2 (cos th, sin th), th by the law of cosines. Each mesh force
    is the normal force F/cos alpha along the line of action, i.e. the tangential direction turned by alpha away from the contact;
    the tangential sense at the second contact of a planet is the one that balances the moment of the first. Returns |sum| per planet."""
    th = math.acos((a1 ** 2 + a2 ** 2 - a12 ** 2) / (2 * a1 * a2))
    p2 = (a2 * math.cos(th), a2 * math.sin(th))
    al = math.radians(alpha_deg)

    def cross(u, v):
        return u[0] * v[1] - u[1] * v[0]

    def normal_force(n, t):
        for ang in (al, -al):
            v = (math.cos(ang) * t[0] - math.sin(ang) * t[1], math.sin(ang) * t[0] + math.cos(ang) * t[1])
            if v[0] * n[0] + v[1] * n[1] < 0:
                return (F / math.cos(al) * v[0], F / math.cos(al) * v[1])

    def second(n, m_first):
        t = (-n[1], n[0])
        return t if cross(n, t) * m_first < 0 else (-t[0], -t[1])
    nS = (-1.0, 0.0)
    fS = normal_force(nS, (0.0, float(sg)))
    ln = math.hypot(p2[0] - a1, p2[1])
    e = ((p2[0] - a1) / ln, p2[1] / ln)
    fP = normal_force(e, second(e, cross(nS, fS)))
    q = (-fP[0], -fP[1])
    u = (p2[0] / a2, p2[1] / a2)
    fR = normal_force(u, second(u, cross((-e[0], -e[1]), q)))
    return math.hypot(fS[0] + fP[0], fS[1] + fP[1]), math.hypot(q[0] + fR[0], q[1] + fR[1])


def _close(a, b):
    return abs(a - b) <= 5e-5 * max(abs(a), abs(b), 1e-9) or abs(a - b) < 1e-9


def _spec_tabs():
    spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
    return set(re.findall(r"`([^`]+)`", re.search(r"Workbook: (.*)", spec).group(1)))


def recalc_or_fail(x, out):
    """A skipped agreement test is not a pass: no LibreOffice is a failure."""
    from sheetkit import recalc_with_libreoffice
    rp = recalc_with_libreoffice(x, out)
    if rp is None:
        raise AssertionError("LibreOffice not available: the agreement test cannot run, so S14 is not built")
    return rp


class TestNoLibreOfficeFails(unittest.TestCase):
    def test_none_from_recalc_is_a_failure(self):
        with mock.patch("sheetkit.recalc_with_libreoffice", return_value=None):
            with self.assertRaises(AssertionError):
                recalc_or_fail("x.xlsx", "out")


class Book:
    """Reading helpers over a recalculated workbook."""

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def mesh_rows(self):
        ws = self.wb["MeshLoads"]
        hdr = [c.value for c in ws[2]]
        out = {}
        for row in ws.iter_rows(min_row=3, values_only=True):
            if row[0] is None or row[2] not in ("single", "double", "stepped"):
                continue
            out[(str(row[0]), row[1])] = dict(zip(hdr, row))
        return out

    def planet_rows(self):
        ws = self.wb["Planets"]
        first = self.layout["planets_first"]
        hdr = [c.value for c in ws[first - 1]]
        return {(str(r[0]), r[1], r[2]): dict(zip(hdr, r)) for r in ws.iter_rows(min_row=first, values_only=True) if r[0] is not None}

    def compare_mesh_and_planets(self, arch, gears, T, n):
        rows, prow = self.mesh_rows(), self.planet_rows()
        cnt = 0
        for g, ap in gears.items():
            for m in M.mesh_loads(arch, ap, T, n):
                w = rows[(g, m["set"])]
                for k in ("T_s", "T_r", "T_c", "n_sun_rel_carrier", "n_ring_rel_carrier", "n_planet_rel_carrier", "n_planet2_rel_carrier", "n_carrier", "d_s", "K_gamma",
                          "F_t_sp", "F_t_pp", "F_t_pr", "sun_mesh_cycles_per_output_rev", "ring_mesh_cycles_per_output_rev", "planet_tooth_cycles_per_output_rev",
                          "planet2_tooth_cycles_per_output_rev"):
                    if m.get(k) is None:
                        continue
                    self.assertTrue(_close(w[k], m[k]), (g, m["set"], k, w[k], m[k]))
                    cnt += 1
                for p in m["planets"]:
                    w = prow[(g, m["set"], p["planet"])]
                    for k in ("F_mesh_tangential", "F_mesh_radial", "F_mesh_sum", "F_centrifugal", "F_bearing"):
                        self.assertTrue(_close(w[k], p[k]), (g, m["set"], p["planet"], k, w[k], p[k]))
                        cnt += 1
                    self.assertTrue(_close(w["r_c [m]"], p["r_c_m"]))
                    if p.get("shared"):
                        self.assertTrue(_close(w["ring-mesh F_t, one contact [N] (shared planet, Fable-3 §266)"], p["ring_mesh"]["F_t"]))
                        cnt += 1
        return cnt


class TestWorkbookAgreement(Book, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        cls.case = B.workbook_case()
        x = X.export(None, os.path.join(tmp, "S14_test.xlsx"))
        cls.layout = X.export.layout
        cls.wb = load_workbook(recalc_or_fail(x, os.path.join(tmp, "r")), data_only=True)
        cls.wf = load_workbook(x)

    def test_tab_set_matches_spec(self):
        """SPEC_CONVENTIONS v0.2: compared as sets of tab names, not in order."""
        self.assertEqual(set(self.wf.sheetnames), _spec_tabs())
        self.assertEqual(len(_spec_tabs()), 11)

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_agrees(self):
        arch, gears, T, n, lbl = self.case
        for g, ap in gears.items():
            pf = M.power_flow(arch, ap, T, n, 0.97, 0.99)
            self.assertTrue(_close(self.nm(f"g{g}_ratio"), pf["ratio"]), g)
            self.assertTrue(_close(self.nm(f"g{g}_eta"), pf["eta"]), (g, self.nm(f"g{g}_eta"), pf["eta"]))
            self.assertTrue(_close(self.nm(f"g{g}_tout"), pf["torques_lossless"]["T_out"]), g)

    def test_speeds_tab_agrees(self):
        arch, gears, T, n, lbl = self.case
        ws = self.wb["Speeds"]
        hdr = [c.value for c in ws[2]]
        for i, (g, ap) in enumerate(gears.items(), start=3):
            om = M.kinematics(arch, ap)["omega"]
            for k, node in enumerate(hdr[3:], start=3):
                if node not in om:
                    continue
                self.assertTrue(_close(ws.cell(row=i, column=k + 1).value, om[node] * n), (g, node))

    def test_mesh_loads_and_planets_agree(self):
        arch, gears, T, n, lbl = self.case
        self.assertGreater(self.compare_mesh_and_planets(arch, gears, T, n), 300)

    def test_conditions_agree(self):
        arch, gears, T, n, lbl = self.case
        ws = self.wb["Planets"]
        got = {ws.cell(row=r, column=1).value: r for r in range(4, 4 + len(arch.sets))}
        for st in arch.sets:
            c, r = M.conditions(st), got[st.name]
            self.assertTrue(_close(ws.cell(row=r, column=6).value, c["neighbour_clearance_modules"]), st.name)
            self.assertEqual(ws.cell(row=r, column=5).value == 0, c["assembly"], st.name)
            self.assertEqual(bool(ws.cell(row=r, column=7).value), c["neighbour_margin_ok"], st.name)
            if st.kind == "single":
                self.assertEqual(ws.cell(row=r, column=3).value, c["coaxial_diff_teeth"])
                self.assertEqual(bool(ws.cell(row=r, column=10).value), c["hunting"])

    def test_cs2_hand_block(self):
        self.assertAlmostEqual(self.nm("hc_Fsp"), 2461.0, delta=0.5)
        self.assertAlmostEqual(self.nm("hc_Fpr"), 4219.0, delta=0.5)
        self.assertAlmostEqual(self.nm("hc_Ft"), 6681.0, delta=0.5)                   # ERRATA, tangential-only
        self.assertAlmostEqual(self.nm("hc_Fb"), 6711.6, delta=1.0)                   # with F_r at 20 deg (Fable-2 §236(a))
        self.assertAlmostEqual(self.nm("hc_chk"), 1000.0, places=6)
        self.assertLessEqual(abs(self.nm("hc_i") - 1.16), 0.006)
        arch, gears = B.lenco_cs2_section()
        m = M.mesh_loads(arch, gears["1"], 1000.0, 1000.0)[0]
        self.assertTrue(_close(self.nm("hc_Fb"), m["F_r_planet"]))

    def test_step_9_and_10_blocks(self):
        t = B.b8()["power_split_planetary_teeth"]["value"]
        self.assertEqual((t["sun"], t["ring"]), (B.THS_TEETH["sun"], B.THS_TEETH["ring"]))
        st = M.PSet("PS", "MG1", "RING", "ENG", "single", t["sun"], t["ring"], t["pinion"], n_p=t["n_planets"])
        ps = M.power_split(st, 2000.0, 1500.0, 100.0)
        self.assertTrue(_close(self.nm("ps_Pel"), ps["P_el_kW"]))
        self.assertTrue(_close(self.nm("ps_ns"), ps["n_MG1"]))
        self.assertTrue(_close(self.nm("ps_mech"), ps["mechanical_point_ring_over_engine"]))
        mc = M.mode_change_check(B.accord(), (), ("K",), {"AXLE": 780.0, "ENG": 2000.0}, T_in=200.0)
        self.assertTrue(_close(self.nm("mc_se"), mc["swing"]["ENG"]["swing_rpm"]))
        self.assertTrue(_close(self.nm("mc_sg"), mc["swing"]["GEN"]["swing_rpm"]))
        self.assertTrue(_close(self.nm("mc_w0"), mc["to_S12"]["K"]["dw_0_rad_s"]))
        self.assertTrue(_close(self.nm("mc_Tc"), mc["to_S12"]["K"]["T_c_Nm"]))

    def test_benchmark_live_rows_pass(self):
        ws = self.wb["Benchmark"]
        rows = [ws.cell(row=r, column=7).value for r in range(4, self.layout["bench_live_end"] + 1)]
        self.assertEqual(len(rows), 14 + 23 + 8)
        self.assertEqual(set(rows), {"PASS"})

    def test_live_tabs_hold_formulas(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        for tab, k in (("MeshLoads", 300), ("Planets", 200), ("Benchmark", 100), ("Speeds", 50), ("Gears", 100), ("Torques", 50), ("ToothCounts", 5)):
            self.assertGreater(n(tab), k, tab)


class TestWorkbookStepped(Book, unittest.TestCase):
    """The same writer on the Lenco stepped section: MeshLoads and Planets by set kind, recalculated and against the module."""

    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        cls.arch, cls.gears = B.lenco_cs2_section()
        x = X.export((cls.arch, cls.gears, 1000.0, 1000.0, "Lenco CS2 hand case"), os.path.join(tmp, "S14_step.xlsx"), synth=False)
        cls.layout = X.export.layout
        cls.wb = load_workbook(recalc_or_fail(x, os.path.join(tmp, "r")), data_only=True)

    def test_mesh_loads_and_planets_agree(self):
        self.assertGreater(self.compare_mesh_and_planets(self.arch, self.gears, 1000.0, 1000.0), 30)

    def test_first_gear_hand_values(self):
        w = self.mesh_rows()[("1", "L1")]
        self.assertAlmostEqual(w["F_t_sp"], 2461.0, delta=0.5)
        self.assertAlmostEqual(w["F_t_pr"], 4219.0, delta=0.5)
        self.assertAlmostEqual(self.planet_rows()[("1", "L1", "p")]["F_mesh_tangential"], 6681.0, delta=0.5)
        self.assertAlmostEqual(self.planet_rows()[("1", "L1", "p")]["F_bearing"], 6711.6, delta=1.0)


def long_pinion_hand(T_s2, T_s3, n_c, m=2.0, mass=0.25, alpha=20.0, n_p=3):
    """Hand construction of the 6HP26 long pinion as one body (Fable-3 §266), written from the geometry, not from the module.
    Carrier frame: short pinion p1 of P3 at a_1 (1, 0); long pinion at a_2 (cos phi, sin phi), phi from the law of cosines on the
    S14.3 centre distances a_1 = (31+28)/2, a_12 = (28+23)/2, a_2 = (85-23)/2 [module], pp_side +1 (counter-clockwise, Fable-3 §267).
    Forces on the long pinion: large sun +F2 t (a positive sun torque pushes the planet in the sun's positive sense); short pinion
    -F3 perp(e), e the unit vector p1 -> long pinion (the moment balance on p1 under the small sun's +F3 t'); ring (F2 - F3) t (moment
    balance of each set's share, then the one contact's signed sum). Separating: F2 tan a outward from the large sun, F3 tan a along +e
    away from the short pinion, |F2 - F3| tan a inward at the ring (one contact). F_cf = m w^2 a_2 m. F = 2000 T/(n_p d), K_gamma 1."""
    F2 = 2000 * T_s2 / (n_p * 38 * m)
    F3 = 2000 * T_s3 / (n_p * 31 * m)
    a1, a12, a2 = 29.5, 25.5, 31.0
    phi = math.acos((a1 ** 2 + a2 ** 2 - a12 ** 2) / (2 * a1 * a2))
    r = complex(math.cos(phi), math.sin(phi))
    t = 1j * r
    e = (a2 * r - a1) / abs(a2 * r - a1)
    ta = math.tan(math.radians(alpha))
    F = F2 * t + F2 * ta * r - F3 * 1j * e + F3 * ta * e + (F2 - F3) * t - abs(F2 - F3) * ta * r
    w = n_c * 2 * math.pi / 60
    F += mass * w ** 2 * a2 * m / 1000 * r
    return abs(F), abs(F2 - F3)


class TestSharedPlanet(unittest.TestCase):
    """SPEC v0.5.1(a), Fable-3 §266: one row per physical planet. Operating point (BACKLOG 273(a) leaves it open; taken from review
    2026-11-07_batch10a.md D-S14-8): the sheet's 6HP26 workbook case, 400 N m at 4,500 rpm, module 2 mm, planet 0.25 kg, n_p 3; gear 2
    (and gear 3); the long pinion. Sun torques and carrier speed from L01-037 Tables 5-6 (gear 2: T_S2 326.7, T_S3 608.3 N m, n_C 1,331
    rpm; gear 3: 212.6, 395.8 N m, 2,959 rpm)."""

    @classmethod
    def setUpClass(cls):
        a, g, T, n, _ = B.workbook_case()
        cls.rows = {k: {r["set"]: r for r in M.mesh_loads(a, g[k], T, n)} for k in ("1", "2", "3")}

    def body(self, gear):
        return self.rows[gear]["P2"]["planets"][0]

    def test_one_row_per_physical_planet(self):
        for gear in ("1", "2", "3"):
            names = [p["planet"] for r in self.rows[gear].values() for p in r.get("planets", [])]
            self.assertEqual(names.count("P2.p+P3.p2"), 1)
            self.assertNotIn("p2", names)
            self.assertEqual([p["planet"] for p in self.rows[gear]["P2"]["planets"]], ["P2.p+P3.p2"])
            self.assertFalse(self.body(gear)["provisional"])

    def test_gear2_hand_value(self):
        hand, ring = long_pinion_hand(326.7, 608.3, 1331.0)
        self.assertAlmostEqual(hand, 7124.0, delta=5.0)        # the hand value itself, for the record
        self.assertAlmostEqual(self.body("2")["F_bearing"], hand, delta=hand * 1e-3)
        ring_row = [m for m in self.rows["2"]["P2"]["meshes"] if m["mesh"] == "planet-ring"][0]
        self.assertAlmostEqual(ring_row["F_t"], ring, delta=ring * 1e-3)
        self.assertAlmostEqual(ring_row["F_t"], 3675.0, delta=3.0)    # review D-S14-8: one contact, 3,675 N
        # from the ring torque: |T_R2 + T_R3| = |731.8 - 1666.8| N m on n_p 3 at d_r = 170 mm (review: 3,667 N, the rounded-alpha case)
        self.assertAlmostEqual(2000 * abs(731.8 - 1666.8) / (3 * 170.0), 3667.0, delta=1.0)

    def test_gear3_hand_value(self):
        hand, ring = long_pinion_hand(212.6, 395.8, 2959.0)
        self.assertAlmostEqual(self.body("3")["F_bearing"], hand, delta=hand * 1e-3)
        ring_row = [m for m in self.rows["3"]["P2"]["meshes"] if m["mesh"] == "planet-ring"][0]
        self.assertAlmostEqual(ring_row["F_t"], 2391.0, delta=3.0)    # review D-S14-8

    def test_one_sun_loaded_equals_that_sets_planet(self):
        """Gear 1: only the small sun is loaded, so the body is P3's planet 2 alone (its F_cf at a_2 as before)."""
        hand, _ = long_pinion_hand(0.0, 608.3, 0.0)
        self.assertAlmostEqual(self.body("1")["F_bearing"], hand, delta=hand * 1e-3)

    def test_ruling_value_7124(self):
        """Fable-4 §277 test value 7,124 N (gear 2), superseding the Fable-3 §266 5,130 N (which counted the ring's separating force once
        per set): ring contact 3,675 N, one separating force |F2 - F3| tan a = 1,338 N. SPEC v0.5.2 §8."""
        self.assertAlmostEqual(self.body("2")["F_bearing"], 7124.0, delta=7.124)
        ring_row = [m for m in self.rows["2"]["P2"]["meshes"] if m["mesh"] == "planet-ring"][0]
        self.assertAlmostEqual(ring_row["F_t"], 3675.0, delta=3.7)


class TestAlphaFallbackAndPpSide(unittest.TestCase):
    def test_fallback_flagged(self):
        """Fable-3 §255: the 20 deg fallback is accepted and every mesh that used it is flagged."""
        st = simple(m_n=2.0, n_p=3)
        row = M.mesh_loads(ring_held(st), "H", 100.0, 3000.0)[0]
        self.assertTrue(all(m["alpha_wt_fallback"] for m in row["meshes"]))
        self.assertTrue(row["alpha_wt_fallback_used"])
        self.assertEqual(row["planets"][0]["alpha_wt_fallback"], {"sp": True, "pr": True})
        st2 = simple(m_n=2.0, n_p=3, alpha_wt_sp=21.0)
        row2 = M.mesh_loads(ring_held(st2), "H", 100.0, 3000.0)[0]
        self.assertEqual([m["alpha_wt_fallback"] for m in row2["meshes"]], [False, True])

    def test_pp_side_documented(self):
        """Fable-3 §267: +1 = counter-clockwise from the sun-planet-1 line, seen from the input end; in the docstring and the schema."""
        self.assertIn("counter-clockwise seen from the input end", M.planet_bearing_loads.__doc__)
        sch = json.load(open(os.path.join(SHEET, "schema.json"), encoding="utf-8"))
        self.assertIn("counter-clockwise seen from the input end", json.dumps(sch, ensure_ascii=False))


class TestLevers(unittest.TestCase):
    def test_exports_leave_levers_unchanged_in_git(self):
        """A test export goes to a temporary path; levers/ is written only by the workbook's own export."""
        import export_workbook as X
        tmp = tempfile.mkdtemp()
        arch, gears = B.lenco_cs2_section()
        X.export((arch, gears, 1000.0, 1000.0, "t"), os.path.join(tmp, "t.xlsx"), synth=False)
        out = subprocess.run(["git", "status", "--porcelain", "--", "levers"], cwd=SHEET, capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.strip(), "")


if __name__ == "__main__":
    unittest.main()
