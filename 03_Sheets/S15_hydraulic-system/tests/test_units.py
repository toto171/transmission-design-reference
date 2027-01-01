"""S15 acceptance tests (SPEC v0.3.5 §8; Fable-2 §232) and module/workbook agreement. Run: python -m unittest discover -s tests
The agreement class fails, and does not skip, when LibreOffice is absent: a sheet whose agreement test cannot run is not built."""
import math, os, re, sys, tempfile, unittest
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s15_hydraulics as M  # noqa: E402


class Acceptance(unittest.TestCase):
    def test_flow_budget_sums(self):
        fb = M.flow_budget(6.0, 100.0, 5, 12, 3.0, 5.0, 5.0, 1.0, 9.0, 0.06)
        parts = sum(v for k, v in fb.items() if k != "Q_demand")
        self.assertAlmostEqual(fb["Q_demand"], parts, places=12)
        self.assertAlmostEqual(fb["Q_shift"], 9.0 / 1000 / 0.06 * 60, places=12)
        self.assertAlmostEqual(fb["Q_leak_clutches"], 5 * 0.5 * 0.6, places=9)      # 0.5 L/min at 10 bar, 100 °C, ∝ p

    def test_leak_cold_factor(self):
        self.assertAlmostEqual(M.leak_Lpm(10.0, 20.0) / M.leak_Lpm(10.0, 100.0), 0.2, places=9)

    def test_pump_sizing_inverse(self):
        Vd = M.size_pump(20.0, 700.0, 1.0)
        self.assertAlmostEqual(Vd * 700.0 * 1.0 * 0.90 / 1000.0, 1.1 * 20.0, places=9)
        self.assertAlmostEqual(M.pump_flow(Vd, 700.0, 1.0, 700.0), 22.0, places=9)
        # book Part IV ch 14 hand values (PartIV_recompute S15.2 rows)
        self.assertAlmostEqual(M.size_pump(21.0, 1800.0, 1.0, 0.95), 13.5088, places=3)
        self.assertAlmostEqual(M.size_pump(21.0, 700.0, 1.0, 0.90), 36.667, places=3)

    def test_orifice_hand_value(self):
        # d = 1 mm, Δp = 5 bar, C_d 0.65, ρ 850: 0.65·π/4·1e-6·√(2·5e5/850)·6e4 = 1.0506 L/min
        self.assertAlmostEqual(M.orifice_flow_Lpm(5.0, d_mm=1.0, Cd=0.65, rho=850.0), 1.05062, places=4)
        self.assertAlmostEqual(M.orifice_flow_Lpm(-5.0, d_mm=1.0), -M.orifice_flow_Lpm(5.0, d_mm=1.0), places=12)

    def test_laminar_term_and_K1(self):
        K1 = M.K1_passage(1.0, 40.0, 6.0, 850.0)
        hand = math.pi * 1e-12 / (128 * 850 * 6e-6 * 0.04) * 1e5 * 60000
        self.assertAlmostEqual(K1, hand, places=9)
        self.assertAlmostEqual(M.fill_flow_parallel_Lpm(3.0, 1.0, K1) - M.orifice_flow_Lpm(3.0, d_mm=1.0), 3.0 * K1, places=12)

    def test_series_restriction(self):
        """S15.3 (RULINGS round 6 §133/148): Δp = Q/K₁ + ρQ²/(2C_d²A²); the solved Q returns Δp; limits."""
        K1, d, dp = 1.5, 1.6, 5.0
        Q = M.fill_flow_Lpm(dp, d, K1)
        A = math.pi / 4 * (d * 1e-3) ** 2
        back = Q / K1 + 850.0 * (Q / 60000) ** 2 / (2 * 0.65 ** 2 * A ** 2) / 1e5
        self.assertAlmostEqual(back, dp, places=9)
        self.assertLess(Q, min(M.orifice_flow_Lpm(dp, d_mm=d), K1 * dp))
        self.assertAlmostEqual(M.fill_flow_Lpm(dp, d, None), M.orifice_flow_Lpm(dp, d_mm=d), places=12)
        self.assertAlmostEqual(M.fill_flow_Lpm(-dp, d, K1), -Q, places=12)

    def test_structural_compliance_slows_ramp(self):
        c = M.illustrative_case()
        el = dict(c["el"], n_leak=0)
        V = el["V_dead"] + el["A_p"] * el["s_kiss"]
        r0 = M.fill_release_sim(dict(el, C_struct=0.0), c["feed"], 90.0, p_target_bar=6.0, t_end=0.2, Q_source_Lpm=6.0, dt=2e-6, record_every=1000)
        r1 = M.fill_release_sim(dict(el, C_struct=M.c_struct_from_ratio(V, 5.0, 15.0)), c["feed"], 90.0, p_target_bar=6.0,
                                t_end=0.2, Q_source_Lpm=6.0, dt=2e-6, record_every=1000)
        self.assertGreater((r1["t_target"] - r1["t_kiss"]) / (r0["t_target"] - r0["t_kiss"]), 10)

    def test_fill_rigid_constant_source(self):
        """§8: with infinite supply (constant flow source) and zero compliance, t_fill = V_fill/Q."""
        c = M.illustrative_case()
        el = dict(c["el"], compliance=False, n_leak=0)
        o = M.fill_release_sim(el, c["feed"], 90.0, Q_source_Lpm=6.0, p_target_bar=5.0, t_end=0.5)
        t_hand = o["V_fill_cm3"] / 1000.0 / 6.0 * 60.0
        self.assertLessEqual(abs(o["t_kiss"] - t_hand), 2 * 0.5e-3 + 1e-12)
        self.assertAlmostEqual(o["t_fill"], o["t_kiss"] + M.cal("CAL_S15_t_solenoid"), places=12)

    def test_spring_floor(self):
        el = {"A_p": 0.005, "F0": 500.0, "k": 1e5, "F_seal": 25.0, "k_is": 4e5, "s_free": 1e-3}
        self.assertAlmostEqual(M.pressure_floor_bar(0.0, el), 525.0 / 0.005 / 1e5, places=12)       # eq. 2.6
        self.assertAlmostEqual(M.pressure_floor_bar(1.5e-3, el), (500 + 150 + 200 + 25) / 0.005 / 1e5, places=12)  # region 3

    def test_fill_pressure_never_below_floor_during_stroke(self):
        c = M.illustrative_case()
        o = M.fill_release_sim(c["el"], c["feed"], 90.0, p_target_bar=6.0)
        tr = o["trace"]
        stroking = [(p, s) for p, s in zip(tr["p"], tr["s_mm"]) if 0 < s < c["el"]["s_kiss"] * 1e3]
        self.assertTrue(stroking)
        for p, s in stroking:
            self.assertGreaterEqual(p + 1e-9, M.pressure_floor_bar(s / 1e3, c["el"]))

    def test_release_completes(self):
        c = M.illustrative_case()
        self.assertIsNotNone(M.fill_release_sim(c["el"], c["feed"], 90.0, release=True, t_end=2.0)["t_release"])

    def test_cold_fill_longer(self):
        c = M.illustrative_case()
        hc = M.fill_hot_cold(c["el"], c["feed"], p_target_bar=6.0, t_end=0.6)
        self.assertGreater(hc["ratio"], 1.0)

    def test_pump_power_constant_cycle(self):
        """§8: pump power over a constant-speed, constant-pressure cycle equals p Q t/η, with S15.2's η = η_vol η_mech on the
        delivered flow (Fable 216(c)). Hand value: 10 bar, Q = 15 · 2000 · 0.95/1000 = 28.5 L/min, 0.95 · 0.85 = 0.8075:
        P = 285/(600 · 0.8075) = 0.58824 kW, 58.824 kJ in 100 s (0.55882 kW was the superseded form, without η_vol)."""
        Vd = 15.0
        r = M.pump_power_cycle(Vd, 1.0, 700.0, [{"n_e": 2000.0, "p_line": 10.0, "Q_demand": 99.0, "t_s": 100.0}])
        self.assertAlmostEqual(r["E_fixed_kJ"], 58.824, places=3)
        self.assertAlmostEqual(M.pump_power_kW(10.0, 28.5, 0.95, 0.85), 0.58824, places=5)
        self.assertAlmostEqual(r["rows"][0]["eta_pump"], 0.8075, places=12)
        self.assertAlmostEqual(r["rows"][0]["eta_vol"], 0.95, places=12)

    def test_pump_power_needs_eta_vol(self):
        """S15.2 reads low by η_vol without it (D-S15-3): the argument is required."""
        with self.assertRaises(TypeError):
            M.pump_power_kW(10.0, 28.5)

    def test_eta_pump_output(self):
        """η_pump = η_vol η_mech, an output for S18: 0.90 · 0.85 at hot idle (§6 marks)."""
        self.assertAlmostEqual(M.eta_pump(0.90), 0.765, places=12)
        R = M.run()
        self.assertAlmostEqual(R["eta_pump"][0], 0.765, places=12)
        self.assertEqual(len(R["eta_pump"]), len(M.illustrative_case()["cycle"]))

    def test_pump_power_map(self):
        """§10: a map point is S15.2 by hand: V_d 20, 3000 rpm, 15 bar: Q = 57 L/min, P = 855/(600 · 0.8075) = 1.76471 kW."""
        rows = M.pump_power_map(20.0, 1.0, 700.0, [700.0, 3000.0], [5.0, 15.0])
        self.assertEqual(len(rows), 4)
        r = [x for x in rows if x["n_e"] == 3000.0 and x["p_line"] == 15.0][0]
        self.assertAlmostEqual(r["Q_pump"], 57.0, places=9)
        self.assertAlmostEqual(r["P_kW"], 1.76471, places=4)

    def test_c_struct_thin_cylinder(self):
        """§161(e) hand value: d 100, t 5, l 20 mm, E 210,000 MPa: π 1e6 · 20/(4 · 210000 · 5) = 0.0149600 mm³/MPa
        = 1.49600e-14 m³/Pa = 1.49600e-3 cm³/bar."""
        C = M.c_struct_thin_cylinder(100.0, 5.0, 20.0)
        self.assertAlmostEqual(C / 1.49600e-14, 1.0, delta=1e-4)
        self.assertAlmostEqual(M.c_struct_cm3_bar(C) / 1.49600e-3, 1.0, delta=1e-4)
        self.assertAlmostEqual(M.c_struct_thin_cylinder(100.0, 5.0, 20.0, 70000.0) / C, 3.0, places=9)     # E is the divisor

    def test_c_struct_default_and_missing_parameter(self):
        """Default from the cylinder; a missing parameter leaves only that term structural (§161(b)), and the fill still runs."""
        c = M.illustrative_case()
        o = M.fill_release_sim(c["el"], c["feed"], 90.0, p_target_bar=6.0)
        self.assertAlmostEqual(o["C_struct"], M.c_struct_thin_cylinder(120.0, 4.0, 10.0), places=20)
        self.assertIn("thin cylinder", o["C_struct_basis"])
        m = M.fill_release_sim(dict(c["el"], cyl={"d_mm": 120.0, "t_mm": 4.0}), c["feed"], 90.0, p_target_bar=6.0)
        self.assertEqual(m["C_struct"], 0.0)
        self.assertIn("structural", m["C_struct_basis"])
        self.assertIsNotNone(m["t_fill"])

    def test_lube_check_reads_the_mark(self):
        """Step 5: 2 L/min, Ø3 × 400 mm, ΣK 2, 100 °C, ν 6 mm²/s, ρ 850: v = 4.7157 m/s, Re = 2,357.9 (Blasius f = 0.04537),
        Δp = (0.04537 · 133.33 + 2) · 850 · 4.7157²/2 = 0.7605 bar; far end 2.0 − 0.7605 = 1.2395 bar against 0.5."""
        p = {"Q": 2.0, "d_mm": 3.0, "L_mm": 400.0, "K": 2.0}
        r = M.lube_check(2.0, p, 100.0)
        self.assertAlmostEqual(r["p_far_bar"], 1.2395, delta=0.0005)
        self.assertEqual(r["dp_lube_min"], M.cal("CAL_S15_dp_lube_min"))
        self.assertTrue(r["ok"])
        self.assertFalse(M.lube_check(1.2, p, 100.0)["ok"])                 # 0.44 bar at the far end

    def test_p_min_per_consumer(self):
        """D-S15-1: each consumer has its floor and the variator enters as its own (S16); the highest floor governs at zero torque."""
        g = M.illustrative_case()["gears"]
        base = M.line_pressure_schedule([0.0], g)
        self.assertTrue(all(r["floor"] == 4.5 for r in base))
        v = M.line_pressure_schedule([0.0], g, {"lubrication": 4.5, "control": 4.5, "variator": 12.0})
        self.assertTrue(all(r["p_line"] == 12.0 and r["floor_consumer"] == "variator" for r in v))
        self.assertEqual(M.consumer_floors({"lubrication": 4.5, "variator": None}), {"lubrication": 4.5})

    def test_regulator_spool_not_decided(self):
        """Step 4 prints no regulator equation: the characteristic is the p_line line, spool forces NOT_RUN."""
        r = M.regulator_characteristic(M.line_pressure_schedule([0.0, 100.0], M.illustrative_case()["gears"]))
        self.assertEqual(r["spool_forces"], "NOT_RUN")
        self.assertEqual(len(r["p_line_vs_T_in"][1]), 2)
        self.assertEqual(r["model"], "ideal, p_line = p_set")                         # Fable-2 §232: ideal by default

    def test_regulator_ideal_by_default(self):
        """Fable-2 §232: CAL_S15_reg_droop default 0 bar per L/min, basis practice; p_line = p_set whatever the flow."""
        c = M.CALIBRATIONS["CAL_S15_reg_droop"]
        self.assertEqual(c.default, 0.0)
        self.assertIn("practice", c.basis)
        self.assertEqual(M.regulated_pressure(12.0, 25.0), 12.0)
        for row in M.run()["cycle"]["rows"]:
            self.assertEqual(row["p_line_reg"], row["p_set"])

    def test_regulator_droop_on_q_reg(self):
        """Droop multiplies Q_reg, the flow the regulator passes (the spec's reading; BACKLOG 253 open): 12 bar set, 0.05 bar per L/min,
        20 L/min through the regulator: 12 - 0.05 x 20 = 11.0 bar. On the duty cycle Q_reg = Q_pump - Q_demand, and the fixed pump's
        power falls with the line: P = p_line Q_pump/(600 eta_vol eta_mech)."""
        self.assertAlmostEqual(M.regulated_pressure(12.0, 20.0, 0.05), 11.0, places=12)
        self.assertEqual(M.regulated_pressure(12.0, -3.0, 0.05), 12.0)               # no flow through the regulator, no droop
        R = M.run()
        Vd, ip, ni = R["V_d_req"], M.illustrative_case()["i_pump"], M.illustrative_case()["n_idle"]
        pts = [{k: r[k] for k in ("name", "n_e", "p_line", "t_s", "Q_demand")} for r in R["cycle"]["rows"]]
        cy = M.pump_power_cycle(Vd, ip, ni, pts, droop=0.05)
        for r in cy["rows"]:
            self.assertAlmostEqual(r["Q_reg_Lpm"], max(r["Q_pump"] - r["Q_demand"], 0.0), places=12)
            self.assertAlmostEqual(r["p_line_reg"], r["p_set"] - 0.05 * r["Q_reg_Lpm"], places=12)
            self.assertAlmostEqual(r["P_fixed_kW"], r["p_line_reg"] * r["Q_pump"] / (600 * r["eta_pump"]), places=12)

    def test_appendix_c_spring_floor(self):
        """§7: F_initial/A_N closes on the held kiss pressures, 6.0 and 2.2 bar (L02-024 Appendix C)."""
        k1, k2 = M.APPENDIX_C["K1"], M.APPENDIX_C["K2"]
        self.assertAlmostEqual(M.pressure_floor_bar(0.0, {"F0": k1["F_initial_N"], "k": 0.0, "A_p": k1["A_N_m2"]}), 6.0, places=9)
        self.assertAlmostEqual(M.pressure_floor_bar(0.0, {"F0": k2["F_initial_N"], "k": 0.0, "A_p": k2["A_N_m2"]}), 2.2, delta=0.05)

    def test_pump_margin(self):
        self.assertAlmostEqual(M.pump_margin_pct(M.size_pump(20.0, 700.0), 20.0, 700.0), 10.0, places=9)

    def test_S15_4_S_T_on_torque_only(self):
        p0 = M.p_req_bar(0.0, 6, 0.12, 70.0, 6500.0, F_spring=1100.0, S_T=1.3)
        self.assertAlmostEqual(p0, 1100.0 / 6500.0 * 10, places=12)
        p1 = M.p_req_bar(200.0, 6, 0.12, 70.0, 6500.0, F_spring=1100.0, F_cf=300.0, S_T=1.3)
        self.assertAlmostEqual(p1, (1.3 * 200.0 / (6 * 0.12 * 0.070) + 1100.0 - 300.0) / 6500.0 * 10, places=12)

    def test_line_pressure_floor(self):
        s = M.line_pressure_schedule([0.0], M.illustrative_case()["gears"])
        self.assertTrue(all(r["p_line"] >= M.cal("CAL_S15_p_min") for r in s))

    def test_beta_eff_points(self):
        """§7/§8: x_air 0.6 % → 165 bar by L02-057 eq. 4.4; 3 % → ≈ 33 bar; forms agree at 1 bar; β → β_oil without air."""
        self.assertAlmostEqual(M.beta_eff(1.0, 0.006), 165.0, delta=0.5)
        self.assertAlmostEqual(M.beta_eff(1.0, 0.03), 33.27, delta=0.05)
        self.assertAlmostEqual(M.beta_eff(1.0, 0.03, form="constant_air"), M.beta_eff(1.0, 0.03), places=12)
        self.assertAlmostEqual(M.beta_eff(9.0, 0.03), 1 / (1 / 16760 + 0.03 / 9 / 9), places=6)         # air at pressure is the default
        self.assertAlmostEqual(M.compressed_volume_cm3(42, 1, 9, 0.03), 1.14, delta=0.005)
        self.assertAlmostEqual(M.beta_eff(5.0, 0.0), 16760.0, places=6)
        self.assertGreater(M.beta_eff(10.0, 0.006), M.beta_eff(2.0, 0.006))

    def test_viscosity_fit(self):
        self.assertAlmostEqual(M.viscosity(40.0), 30.0, places=6)
        self.assertAlmostEqual(M.viscosity(100.0), 6.0, places=6)

    def test_passage_regimes(self):
        hot = M.passage_dp_bar(25.0, 8.0, 300.0, 100.0)
        cold = M.passage_dp_bar(25.0, 8.0, 300.0, -20.0)
        self.assertEqual(cold["regime"], "laminar")
        self.assertAlmostEqual(cold["f"], 64.0 / cold["Re"], places=12)
        self.assertGreater(cold["dp_bar"], hot["dp_bar"])

    def test_lube_minimum_flow_and_dT_pack(self):
        r = M.cooler_lube_split(2.0, [{"name": "x", "d_or_mm": 2.0, "P_heat_kW": 1.0, "dT_allow": 15.0}])[0]
        self.assertAlmostEqual(r["Q_min"], 1000.0 / (850 * 2000 * 15) * 60000, places=9)
        r2 = M.cooler_lube_split(2.0, [{"name": "pack", "d_or_mm": 2.0, "P_heat_kW": 1.0}])[0]
        self.assertEqual(r2["status"], "INFO")
        self.assertAlmostEqual(r2["dT_at_Q"], M.dT_pack(1.0, r2["Q"]), places=9)
        self.assertAlmostEqual(M.dT_pack(1.0), 1000.0 / (850 * 2000 * 3.5 / 60000), places=9)       # §126(b), 3.5 L/min default

    def test_calibrations_listed(self):
        names = [c.name for c in M.list_calibrations()]
        for n in ("CAL_S15_leak_clutch", "CAL_S15_leak_valve", "CAL_S15_eta_vol", "CAL_S15_eta_mech", "CAL_S15_Cd", "CAL_S15_C_struct",
                  "CAL_S15_beta_eff", "CAL_S15_p_min", "CAL_S15_dT_pack"):
            self.assertIn(n, names)
        self.assertEqual(M.cal("CAL_S15_beta_eff")["beta_oil_bar"], 16760.0)


def spec_tabs():
    """Tab set from the SPEC §10 'Workbook:' line; `Fill_<element>` comes back as the per-item pattern."""
    with open(os.path.join(HERE, "SPEC.md"), encoding="utf-8") as f:
        text = f.read()
    line = re.search(r"Workbook:(.*?)\. The tab list", text).group(1)
    return set(re.findall(r"`([^`]+)`", line))


class WorkbookAgreement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import export_workbook as X
        from sheetkit import recalc_with_libreoffice
        from openpyxl import load_workbook
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(cls.tmp, "S15_hydraulic-system.xlsx")
        wb, cls.R = X.build()
        wb.save(src)
        cls.formulas = load_workbook(src)
        os.environ["APPDATA"] = cls.tmp                # a private LibreOffice profile: other lanes may be running it
        out = recalc_with_libreoffice(src, os.path.join(cls.tmp, "out"))
        if out is None:
            raise AssertionError("LibreOffice not available: the agreement test cannot run, so S15 is not built")
        cls.wb = load_workbook(out, data_only=True)

    def test_tab_list_matches_spec(self):
        """Fable 218: tab lists compare as sets; per-item tabs are instantiated for the case."""
        want = {t.replace("Fill_<element>", "Fill_C2") for t in spec_tabs()}
        self.assertEqual(set(self.formulas.sheetnames), want)

    def test_no_error_cells(self):
        for ws in self.wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    self.assertFalse(isinstance(c.value, str) and (c.value.startswith("#") or c.value.startswith("Err:")),
                                     f"{ws.title}!{c.coordinate} = {c.value}")

    def test_live_tabs_hold_formulas(self):
        """Live tabs: every tab but Fill_C2 (trace) and Cover/Calibrations carries formulas (Built means)."""
        for t in ("Inputs", "FlowBudget", "Pump", "LinePressure", "Passages", "CoolerLube", "BetaEff", "Accumulator", "Benchmark"):
            n = sum(1 for row in self.formulas[t].iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("="))
            self.assertGreater(n, 0, t)

    def test_flow_budget_and_pump(self):
        f = self.wb["FlowBudget"]
        vals = {f.cell(r, 1).value: f.cell(r, 2).value for r in range(3, 15)}
        self.assertAlmostEqual(vals["Q_demand,idle"], self.R["flow_budget_idle"]["Q_demand"], places=9)
        self.assertAlmostEqual(vals["V_d,req (S15.2) cm³/rev"], self.R["V_d_req"], places=9)
        self.assertAlmostEqual(vals["margin at hot idle %"], self.R["margin_pct"], places=9)
        p = self.wb["Pump"]
        n = len(self.R["cycle"]["rows"]) + 2
        self.assertAlmostEqual(p.cell(n, 11).value, self.R["cycle"]["E_fixed_kJ"], places=6)
        self.assertAlmostEqual(p.cell(n, 12).value, self.R["cycle"]["E_var_kJ"], places=6)
        for i, row in enumerate(self.R["cycle"]["rows"]):
            self.assertAlmostEqual(p.cell(2 + i, 9).value, row["P_fixed_kW"], places=9)
            self.assertAlmostEqual(p.cell(2 + i, 10).value, row["P_var_kW"], places=9)
            self.assertAlmostEqual(p.cell(2 + i, 13).value, row["eta_pump"], places=12)
            self.assertAlmostEqual(p.cell(2 + i, 14).value, row["P_dump_kW"], places=9)
            self.assertAlmostEqual(p.cell(2 + i, 15).value, row["Q_reg_Lpm"], places=9)
            self.assertAlmostEqual(p.cell(2 + i, 16).value, row["p_line_reg"], places=9)

    def test_pump_map(self):
        p = self.wb["Pump"]
        r0 = len(self.R["cycle"]["rows"]) + 2 + 5 + 2
        for i, row in enumerate(self.R["pump_map"]):
            self.assertEqual(p.cell(r0 + i, 1).value, row["n_e"])
            self.assertAlmostEqual(p.cell(r0 + i, 6).value, row["eta_pump"], places=12)
            self.assertAlmostEqual(p.cell(r0 + i, 7).value, row["P_kW"], places=9)

    def test_line_pressure(self):
        l = self.wb["LinePressure"]
        for i, row in enumerate(self.R["schedule"]):
            self.assertAlmostEqual(l.cell(2 + i, 8).value, row["p_line"], places=9)

    def test_beta_passages_lube(self):
        b = self.wb["BetaEff"]
        self.assertAlmostEqual(b.cell(12, 2).value, M.beta_eff(1.0), places=6)
        self.assertAlmostEqual(b.cell(17, 3).value, M.beta_eff(10.0), places=6)
        self.assertAlmostEqual(b.cell(17, 2).value, M.beta_eff(10.0, form="constant_air"), places=6)
        pa = self.wb["Passages"]
        for i, row in enumerate(self.R["passages"]):
            self.assertAlmostEqual(pa.cell(2 + i, 11).value, row["dp_bar"], places=9)
        r = 2 + len(self.R["passages"]) + 2
        self.assertAlmostEqual(pa.cell(r, 2).value, self.R["lube_check"]["p_far_bar"], places=9)
        self.assertEqual(pa.cell(r + 2, 2).value, "PASS" if self.R["lube_check"]["ok"] else "FAIL")
        c = self.wb["CoolerLube"]
        for i, row in enumerate(self.R["lube"]):
            self.assertAlmostEqual(c.cell(2 + i, 5).value, row["Q"], places=9)
            if row["Q_min"] is not None:
                self.assertAlmostEqual(c.cell(2 + i, 6).value, row["Q_min"], places=9)
            self.assertAlmostEqual(c.cell(2 + i, 8).value, row["dT_at_Q"], places=9)

    def test_epump_live(self):
        a = self.wb["Accumulator"]
        for r, k in ((2, "Q_Lpm"), (3, "P_kW"), (4, "E_kJ_per_stop")):
            self.assertAlmostEqual(a.cell(r, 6).value, self.R["epump"][k], places=9)
            self.assertAlmostEqual(a.cell(r, 7).value, self.R["epump"][k], places=12)
        self.assertTrue(self.formulas["Accumulator"]["F2"].value.startswith("="))

    def test_c_struct_live(self):
        i = self.wb["Inputs"]
        v = {i.cell(r, 1).value: i.cell(r, 2).value for r in range(1, i.max_row + 1)}
        self.assertAlmostEqual(v["C_struct"] / self.R["fill"]["hot"]["C_struct"], 1.0, delta=1e-12)

    def test_benchmark_live(self):
        b = self.wb["Benchmark"]
        n = 0
        for r in range(4, b.max_row + 1):
            if b.cell(r, 7).value is None or not isinstance(b.cell(r, 2).value, (int, float)):
                break
            self.assertAlmostEqual(b.cell(r, 2).value / b.cell(r, 7).value, 1.0, delta=1e-9, msg=f"row {r}")
            self.assertEqual(b.cell(r, 6).value, "PASS", f"row {r}")
            n += 1
        self.assertEqual(n, 10)


if __name__ == "__main__":
    unittest.main()
