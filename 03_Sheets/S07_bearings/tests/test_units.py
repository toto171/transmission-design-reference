"""S07 acceptance tests (SPEC v0.3.4 §8) and builder unit tests. Run: python3 -m unittest discover -s tests
The LibreOffice agreement test fails, never skips, without LibreOffice. Roller a_ISO per ruling §116: L07-057's printed form (0.399)
is the sheet's; the NTN chart (0.406) checks it at 5 %."""
import math, os, sys, json, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.dirname(HERE)
sys.path.insert(0, SHEET)
sys.path.insert(0, os.path.join(SHEET, "..", "_common"))
import s07_bearings as M  # noqa: E402
import benchmark_cases as B  # noqa: E402

CAT = M.load_catalogue(os.path.join(SHEET, "catalogue.json"))


class AIso(unittest.TestCase):
    def test_ball_point_243(self):
        self.assertAlmostEqual(M.a_iso("ball", 0.1, 1.0), 2.43, delta=0.005)

    def test_roller_point_0399_sheet_form(self):
        self.assertAlmostEqual(M.a_iso("roller", 0.1, 1.0), 0.399, delta=0.001)          # ruling §116

    def test_roller_superseded_form_284(self):
        self.assertAlmostEqual(M.a_iso("roller", 0.1, 1.0, "spec_v0.3"), 2.84, delta=0.005)

    def test_ball_chart_15pct(self):
        ch = B.chart_points()["charts"]["ball"]["a_ISO_chart"]
        self.assertAlmostEqual(M.a_iso("ball", 0.1, 1.0) / ch, 1.0, delta=0.15)

    def test_roller_chart_5pct(self):
        """Ruling §116: the digitised NTN chart (L07-054 Fig. 3.4, 0.406) checks the sheet's roller form at 5 %."""
        ch = B.chart_points()["charts"]["roller"]["a_ISO_chart"]
        self.assertAlmostEqual(M.a_iso("roller", 0.1, 1.0) / ch, 1.0, delta=0.05)

    def test_low_kappa_and_cap(self):
        self.assertAlmostEqual(M.a_iso("ball", 1e-4, 0.1), 0.1, delta=0.005)
        self.assertAlmostEqual(M.a_iso("roller", 1e-4, 0.1), 0.1, delta=0.005)
        self.assertEqual(M.a_iso("ball", 5, 4), 50.0)

    def test_claim_cap_without_measured_cleanliness(self):
        r = M.l_nm(CAT["6208"], 1000, 3000, 2.0, 0.6)
        self.assertLessEqual(r["a_ISO_claimed"], 3.0)
        self.assertGreater(r["a_ISO"], 3.0)


class CatalogueExamples(unittest.TestCase):
    def test_ntn_examples_1pct(self):
        N = B.NTN
        self.assertAlmostEqual(M.l10h(CAT["6208"], 3200, 650) / N["ex1"]["printed"]["L10h"], 1, delta=0.01)
        eq = M.equivalent_load(CAT["6208"], 3200, 1800)
        self.assertAlmostEqual(eq["P"] / 4380, 1, delta=0.01)
        self.assertAlmostEqual(M.l10h(CAT["6208"], eq["P"], 650) / 10500, 1, delta=0.01)
        tp = M.taper_pair(CAT["32907XU"], CAT["32908XU"], 5980, 4180)
        self.assertAlmostEqual(M.l10h(CAT["32907XU"], tp["P_A"], 2000) / 1900, 1, delta=0.01)
        self.assertAlmostEqual(M.l10h(CAT["32908XU"], tp["P_B"], 2000) / 7550, 1, delta=0.01)
        e5 = N["ex5"]
        self.assertAlmostEqual(M.spectrum_equivalent(e5["P"], e5["n"], e5["phi"], 10 / 3)["P_m"] / 50000, 1, delta=0.01)
        self.assertAlmostEqual(M.l10h(CAT["NUP312"], 10000, 2000) / 51000, 1, delta=0.01)

    def test_spectrum_miner_equals_equivalent_for_L10(self):
        bins = [{"Fr": 3000, "n": 1000, "t": 2}, {"Fr": 5000, "n": 3000, "t": 1}]
        r = M.spectrum_life(CAT["6208"], bins, eC=0.4)
        self.assertAlmostEqual(r["L10h_equiv"] / r["L10h_miner"], 1, delta=1e-9)


class TaperPairs(unittest.TestCase):
    def test_pure_external_thrust_zero_preload(self):
        A, Bb = CAT["32907XU"], CAT["32908XU"]
        tp = M.taper_pair(A, Bb, 2000, 2000, 3000)
        self.assertAlmostEqual(tp["F_aB"], 3000 + 2000 / (2 * A.Y))
        self.assertAlmostEqual(tp["F_aA"], 2000 / (2 * A.Y))

    def test_preload_split_equilibrium(self):
        r = M.preload_split(1500, 0.05, 0.05, -40, 0.9)
        self.assertTrue(r["preloaded"])
        self.assertAlmostEqual(r["F_A"] - r["F_B"], 1500, delta=1e-6)
        self.assertAlmostEqual(0.05 * r["F_A"] ** 0.9 + 0.05 * r["F_B"] ** 0.9, 40, delta=1e-6)

    def test_thermal_example_130um(self):
        self.assertAlmostEqual(M.preload_stack(0, 150, 80)["span_growth_um"], 132.0, delta=0.5)

    def test_timken_spin_right(self):
        self.assertAlmostEqual(M.shim_classes(0.018 * 25.4, 2)["shim_increment_mm"], 0.009 * 25.4, delta=0.005)


class Misc(unittest.TestCase):
    def test_planet_2Ft(self):
        self.assertEqual(M.planet_bearing(1234.0)["F_r"], 2468.0)

    def test_speed_check_fires(self):
        self.assertFalse(M.speed_checks(CAT["6208"], 40000)["ok_ndm"])
        self.assertTrue(M.speed_checks(CAT["6208"], 20000)["ok_ndm"])
        self.assertFalse(M.speed_checks(CAT["32908XU"], 12000)["ok_ndm"])

    def test_ts16281_clearance_trend(self):
        r = [M.ts16281_simplified(10000, 0, 14, 0, 3e5, g)["life_ratio_to_zero_clearance"] for g in (-0.01, 0.0, 0.01, 0.03)]
        self.assertTrue(r[0] > r[1] > r[2] > r[3])
        self.assertAlmostEqual(r[1], 1.0)

    def test_ts16281_equilibrium(self):
        res = M.ts16281_simplified(8000, 3000, 17, 15, 3e5, 0.02)
        psis = [2 * math.pi * j / 17 for j in range(17)]
        a = math.radians(15)
        self.assertAlmostEqual(sum(q * math.cos(a) * math.cos(p) for q, p in zip(res["roller_loads"], psis)), 8000, delta=0.1)
        self.assertAlmostEqual(sum(q * math.sin(a) for q in res["roller_loads"]), 3000, delta=0.1)

    def test_nu1_switch(self):
        self.assertAlmostEqual(M.nu1(1000, 50), 4500 * 1000 ** -0.5 * 50 ** -0.5)

    def test_chain_from_s06(self):
        import export_workbook as X
        rx = X.s06_reactions()
        tp = M.taper_pair(CAT["32907XU"], CAT["32908XU"], rx["I"]["F_r"], rx["II"]["F_r"])
        self.assertAlmostEqual(M.l10h(CAT["32907XU"], tp["P_A"], 2000) / 1900, 1, delta=0.01)

    def test_calibrations_cover_spec(self):
        names = {c.name for c in M.list_calibrations()}
        for n in ("CAL_S07_eC", "CAL_S07_preload_target", "CAL_S07_dT_bearing", "CAL_S07_a1", "CAL_S07_fit_reduction"):
            self.assertIn(n, names)


class SpecV034(unittest.TestCase):
    """SPEC v0.3.4 (RULINGS round 8 §183): centrifugal ball load, wave-spring case, electrical screening, CAL_S07_BVR / ndm_hybrid."""

    def test_centrifugal_ball_load_6207(self):
        # L07-053 pp. 250-251: K_B(6207) = 25.5e-8 N/rpm^2 gives 84 N at 18,100 rpm
        r = M.centrifugal_ball_load(18100.0)
        self.assertAlmostEqual(r["F_c"], 25.5e-8 * 18100.0 ** 2, places=9)
        self.assertAlmostEqual(r["F_c"], 84.0, delta=0.84)                  # within 1 % of the printed 84 N
        self.assertAlmostEqual(M.centrifugal_ball_load(9050.0)["F_c"] * 4, r["F_c"], places=9)   # n^2 law

    def test_centrifugal_load_needs_K_B_for_other_bearings(self):
        self.assertTrue(M.centrifugal_ball_load(10000.0, "6208")["status"].startswith("NOT_RUN"))
        self.assertAlmostEqual(M.centrifugal_ball_load(10000.0, "6208", K_B=3e-7)["F_c"], 3e-7 * 1e8)

    def test_electrical_screening_bvr_band_and_withstand(self):
        r = M.electrical_screening(100.0, 0.5)                              # 15 V/um x 0.5 um = 7.5 V
        self.assertAlmostEqual(r["U_withstand"], 7.5)
        self.assertAlmostEqual(r["U_b_min"], 3.0)                           # BVR 3 %
        self.assertAlmostEqual(r["U_b_max"], 10.0)                          # BVR 10 %
        self.assertFalse(r["flag_at_min"])
        self.assertTrue(r["flag_at_max"])
        self.assertTrue(r["flag"])
        self.assertFalse(M.electrical_screening(100.0, 1.0)["flag"])        # 15 V > 10 V at both ends
        self.assertIn("G3", r["record_at_G3"])

    def test_bvr_mark_is_the_band_3_to_10_percent(self):
        self.assertEqual(M.cal("CAL_S07_BVR"), {"min": 0.03, "max": 0.10})

    def test_ndm_hybrid_has_no_held_default(self):
        self.assertIsNone(M.cal("CAL_S07_ndm_hybrid"))                     # SPEC §6: visible empty cell
        self.assertIn("CAL_S07_ndm_hybrid", {c.name for c in M.list_calibrations()})

    def test_wave_spring_not_run_without_preload(self):
        r = M.wave_spring_split(500.0, None)
        self.assertTrue(r["status"].startswith("NOT_RUN"))
        self.assertIsNone(r["F_A"])

    def test_wave_spring_split_equilibrium(self):
        r = M.wave_spring_split(500.0, 1200.0)
        self.assertAlmostEqual(r["F_A"] - r["F_B"], 500.0)                  # S07.4: F_A - F_B = F_ext
        self.assertEqual(r["F_B"], 1200.0)                                   # the input preload
        self.assertEqual(r["status"], "OK")
        self.assertTrue(M.wave_spring_split(-2000.0, 1200.0)["status"].startswith("A_unloaded"))

    def test_wave_spring_clearance_from_deflections(self):
        r = M.wave_spring_split(300.0, 1000.0, 0.05, 0.05, 0.9)
        self.assertAlmostEqual(r["s_op_um"], -(0.05 * 1300.0 ** 0.9 + 0.05 * 1000.0 ** 0.9), places=9)

    def test_run_id_recipe(self):
        import hashlib
        rec = {"sheet": "S06", "sheet_version": "0.1.0", "called_by": "S07", "inputs": {"a": 1.5}, "outputs": {"I": {"F_r": 5980.0}}}
        h = hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
        self.assertEqual(M.run_id(rec), f"S06-{h}")
        self.assertEqual(M.run_id({**rec, "run_date": "2026-11-07"}), M.run_id(rec))


def _spec_tabs(positions):
    """Tab list from the SPEC 'Workbook:' line (section 10), per-item tabs instantiated for the benchmark case."""
    import re
    spec = open(os.path.join(SHEET, "SPEC.md"), encoding="utf8").read()
    line = re.search(r"Workbook: (.*)", spec).group(1)
    out = []
    for name in re.findall(r"`([^`]+)`", line):
        out += [name.replace("<pos>", p) for p in positions] if "<pos>" in name else [name]
    return out


def _ok(a, b, tol=1e-9):
    if isinstance(b, bool) or isinstance(a, bool):
        return bool(a) == bool(b)
    if isinstance(b, str) or isinstance(a, str):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))


class WorkbookAgreement(unittest.TestCase):
    """Module vs the LibreOffice-recalculated workbook. Fails (does not skip) when LibreOffice is unavailable: a skipped test is not a pass."""

    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from openpyxl import load_workbook
        from sheetkit import recalc_with_libreoffice
        cls.X = X
        tmp = tempfile.mkdtemp()
        cls.path = os.path.join(tmp, "S07.xlsx")
        X.build(cls.path)
        cls.layout = X.build.layout
        rp = recalc_with_libreoffice(cls.path, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S07 is not built")
        cls.wb = load_workbook(rp, data_only=True)
        cls.wf = load_workbook(cls.path)
        # second build with a wave-spring preload entered, to exercise those formulas
        cls.path2 = os.path.join(tmp, "S07_ws.xlsx")
        X.build(cls.path2, F_ws=1200.0)
        rp2 = recalc_with_libreoffice(cls.path2, os.path.join(tmp, "r2"))
        cls.wb2 = load_workbook(rp2, data_only=True)
        X.build(cls.path)                                     # restore layout of the default build

    def test_tab_list_matches_spec(self):
        self.assertEqual(self.wf.sheetnames, _spec_tabs(list(self.X.POSITIONS)))
        self.assertEqual(self.wf.sheetnames, ["Cover", "Catalogue", "Loads", "Bearing_I", "Bearing_II", "Bearing_ex2", "TaperPairs", "Summary", "Benchmark", "Calibrations"])

    def test_formula_counts(self):
        def n(tab):
            return sum(1 for row in self.wf[tab].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
        for pos in self.X.POSITIONS:
            self.assertGreater(n(f"Bearing_{pos}"), 30, pos)
        self.assertGreater(n("TaperPairs"), 15)
        self.assertGreater(n("Summary"), 60)
        self.assertEqual(n("Loads"), 0)                       # imports are plain numbers (third cell category)
        self.assertEqual(n("Catalogue"), 0)

    def test_no_errors(self):
        for wb in (self.wb, self.wb2):
            for ws in wb:
                for row in ws.iter_rows(values_only=True):
                    for v in row:
                        self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_bearing_tabs_agree_with_module(self):
        L = self.layout["bearing_rows"]
        for pos in self.X.POSITIONS:
            ws, W = self.wb[f"Bearing_{pos}"], L[pos]
            self.assertTrue(_ok(ws[f"B{W['P']}"].value, ws[f"B{W['m_P']}"].value), pos)
            self.assertTrue(_ok(ws[f"B{W['L10h']}"].value, ws[f"B{W['m_L10h']}"].value), pos)
            self.assertTrue(_ok(ws[f"B{W['aiso']}"].value, ws[f"B{W['m_aiso']}"].value), pos)
            self.assertTrue(_ok(ws[f"B{W['Lnmh']}"].value, ws[f"B{W['m_Lnmh']}"].value), pos)

    def test_bearing_tabs_agree_with_catalogue_examples(self):
        # expected values: NTN printed P and L10h (L07-054 ex. 2 and 4), not the module's output
        L = self.layout["bearing_rows"]
        ws = self.wb["Bearing_ex2"]
        self.assertAlmostEqual(ws[f"B{L['ex2']['P']}"].value / 4380.0, 1.0, delta=0.01)
        self.assertAlmostEqual(ws[f"B{L['ex2']['L10h']}"].value / 10500.0, 1.0, delta=0.01)
        self.assertAlmostEqual(self.wb["Bearing_I"][f"B{L['I']['L10h']}"].value / 1900.0, 1.0, delta=0.01)
        self.assertAlmostEqual(self.wb["Bearing_II"][f"B{L['II']['L10h']}"].value / 7550.0, 1.0, delta=0.01)

    def test_taper_pair_and_preload(self):
        t = self.wb["TaperPairs"]
        self.assertTrue(_ok(t["J2"].value, t["L2"].value))
        self.assertTrue(_ok(t["Q13"].value, t["R13"].value))

    def test_wave_spring_case(self):
        t = self.wb["TaperPairs"]
        self.assertEqual(t["B9"].value, "NOT_RUN")
        self.assertTrue(str(t["B7"].value).startswith("NOT_RUN"))
        t2 = self.wb2["TaperPairs"]
        r = M.wave_spring_split(t2["B6"].value, 1200.0)
        self.assertTrue(_ok(t2["B7"].value, r["F_B"]) and _ok(t2["B8"].value, r["F_A"]))
        self.assertEqual(t2["B9"].value, "OK")

    def test_loads_tab_is_the_import_record(self):
        ws = self.wb["Loads"]
        rx, rec = self.X.s06_import()
        import hashlib
        h8 = hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:8]
        for r, k in ((2, "I"), (3, "II")):
            self.assertEqual((ws[f"A{r}"].value, ws[f"G{r}"].value, ws[f"H{r}"].value, ws[f"I{r}"].value), (k, "S06", rec["sheet_version"], f"S06-{h8}"))
            self.assertAlmostEqual(ws[f"C{r}"].value, rx[k]["F_r"], places=6)
            self.assertRegex(str(ws[f"J{r}"].value), r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn(("S06", "S07"), {(rec["sheet"], rec["called_by"])})
        self.assertAlmostEqual(rx["I"]["F_r"] / 5980.0, 1.0, delta=0.01)        # NTN ex. 4 printed reaction

    def test_summary(self):
        ws, lay = self.wb["Summary"], self.layout["summary"]
        for i, pos in enumerate(self.X.POSITIONS, start=3):
            self.assertTrue(_ok(ws[f"D{i}"].value, ws[f"I{i}"].value), pos)
            self.assertTrue(_ok(ws[f"E{i}"].value, ws[f"J{i}"].value), pos)
        sp = lay["spectrum_row"]
        self.assertTrue(_ok(ws[f"B{sp}"].value, ws[f"B{sp + 2}"].value))
        self.assertAlmostEqual(ws[f"B{sp}"].value / 50000.0, 1.0, delta=0.01)   # NTN ex. 5 printed mean load
        for r in lay["aiso_rows"]:
            self.assertTrue(_ok(ws[f"D{r}"].value, M.a_iso(ws[f"B{r}"].value, ws[f"A{r}"].value, 1.0)), r)
        fc = lay["fc_row"]
        self.assertAlmostEqual(ws[f"B{fc + 3}"].value / ws[f"B{fc + 4}"].value, 1.0, delta=0.01)   # 84 N printed
        self.assertTrue(_ok(ws[f"B{fc + 3}"].value, ws[f"B{fc + 5}"].value))
        e = lay["elec_row"]
        r = M.electrical_screening(100.0, 0.5)
        self.assertTrue(_ok(ws[f"B{e + 6}"].value, r["U_b_min"]) and _ok(ws[f"B{e + 7}"].value, r["U_b_max"]))
        self.assertTrue(_ok(ws[f"B{e + 8}"].value, r["U_withstand"]))
        self.assertEqual((ws[f"B{e + 9}"].value, ws[f"B{e + 10}"].value, ws[f"B{e + 11}"].value), (r["flag_at_min"], r["flag_at_max"], r["flag"]))

    def test_ndm_hybrid_cell_is_empty_on_calibrations(self):
        ws = self.wf["Calibrations"]
        rows = {ws.cell(row=i, column=1).value: ws.cell(row=i, column=2).value for i in range(2, 14)}
        self.assertIn("CAL_S07_ndm_hybrid", rows)
        self.assertIsNone(rows["CAL_S07_ndm_hybrid"])


if __name__ == "__main__":
    unittest.main()
