"""S02 acceptance tests (SPEC §8). Run: python3 -m unittest discover -s tests"""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import s02_duty_cycle_load_spectrum as M  # noqa: E402
S01 = M.S01


class TestS02(unittest.TestCase):
    def test_wltc_distance(self):          # GTR 15 class 3b: 23.27 km +/- 0.5 %
        self.assertAlmostEqual(M.cycle_distance_km(M.load_cycle("WLTC_class3b")) / 23.27, 1, delta=0.005)

    def test_midc_distance(self):          # AIS-137 MIDC: 10.65 km +/- 0.5 %
        self.assertAlmostEqual(M.cycle_distance_km(M.load_cycle("MIDC")) / 10.65, 1, delta=0.005)

    def test_teq_toy(self):                # 3 bins by hand: (100^3*1 + 200^3*2 + 300^3*1)/4 = 11.0e6 -> 222.40
        rows = [{"gear": 1, "torque_bin_Nm": T, "cycles": N} for T, N in ((100, 1), (200, 2), (300, 1))]
        self.assertAlmostEqual(M.equivalent_torque(rows, 3.0, 1), 11.0e6 ** (1 / 3), places=9)

    def test_rainflow_astm_example(self):  # ASTM E1049 example history -2,1,-3,5,-1,3,-4,4,-2 (C11-006)
        res = {}
        for rng, _, c in M.rainflow([-2, 1, -3, 5, -1, 3, -4, 4, -2]):
            res[rng] = res.get(rng, 0) + c
        self.assertEqual(res, {3: 0.5, 4: 1.5, 6: 0.5, 8: 1.0, 9: 0.5})

    def test_shift_count_matches_tally(self):
        veh = S01.Vehicle(m_kerb=1500, m_gvw=2000, tyre="225/45R17", CdA=0.70, xi=0.6)
        eng = S01.Engine([1000, 2000, 4000, 6500], [200, 320, 340, 260], 800, 6500, 1500)
        rs = S01.RatioSet([3.6, 2.1, 1.4, 1.06, 0.86, 0.71], 3.6)
        smap = S01.evaluate(veh, eng, rs, S01.Targets(n_gears=6))["shift_map"]
        sim = M.simulate(veh, eng, rs, smap, M.Segment(M.load_cycle("WLTC_class3b"), 0.0, 1700))
        tally = sum(1 for a, b in zip(sim.gear[:-1], sim.gear[1:]) if a > 0 and b > 0 and a != b)
        c = M.count_shifts(sim, rs, S01.vehicle_r_dyn_mm(veh) / 1000)
        self.assertEqual(sum(c["counts"].values()), tally)
        self.assertEqual(c["launches"], sum(1 for a, b in zip(sim.gear[:-1], sim.gear[1:]) if a == 0 and b > 0)
                         + (1 if sim.gear[0] > 0 else 0))


if __name__ == "__main__":
    unittest.main()


class TestS02v02(unittest.TestCase):
    """SPEC v0.2 additions."""

    def test_epa_cycle_distances(self):   # EPA rated: UDDS 7.45 mi, HWFET 10.26 mi, US06 8.01 mi, FTP-75 11.04 mi (+/- 0.5 %)
        mi = 1.609344
        for name, ref in (("epa/udds_ftp75_cold", 7.45), ("epa/hwfet", 10.26), ("epa/us06", 8.01)):
            self.assertAlmostEqual(M.cycle_distance_km(M.load_cycle(name)) / (ref * mi), 1, delta=0.005, msg=name)
        self.assertAlmostEqual(M.cycle_distance_km(M.ftp75_full()) / (11.04 * mi), 1, delta=0.005)

    def _case(self):
        veh = S01.Vehicle(m_kerb=1500, m_gvw=1800, tyre="225/45R17", CdA=0.70, xi=0.6)
        eng = S01.Engine([1000, 2000, 4000, 6500], [200, 320, 340, 260], 800, 6500, 1500)
        rs = S01.RatioSet([3.6, 2.1, 1.4, 1.06, 0.86, 0.71], 3.6)
        return veh, eng, rs

    def test_overrun_times_eta(self):
        veh, eng, rs = self._case()
        smap = S01.evaluate(veh, eng, rs, S01.Targets(n_gears=6))["shift_map"]
        trace = [60.0, 60.0, 57.0, 54.0, 51.0, 48.0, 48.0]          # coasting deceleration
        sim = M.simulate(veh, eng, rs, smap, M.Segment(trace, 0.0, 1700), overrun_frac=-10.0)
        r = S01.vehicle_r_dyn_mm(veh) / 1000
        ov, eta = rs.overall(), 0.95
        j = 3
        k = sim.gear[j] - 1
        F = S01.road_load(trace[j] / 3.6, 1700, 0.0, veh) + 1700 * S01.rotating_mass_factor(veh, eng, ov[k], r, eta, 1700) * (-3 / 3.6)
        self.assertLess(F, 0)
        self.assertAlmostEqual(sim.T_in[j], F * r * eta / ov[k], places=9)

    def test_hours_floor(self):
        veh, eng, rs = self._case()
        a = M.run(veh, eng, rs, 100000.0)
        b = M.run(veh, eng, rs, 100000.0, life_h=2 * a["hours_from_km"])
        self.assertAlmostEqual(b["hours_scale"], 2.0, places=9)
        self.assertAlmostEqual(sum(b["N_k"].values()) / sum(a["N_k"].values()), 2.0, places=9)
        c = M.run(veh, eng, rs, 100000.0, life_h=0.5 * a["hours_from_km"])
        self.assertEqual(c["hours_scale"], 1.0)

    def test_wot_weights(self):
        veh, eng, rs = self._case()
        smap = S01.evaluate(veh, eng, rs, S01.Targets(n_gears=6))["shift_map"]
        seg = M.Segment(M.load_cycle("WLTC_class3b")[:590], 0.0, 1700)
        sim = M.simulate(veh, eng, rs, smap, seg)
        w, wsim = M.wot_events(veh, eng, rs, smap, seg, sim, {"launch": 0.03, "accel": 0.02})
        self.assertTrue(all(x in (1.0, 0.97, 0.98) for x in w))
        self.assertTrue(set(wsim.w) <= {0.03, 0.02} and wsim.t)
        Tfull = [S01.engine_torque(eng, max(n, 1500) if g == 1 else n) for g, n in zip(wsim.gear, wsim.n_in)]
        self.assertTrue(all(T <= tf + 1e-9 for T, tf in zip(wsim.T_in, Tfull)))


class TestV045(unittest.TestCase):
    """SPEC v0.4-v0.4.5 name and count changes (BACKLOG 260). Expected values from the SPEC, written out here."""

    def test_calibrations(self):
        self.assertEqual(M.CALIBRATIONS["CAL_S02_p_misuse"].default, 0.01)        # SPEC §3/§6, v0.4.3 §121
        self.assertEqual(M.CALIBRATIONS["CAL_S02_presel_cancel"].default, 0.2)    # SPEC §6, count x 1.2
        self.assertEqual(M.CALIBRATIONS["CAL_S02_wot_share"].default, {"launch": 0.03, "accel": 0.02})   # §105(c)
        self.assertEqual((M.VERSION, M.SPEC_VERSION), ("0.4.6", "0.4.6"))

    def test_preselections_hand(self):
        # shifts 1-2 x10, 2-3 x5, 3-2 x2, 2-1 x4: preselections into 2 = 12, 3 = 5, 1 = 4, each x 1.2
        got = M.preselection_counts({"1-2": 10, "2-3": 5, "3-2": 2, "2-1": 4})
        self.assertEqual(set(got), {1, 2, 3})
        for g, v in {1: 4.8, 2: 14.4, 3: 6.0}.items():
            self.assertAlmostEqual(got[g], v, places=12)

    def test_mode_index_beside_gear(self):
        sp = M.bin_spectrum([(M.SimResult(t=[0.0, 1.0], v=[0, 0], gear=[1, 2], T_in=[50.0, 60.0], n_in=[1000.0, 2000.0], dt=1.0), 1.0)],
                            2, 0.0, 100.0, 3000.0, 4, 3)
        if True:
            self.assertTrue(all(r["mode"] == 1 for r in sp.rows))
            self.assertEqual(len(sp.rows), 2)


class TestV046(unittest.TestCase):
    """SPEC v0.4.6 (fable-4 section 282): CAL_S02_p_misuse is the share of life distance in the abusive-event bins."""

    def test_overload_events_carry_the_share(self):
        veh, eng, rs, life, arch, lbl, src = __import__("benchmark_cases").workbook_case()
        ev = {e["event"].split(" (")[0]: e for e in M.overload_events(eng, "manual", life_km=240000.0)}
        for k in ("clutch dump / hard launch", "curb strike"):
            self.assertEqual(ev[k]["distance_share"], 0.01)                   # SPEC table: 0.01
            self.assertAlmostEqual(ev[k]["distance_km"], 2400.0, places=9)    # 0.01 x 240,000 km
            self.assertIsNone(ev[k]["count"])                                 # no rate in the SPEC: not derived (BACKLOG 316)
        self.assertNotIn("distance_share", ev["reverse into drive"])

    def test_regular_spectrum_not_scaled(self):
        """The share adds events; it does not scale the spectrum: the run's N_k equals the run with the share changed."""
        veh, eng, rs, life, arch, lbl, src = __import__("benchmark_cases").workbook_case()
        a = M.run(veh, eng, rs, life, arch=arch)
        import dataclasses
        from unittest import mock
        cal = dataclasses.replace(M.CALIBRATIONS["CAL_S02_p_misuse"], default=0.05)
        with mock.patch.dict(M.CALIBRATIONS, {"CAL_S02_p_misuse": cal}):
            b = M.run(veh, eng, rs, life, arch=arch)
        self.assertEqual(a["N_k"], b["N_k"])
        self.assertEqual(a["T_eq"], b["T_eq"])
        self.assertEqual(b["overloads"][0]["distance_share"], 0.05)


class TestWorkbookAgreement(unittest.TestCase):
    """Workbook (recalculated in LibreOffice) agrees with the module to 4 s.f. (shared convention, S01 §8)."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "_common"))
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        from export_workbook import export, _benchmark_record
        from benchmark_cases import workbook_case
        tmp = tempfile.mkdtemp()
        veh, eng, rs, life, arch, lbl, src = workbook_case()
        p, cls.out = export(veh, eng, rs, life, None, arch, path=os.path.join(tmp, "S02_test.xlsx"), case_label=lbl,
                            benchmark_rows=_benchmark_record()[0])
        cls.wb_f = load_workbook(p)
        rp = recalc_with_libreoffice(p, os.path.join(tmp, "r"))
        if rp is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S02 is not built (a skip is not a pass)")
        cls.wb = load_workbook(rp, data_only=True)

    def nm(self, n):
        sh, ref = list(self.wb.defined_names[n].destinations)[0]
        return self.wb[sh][ref.replace("$", "")].value

    def close(self, a, b):
        self.assertTrue(abs(a - b) <= 5e-4 * max(abs(a), abs(b), 1e-12), f"{a} vs {b}")

    def test_no_errors(self):
        for ws in self.wb:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    self.assertFalse(isinstance(v, str) and v.startswith(("#", "Err:")), ws.title)

    def test_per_gear(self):
        o = self.out
        for k in o["N_k"]:
            self.close(self.nm(f"g{k}_time_s"), o["time_k"][k])
            self.close(self.nm(f"g{k}_N_revs"), o["N_k"][k])
            for p in ("bending", "pitting", "ball", "roller"):
                self.close(self.nm(f"g{k}_T_eq_{p}"), o["T_eq"][k][p])
            self.close(self.nm(f"g{k}_test_time_s"), o["test_spectrum_bending"][k]["time_s"])

    def test_counts_and_thermal(self):
        o = self.out
        self.close(self.nm("launches"), o["launches"])
        self.close(self.nm("shifts_total"), sum(o["shifts"].values()))
        self.assertEqual(self.nm("thermal_usage"), o["thermal_worst"]["usage"])
        self.close(self.nm("thermal_P"), o["thermal_worst"]["P_mean_kW"])

    def test_tab_set_matches_spec(self):
        """SPEC v0.4.5 'Workbook:' line, compared as a set (round 9 'Lane E, per spec'); an Imports tab is ignored (Fable-3 B)."""
        import re
        spec = open(os.path.join(os.path.dirname(HERE), "SPEC.md"), encoding="utf-8").read()
        line = [l for l in spec.splitlines() if "Workbook: `" in l][0].split("Workbook: `", 1)[1]
        line = "`" + line
        want = set()
        for nm in re.findall(r"`([^`]+)`", line):
            if nm == "LDD_gear<k>":
                want |= {f"LDD_gear{k}" for k in range(1, len(self.out["N_k"]) + 1)}
            else:
                want.add(nm)
        self.assertEqual(set(self.wb_f.sheetnames) - {"Imports"}, want)

    def test_overloads_share_formulas(self):
        ws = self.wb["Overloads"]
        for r in (2, 4):
            self.assertAlmostEqual(ws.cell(row=r, column=5).value, 0.01, places=12)
            self.assertAlmostEqual(ws.cell(row=r, column=6).value, 0.01 * self.out["spectrum"].life_km, delta=1e-6)

    def test_benchmark_tab_live_formulas(self):
        """Fable-2 236(e): deviation / status cells are formulas; the recalculated status equals the recorded one (S09/S16 pattern)."""
        from export_workbook import _benchmark_record
        rows, _ = _benchmark_record()
        wf, wv = self.wb_f["Benchmark"], self.wb["Benchmark"]
        nform = 0
        for k, row in enumerate(rows):
            r = 4 + k
            self.assertEqual(wv.cell(row=r, column=3).value, row["check"])
            if row["status"] in ("PASS", "FAIL") and row["ours"] is not None:
                self.assertTrue(str(wf.cell(row=r, column=8).value).startswith("="), row["check"])
                self.assertEqual(wv.cell(row=r, column=8).value, row["status"], row["check"])
                nform += 1
            else:
                self.assertEqual(wv.cell(row=r, column=8).value, row["status"])
        self.assertGreater(nform, 10)

    def test_preselections_formula(self):
        """Manual case: the DCT preselection rows are blank (arch is not DCT), present as formulas."""
        ws = self.wb_f["Shifts"]
        f = [c.value for c in ws["B"] if isinstance(c.value, str) and "CAL_S02_presel_cancel" in c.value]
        self.assertEqual(len(f), len(self.out["N_k"]))

    def test_outputs_are_formulas(self):
        for sh in ("Summary", "Shifts", "TestSpectrum", "LDD_gear1"):
            for row in self.wb_f[sh].iter_rows(min_row=4, min_col=3, max_col=34, max_row=40):
                for c in row:
                    self.assertFalse(isinstance(c.value, float), f"pasted value {sh}!{c.coordinate}")
