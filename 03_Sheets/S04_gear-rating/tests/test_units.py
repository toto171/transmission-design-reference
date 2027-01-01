"""S04 acceptance tests (SPEC v0.2 §8, rulings §118/§119). Run: python3 -m unittest discover -s tests (SHEETS_SKIP_LO=1 skips LibreOffice)."""
import dataclasses, math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s04_gear_rating as M  # noqa: E402
import s04_factors as F  # noqa: E402
from benchmark_cases import l07009_case, L07009_IN, L07009_OUT, workbook_case  # noqa: E402

FACTORS_1PCT = ["Z_H", "Z_E", "Z_eps", "Z_beta", "Z_L", "Z_v", "Z_R", "Y_F1", "Y_F2", "Y_S1", "Y_S2", "Y_eps", "Y_beta",
                "Y_dT1", "Y_dT2", "Y_dT_st1", "Y_dT_st2", "Y_RT1", "Y_RT2", "K_v", "m_red", "c_prime", "c_ga", "N", "K_Hb",
                "K_Fb", "F_by", "c_gb", "K_Ha", "K_Fa", "sigma_H1", "sigma_H2", "sigma_F1", "sigma_F2", "S_H1", "S_H2",
                "S_F1", "S_F2", "sigma_H0", "sigma_F01", "sigma_F02", "sigma_HP1", "sigma_HP2", "sigma_FP1", "sigma_FP2"]


class TestWorkedExample(unittest.TestCase):
    """SPEC §7(a)/§8: L07-009 set 1, every factor within 1 % (K_Ha and what it feeds are the logged miss)."""

    @classmethod
    def setUpClass(cls):
        cls.case = l07009_case(F_bx=L07009_IN["F_bx_printed"])
        p, T1, n1, mats, oil, tol, opt, N1 = cls.case
        cls.r = M.rate_point(p, T1, n1, mats, oil, tol, opt, N1)

    def test_factors(self):
        for k in FACTORS_1PCT:
            self.assertLessEqual(abs(self.r[k] / L07009_OUT[k] - 1), 0.01, k)

    def test_printed_load_factors_give_printed_safeties(self):
        p, T1, n1, mats, oil, tol, opt, N1 = self.case
        ov = {k: L07009_OUT[k] for k in ("K_v", "K_Hb", "K_Fb", "K_Ha", "K_Fa")}
        r = M.rate_point(p, T1, n1, mats, oil, tol, opt, N1, overrides=ov)
        for k in ("sigma_H1", "sigma_F1", "sigma_F2", "S_H1", "S_H2", "S_F1", "S_F2"):
            self.assertLessEqual(abs(r[k] / L07009_OUT[k] - 1), 0.001, k)

    def test_K_Halpha_uses_max_fpb_ffa(self):
        # ruling §118: max(f_pb, f_fa); +0.4 % against the print (v0.2.0 with f_pb alone: -4.6 %)
        self.assertEqual(self.r["f_pb_alpha"], max(self.case[5].f_pb, self.case[5].f_fa))
        self.assertAlmostEqual(self.r["K_Ha"] / L07009_OUT["K_Ha"] - 1, 0.0044, delta=0.001)

    def test_edition_switch(self):
        p, T1, n1, mats, oil, tol, opt, N1 = self.case
        r19 = M.rate_point(p, T1, n1, mats, oil, tol, dataclasses.replace(opt, iso_edition="2019"), N1)
        self.assertAlmostEqual(r19["Y_beta"] / self.r["Y_beta"], 1 / math.cos(math.radians(18)) ** 3, places=12)
        self.assertEqual(M.Options().iso_edition, "2019")

    def test_agma_I(self):
        p, T1, n1, mats, oil, tol, opt, N1 = self.case
        a = M.agma_crosscheck(p, T1, n1, mats, oil, tol, opt)
        self.assertAlmostEqual(a["Z_I"], 0.2363, places=4)
        self.assertAlmostEqual(a["L_min"] / 25.4, 10.55, places=2)


class TestFactorPoints(unittest.TestCase):
    def test_life_factor_endpoints(self):
        self.assertAlmostEqual(F.life_factor("Eh", "pitting", 1e5), 1.6)
        self.assertAlmostEqual(F.life_factor("Eh", "pitting", 5e7), 1.0)
        self.assertAlmostEqual(F.life_factor("Eh", "bending", 1e3), 2.5)
        self.assertAlmostEqual(F.life_factor("Eh", "bending", 3e6), 1.0)
        self.assertAlmostEqual(F.life_factor("Eh", "pitting", 1e10, "decline"), 0.85)
        self.assertAlmostEqual(F.life_factor("Eh", "pitting", 1e10, "flat"), 1.0)
        # power law: slope 13.2 for Eh pitting (L07-014)
        self.assertAlmostEqual(math.log(500) / math.log(1.6), 13.22, places=2)
        self.assertAlmostEqual(F.life_factor("Eh", "pitting", 1e6), 1.6 * 10 ** (math.log(1 / 1.6) / math.log(500)), places=12)

    def test_Kv_branches(self):
        cp, eg, fpb, ff, Ca, w = 14.0, 2.4, 8.0, 7.0, 0.0, 300.0
        kv, br, Bp, Bf, Bk = F.K_v(0.4, eg, cp, fpb, ff, Ca, w)
        c = F.Cv(eg)
        self.assertEqual(br, "subcritical")
        self.assertAlmostEqual(kv, 0.4 * (c[0] * Bp + c[1] * Bf + c[2] * Bk) + 1, places=12)
        main = F.K_v(1.0, eg, cp, fpb, ff, Ca, w)[0]
        sup = F.K_v(1.6, eg, cp, fpb, ff, Ca, w)[0]
        self.assertAlmostEqual(F.K_v(1.15000001, eg, cp, fpb, ff, Ca, w)[0], main, places=5)
        self.assertAlmostEqual(F.K_v(1.4999999, eg, cp, fpb, ff, Ca, w)[0], sup, places=5)

    def test_KHbeta_branches_continuous(self):
        k1, b1 = F.K_Hbeta(10.0, 15.0, 2 * 10 * 15 / 2 * 1.0001)      # x just below 1
        k2, b2 = F.K_Hbeta(10.0, 15.0, 10 * 15 / 2 * 0.9999)          # x just above 1
        self.assertEqual((b1, b2), ("full", "partial"))
        self.assertAlmostEqual(F.K_Hbeta(10.0, 15.0, 75.0)[0], 2.0, places=12)
        self.assertAlmostEqual(k2, 2.0, places=3)

    def test_NF_ruling(self):
        self.assertAlmostEqual(F.N_F(30.0, 5.0), 36 / 43, places=12)
        self.assertAlmostEqual(F.N_F(10.0, 5.0), 9 / 13, places=12)       # b/h floored at 3

    def test_hertz_main_shear(self):
        # classic: max (sigma_x - sigma_z)/2 = 0.300 p_H at y = 0.786 b_H
        ys = [0.001 * j for j in range(1, 2000)]
        t = [M.hertz_main_shear(y, 1.0, 1.0) for y in ys]
        j = max(range(len(t)), key=t.__getitem__)
        self.assertAlmostEqual(t[j], 0.300, places=3)
        self.assertAlmostEqual(ys[j], 0.786, places=2)


class TestMinerAndOptions(unittest.TestCase):
    def setUp(self):
        p, T1, n1, mats, oil, tol, opt, N1 = l07009_case(F_bx=7.2653)
        self.p, self.T1, self.n1, self.mats, self.oil, self.tol = p, T1, n1, mats, oil, tol
        self.opt = dataclasses.replace(opt, K_A=1.0, long_life="flat")

    def test_one_bin_equals_single_point(self):
        mats = (M.Material("Eh", 1500, 920), M.Material("Eh", 1500, 920))
        spec = [(2.0 * self.T1, self.n1, 1e6)]
        eq = M.equivalent_safety(self.p, spec, mats, self.oil, self.tol, self.opt, "H1")
        r = M.rate_point(self.p, 2.0 * self.T1 * eq["k_T"], self.n1, mats, self.oil, self.tol, self.opt, 1e6)
        self.assertAlmostEqual(r["sigma_H1"] / r["sigma_HG1"], 1.0, places=6)
        self.assertAlmostEqual(M.miner(self.p, spec, mats, self.oil, self.tol, self.opt, eq["k_T"])["D"]["H1"], 1.0, places=5)

    def test_KA_refused_with_spectrum(self):
        with self.assertRaises(ValueError):
            M.miner(self.p, [(self.T1, self.n1, 1e6)], self.mats, self.oil, self.tol, dataclasses.replace(self.opt, K_A=1.25))

    def test_reversed_bending_YM(self):
        r0 = M.rate_point(self.p, self.T1, self.n1, self.mats, self.oil, self.tol, self.opt, 1e7)
        r1 = M.rate_point(self.p, self.T1, self.n1, self.mats, self.oil, self.tol,
                          dataclasses.replace(self.opt, reversed_bending=(True, False)), 1e7)
        self.assertAlmostEqual(r1["sigma_FG1"] / r0["sigma_FG1"], 0.7, places=12)
        self.assertAlmostEqual(r1["sigma_FG2"], r0["sigma_FG2"], places=9)

    def test_scuffing_zero_at_pitch_point_and_screens(self):
        sc = M.scuffing(self.p, self.T1, self.n1, self.mats, self.oil, self.tol, self.opt)
        self.assertEqual(sc["S_S"], None)
        self.assertLess(min(r["theta_fl"] for r in sc["rows"]), 0.1 * sc["theta_fl_max"])
        oil = dataclasses.replace(self.oil, theta_S=300.0)
        self.assertAlmostEqual(M.scuffing(self.p, self.T1, self.n1, self.mats, oil, self.tol, self.opt)["S_S"],
                               (300 - oil.theta_oil) / (sc["theta_B_max"] - oil.theta_oil), places=9)
        self.assertTrue(M.micropitting(self.p, self.T1, self.n1, self.mats, self.oil, self.tol, self.opt)["status"].startswith("NOT_RUN"))
        self.assertTrue(M.flank_fracture(1500.0, 0.4, None)["status"].startswith("NOT_RUN"))   # no hardness profile
        ff = M.flank_fracture(1500.0, 0.4, lambda y: 700.0)                                     # ruling round 6 §137a: 0.45 / 1.0
        self.assertAlmostEqual(ff["A_FF_max"], 0.300 * 1500 / (0.45 * 700) + 0.04, places=2)
        # mu_m: Schlenk / ISO/TR 14179-2 (L07-043 eq. 19) once at the pitch point C (ruling round 6 §137d)
        self.assertTrue(all(q["mu_m"] == sc["mu_m_C"] for q in sc["rows"]))
        loc = M.scuffing(self.p, self.T1, self.n1, self.mats, self.oil, self.tol, dataclasses.replace(self.opt, mu_local=True))
        q = loc["rows"][3]
        mu = 0.048 * (loc["w_n"] * q["X_Gamma"] / ((q["v_r1"] + q["v_r2"]) * q["rho_n"])) ** 0.2 * 0.5 ** 0.25 \
            * loc["eta_oil_mPas"] ** -0.05 * self.oil.X_L
        self.assertAlmostEqual(q["mu_m"], mu, places=12)

    def test_static_check_uses_f_ma_wc(self):
        tol = dataclasses.replace(self.tol, F_bx=None, f_ma=8.0, f_ma_wc=20.0)
        s = M.static_check(self.p, self.T1, self.n1, self.mats, self.oil, tol, self.opt)
        self.assertEqual(s["f_ma_used"], 20.0)
        s0 = M.static_check(self.p, self.T1, self.n1, self.mats, self.oil, dataclasses.replace(tol, f_ma_wc=None), self.opt)
        self.assertLess(s["S_F_static1"], s0["S_F_static1"])

    def test_ybeta_2019_default_at_18deg(self):
        self.assertAlmostEqual(F.Y_beta(3.0, math.radians(18)), 0.988, places=3)
        self.assertAlmostEqual(F.Y_beta(3.0, math.radians(18), "2006"), 0.850, places=3)


def _close(a, b):
    return abs(a - b) <= 5e-5 * max(abs(a), abs(b), 1e-12) or abs(a - b) < 1e-12


@unittest.skipIf(os.environ.get("SHEETS_SKIP_LO") == "1", "SHEETS_SKIP_LO=1")
class TestWorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from export_workbook import export, AGREE
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        cls.case = workbook_case()
        cls.AGREE = AGREE
        x = export(cls.case, os.path.join(tmp, "S04_test.xlsx"))
        rp = recalc_with_libreoffice(x, os.path.join(tmp, "r"))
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

    def test_pair_agrees(self):
        p, T1, n1, mats, oil, tol, opt, N1, spec, lbl = self.case
        r = M.rate_point(p, T1, n1, mats, oil, tol, opt, N1)
        for k, v in self.AGREE.items():
            self.assertTrue(_close(self.nm("p1_" + v), r[k]), f"{k}: {self.nm('p1_' + v)} vs {r[k]}")

    def test_spectrum_and_scuffing_agree(self):
        p, T1, n1, mats, oil, tol, opt, N1, spec, lbl = self.case
        mn = M.miner(p, spec, mats, oil, tol, dataclasses.replace(opt, K_A=1.0))
        for k in ("H1", "H2", "F1", "F2"):
            self.assertTrue(_close(self.nm("sp_D" + k), mn["D"][k]), k)
        sc = M.scuffing(p, T1, n1, mats, oil, tol, opt)
        self.assertTrue(_close(self.nm("sc_thflmax"), sc["theta_fl_max"]))
        self.assertTrue(_close(self.nm("sc_thm"), sc["theta_M"]))


if __name__ == "__main__":
    unittest.main()
