"""S06 acceptance tests (SPEC v0.4 §8) and builder unit tests. Run: python3 -m unittest discover -s tests
SHEETS_SKIP_LO=1 skips the LibreOffice workbook-agreement test."""
import math, os, sys, unittest, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s06_shafts_splines as M  # noqa: E402
import din743_fits as F  # noqa: E402
import benchmark_cases as B  # noqa: E402


class Beam(unittest.TestCase):
    def test_simply_supported_centre_load(self):
        m = M.ShaftModel("ss", [M.Segment(400, 40)], [M.Support(0), M.Support(400)], timoshenko=False)
        sol = M.beam_solve(m, [M.PointLoad(200, Fy=1000)])
        exact = 1000 * 400 ** 3 / (48 * M.E_STEEL * M.section_props(40)["I"])
        self.assertAlmostEqual(M.deflections(sol, [200])[0]["defl_y_um"] / 1000 / exact, 1.0, delta=0.001)

    def test_three_bearing_reactions_sum(self):
        m = M.ShaftModel("3b", [M.Segment(150, 35), M.Segment(150, 45), M.Segment(100, 35)],
                         [M.Support(0, 2e5, name="A", locating=True), M.Support(200, 3e5, name="B"), M.Support(400, 2e5, name="C")])
        L = [M.gear_load(80, 5000, 1900, 2300, 60, 90, 1, "g1"), M.gear_load(330, 8000, 3000, -3500, 45, -90, -1, "g2")]
        bl = M.bearing_loads(m, M.beam_solve(m, L))
        for comp, lk in (("F_ry", "Fy"), ("F_rz", "Fz"), ("F_a", "Fa")):
            self.assertAlmostEqual(sum(b[comp] for b in bl), sum(getattr(l, lk) for l in L), delta=1e-6 * 1e4)
        self.assertAlmostEqual(sum(b["F_ry"] * b["x"] for b in bl), sum(l.Fy * l.x - l.my for l in L), delta=1e-3)

    def test_moment_sign_matches_curvature(self):
        m = M.ShaftModel("ss", [M.Segment(400, 40)], [M.Support(0), M.Support(400)], timoshenko=False)
        sol = M.beam_solve(m, [M.PointLoad(150, Fy=1000, my=2e4)])
        x, w = sol["x"], sol["y"]["w"]
        i = int(abs(x - 100).argmin())
        curv = (w[i + 1] - 2 * w[i] + w[i - 1]) / (x[i + 1] - x[i]) ** 2
        Mb = M.diagrams(m, sol, [x[i]])[0]["M_y"]
        self.assertAlmostEqual(Mb / (M.E_STEEL * M.section_props(40)["I"]) / curv, 1.0, delta=1e-3)

    def test_timoshenko_adds_shear_deflection(self):
        kw = dict(segments=[M.Segment(80, 60)], supports=[M.Support(0), M.Support(80)])
        eb = M.beam_solve(M.ShaftModel("eb", timoshenko=False, **kw), [M.PointLoad(40, Fy=1e4)])
        tb = M.beam_solve(M.ShaftModel("tb", timoshenko=True, **kw), [M.PointLoad(40, Fy=1e4)])
        self.assertGreater(tb["y"]["w"].max(), eb["y"]["w"].max() * 1.05)

    def test_ntn_example4_reaction_split(self):
        m, loads, kr = B.ntn_ex4_model()
        bl = {b["bearing"]: b for b in M.bearing_loads(m, M.beam_solve(m, loads))}
        self.assertAlmostEqual(bl["I"]["F_r"] / 5.98e3, 1, delta=0.01)
        self.assertAlmostEqual(bl["II"]["F_r"] / 4.18e3, 1, delta=0.01)

    def test_twist(self):
        m = M.ShaftModel("t", [M.Segment(100, 40)], [M.Support(0), M.Support(100)])
        self.assertAlmostEqual(M.twist(m, 0, 100, 500), 500e3 * 100 / (M.G_STEEL * M.section_props(40)["Jp"]), places=12)


class DIN743(unittest.TestCase):
    def test_c07028_worked_example_2pct(self):
        n, mat = B.c07028_notch()
        i, pr = B.C07028["inputs"], B.C07028["printed"]
        st = M.nominal_stresses(i["d"], 0, i["M_b_Nm"] * 1e3, i["T_Nm"] * 1e3, 0)
        r = M.din743_section(n, mat, {"b": st["b"], "t": 0, "zd": 0}, {"b": st["b"], "t": st["t"], "zd": 0})
        for k, v in pr.items():
            self.assertAlmostEqual(r[k] / v, 1.0, delta=0.02, msg=k)

    def test_k1_continuous(self):
        for g, (A, d2, kmin) in F.K1_GROUPS.items():
            self.assertAlmostEqual(1 - A * math.log10(d2 / 16), kmin, delta=0.005, msg=g)

    def test_spectrum_equivalent_single_bin(self):
        self.assertAlmostEqual(M.spectrum_equivalent_amplitude([100.0], [1e6], 5), 100.0)


class CriticalSpeed(unittest.TestCase):
    def test_uniform_shaft_rayleigh_and_fe_3pct(self):
        m = M.ShaftModel("u", [M.Segment(1000, 30)], [M.Support(0), M.Support(1000)], timoshenko=False)
        cs = M.critical_speed(m)
        ex = M.critical_speed_uniform_analytical(1000, 30)
        self.assertAlmostEqual(cs["n_c1_Rayleigh_rpm"] / ex, 1, delta=0.03)
        self.assertAlmostEqual(cs["n_c1_FE_rpm"] / ex, 1, delta=0.01)


class JointsAndChecks(unittest.TestCase):
    def test_press_fit_lame_special_case(self):
        # equal materials, solid shaft, no roughness, no speed: p = E Delta (1 - Q_A^2)/(2 d)
        r = M.press_fit(50, 30, 60, 100, Rz_shaft=0, Rz_hub=0)
        self.assertAlmostEqual(r["p"] / (M.E_STEEL * 0.060 * (1 - 0.25) / (2 * 50)), 1, delta=1e-9)
        self.assertAlmostEqual(r["T_fit_Nm"], 0.5 * r["p"] * math.pi * 50 ** 2 * 30 * r["mu"] / 1000, places=9)

    def test_press_fit_centrifugal_loss_positive(self):
        self.assertGreater(M.press_fit(50, 30, 60, 100, n_rpm=15000)["loss_centrifugal_um"], 0)

    def test_spline_formula(self):
        r = M.spline(500, 40, 1.25, 30, 30, "sliding")
        self.assertAlmostEqual(r["p_spline"], 2 * 500e3 / (40 * 1.0 * 30 * 0.75 * 30), places=9)
        self.assertEqual(r["p_allow"], 100.0)

    def test_speed_check_fires(self):
        self.assertFalse(M.bearing_speed_check(60, 35000, "ball_conventional")["ok"])
        self.assertTrue(M.bearing_speed_check(60, 30000, "ball_EV")["ok"])

    def test_calibrations_cover_spec_section6(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S06_ncrit_margin", "CAL_S06_p_spline", "CAL_S06_beta_pressfit", "CAL_S06_beta_spline_runout", "CAL_S06_KV",
                  "CAL_S06_mu_pressfit", "CAL_S06_spline_phi", "CAL_S06_k_slope"):
            self.assertIn(n, names)
        self.assertNotIn("CAL_S06_p_allow_spline", names)     # superseded (SPEC v0.4)

    def test_demo_chain_from_s03(self):
        m, cases, mx, info = B.demo_countershaft()
        r = M.run_all_gears(m, cases, mx)
        c = list(r["cases"].values())[0]
        F_app = sum(l.Fy for l in list(cases.values())[0])
        self.assertAlmostEqual(sum(b["F_ry"] for b in c["bearings"]), F_app, delta=1e-3)
        self.assertEqual(len(c["mesh"]), 2)


@unittest.skipIf(os.environ.get("SHEETS_SKIP_LO") == "1" or not shutil.which("soffice"), "LibreOffice agreement test skipped")
class WorkbookAgreement(unittest.TestCase):
    def test_workbook_formulas_match_module(self):
        import export_workbook as X
        from openpyxl import load_workbook
        tmp = tempfile.mkdtemp()
        path, _ = X.build(os.path.join(tmp, "S06.xlsx"))
        env = dict(os.environ, HOME=tmp)
        subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir", os.path.join(tmp, "out"), path],
                       check=True, capture_output=True, timeout=170, env=env)
        wb = load_workbook(os.path.join(tmp, "out", "S06.xlsx"), data_only=True)
        ws = wb["DIN743"]
        n = 0
        for r in range(2, ws.max_row + 1):
            if ws[f"AU{r}"].value is not None and ws[f"AT{r}"].value is not None:
                self.assertAlmostEqual(ws[f"AT{r}"].value / ws[f"AU{r}"].value, 1, delta=1e-9)
                n += 1
            if ws[f"AY{r}"].value is not None:
                self.assertAlmostEqual(ws[f"AX{r}"].value / ws[f"AY{r}"].value, 1, delta=1e-9)
        self.assertGreaterEqual(n, 5)
        p = wb["PressFits"]
        self.assertAlmostEqual(p["Z2"].value / p["AF2"].value, 1, delta=1e-9)
        self.assertAlmostEqual(p["AA2"].value / p["AG2"].value, 1, delta=1e-9)
        s = wb["Splines"]
        self.assertAlmostEqual(s["J2"].value / s["O2"].value, 1, delta=1e-9)
        c = wb["CriticalSpeed"]
        self.assertAlmostEqual(c["H2"].value / c["H7"].value, 1, delta=1e-9)
        q = wb["Prelim"]
        self.assertAlmostEqual(q["E2"].value / q["F2"].value, 1, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
