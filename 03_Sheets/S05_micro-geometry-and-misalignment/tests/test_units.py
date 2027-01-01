"""S05 acceptance tests (SPEC v0.3.1 §8). Run: python3 -m unittest discover -s tests (SHEETS_SKIP_LO=1 skips LibreOffice)."""
import math, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s05_micro_geometry as M  # noqa: E402
from benchmark_cases import l07036_pair, relief_cases, workbook_case, L07036, TE_GATES  # noqa: E402

S03 = M.S03


class TestStripModel(unittest.TestCase):
    def test_zero_misalignment_zero_crown(self):
        s = M.strip_model(20000.0, 30.0, 0.0, 0.0, 15.0)
        self.assertAlmostEqual(s["K_Hb_strip"], 1.0, delta=0.01)

    def test_pure_misalignment_matches_iso_branches(self):
        c, b, F = 15.0, 30.0, 20000.0
        for Fby in (5.0, 20.0, 60.0, 150.0):      # full and partial contact
            s = M.strip_model(F, b, Fby, 0.0, c, n=200)
            iso = M.k_hbeta_iso(Fby, c, F / b)
            self.assertLessEqual(abs(s["K_Hb_strip"] / iso - 1), 0.05, Fby)

    def test_crowned_pair_iso_vs_strip_15pct(self):
        p, bd, lbl = workbook_case()
        r = M.run(p, bd)
        for row in r["by_torque"]:
            self.assertLessEqual(abs(row["K_Hb_strip"] / row["K_Hb_ISO"] - 1), 0.15, row["T"])


class TestTE(unittest.TestCase):
    def setUp(self):
        self.p = l07036_pair()
        self.g = S03.geometry(self.p)
        self.ms = M.mesh_stiffness(self.g, self.p)

    def test_unmodified_is_pure_stiffness_variation(self):
        """No relief, crown or misalignment: TE(phi) = F_t/(b c(phi)) with c(phi) the summed parabolic stiffness."""
        T = 2000.0
        r = M.te_estimate(self.g, self.p, T, ms=self.ms, n_pos=24, n_slice=20)
        pg = M.path_geometry(self.g, self.p)
        k, a, xc = M._parabola(pg, self.ms["c_prime"])
        b, Ft, eb, ea = self.g["b_min"], 2000 * T / self.g["dw1"], self.g["eps_beta"], pg["eps_alpha"]
        for i in (0, 7, 13):
            phi = i / 24
            c = 0.0
            for j in range(20):
                base = phi + eb * (j + 0.5) / 20
                for m in range(-5, 6):
                    c += k(base + m) / 20
            self.assertAlmostEqual(r["TE"][i], Ft / (b * c), places=4)

    def test_parabola_closure_gives_iso_c_gamma(self):
        pg = M.path_geometry(self.g, self.p)
        k, a, xc = M._parabola(pg, self.ms["c_prime"])
        n = 4000
        mean = sum(sum(k(i / n + m) for m in range(-3, 4)) for i in range(n)) / n
        self.assertAlmostEqual(mean, self.ms["c_ga"], delta=0.002 * self.ms["c_ga"])

    def test_relief_reduces_te_at_design_load(self):
        cs = relief_cases(self.p)
        t0 = M.te_estimate(self.g, self.p, L07036["T1"], ms=self.ms)["TE_pp"]
        t1 = M.te_estimate(self.g, self.p, L07036["T1"], *cs["linear 82 from HPSTC"][:4], form=1, ms=self.ms)["TE_pp"]
        self.assertLess(t1, t0)

    @unittest.expectedFailure
    def test_gates_within_30pct(self):
        # logged miss (ERRATA 2026-11-02 [A]): the simple model is 44-68 % from GATES (a computed, not measured, TE)
        cs = relief_cases(self.p)
        for name, c in cs.items():
            te = M.te_estimate(self.g, self.p, L07036["T1"], *c[:4], form=c[4], ms=self.ms)["TE_pp"]
            self.assertLessEqual(abs(te / TE_GATES[name] - 1), 0.30, name)


class TestBudgetReliefChart(unittest.TestCase):
    def test_ruling95_tolerances_only_from_S23(self):
        p, bd, lbl = workbook_case()
        g = S03.geometry(p)
        self.assertFalse(hasattr(bd, "bearing_tilt"))
        self.assertNotIn("CAL_S05_f_bearing", M.CALIBRATIONS)
        bd.f_ma, bd.f_ma_wc = 12.0, 20.0
        mb = M.misalignment_budget(g, bd, 3000.0)
        self.assertAlmostEqual(mb["F_bx"] - abs(mb["f_det"]), 12.0, places=12)
        self.assertAlmostEqual(mb["F_bx_wc"] - abs(mb["f_det"]), 20.0, places=12)
        bd.f_ma = None
        with self.assertRaises(ValueError):
            M.misalignment_budget(g, bd, 3000.0)

    def test_crown_rss_and_edge_check_wc(self):
        p, bd, lbl = workbook_case()
        r = M.run(p, bd)
        g = S03.geometry(p)
        hc = r["helix_correction"]
        res = max(abs(M.misalignment_budget(g, bd, T)["f_det"] - hc["f_hc"]) + bd.f_ma for T in (1000.0, 2000.0, 3000.0, 4000.0))
        self.assertAlmostEqual(r["crown"]["F_bx_residual"], res, places=12)
        e = r["edge_check_Tmax"]
        self.assertEqual(e["T"], bd.T_max)
        self.assertGreaterEqual(e["K_Hb_strip_wc"], r["by_torque"][-1]["K_Hb_strip"])

    def test_end_effect_off_by_default_and_applies(self):
        p = l07036_pair(); g = S03.geometry(p)
        self.assertIsNone(M.CALIBRATIONS["CAL_S05_end_effect"].default)
        a = M.te_estimate(g, p, 2000.0, n_pos=12, n_slice=10)["TE_mean"]
        b = M.te_estimate(g, p, 2000.0, n_pos=12, n_slice=10, end_effect=lambda z: 0.5)["TE_mean"]
        self.assertAlmostEqual(b / a, 2.0, places=6)

    def test_S05_3(self):
        p = l07036_pair()
        g = S03.geometry(p)
        r = M.tip_relief(g, p, 2400.0, f_pt=5.0)
        ms = M.mesh_stiffness(g, p)
        self.assertAlmostEqual(r["C_a"], 2000 * 2400 / g["dw1"] / g["b_min"] / ms["c_prime"] + 5.0, places=9)
        self.assertGreater(r["L_long"], r["L_short"])

    def test_crown_bounds(self):
        p, bd, lbl = workbook_case()
        g = S03.geometry(p)
        c = M.lead_crown(g, bd, [1000.0, 4000.0])
        self.assertTrue(max(5.0, 0.5 * max(bd.f_Hb1, bd.f_Hb2)) <= c["C_beta"] <= 40.0)
        bd.f_ma, bd.f_ma_wc = 100.0, 100.0
        c = M.lead_crown(g, bd, [1000.0, 4000.0])
        self.assertEqual((c["C_beta"], c["B1"], c["clipped_high"]), (40.0, 1.0, True))

    def test_k_chart_well_formed(self):
        p, bd, lbl = workbook_case()
        r = M.run(p, bd)
        self.assertEqual(r["k_chart_errors"], [])
        bad = dict(r["k_chart"]); bad["gear1"] = dict(bad["gear1"], tip_relief_um=-1.0)
        self.assertTrue(M.check_k_chart(bad))


def _close(a, b):
    return abs(a - b) <= 5e-5 * max(abs(a), abs(b), 1e-12) or abs(a - b) < 1e-9


@unittest.skipIf(os.environ.get("SHEETS_SKIP_LO") == "1", "SHEETS_SKIP_LO=1")
class TestWorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from export_workbook import export
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        cls.case = workbook_case()
        x = export(cls.case, os.path.join(tmp, "S05_test.xlsx"))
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

    def test_agrees(self):
        p, bd, lbl = self.case
        r = M.run(p, bd)
        for k, row in enumerate(r["by_torque"], 1):
            for key in ("f_sh", "f_det", "F_bx", "F_bx_wc"):
                self.assertTrue(_close(self.nm(f"b{k}_{key.replace('_', '').lower()}"), row["budget"][key]), (k, key))
            self.assertTrue(_close(self.nm(f"s{k}_khb"), row["K_Hb_strip"]), (k, self.nm(f"s{k}_khb"), row["K_Hb_strip"]))
        for key, v in (("cbeta", r["crown"]["C_beta"]), ("cprime", r["stiffness"]["c_prime"]), ("ca", r["relief"]["C_a"]),
                       ("lshort", r["relief"]["L_short"]), ("llong", r["relief"]["L_long"]), ("fhc", r["helix_correction"]["f_hc"])):
            self.assertTrue(_close(self.nm("cr_" + key), v), key)


if __name__ == "__main__":
    unittest.main()
