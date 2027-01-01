"""S12 workbook export (the module writes the workbook). Live formulas on every tab; column 'Module value' is the agreement column.
Calibration defaults are named cells on the Calibrations tab, inputs are named cells (in_*) on the Inputs tab, imported results sit on the
Imports tab (RULINGS round 8 'Imported results'). Tabs (SPEC §10, compared as a set): Cover, Inputs, Element_<name>, Thermal, Drag,
FrictionSlope, ShiftEvent, Benchmark, Calibrations, and Imports (BACKLOG row to lane E: the line lacks it)."""
import datetime, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s12_wet_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name, run_id  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

XLSX = os.path.join(HERE, "S12_wet-clutches-and-brakes.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S12.json")
PI2 = "2*PI()/60"

# stand-in cases of the workbook: element K1 of the 02E (L02-024 Appendix C), launch, shift (CHANGES.md)
N_MAX, Q_FILL, H_GAP, N_ST, M_ST = 6500.0, 2.0, 0.25, 5, 0.25
EXHAUST = {"d_ex_mm": 1.5, "C_d": 0.65}
LAUNCH = {"T_c": 350.0, "n_slip": 1500.0, "t_s": 1.0, "T_start": 90.0}
SHIFT = dict(T_e=300.0, J_in=0.2, i_k=2.0, i_k1=1.4, n_out_rpm=2000.0, m_veh=1500.0, r_dyn=0.32, i_fd=3.5, eta=0.95)
RAMP_DPDT, RAMP_MU = 5.0, 0.12
INTERVAL = 12.0


def case():
    """The workbook's element case through the module (run_benchmark and the tests read the same numbers)."""
    k = B.K1_02E
    ch = B.chamber(k["r_o"], k["A_p"])
    el = M.Element(k["name"], k["r_o"], k["r_i"], k["N_p"], k["A_p"], k["F_spring"], ch[0], ch[1], None, None, H_GAP, 0.0, N_ST, M_ST)
    w_max = N_MAX * 2 * math.pi / 60
    ev = {"T_c": LAUNCH["T_c"], "d_omega": LAUNCH["n_slip"] * 2 * math.pi / 60, "t_s": LAUNCH["t_s"], "T_start": LAUNCH["T_start"]}
    res = M.run(el, k["T_req"], k["p_line"], w_max, Q_FILL, [ev], exhaust=EXHAUST)
    imp = M.omega_idle_import(w_max)
    pk = M.parked_clutch_check(B.PARKED["p_park"], k["p_kiss"], k["A_p"], imp["outputs"]["omega_idle"], ch)
    r_m = res["capacity"]["r_m"]
    se = M.shift_event(**SHIFT, t_fill=res["kiss_fill"]["t_fill_s"],
                       ramp={"A_p": k["A_p"], "n_f": k["n_f"], "mu": RAMP_MU, "r_m": r_m, "dpdt_bar_s": RAMP_DPDT})
    return {"k": k, "ch": ch, "el": el, "res": res, "imp": imp, "pk": pk, "se": se}


def bench_summary(entries=None):
    if entries is None:
        try:
            with open(RESULTS, encoding="utf-8") as f:
                entries = json.load(f)["runs"]
        except OSError:
            return "not yet run", []
    return "; ".join(f"{e['application'][:60]}: {e['status']}" for e in entries), entries


def _cals(wb, ws):
    write_calibrations(ws, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for c in M.CALIBRATIONS.values():
        if isinstance(c.default, list):
            continue
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm)
            ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2))
            define_name(wb, nm, ws.title, f"$B${r}")
            r += 1


def inputs_tab(wb, ws, C):
    """Named input cells. None = entered by the user, no default (steps 10, 11)."""
    k = C["k"]
    rows = [
        ("Element K1 of the 02E (stand-in; L02-024 Appendix C, BACKLOG 212)",),
        ("r_o", "friction outer radius", k["r_o"], "mm", "L02-024 appendix; assignment kept from v0.1.0"),
        ("r_i", "friction inner radius", k["r_i"], "mm", "same"),
        ("N_p", "friction plates (input)", k["N_p"], "-", "L02-024 p. 208 N_p,1 8 counts friction interfaces (pdf p. 75, eq. 3.59): 8 faces = 4 plates"),
        ("fpp", "friction faces per plate (stack convention)", 2, "-", M.STACK_CONVENTION),
        ("n_f", "friction faces, derived n_f = 2 N_p (S12.1 uses n_f)", "=in_N_p*in_fpp", "-", "SPEC v0.6.0 §3, Fable-2 §243"),
        ("A_p", "piston area", k["A_p"], "mm2", "A_N,1 4.5e-3 m2, L02-024 p. 208"),
        ("F_spring", "return-spring preload", k["F_spring"], "N", "F_initial,K1, L02-024 p. 208"),
        ("p_kiss_held", "kiss pressure held", k["p_kiss"], "bar", "L02-024; closes on 2,700 N / 4.5e-3 m2"),
        ("r_o_p", "apply chamber outer radius", C["ch"][0], "mm", "stand-in = r_o"),
        ("r_i_p", "apply chamber inner radius", "=SQRT(in_r_o_p^2-in_A_p/PI())", "mm", "from A_p; full chamber's F_cf depends on A_p alone"),
        ("r_fill", "free-surface radius (full to r_i,p)", "=in_r_i_p", "mm", "chamber full"),
        ("T_req", "element torque", k["T_req"], "Nm", "stand-in until the S14 run is wired"),
        ("p_line", "line pressure", k["p_line"], "bar", "stand-in until S15 is wired"),
        ("n_max", "speed of the rotating clutch; engine speed for S09's idle shaft", N_MAX, "rpm", "stand-in"),
        ("h_gap", "clearance per face", H_GAP, "mm", "§3 typical 0.15-0.35"),
        ("Q_fill", "fill flow", Q_FILL, "L/min", "stand-in until S15 is wired"),
        ("p_park", "parked pressure", B.PARKED["p_park"], "bar", "L02-057 p. 92"),
        ("d_ex", "exhaust orifice", EXHAUST["d_ex_mm"], "mm", "stand-in, S15 illustrative case"),
        ("C_d", "exhaust discharge coefficient", EXHAUST["C_d"], "-", "CAL_S15_Cd (S15 §6)"),
        ("Launch event and steel plates (stand-in)",),
        ("T_c_ev", "launch clutch torque", LAUNCH["T_c"], "Nm", "stand-in"),
        ("n_slip", "launch initial slip", LAUNCH["n_slip"], "rpm", "stand-in"),
        ("t_s", "launch slip time", LAUNCH["t_s"], "s", "stand-in"),
        ("T_start", "oil temperature", LAUNCH["T_start"], "degC", "stand-in"),
        ("n_st", "steel plates", N_ST, "-", "stand-in"),
        ("m_st", "mass per steel plate", M_ST, "kg", "stand-in"),
        ("interval", "interval between repeated launches", INTERVAL, "s", "step 4: 10 hill starts in 2 min"),
        ("Shift event (stand-in)",),
        ("app", "application: automatic or ev_dht (selects CAL_S12_t_shift)", "automatic", "-", "step 9"),
        ("T_e", "engine torque", SHIFT["T_e"], "Nm", "stand-in"),
        ("T_e_red", "engine torque during the intervention (none here)", SHIFT["T_e"], "Nm", "stand-in"),
        ("J_in", "input inertia", SHIFT["J_in"], "kg m2", "stand-in"),
        ("i_k", "ratio before the shift", SHIFT["i_k"], "-", "stand-in"),
        ("i_k1", "ratio after the shift", SHIFT["i_k1"], "-", "stand-in"),
        ("n_out", "output speed", SHIFT["n_out_rpm"], "rpm", "stand-in"),
        ("m_veh", "vehicle mass", SHIFT["m_veh"], "kg", "stand-in"),
        ("r_dyn", "dynamic rolling radius", SHIFT["r_dyn"], "m", "stand-in"),
        ("i_fd", "final-drive ratio", SHIFT["i_fd"], "-", "stand-in"),
        ("eta", "efficiency, clutch to wheels", SHIFT["eta"], "-", "stand-in"),
        ("dpdt", "pressure ramp", RAMP_DPDT, "bar/s", "stand-in"),
        ("mu_ramp", "friction coefficient of the ramp", RAMP_MU, "-", "CAL_S12_mu_d paper"),
        ("Step 10 one-way clutch and step 11 AWD coupling: entered, no default",),
        ("owc_rating", "OWC supplier rating", None, "Nm", "supplier input; NOT_RUN if empty"),
        ("awd_T_c_req", "coupling torque demand T_c,req", None, "Nm", "S01/S08 load-transfer case (step 11 NOT_RUN in v1.0, Fable-2 §222)"),
        ("awd_G", "ball-ramp or pilot gain G", None, "-", "L09-068 pdf pp. 25-26 (v1.1, ch28_notes.md)"),
        ("awd_thresholds", "thermal protection thresholds", None, "-", "L09-080 cols 3-4 (v1.1, ch28_notes.md)"),
    ]
    for j, h in enumerate(["Name", "Value", "Unit", "Meaning", "Source"], 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, 5)
    for i, row in enumerate(rows, start=2):
        if len(row) == 1:
            ws.cell(row=i, column=1, value=row[0])
            continue
        nm, label, v, unit, src = row
        ws.cell(row=i, column=1, value=f"in_{nm}")
        c = ws.cell(row=i, column=2, value=v)
        if not (isinstance(v, str) and v.startswith("=")):
            mark_input(c)
        ws.cell(row=i, column=3, value=unit)
        ws.cell(row=i, column=4, value=label)
        ws.cell(row=i, column=5, value=src)
        define_name(wb, f"in_{nm}", ws.title, f"$B${i}")
    for col, w in zip("ABCDE", (18, 14, 8, 60, 50)):
        ws.column_dimensions[col].width = w


def vertical(ws, rows, start=2, ncol4="Module value"):
    """rows: (key, label, '=formula with {key}', unit[, module value]). Returns {key: cell}."""
    ref = {k: f"B{start + i}" for i, (k, *_r) in enumerate(rows)}
    for j, h in enumerate(["Quantity", "Value", "Unit", ncol4], 1):
        ws.cell(row=start - 1, column=j, value=h)
    style_header(ws, start - 1, 4)
    for i, row in enumerate(rows):
        key, label, val, unit = row[:4]
        r = start + i
        ws.cell(row=r, column=1, value=label)
        if isinstance(val, str) and val.startswith("="):
            val = re.sub(r"\{(\w+)\}", lambda m: ref[m.group(1)], val)
        ws.cell(row=r, column=2, value=val)
        ws.cell(row=r, column=3, value=unit)
        if len(row) > 4:
            ws.cell(row=r, column=4, value=row[4])
    ws.column_dimensions["A"].width = 62
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["D"].width = 16
    return ref


def absref(cell):
    return "$" + cell[0] + "$" + cell[1:]


def build(path=XLSX, entries=None):
    C = case()
    res, se, pk, k = C["res"], C["se"], C["pk"], C["k"]
    e0 = res["events"][0]
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"
    wi = wb.create_sheet("Inputs")
    inputs_tab(wb, wi, C)
    wc = wb.create_sheet("Calibrations")
    _cals(wb, wc)

    # Imports (RULINGS round 8 'Imported results' (c)): S09's idle-shaft speed from its engine
    wim = wb.create_sheet("Imports")
    hdr = ["Value", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by", "Basis"]
    for j, h in enumerate(hdr, 1):
        wim.cell(row=1, column=j, value=h)
    style_header(wim, 1, len(hdr))
    rec = C["imp"]
    today = datetime.date.today().isoformat()
    for j, v in enumerate(["omega_idle shaft", rec["outputs"]["omega_idle"], "rad/s", rec["sheet"], rec["sheet_version"], run_id(rec), today, rec["called_by"], rec["outputs"]["basis"]], 1):
        wim.cell(row=2, column=j, value=v)
    define_name(wb, "imp_omega_idle", wim.title, "$B$2")
    wim["A4"] = "Engine call inside this sheet's run, engine speed = in_n_max; a workbook does not re-implement S09's engine."
    for col, w in zip("ABFI", (18, 14, 14, 30)):
        wim.column_dimensions[col].width = w

    # Element_K1
    we = wb.create_sheet("Element_K1")
    head = ("=PI()*CAL_S12_rho_oil*{w}^2/4*(((in_r_o_p/1000)^2-(in_r_fill/1000)^2)^2-(({rlo}/1000)^2-(in_r_fill/1000)^2)^2)")
    rel, tr = res["release"], res["residual_trap"]
    rows = [
        ("rm", "r_m uniform pressure (S12.1)", "=2/3*(in_r_o^3-in_r_i^3)/(in_r_o^2-in_r_i^2)", "mm", res["capacity"]["r_m"]),
        ("w", "omega_max", f"=in_n_max*{PI2}", "rad/s"),
        ("rlo", "inner limit max(r_i,p, r_fill)", "=MAX(in_r_i_p,in_r_fill)", "mm"),
        ("Fcf", "F_cf at n_max (S12.2, RULINGS §112c)", head, "N", res["centrifugal"]["F_cf"]),
        ("Fa", "F_a = p A_p - F_spring + F_cf", "=in_p_line*0.1*in_A_p-in_F_spring+{Fcf}", "N"),
        ("Tc", "T_c at p_line, hot minimum mu (S12.1)", "=in_n_f*CAL_S12_S_T_rule_mu*{Fa}*{rm}/1000", "Nm", res["capacity"]["T_c"]),
        ("ST", "S_T = T_c/T_req", "={Tc}/in_T_req", "-", res["capacity"]["S_T"]),
        ("STok", "S_T >= CAL_S12_S_T_rule", "={ST}>=CAL_S12_S_T_rule_S_T", "-"),
        ("pf", "p_f facing pressure at p_line", "={Fa}/(PI()*(in_r_o^2-in_r_i^2))", "MPa", res["capacity"]["p_f"]),
        ("pfok", "p_f <= CAL_S12_pf_max, role static (shift-only)", "={pf}<=CAL_S12_pf_max_static", "-"),
        ("preq", "p_req for T_req (to S15)", "=(in_T_req*1000/(in_n_f*CAL_S12_S_T_rule_mu*{rm})+in_F_spring-{Fcf})/in_A_p/0.1", "bar", res["required"]["p_req_bar"]),
        ("Fcfs", "F_cf / F_spring", "={Fcf}/in_F_spring", "-", res["F_cf_over_spring"]),
        ("sk", "s_kiss = n_f h_gap", "=in_n_f*in_h_gap", "mm", res["kiss_fill"]["s_kiss_mm"]),
        ("Vf", "V_fill = A_p n_f h_gap + V_dead (S12.3)", "=in_A_p*{sk}/1000", "cm3", res["kiss_fill"]["V_fill_cm3"]),
        ("tf", "t_fill = V_fill/Q", "={Vf}/1000/(in_Q_fill/60)", "s", res["kiss_fill"]["t_fill_s"]),
        ("pk", "p_kiss = (F_spring + F_seal)/A_p", "=(in_F_spring+CAL_S12_F_seal)/in_A_p/0.1", "bar", res["kiss_fill"]["p_kiss_bar"]),
        ("wid", "omega_idle shaft (S09, Imports tab)", "=imp_omega_idle", "rad/s"),
        ("pcf", "p_cf at omega_idle shaft = F_cf/A_p", head.replace("{w}", "{wid}") + "/in_A_p/0.1", "bar", pk["p_cf_bar"]),
        ("pok", "parked check p_park + p_cf < p_kiss (RULINGS §113c, §124d)", "=in_p_park+{pcf}<in_p_kiss_held", "-"),
        ("dw", "launch: initial slip", f"=in_n_slip*{PI2}", "rad/s"),
        ("E", "E = 1/2 T_c dw_0 t_s (step 4, RULINGS §98c)", "=0.5*in_T_c_ev*{dw}*in_t_s", "J", e0["E"]),
        ("e", "e = E/(n_f A_f)", "={E}/(in_n_f*PI()*(in_r_o^2-in_r_i^2))", "J/mm2", e0["e"]),
        ("q", "q = e/t_s", "={e}/in_t_s", "W/mm2", e0["q"]),
        ("dTb", "dT_bulk = eta E/(n_st m_st c_p) (S12.4)", "=CAL_S12_eta_steel*{E}/(in_n_st*in_m_st*CAL_S12_steel_props_c_p)", "K", e0["dT_bulk"]),
        ("dTs", "dT_surf = 2 q sqrt(t/(pi k rho c_p)) (S12.4)",
         "=2*CAL_S12_eta_steel*{q}*1E6*SQRT(in_t_s/(PI()*CAL_S12_steel_props_k*CAL_S12_steel_props_rho*CAL_S12_steel_props_c_p))", "K", e0["dT_surf"]),
        ("Tpk", "T_peak from the oil temperature", "=in_T_start+{dTb}+{dTs}", "degC", e0["T_peak"]),
        ("Tok", "T_peak <= CAL_S12_T_steel_max", "={Tpk}<=CAL_S12_T_steel_max", "-"),
        ("cok", "coning screen dT_plate <= CAL_S12_buckling", "={dTs}<=CAL_S12_buckling", "-"),
        ("eok", "e and q within CAL_S12_e_q_limits", "=AND({e}<=CAL_S12_e_q_limits_e,{q}<=CAL_S12_e_q_limits_q)", "-"),
        ("Ecum", "E_cum = E x CAL_S12_launches_life (step 4, to S25)", "={E}*CAL_S12_launches_life", "J", e0["E_cum_J"]),
        ("spr", "spring preload in the held band 150-2,700 N (INFO, §112e)", "=AND(in_F_spring>=150,in_F_spring<=2700)", "-"),
        ("psp", "step 8: spring pressure F_spring/A_p", "=in_F_spring/in_A_p/0.1", "bar", rel["p_spring_bar"]),
        ("Qex", "step 8: exhaust flow C_d A sqrt(2 p/rho)", "=in_C_d*PI()/4*(in_d_ex/1000)^2*SQRT(2*{psp}*100000/CAL_S12_rho_oil)*60000", "L/min", rel["Q_ex_Lmin"]),
        ("trel", "step 8: release time A_p s/Q (preload only)", "=in_A_p*1E-6*{sk}/1000/({Qex}/60000)", "s", rel["t_release_s"]),
        ("ptr", "step 8: residual head at n_max, p_cf", "={Fcf}/in_A_p/0.1", "bar", tr["p_cf_bar"]),
        ("trok", "step 8: residual trap check p_cf < F_spring/A_p", "={ptr}<{psp}", "-"),
    ]
    ref = vertical(we, rows)
    for nm, key in (("S12_Tc", "Tc"), ("S12_Fcf", "Fcf"), ("S12_preq", "preq"), ("S12_E", "E"), ("S12_dTs", "dTs"), ("S12_pcf", "pcf"), ("S12_tfill", "tf"), ("S12_rm", "rm")):
        define_name(wb, nm, we.title, absref(ref[key]))

    # Thermal: repeated launches (live recursion)
    wt = wb.create_sheet("Thermal")
    mc = N_ST * M_ST * M.cal("CAL_S12_steel_props")["c_p"]
    Acool = 2 * N_ST * M.facing_area(k["r_o"], k["r_i"]) * 1e-6
    rep = M.repeated_events(e0["E"], 10, INTERVAL, mc, Acool)
    wt.append(["Repeated launches (SPEC step 4: 10 hill starts in 2 min); tau = m c/(h_oil A_cool)"])
    wt.append(["E per event [J]", "=S12_E", "m c [J/K]", "=in_n_st*in_m_st*CAL_S12_steel_props_c_p", "A_cool [m2]", "=2*in_n_st*PI()*(in_r_o^2-in_r_i^2)*1E-6",
               "interval [s]", "=in_interval", "T_oil [degC]", "=in_T_start"])
    wt.append(["tau [s]", "=D2/(CAL_S12_h_oil*F2)", "module tau", rep["tau_s"]])
    wt.append(["event", "T after event [degC]", "T before next [degC]", "module"])
    style_header(wt, 4, 4)
    for i in range(10):
        r = 5 + i
        prev = "J2" if i == 0 else f"C{r - 1}"
        wt.append([i + 1, f"={prev}+CAL_S12_eta_steel*B2/D2", f"=J2+(B{r}-J2)*EXP(-H2/B3)", rep["T_after_event"][i]])
    wt["F3"], wt["G3"] = "peak", "=MAX(B5:B14)"
    cht = ScatterChart()
    cht.title, cht.x_axis.title, cht.y_axis.title = "Repeated launches", "event", "degC"
    cht.series.append(Series(Reference(wt, min_col=2, min_row=5, max_row=14), Reference(wt, min_col=1, min_row=5, max_row=14), title="after event"))
    wt.add_chart(cht, "F5")

    # Drag map (Yuan, live) and the peak locators
    wd = wb.create_sheet("Drag")
    d = B.L02052
    mu = d["rho"] * d["nu"]
    wd.append(["S12.5 Yuan (2007) form as in L02-007 eqs. 2.41-2.46; case L02-052 smooth disc (benchmark (c))"])
    wd.append(["mu_oil [Pa s]", mu, "rho", d["rho"], "r_o [mm]", d["r_o"], "r_i [mm]", d["r_i"], "h [mm]", d["h"], "Q [L/min]", d["Q_Lmin"], "n_gaps", 1])
    for col in "BDFHJLN":
        mark_input(wd[f"{col}2"])
    wd.append(["rpm", "omega", "W = 0.3 dw^2 (one disc still)", "R* [m]", "T_ff [Nm]", "T_rf [Nm]", "T_drag [Nm]", "module"])
    style_header(wd, 3, 8)
    for i, n in enumerate(range(100, 4001, 100)):
        r = 4 + i
        w = n * 2 * math.pi / 60
        mod = M.drag_torque(1, mu, 0.0, w, d["r_o"], d["r_i"], d["h"], d["Q_Lmin"], d["rho"])["T_drag"]
        wd.append([n, f"=A{r}*{PI2}", f"=0.3*B{r}^2",
                   f"=MIN(MAX(SQRT(6*$B$2*$L$2/1000/60/($D$2*PI()*($J$2/1000)^3*C{r})),$H$2/1000),$F$2/1000)",
                   f"=PI()*$B$2*B{r}*$N$2*(D{r}^4-($H$2/1000)^4)/(2*$J$2/1000)",
                   f"=IF(D{r}<$F$2/1000,6*$B$2^2*B{r}*$L$2/1000/60*$N$2/($D$2*($J$2/1000)^4*C{r})*(($F$2/1000)^2-D{r}^2),0)",
                   f"=CAL_S12_drag_coeffs_groove_area_ratio*(E{r}+F{r})", mod])
    pkd = M.drag_peak(mu, d["rho"], d["Q_Lmin"], d["h"], d["r_o"])
    wd["A46"] = "Peak locators (§129(2), §157(b))"
    wd["B46"], wd["C46"] = "value", "module"
    style_header(wd, 46, 3)
    wd["A47"] = "Leister Omega_crit [rad/s], Q* = CAL_S12_Qstar_crit"
    wd["B47"] = "=SQRT($L$2/60000*$B$2/$D$2/(CAL_S12_Qstar_crit*($F$2/1000)^2*($J$2/1000)^3))"
    wd["C47"] = pkd["omega_crit_leister"]
    wd["A48"] = "Leister n_crit [rpm]"
    wd["B48"] = f"=B47/({PI2})"
    wd["C48"] = pkd["n_crit_leister_rpm"]
    wd["A49"] = "Yuan onset R* = r_o, omega1 = 0 [rad/s]"
    wd["B49"] = "=SQRT(6*$B$2*$L$2/60000/($D$2*PI()*($J$2/1000)^3*($F$2/1000)^2)/0.3)"
    wd["C49"] = pkd["dw_peak_yuan"]
    ch = ScatterChart()
    ch.title, ch.x_axis.title, ch.y_axis.title = "Drag torque (Yuan form)", "rpm", "Nm"
    ch.series.append(Series(Reference(wd, min_col=7, min_row=4, max_row=43), Reference(wd, min_col=1, min_row=4, max_row=43), title="T_drag"))
    wd.add_chart(ch, "J5")

    # Friction slope (live end-point test and curve)
    wf = wb.create_sheet("FrictionSlope")
    wf.append(["S12.6 end-point test governs (RULINGS §113b, §124c): mu_d/mu_s >= 1.0 pass, 0.95-1.0 INFO, < 0.95 FAIL; L02-024 Table 5.7 sets"])
    wf.append(["set", "mu_C (Coulomb, end)", "mu_s (static)", "mu_d/mu_s", "status", "thesis slope positive", "module ratio", "module status"])
    style_header(wf, 2, 8)
    for i, (kk, (muC, mus, pos)) in enumerate(B.BARR_T57.items()):
        r = 3 + i
        m = M.friction_slope_check(mus, muC)
        wf.append([kk, muC, mus, f"=B{r}/C{r}", f'=IF(D{r}>=1,"PASS",IF(D{r}>=0.95,"INFO","FAIL"))', pos, m["ratio"], m["end_point_status"]])
    p = B.BARR_T53
    wr_ = M.HELD["omega_rel_rad_s"][0]
    wf.append([])
    wf.append(["Table 5.3 curve, eq. 3.72 p. 53: mu = mu_C + (mu_s - mu_C) exp(-(c_s (w - w_rel))^delta), mu_s at or below w_rel (stick)", "mu_C", p["mu_C"], "mu_s",
               p["mu_s"], "c_s [s/rad]", p["c_s"], "delta", p["delta"], "w_rel [rad/s]", wr_])
    r0 = wf.max_row
    wf.append(["w [rad/s]", "mu", "slope", "slope >= CAL_S12_dmu_dv_min", "module mu"])
    style_header(wf, r0 + 1, 5)
    grid = [0.025] + [float(i) for i in range(1, 41)]
    for i, v in enumerate(grid, start=1):
        r = r0 + 1 + i
        wf.append([v, f"=IF(A{r}<=$K${r0},$E${r0},$C${r0}+($E${r0}-$C${r0})*EXP(-(($G${r0}*(A{r}-$K${r0}))^$I${r0})))",
                   None if i == 1 else f"=(B{r}-B{r - 1})/(A{r}-A{r - 1})", None if i == 1 else f"=C{r}>=CAL_S12_dmu_dv_min",
                   M.stribeck_mu(v, p["mu_C"], p["mu_s"], p["c_s"], p["delta"])])

    # Shift event (live)
    wsv = wb.create_sheet("ShiftEvent")
    srows = [("tfill", "t_fill (S12.3, until S15)", "=S12_tfill", "s", se["t_fill"]),
             ("dT", "Delta(T_out i_fd eta_fd) at the wheel in the torque phase (S12.7, §137f)", "=in_T_e*(in_i_k-in_i_k1)*in_i_fd*in_eta", "Nm"),
             ("ttp", "t_tp >= Delta(T_out i_fd eta_fd)/(j_max m r_dyn) (S12.7)", "={dT}/(CAL_S12_jerk_max*in_m_veh*in_r_dyn)", "s", se["t_tp"]),
             ("j7", "jerk of the torque phase (S12.7, the acceptance quantity, §157(a))", "={dT}/({ttp}*in_m_veh*in_r_dyn)", "m/s3", se["jerk_torque_phase"]),
             ("tip", "t_ip = CAL_S12_t_shift by application (design, §124b, Fable 193(a))",
              '=IF(in_app="ev_dht",CAL_S12_t_shift_ev_dht,CAL_S12_t_shift_automatic)', "s", se["t_ip"]),
             ("win", "omega_in", f"=in_n_out*{PI2}*in_i_k", "rad/s"),
             ("dw", "Delta omega_in = omega_in (i_k - i_k+1)/i_k (S12.9)", "={win}*(in_i_k-in_i_k1)/in_i_k", "rad/s", se["d_omega"]),
             ("Tc", "T_c,ip = T_e,red + J_in Delta omega_in/t_shift (S12.9)", "=in_T_e_red+in_J_in*{dw}/{tip}", "Nm", se["T_c"]),
             ("Tint", "torque intervention T_e - T_e,red", "=in_T_e-in_T_e_red", "Nm", se["T_intervention"]),
             ("E", "E_shift = 1/2 T_c dw_0 (t_tp + t_ip) (S12.8)", "=0.5*{Tc}*{dw}*({ttp}+{tip})", "J", se["E"]),
             ("j10", "jerk of the pressure ramp (S12.10)", "=in_dpdt*100000*in_A_p*1E-6*in_n_f*in_mu_ramp*S12_rm/1000*in_i_k*in_i_fd*in_eta/(in_m_veh*in_r_dyn)", "m/s3", se["jerk_ramp"]),
             ("j10ok", "S12.10 jerk <= CAL_S12_jerk_max", "={j10}<=CAL_S12_jerk_max", "-"),
             ("dpmax", "ramp rate that meets CAL_S12_jerk_max", "=CAL_S12_jerk_max/({j10}/in_dpdt)", "bar/s", se["dpdt_max_bar_s"]),
             ("tt", "total shift time incl. fill", "={tfill}+{ttp}+{tip}", "s", se["t_total"])]
    sref = vertical(wsv, srows)
    define_name(wb, "S12_shift_E", wsv.title, absref(sref["E"]))

    # Benchmark: guide example, S12.8 on L10-017, step 10, C1, step 11 (live), then the rows that are not PASS
    wb_ = wb.create_sheet("Benchmark")
    g, pr = B.GUIDE, B.GUIDE["printed"]
    rq = M.required(g["T_design"], g["z"], 0.09, g["r_o"], g["r_i"], 1.0, 0.0, 0.0, None, "wear")
    cp = M.capacity(g["z"], 0.09, rq["F_a_req"], g["r_o"], g["r_i"], None, "wear")
    dr = lambda eta, dw: M.drag_torque(g["z"], eta, 0.0, dw, g["r_o"], g["r_i"], g["gap_mm"])["T_drag"]  # noqa: E731
    brows = [("z", "faces", g["z"], "-"), ("ro", "r_o", g["r_o"], "mm"), ("ri", "r_i", g["r_i"], "mm"), ("mu", "mu worst", 0.09, "-"),
             ("T", "design torque", g["T_design"], "Nm"), ("rm", "r_m uniform wear (§7(a))", "=({ro}+{ri})/2", "mm", pr.get("r_m"), M.mean_radius(g["r_o"], g["r_i"], "wear")),
             ("Fa", "F_a = T/(z mu r_m)", "={T}*1000/({z}*{mu}*{rm})", "N", pr["F_a"], rq["F_a_req"]),
             ("pm", "mean facing pressure", "={Fa}/(PI()*({ro}^2-{ri}^2))", "MPa", pr["p_mean"], cp["p_f"]),
             ("pp", "uniform-wear peak at r_i", "={Fa}/(2*PI()*{ri}*({ro}-{ri}))", "MPa", pr["p_peak"], cp["p_f_peak_wear"]),
             ("T11", "T_c at mu 0.11", "={z}*0.11*{Fa}*{rm}/1000", "Nm", pr["T_mu011"], M.capacity(g["z"], 0.11, rq["F_a_req"], g["r_o"], g["r_i"], None, "wear")["T_c"]),
             ("T15", "T_c at mu 0.15", "={z}*0.15*{Fa}*{rm}/1000", "Nm", pr["T_mu015"], M.capacity(g["z"], 0.15, rq["F_a_req"], g["r_o"], g["r_i"], None, "wear")["T_c"]),
             ("dTs", "abuse 800 Nm x 21.1 rad/s over 1,720 J/K, per second", "=800*21.1/1720", "K/s", pr["dT_per_s"], M.lumped_heating(800 * 21.1, 1, g["mc_JK"])),
             ("dw", "Subaru-limit slip", 0.55, "rad/s"), ("s", "gap", g["gap_mm"], "mm"),
             ("Dw", "drag warm 0.025 Pa s", "={z}*PI()*0.025*{dw}*(({ro}/1000)^4-({ri}/1000)^4)/(2*{s}/1000)", "Nm", pr["drag_warm_subaru"], dr(0.025, 0.55)),
             ("Dc", "drag cold 1.0 Pa s", "={z}*PI()*1*{dw}*(({ro}/1000)^4-({ri}/1000)^4)/(2*{s}/1000)", "Nm", pr["drag_cold_subaru"], dr(1.0, 0.55))]
    bref = {k_: f"B{3 + i}" for i, (k_, *_r) in enumerate(brows)}
    wb_["A1"] = "§7(a) AWD coupling guide §9, at the guide's mu 0.09 with the uniform-wear r_m (S12.1's default is uniform pressure; hot minimum 0.10)"
    for j, h in enumerate(["Quantity", "Value", "Unit", "Printed (guide §9)", "Module value"], 1):
        wb_.cell(row=2, column=j, value=h)
    style_header(wb_, 2, 5)
    for i, row in enumerate(brows):
        r = 3 + i
        key, lab, val, unit = row[:4]
        if isinstance(val, str) and val.startswith("="):
            val = re.sub(r"\{(\w+)\}", lambda m: bref[m.group(1)], val)
        wb_.cell(row=r, column=1, value=lab)
        c = wb_.cell(row=r, column=2, value=val)
        if not (isinstance(val, str) and val.startswith("=")):
            mark_input(c)
        wb_.cell(row=r, column=3, value=unit)
        if len(row) > 4:
            wb_.cell(row=r, column=4, value=row[4])
            wb_.cell(row=r, column=5, value=row[5])
    define_name(wb, "S12_bench_Fa", wb_.title, absref(bref["Fa"]))
    wb_.column_dimensions["A"].width = 60

    t = B.TAYCAN
    r = 3 + len(brows) + 2
    wb_.cell(row=r, column=1, value="§7 S12.8 against L10-017 Table 1 p. 26, 96 % SOC, tolerance 12 %; T_c and slip by the book's ch23 reading")
    r += 1
    wb_.cell(row=r, column=1, value="Constants")
    for j, (lab, v) in enumerate((("P_motor W", t["P_W"]), ("82/29", "=82/29"), ("i_0 = 103/49", "=103/49"), ("t_tp s", t["t_tp"]), ("T_m Nm", t["T_m"])), 0):
        wb_.cell(row=r, column=2 + 2 * j, value=lab)
        c = wb_.cell(row=r, column=3 + 2 * j, value=v)
        if not isinstance(v, str):
            mark_input(c)
    rc = r
    cP, cI, c0, cT, cM = f"$C${rc}", f"$E${rc}", f"$G${rc}", f"$I${rc}", f"$K${rc}"
    r += 1
    hh = ["upshift rpm", "t_ip s", "omega_m rad/s", "T_c Nm", "slip rad/s", "E_shift kJ", "Table 1 kJ", "deviation", "status", "module kJ"]
    for j, h in enumerate(hh, 1):
        wb_.cell(row=r, column=j, value=h)
    style_header(wb_, r, len(hh))
    r_l10 = r + 1
    for n, t_ip, e_kJ in t["rows"]:
        r += 1
        wm = n * 2 * math.pi / 60
        Tcv = t["P_W"] / wm * t["i_in"]
        dwv = wm / (t["i_in"] * t["i_0"])
        vals = [n, t_ip, f"=A{r}*{PI2}", f"={cP}/C{r}*{cI}", f"=C{r}/({cI}*{c0})", f"=0.5*D{r}*E{r}*({cT}+B{r})/1000", e_kJ, f"=F{r}/G{r}-1",
                f'=IF(ABS(H{r})<=0.12,"PASS","FAIL")', M.slip_energy(Tcv, dwv, t["t_tp"] + t_ip) / 1000]
        for j, v in enumerate(vals, 1):
            wb_.cell(row=r, column=j, value=v)
        mark_input(wb_.cell(row=r, column=1))
        mark_input(wb_.cell(row=r, column=2))
    r += 2
    wb_.cell(row=r, column=1, value="Step 10, one-way clutch, and C1 (INFO)")
    style_header(wb_, r, 5)
    T_car = t["T_m"] * t["i_in"]
    dem = M.owc_reaction_double_star(T_car, t["i_0"])
    rm_c1 = M.mean_radius(t["r_o"], t["r_i"])
    wb_.cell(row=r, column=2, value="Value")
    wb_.cell(row=r, column=3, value="Unit")
    wb_.cell(row=r, column=4, value="Quoted")
    wb_.cell(row=r, column=5, value="Module value")
    r_owc = r + 1
    rows2 = [("carrier torque at 610 Nm", f"={cM}*{cI}", "Nm", None, T_car),
             ("OWC demand by S14.1 statics, T_c/(i_0 - 1)", f"=B{r_owc}/({c0}-1)", "Nm", t["T_owc_public"], dem),
             ("OWC against the entered rating", f'=IF(ISBLANK(in_owc_rating),"NOT_RUN",IF(B{r_owc + 1}<=in_owc_rating,"PASS","FAIL"))', "-", None, M.owc_demand(dem)["status"]),
             ("C1 r_m, 12 faces, 104.8/97.2 mm", f"=2/3*({t['r_o']}^3-{t['r_i']}^3)/({t['r_o']}^2-{t['r_i']}^2)", "mm", None, rm_c1),
             ("C1 capacity at mu 0.22: S12.1 on n_f = 2 x 6 plates, the book's 6.00 kN clamp (INFO, identity: 1,600 near L10-017 p. 12 is the back-solved input)", f"=2*{t['N_p']}*0.22*{t['C1_clamp_N']}*B{r_owc + 3}/1000", "Nm", M.HELD["C1_quoted"][0]["T_Nm"], M.capacity(M.faces_from_plates(t["N_p"]), 0.22, t["C1_clamp_N"], t["r_o"], t["r_i"])["T_c"]),
             ("C1 capacity at mu 0.10 (727) (INFO, identity)", f"=2*{t['N_p']}*0.10*{t['C1_clamp_N']}*B{r_owc + 3}/1000", "Nm", M.HELD["C1_quoted"][1]["T_Nm"], M.capacity(M.faces_from_plates(t["N_p"]), 0.10, t["C1_clamp_N"], t["r_o"], t["r_i"])["T_c"]),
             ("C1 demand 610 x 82/29 = carrier torque (Fable-2 §241)", f"=B{r_owc}", "Nm", M.HELD["C1_demand_Nm"][0], T_car),
             ("capacity ratio mu 0.10/mu 0.22 (exactly 0.10/0.22) (INFO, identity)", f"=B{r_owc + 5}/B{r_owc + 4}", "-", 0.10 / 0.22, 0.10 / 0.22),
             ("C1 capacity/demand at mu 0.22 (INFO: about 7 % below; slip-controlled shift clutch, not a sizing error)", f"=B{r_owc + 4}/B{r_owc + 6}", "-", None,
              M.capacity(M.faces_from_plates(t["N_p"]), 0.22, t["C1_clamp_N"], t["r_o"], t["r_i"])["T_c"] / T_car)]
    for lab, f, unit, q, mod in rows2:
        r += 1
        wb_.cell(row=r, column=1, value=lab)
        wb_.cell(row=r, column=2, value=f)
        wb_.cell(row=r, column=3, value=unit)
        wb_.cell(row=r, column=4, value=q)
        wb_.cell(row=r, column=5, value=mod)
    r += 2
    wb_.cell(row=r, column=1, value="Step 11, AWD coupling (Fable 203(c); inputs without default, Low)")
    style_header(wb_, r, 5)
    r += 1
    wb_.cell(row=r, column=1, value="status, whatever is entered: NOT_RUN in v1.0 (Fable-2 §222); equations from ch28_notes.md in v1.1")
    wb_.cell(row=r, column=2, value="NOT_RUN")
    wb_.cell(row=r, column=5, value=M.awd_coupling()["status"])
    r_awd = r
    r += 1
    wb_.cell(row=r, column=1, value="facing-pressure limits, coupling role of CAL_S12_pf_max: modulating, locked")
    wb_.cell(row=r, column=2, value="=CAL_S12_pf_max_coupling_modulating")
    wb_.cell(row=r, column=3, value="=CAL_S12_pf_max_coupling_locked")

    summ, ent = bench_summary(entries)
    r += 2
    wb_.cell(row=r, column=1, value="Run record: rows that are not PASS (04_Benchmarks/results/S12.json; PASS rows are live on their tabs)")
    r += 1
    hdr = ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
    for j, h in enumerate(hdr, 1):
        wb_.cell(row=r, column=j, value=h)
    style_header(wb_, r, len(hdr))
    for e in ent:
        for ck in e["checks"]:
            if ck["status"] == "PASS":
                continue
            r += 1
            for j, v in enumerate([ck["name"], ck["ours"], ck["public"], ck["deviation"], ck["tolerance"], ck["status"], ck["note"]], 1):
                wb_.cell(row=r, column=j, value=str(v) if isinstance(v, bool) else v)
    wb._rows = {"l10": r_l10, "owc": r_owc, "awd": r_awd}

    write_cover(ws, code="S12", title="Wet clutches and brakes", version=M.VERSION,
                purpose="Sizes and checks wet multi-plate clutches and brakes: capacity and safety, centrifugal head and balance chamber, kiss point, "
                        "fill and the parked-clutch check, event energy and plate temperature, drag, friction slope, plate checks, release, shift event, "
                        "one-way clutch demand; AWD coupling step as inputs only.",
                inputs="Element geometry (user), torques (S14/S01), energies and counts (S02), pressures and flows (S15; stand-ins here), fluid (S20). "
                       "Element sheet: 02E clutch K1 from L02-024 Appendix C (2,700 N, 4,500 mm2, 6.0 bar).",
                benchmark=summ, open_cals=[c.name for c in M.CALIBRATIONS.values()],
                equations=["S12.1", "S12.2", "S12.3", "S12.4", "S12.5", "S12.6", "S12.7", "S12.8", "S12.9", "S12.10"], module="s12_wet_clutches.py",
                spec=f"SPEC.md v{M.SPEC_VERSION} + RULINGS round 5 §98, §112, §113; round 6 §124, §129, §130, §137(f); round 7 §157; round 8 §183; Fable §193, §203, §218")
    order = ["Cover", "Inputs", "Element_K1", "Thermal", "Drag", "FrictionSlope", "ShiftEvent", "Imports", "Benchmark", "Calibrations"]
    wb._sheets = [wb[n] for n in order]
    wb.save(path)
    return path, wb._rows


if __name__ == "__main__":
    print(build()[0])
