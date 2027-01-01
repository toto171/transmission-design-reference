"""S03 acceptance tests (SPEC v0.3 header and §8). Run: python3 -m unittest discover -s tests (SHEETS_SKIP_LO=1 skips LibreOffice)."""
import math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s03_gear_macro_geometry as M  # noqa: E402
from benchmark_cases import L07001, l07001_pair, IN, workbook_case  # noqa: E402


class TestWorkedExample(unittest.TestCase):
    """L07-001 Table 4 to 0.01 mm (table printed in inches to 4 decimals; the centre distance and clearances of the
    shifted set are printed to 0.01 in, so they are compared at that resolution, 0.254 mm / 2)."""

    def test_table4(self):
        for cfg, v in L07001.items():
            g = M.geometry(l07001_pair(cfg))
            for key, ours in (("rf1", g["df1"] / 2), ("rf2", g["df2"] / 2), ("ra1", g["da1_unshortened"] / 2),
                              ("ra2", g["da2_unshortened"] / 2)):
                self.assertAlmostEqual(ours, v[key] * IN, delta=0.01, msg=f"{cfg} {key}")
            tol = 0.01 if cfg == "without" else 0.005 * IN      # 6.78 and 0.01 printed to 2 decimals (inches)
            self.assertAlmostEqual(g["a"], v["a"] * IN, delta=tol, msg=f"{cfg} a")
            self.assertAlmostEqual(g["clearance1_unshortened"], v["c1"] * IN, delta=tol)
            self.assertAlmostEqual(g["clearance2_unshortened"], v["c2"] * IN, delta=tol)

    def test_contact_ratio_unshifted_hand(self):
        # standard spur 25/40, m 5.08, 20 deg, ha* 1: eps_alpha by hand (S03.4 written out) = 1.6626
        g = M.geometry(l07001_pair("without"))
        m, a20 = 0.2 * IN, math.radians(20)
        rb1, rb2, ra1, ra2 = 12.5 * m * math.cos(a20), 20 * m * math.cos(a20), 13.5 * m, 21 * m
        e = (math.sqrt(ra1**2 - rb1**2) + math.sqrt(ra2**2 - rb2**2) - 32.5 * m * math.sin(a20)) / (math.pi * m * math.cos(a20))
        self.assertAlmostEqual(g["eps_alpha"], e, places=9)
        self.assertAlmostEqual(g["eps_alpha"], 1.6626, places=3)


class TestMethod(unittest.TestCase):
    def test_inverse_involute_10_to_35(self):
        for d in range(10, 36):
            a = math.radians(d)
            self.assertAlmostEqual(M.inv_inverse(M.inv(a), math.radians(20)), a, places=12)

    def test_centre_distance_round_trip_helical(self):
        p = M.GearPair(19, 41, 2.25, 28.0, 17.5, x1=0.35, x2=0.12)
        a, awt = M.centre_distance_for_shift(p, 0.47)
        awt2, xs = M.profile_shift_for_centre_distance(p, a)
        self.assertAlmostEqual(xs, 0.47, places=10)
        self.assertAlmostEqual(awt2, awt, places=12)

    def test_checks_fire_on_bad_input(self):
        p = M.GearPair(9, 40, 3.0, 0.0, 20.0, x1=-0.3, x2=0.0)          # undercut pinion
        names = [c["check"] for c in M.checks(p, M.geometry(p)) if not c["ok"]]
        self.assertIn("undercut pinion (z_n >= z_n,min)", names)
        q = M.GearPair(14, 30, 2.0, 0.0, 20.0, x1=1.2, x2=0.0)          # pointed pinion tip
        g = M.geometry(q)
        self.assertLess(g["s_an1"], 0.4 * 2.0)
        self.assertIn("tip thickness pinion >= CAL_S03_tip_thickness_min",
                      [c["check"] for c in M.checks(q, g) if not c["ok"]])

    def test_axial_direction_hand_drawn(self):
        # RH driving pinion turning CCW seen from +z: right thumb along +z -> thrust on the pinion +z, on the wheel -z.
        self.assertEqual(M.axial_sign("R", +1, True), +1)
        self.assertEqual(M.axial_sign("L", +1, True), -1)
        self.assertEqual(M.axial_sign("R", -1, True), -1)
        p = M.GearPair(20, 40, 2.0, 25.0, x1=0, x2=0, hand1="R")
        f = M.mesh_forces(M.geometry(p), p, 100.0, 1000.0, +1, True)
        self.assertEqual((f["F_a1_dir"], f["F_a2_dir"]), (1, -1))
        self.assertAlmostEqual(f["F_a"], f["F_t"] * math.tan(math.radians(25)), places=9)

    def test_backlash_S03_9(self):
        p = M.GearPair(20, 40, 2.0, 30.0, 20.0, x1=0.2, x2=0.1, E_sn1=-0.04, E_sn2=-0.06, da_tol=0.03)
        g = M.geometry(p)
        exp = 0.10 * math.cos(math.radians(20)) + 2 * 0.03 * math.sin(g["alpha_wt"]) * math.cos(g["beta_b"])
        self.assertAlmostEqual(g["j_bn"], exp, places=12)

    def test_presize_units_and_Zbeta(self):
        r = M.presize_centre_distance(100.0, 2.0, 0.0)
        self.assertAlmostEqual(M.Z_beta(0.0), 1.0)
        d1 = (2 * 100e3 * 1.6 * 3 * (189.8 * r["Z_H"] * r["Z_eps"]) ** 2 / (0.8 * 2 * 1400 ** 2)) ** (1 / 3)
        self.assertAlmostEqual(r["d1_min"], d1, places=9)
        self.assertEqual(r["Z_NT"], 1.0)

    def test_Zbeta_L07009(self):
        # L07-009 ISO 6336:2006 print-out, set 1: beta 18 deg -> Z_beta 1.0254
        self.assertAlmostEqual(M.Z_beta(math.radians(18.0)), 1.0254, places=4)


class TestPeakBasis(unittest.TestCase):
    """SPEC v0.3 header (BACKLOG 84/89): peak rating -> Z_NT at CAL_S03_peak_cycles on the Eh curve."""

    def test_ZNT_points(self):
        self.assertAlmostEqual(M.Z_NT_presize(1e5), 1.6)
        self.assertAlmostEqual(M.Z_NT_presize(5e7), 1.0)
        self.assertAlmostEqual(M.Z_NT_presize(1e3), 1.6)
        self.assertAlmostEqual(M.Z_NT_presize(1e9), 1.0)
        self.assertAlmostEqual(M.Z_NT_presize(1e6), 1.344, delta=0.002)    # ruling §106: power law, 1.344
        self.assertAlmostEqual(M.Z_NT_presize(1e6), 1.6 * 10 ** (math.log(1 / 1.6) / math.log(500)), places=12)

    def test_peak_scales_a_by_ZNT_power(self):
        r0 = M.presize_centre_distance(600.0, 2.0, 25.0)
        r1 = M.presize_centre_distance(600.0, 2.0, 25.0, basis="peak")
        self.assertAlmostEqual(r1["a_exact"] / r0["a_exact"], r1["Z_NT"] ** (-2 / 3), places=12)
        with self.assertRaises(ValueError):
            M.presize_centre_distance(600.0, 2.0, basis="x")

    def test_tr6060_80_to_86(self):
        from benchmark_cases import b1_inputs
        bi = b1_inputs()
        for app in ("Camaro SS", "Camaro ZL1", "Challenger Hellcat"):
            T, i1 = bi["ratings"][app]
            a = M.layshaft_centre_distance(T, i1, basis="peak")["a_exact"]
            self.assertTrue(80.0 <= a <= 87.5, (app, a))       # ruling §106: 79.7-87.0 over all six
            self.assertLessEqual(abs(a / 85 - 1), 0.10)


class TestShafts(unittest.TestCase):
    def test_two_countershafts(self):
        p1 = M.GearPair(17, 45, 2.0, 25.0, x1=0.3, a=70.0, shaft="A")      # z_sum 62 < 2 a cos(beta)/m_n = 63.4
        p2 = M.GearPair(28, 34, 2.0, 25.0, x1=0.3, a=70.0, shaft="A")
        p3 = M.GearPair(20, 47, 2.0, 25.0, x1=0.3, a=75.0, shaft="B")      # 67 < 67.97
        r = M.run([p1, p2, p3])
        self.assertEqual(set(r["centre_distances"]), {"A", "B"})
        self.assertTrue(all(c["ok"] for c in r["shaft_checks"]))
        p2.a = 71.0
        self.assertFalse(M.run([p1, p2, p3])["shaft_checks"][0]["ok"])


def _close(a, b):
    if isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        return (a in (None, "") and b in (None, "")) or a == b
    return abs(a - b) <= 5e-5 * max(abs(a), abs(b), 1e-6) or abs(a - b) < 1e-9


@unittest.skipIf(os.environ.get("SHEETS_SKIP_LO") == "1", "SHEETS_SKIP_LO=1")
class TestWorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from export_workbook import export, GEO_KEYS
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        pairs, T1, n1, ps, lbl = workbook_case()
        cls.pairs, cls.T1, cls.n1, cls.ps, cls.keys = pairs, T1, n1, ps, GEO_KEYS
        p = export(pairs, T1, n1, ps, os.path.join(tmp, "S03_test.xlsx"), lbl)
        rp = recalc_with_libreoffice(p, os.path.join(tmp, "r"))
        if rp is None:
            raise unittest.SkipTest("LibreOffice not available")
        cls.wb = load_workbook(rp, data_only=True)

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_geometry_agrees(self):
        for k, p in enumerate(self.pairs, start=1):
            g = M.geometry(p)
            for key in self.keys:
                self.assertTrue(_close(self.nm(f"p{k}_{key}"), g[key]), f"pair {k} {key}: {self.nm(f'p{k}_{key}')} vs {g[key]}")
            if self.T1[k - 1] is not None:
                f = M.mesh_forces(g, p, self.T1[k - 1], self.n1[k - 1])
                for key in ("F_t", "F_r", "F_a", "F_a1_dir", "v_t"):
                    self.assertTrue(_close(self.nm(f"p{k}_{key}"), f[key]), key)

    def test_presizing_agrees(self):
        r = M.layshaft_centre_distance(self.ps["T_in"], self.ps["i_overall"], basis=self.ps["basis"])
        self.assertTrue(_close(self.nm("a_req_min"), r["a_exact"]))
        self.assertEqual(self.nm("a_sized"), r["a"])
        self.assertTrue(_close(self.nm("i_cm_best"), r["i_cm"]))


if __name__ == "__main__":
    unittest.main()
