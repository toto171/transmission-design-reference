"""Writes S15_hydraulic-system.xlsx from the module (live formulas where the step is algebraic; the fill, release and
accumulator integrations and the numerical compression integrals are value tables from the module, CHANGES.md).
Tabs (SPEC §10, compared as a set): Cover, Inputs, FlowBudget, Pump, LinePressure, Fill_<element>, Passages, CoolerLube, BetaEff,
Accumulator, Benchmark, Calibrations."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s15_hydraulics as M  # noqa: E402
from sheetkit import (write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name)  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S15_hydraulic-system.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S15.json")

# rows of the run record that the Benchmark tab carries as live formulas; the record below them omits these
LIVE_PREFIXES = ("β_eff at x_air 0.6", "β_eff ≈ 33", "air fraction for reduction factor", "S15.3 series restriction",
                 "S15.3 spring floor F_initial/A_N")


def bench_summary(entries=None):
    """Cover line from the run record (entries, or the last results/S15.json)."""
    if entries is None:
        try:
            with open(RESULTS, encoding="utf-8") as f:
                entries = json.load(f)["runs"]
        except OSError:
            return "not yet run"
    return "; ".join(f"{e['application'][:70]}: {e['status']}" for e in entries)


def build(path=OUT, case=None, entries=None):
    c = case or M.illustrative_case()
    R = M.run(c)
    wb = Workbook()
    ws = wb.active; ws.title = "Cover"
    cals = M.list_calibrations()
    write_cover(ws, code="S15", title="Hydraulic system", version=M.VERSION,
                purpose="Flow budget at hot idle with a shift in progress, pump displacement and power (fixed vs variable), "
                        "line-pressure schedule (S15.4, S_T on torque only), fill and release of an element (S15.3 with the "
                        "laminar term and the spring floor, β_eff(p, x_air)), passage losses and the lube reach check, accumulator ramp, "
                        "cooler/lube split, e-pump budget, overall pump efficiency for S18.",
                inputs="Illustrative AT case (no benchmark pack holds a valve body); fluid stand-in until the S20 fluid record exists",
                benchmark=bench_summary(entries),
                open_cals=[k.name for k in cals], equations=["S15.1", "S15.2", "S15.3", "S15.4"],
                module="s15_hydraulics.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 5 §101, §112; round 6 §126(b), §133/148, §153(a); round 7 §161; Fable §216, §218")

    # ---------------------------------------------------------------- Inputs (scalar cells with names)
    wi = wb.create_sheet("Inputs")
    fl = M.cal("CAL_S15_fluid"); be = M.cal("CAL_S15_beta_eff"); lk = M.cal("CAL_S15_leak_clutch"); lv = M.cal("CAL_S15_leak_valve")
    ev = M.cal("CAL_S15_eta_vol")
    rows = [  # name, value, unit, note, kind (i=input, c=calibrate)
        ("nu_40", fl["nu_40"], "mm²/s", "CAL_S15_fluid (S20 stand-in)", "c"), ("nu_100", fl["nu_100"], "mm²/s", "CAL_S15_fluid", "c"),
        ("rho", fl["rho"], "kg/m³", "CAL_S15_fluid", "c"), ("c_p", fl["c_p"], "J/(kg K)", "CAL_S15_fluid", "c"),
        ("beta_oil", be["beta_oil_bar"], "bar", "CAL_S15_beta_eff (L02-057 p. 57)", "c"), ("n_poly", be["n_poly"], "–", "CAL_S15_beta_eff", "c"),
        ("x_air", M.cal("CAL_S15_x_air"), "–", "CAL_S15_x_air (builder)", "c"),
        ("Cd", M.cal("CAL_S15_Cd"), "–", "CAL_S15_Cd", "c"), ("eta_mech", M.cal("CAL_S15_eta_mech"), "–", "CAL_S15_eta_mech", "c"),
        ("eta_v_idle", ev["hot_idle"], "–", "CAL_S15_eta_vol", "c"), ("eta_v_2000", ev["n_2000"], "–", "CAL_S15_eta_vol", "c"),
        ("p_min", M.cal("CAL_S15_p_min"), "bar", "CAL_S15_p_min: lubrication and control consumers", "c"),
        ("p_min_var", None, "bar", "variator floor from S16 (its own consumer; empty until S16 is wired, BACKLOG 172)", "i"),
        ("dp_lube_min", M.cal("CAL_S15_dp_lube_min"), "bar", "CAL_S15_dp_lube_min (step 5)", "c"),
        ("eta_epump", M.cal("CAL_S15_eta_epump"), "–", "CAL_S15_eta_epump (builder)", "c"),
        ("E_cyl", M.cal("CAL_S15_C_struct")["E_MPa"], "MPa", "CAL_S15_C_struct: steel, as S06 E_STEEL", "c"),
        ("dp_ctrl", M.cal("CAL_S15_dp_control"), "bar", "CAL_S15_dp_control (builder)", "c"),
        ("reg_droop", M.cal("CAL_S15_reg_droop"), "bar/(L/min)", "CAL_S15_reg_droop: 0 = ideal regulator, p_line = p_set (Fable-2 §232); droop multiplies Q_reg (BACKLOG 253)", "c"),
        ("Q_cool_pack", M.cal("CAL_S15_dT_pack")["Q_cool_Lpm"], "L/min", "CAL_S15_dT_pack: default cooling flow per pack (RULINGS round 6 §126(b))", "c"),
        ("leak_c_Q", lk["Q_ref_Lpm"], "L/min", "CAL_S15_leak_clutch at p_ref, T_ref", "c"), ("leak_c_p", lk["p_ref_bar"], "bar", "", "c"),
        ("leak_v_Q", lv["Q_ref_Lpm"], "L/min", "CAL_S15_leak_valve", "c"), ("leak_T_ref", lk["T_ref_C"], "°C", "", "c"),
        ("leak_f20", lk["factor_20C"], "–", "factor at 20 °C", "c"),
        ("T_hot", c["T_hot"], "°C", "hot oil", "i"), ("n_idle", c["n_idle"], "rpm", "hot idle in Drive", "i"),
        ("i_pump", c["i_pump"], "–", "pump drive ratio", "i"), ("n_clutch", c["n_clutches"], "–", "rotating clutch seals", "i"),
        ("n_spool", c["n_spools"], "–", "spools", "i"), ("Q_lube", c["Q_lube"], "L/min", "S18/S19", "i"),
        ("Q_cool", c["Q_cool_idle"], "L/min", "S12/S19", "i"), ("Q_TC", c["Q_TC"], "L/min", "S13", "i"),
        ("p_idle", c["p_line_idle"], "bar", "line pressure at hot idle", "i"),
        ("V_fill", "=Fill_C2!$B$2", "cm³", "A_p s_kiss + V_dead (S15.3), link to Fill_C2", "l"),
        ("t_fill_hot", "=Fill_C2!$B$7", "s", "from the fill simulation, link to Fill_C2", "l"),
        ("lube_p", c["lube_p"], "bar", "lube supply pressure", "i"),
        ("cyl_d", c["el"]["cyl"]["d_mm"], "mm", "bore of the apply cylinder, stand-in (S12 supplies it)", "i"),
        ("cyl_t", c["el"]["cyl"]["t_mm"], "mm", "wall of the apply cylinder, stand-in", "i"),
        ("cyl_l", c["el"]["cyl"]["l_mm"], "mm", "stroke length of the apply cylinder, stand-in", "i"),
        ("p_hold", c["epump"]["p_hold"], "bar", "e-pump holding pressure (step 8)", "i"),
        ("n_cl_held", c["epump"]["n_clutches_held"], "–", "clutches held during the stop", "i"),
        ("n_sp_held", c["epump"]["n_spools"], "–", "spools pressurised during the stop", "i"),
        ("Q_lube_stop", c["epump"]["Q_lube_stop"], "L/min", "lube flow during the stop", "i"),
        ("t_stop", c["epump"]["t_stop_s"], "s", "stop duration", "i"),
    ]
    hdr = ["Name", "Value", "Unit", "Note"]
    for j, h in enumerate(hdr, 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 4)
    for r, (nm, v, u, note, kind) in enumerate(rows, start=2):
        wi.cell(row=r, column=1, value=nm); cl = wi.cell(row=r, column=2, value=v)
        wi.cell(row=r, column=3, value=u); wi.cell(row=r, column=4, value=note)
        if kind != "l":
            (mark_calibrate if kind == "c" else mark_input)(cl)
        define_name(wb, nm, "Inputs", f"$B${r}")
    wi.column_dimensions["A"].width = 14; wi.column_dimensions["D"].width = 50
    # Walther constants as formulas
    r0 = len(rows) + 3
    wi.cell(row=r0, column=1, value="W_B"); wi.cell(row=r0, column=2,
        value="=(LOG10(LOG10(nu_40+0.7))-LOG10(LOG10(nu_100+0.7)))/(LOG10(373.15)-LOG10(313.15))")
    wi.cell(row=r0 + 1, column=1, value="W_A"); wi.cell(row=r0 + 1, column=2, value="=LOG10(LOG10(nu_40+0.7))+W_B*LOG10(313.15)")
    wi.cell(row=r0, column=4, value="ASTM D341 / Ubbelohde–Walther through ν_40, ν_100 (S20 step 1)")
    define_name(wb, "W_B", "Inputs", f"$B${r0}"); define_name(wb, "W_A", "Inputs", f"$B${r0 + 1}")
    nu = lambda T: f"(10^(10^(W_A-W_B*LOG10(({T})+273.15)))-0.7)"      # noqa: E731
    wi.cell(row=r0 + 2, column=1, value="nu_hot"); wi.cell(row=r0 + 2, column=2, value="=" + nu("T_hot"))
    wi.cell(row=r0 + 3, column=1, value="nu_ref"); wi.cell(row=r0 + 3, column=2, value="=" + nu("leak_T_ref"))
    wi.cell(row=r0 + 4, column=1, value="nu_20"); wi.cell(row=r0 + 4, column=2, value="=" + nu("20"))
    wi.cell(row=r0 + 5, column=1, value="leak_a"); wi.cell(row=r0 + 5, column=2, value="=LN(leak_f20)/LN(nu_ref/nu_20)")
    wi.cell(row=r0 + 6, column=1, value="C_struct"); wi.cell(row=r0 + 6, column=2, value="=PI()*cyl_d^3*cyl_l/(4*E_cyl*cyl_t)*1E-15")
    wi.cell(row=r0 + 6, column=3, value="m³/Pa"); wi.cell(row=r0 + 6, column=4, value="CAL_S15_C_struct thin cylinder π d³ l/(4 E t) (§161(e))")
    wi.cell(row=r0 + 7, column=1, value="C_struct cm³/bar"); wi.cell(row=r0 + 7, column=2, value="=C_struct_m3Pa*1E11")
    wi.cell(row=r0 + 7, column=3, value="cm³/bar"); wi.cell(row=r0 + 7, column=4, value="SPEC §3 unit")
    for k, nm in enumerate(["nu_hot", "nu_ref", "nu_20", "leak_a", "C_struct_m3Pa"]):
        define_name(wb, nm, "Inputs", f"$B${r0 + 2 + k}")

    # ---------------------------------------------------------------- FlowBudget (S15.1)
    wf = wb.create_sheet("FlowBudget")
    wf["A1"] = "S15.1 flow budget at hot idle with a shift in progress (L/min)"
    items = [("Q_leak clutches", "=n_clutch*leak_c_Q*p_idle/leak_c_p*(nu_hot/nu_ref)^(-leak_a)"),
             ("Q_leak spools", "=n_spool*leak_v_Q*p_idle/leak_c_p*(nu_hot/nu_ref)^(-leak_a)"),
             ("Q_lube", "=Q_lube"), ("Q_cool", "=Q_cool"), ("Q_TC", "=Q_TC"), ("Q_CVT", 0),
             ("Q_shift = V_fill/t_fill", "=V_fill/1000/t_fill_hot*60")]
    for r, (k, f) in enumerate(items, start=3):
        wf.cell(row=r, column=1, value=k); wf.cell(row=r, column=2, value=f)
    rq = 3 + len(items)
    wf.cell(row=rq, column=1, value="Q_demand,idle"); wf.cell(row=rq, column=2, value=f"=SUM(B3:B{rq - 1})")
    define_name(wb, "Q_dem_idle", "FlowBudget", f"$B${rq}")
    wf.cell(row=rq + 1, column=1, value="V_d,req (S15.2) cm³/rev"); wf.cell(row=rq + 1, column=2, value="=1.1*Q_dem_idle*1000/(n_idle*i_pump*eta_v_idle)")
    define_name(wb, "V_d", "FlowBudget", f"$B${rq + 1}")
    wf.cell(row=rq + 2, column=1, value="margin at hot idle %"); wf.cell(row=rq + 2, column=2, value="=100*(V_d*n_idle*i_pump*eta_v_idle/1000/Q_dem_idle-1)")
    wf.column_dimensions["A"].width = 30

    # ---------------------------------------------------------------- Pump (S15.2) cycle fixed vs variable
    wp = wb.create_sheet("Pump")
    h = ["Point", "n_e rpm", "p_set bar", "t s", "Q_demand L/min", "n_pump", "eta_vol", "Q_pump L/min", "P_fixed kW", "P_var kW", "E_fixed kJ", "E_var kJ",
         "eta_pump = eta_vol eta_mech (S18)", "P_dump kW", "Q_reg = Q_pump - Q_demand L/min", "p_line = p_set - droop Q_reg bar (step 4)"]
    for j, x in enumerate(h, 1):
        wp.cell(row=1, column=j, value=x)
    style_header(wp, 1, len(h))
    for r, pt in enumerate(c["cycle"], start=2):
        wp.cell(row=r, column=1, value=pt["name"])
        for col, key in ((2, "n_e"), (3, "p_line"), (4, "t_s")):
            mark_input(wp.cell(row=r, column=col, value=pt[key]))
        wp.cell(row=r, column=5, value=(f"=n_clutch*leak_c_Q*C{r}/leak_c_p*(nu_hot/nu_ref)^(-leak_a)"
                                        f"+n_spool*leak_v_Q*C{r}/leak_c_p*(nu_hot/nu_ref)^(-leak_a)+Q_lube+Q_cool+Q_TC"))
        wp.cell(row=r, column=6, value=f"=B{r}*i_pump")
        wp.cell(row=r, column=7, value=(f"=IF(F{r}<=n_idle*i_pump,eta_v_idle,IF(F{r}>=2000,eta_v_2000,"
                                        f"eta_v_idle+(eta_v_2000-eta_v_idle)*(F{r}-n_idle*i_pump)/(2000-n_idle*i_pump)))"))
        wp.cell(row=r, column=8, value=f"=V_d*F{r}*G{r}/1000")
        wp.cell(row=r, column=15, value=f"=MAX(H{r}-E{r},0)")
        wp.cell(row=r, column=16, value=f"=C{r}-reg_droop*O{r}")
        wp.cell(row=r, column=9, value=f"=P{r}*H{r}/(600*M{r})")
        wp.cell(row=r, column=10, value=f"=C{r}*MIN(H{r},E{r})/(600*M{r})")
        wp.cell(row=r, column=11, value=f"=I{r}*D{r}"); wp.cell(row=r, column=12, value=f"=J{r}*D{r}")
        wp.cell(row=r, column=13, value=f"=G{r}*eta_mech"); wp.cell(row=r, column=14, value=f"=I{r}-J{r}")
    re_ = 2 + len(c["cycle"])
    wp.cell(row=re_, column=1, value="cycle energy kJ"); wp.cell(row=re_, column=11, value=f"=SUM(K2:K{re_ - 1})")
    wp.cell(row=re_, column=12, value=f"=SUM(L2:L{re_ - 1})")
    wp.cell(row=re_ + 1, column=1, value="variable-displacement saving %"); wp.cell(row=re_ + 1, column=11, value=f"=100*(K{re_}-L{re_})/K{re_}")
    wp.cell(row=re_ + 3, column=1, value="Illustrative duty-cycle points; S02's per-second trace enters through pump_power_cycle() (CHANGES.md)")
    # power map P_pump(n, p), fixed displacement (S15.2; pump_power_map()), one block per pressure, chart
    rm0 = re_ + 5
    wp.cell(row=rm0, column=1, value="Power map P_pump(n, p), S15.2, fixed displacement; CAL_S15_eta_vol has speed points only, so T does not enter")
    hm = ["n_e rpm", "p_line bar", "n_pump", "eta_vol", "Q_pump L/min", "eta_pump", "P kW"]
    for j, x in enumerate(hm, 1):
        wp.cell(row=rm0 + 1, column=j, value=x)
    style_header(wp, rm0 + 1, len(hm))
    r = rm0 + 2
    chm = ScatterChart(); chm.title = "Pump power map"; chm.x_axis.title = "n_e rpm"; chm.y_axis.title = "P kW"
    for pv in c["map_p"]:
        r_a = r
        for nv in c["map_n"]:
            mark_input(wp.cell(row=r, column=1, value=nv)); mark_input(wp.cell(row=r, column=2, value=pv))
            wp.cell(row=r, column=3, value=f"=A{r}*i_pump")
            wp.cell(row=r, column=4, value=(f"=IF(C{r}<=n_idle*i_pump,eta_v_idle,IF(C{r}>=2000,eta_v_2000,"
                                            f"eta_v_idle+(eta_v_2000-eta_v_idle)*(C{r}-n_idle*i_pump)/(2000-n_idle*i_pump)))"))
            wp.cell(row=r, column=5, value=f"=V_d*C{r}*D{r}/1000")
            wp.cell(row=r, column=6, value=f"=D{r}*eta_mech")
            wp.cell(row=r, column=7, value=f"=B{r}*E{r}/(600*F{r})")
            r += 1
        chm.series.append(Series(Reference(wp, min_col=7, min_row=r_a, max_row=r - 1), Reference(wp, min_col=1, min_row=r_a, max_row=r - 1), title=f"{pv:g} bar"))
    wp.add_chart(chm, f"I{rm0}")

    # ---------------------------------------------------------------- LinePressure (S15.4)
    wl = wb.create_sheet("LinePressure")
    els = c["gears"][1]
    h = ["Gear", "T_in Nm"]
    for e in els:
        h += [f"{e['name']} k_T", f"{e['name']} p_req bar"]
    h += ["max p_req", "p_line bar"]
    for j, x in enumerate(h, 1):
        wl.cell(row=1, column=j, value=x)
    style_header(wl, 1, len(h))
    wl.cell(row=1, column=len(h) + 2, value="Element"); wl.cell(row=1, column=len(h) + 3, value="n_f")
    wl.cell(row=1, column=len(h) + 4, value="mu"); wl.cell(row=1, column=len(h) + 5, value="r_m mm")
    wl.cell(row=1, column=len(h) + 6, value="A_p mm²"); wl.cell(row=1, column=len(h) + 7, value="F_spring N")
    wl.cell(row=1, column=len(h) + 8, value="F_cf N"); wl.cell(row=1, column=len(h) + 9, value="S_T")
    from openpyxl.utils import get_column_letter as L
    base = len(h) + 2
    for k, e in enumerate(els):
        rr = 2 + k
        wl.cell(row=rr, column=base, value=e["name"])
        for j, key in enumerate(["n_f", "mu", "r_m_mm", "A_p_mm2", "F_spring", "F_cf", "S_T"], start=1):
            mark_input(wl.cell(row=rr, column=base + j, value=e.get(key, 0.0 if key != "S_T" else 1.3)))
    r = 2
    grid = [0, 50, 100, 150, 200, 250, 300, 350, 400]
    for g, gel in c["gears"].items():
        for T in grid:
            wl.cell(row=r, column=1, value=g); mark_input(wl.cell(row=r, column=2, value=T))
            pcols = []
            for k, e in enumerate(gel):
                ck = 3 + 2 * k
                mark_input(wl.cell(row=r, column=ck, value=e["k_T"]))
                pr = 2 + k
                cn = lambda j: f"${L(base + j)}${pr}"  # noqa: E731
                # S15.4: (S_T T/(n_f mu r_m) + F_spring - F_cf)/A_p, N/mm² -> bar
                wl.cell(row=r, column=ck + 1, value=(f"=({cn(7)}*ABS({L(ck)}{r})*B{r}/({cn(1)}*{cn(2)}*{cn(3)}/1000)+{cn(5)}-{cn(6)})/{cn(4)}*10"))
                pcols.append(f"{L(ck + 1)}{r}")
            cm = 3 + 2 * len(gel)
            wl.cell(row=r, column=cm, value=f"=MAX({','.join(pcols)})")
            wl.cell(row=r, column=cm + 1, value=f"=MAX(p_min,p_min_var,{L(cm)}{r}+dp_ctrl)")
            r += 1
    # schedule chart; the (T_in, p_line) table is the regulator characteristic output (step 4; spool forces NOT_RUN, no equation in the spec)
    chl = ScatterChart(); chl.title = "Line-pressure schedule (regulator characteristic)"; chl.x_axis.title = "T_in Nm"; chl.y_axis.title = "p_line bar"
    for gi, g in enumerate(c["gears"]):
        ra = 2 + gi * len(grid)
        chl.series.append(Series(Reference(wl, min_col=cm + 1, min_row=ra, max_row=ra + len(grid) - 1), Reference(wl, min_col=2, min_row=ra, max_row=ra + len(grid) - 1), title=f"gear {g}"))
    wl.add_chart(chl, f"{L(base)}6")
    wl.cell(row=r + 1, column=1, value="Regulator: ideal by default, p_line = p_set (Fable-2 §232); CAL_S15_reg_droop (Inputs reg_droop, default 0) applies p_line = p_set - droop Q_reg on the Pump tab. Spool forces: NOT_RUN (no spool equation or data); the p_line column is the characteristic output.")

    # ---------------------------------------------------------------- BetaEff (L02-057 p. 57)
    wbeta = wb.create_sheet("BetaEff")
    wbeta["A1"] = "β_eff(p, x_air,0): 1/β_eff = 1/β_oil + x_air,0 (1/p)^(1/n)/(p n), p absolute (SPEC §6, air at pressure); L02-057 p. 57 table at p = 1 bar"
    h = ["Reduction factor", "printed air %", "x from factor (p = 1 bar)", "β_eff at that x, bar", "β_oil/factor, bar"]
    for j, x in enumerate(h, 1):
        wbeta.cell(row=3, column=j, value=x)
    style_header(wbeta, 3, len(h))
    for r, (fac, pr) in enumerate([(100, 0.6), (230, 1.4), (330, 2.0), (500, 3.0), (700, 4.2)], start=4):
        mark_input(wbeta.cell(row=r, column=1, value=fac)); mark_input(wbeta.cell(row=r, column=2, value=pr))
        wbeta.cell(row=r, column=3, value=f"=1*(A{r}/beta_oil-1/beta_oil)")
        wbeta.cell(row=r, column=4, value=f"=1/(1/beta_oil+B{r}/100/(1*n_poly))")
        wbeta.cell(row=r, column=5, value=f"=beta_oil/A{r}")
    wbeta["A10"] = "β_eff vs absolute pressure at x_air,0: v0.3.2 constant-air text (comparison) and the default air-at-pressure form"
    for j, x in enumerate(["p_abs bar", "β_eff constant air (old text)", "β_eff air at p (default)"], 1):
        wbeta.cell(row=11, column=j, value=x)
    style_header(wbeta, 11, 3)
    for r, p in enumerate([1, 2, 3, 5, 7, 10, 15, 20, 25, 30], start=12):
        mark_input(wbeta.cell(row=r, column=1, value=p))
        wbeta.cell(row=r, column=2, value=f"=1/(1/beta_oil+x_air/(A{r}*n_poly))")
        wbeta.cell(row=r, column=3, value=f"=1/(1/beta_oil+x_air*(1/A{r})^(1/n_poly)/(A{r}*n_poly))")

    # ---------------------------------------------------------------- Fill (values) + chart
    wfi = wb.create_sheet("Fill_C2")
    hot, cold = R["fill"]["hot"], R["fill"]["cold"]
    summ = [("element", c["el"]["name"], ""), ("V_fill cm³", hot["V_fill_cm3"], "A_p s_kiss + V_dead"),
            ("hot T °C", hot["T_C"], ""), ("ν hot mm²/s", hot["nu"], ""), ("K₁ hot L/min/bar", hot["K1_Lpm_bar"], "Hagen–Poiseuille"),
            ("t_kiss hot s", hot["t_kiss"], ""), ("t_fill hot s", hot["t_fill"], "t_kiss + t_solenoid"),
            ("cold T °C", cold["T_C"], ""), ("ν cold mm²/s", cold["nu"], ""), ("K₁ cold", cold["K1_Lpm_bar"], ""),
            ("t_kiss cold s", cold["t_kiss"], ""), ("t_fill cold s", cold["t_fill"], ""),
            ("cold/hot ratio", R["fill"]["ratio"], "§7: 3–8× is an illustrative band, INFO (Fable 216(d)); the method test is the series-restriction form"),
            ("release time hot s", R["release"]["t_release"], "spring return through the exhaust orifice"),
            ("release time cold s", R["release_cold"]["t_release"], "same, −20 °C; the exhaust orifice term is turbulent, so ν does not enter"),
            ("C_struct m³/Pa", hot["C_struct"], hot["C_struct_basis"])]
    for r, (k, v, n) in enumerate(summ, start=1):
        wfi.cell(row=r, column=1, value=k); wfi.cell(row=r, column=2, value=v); wfi.cell(row=r, column=3, value=n)
    r0 = len(summ) + 3
    for j, x in enumerate(["t s (hot)", "p bar", "s mm", "t s (cold)", "p bar", "s mm"], 1):
        wfi.cell(row=r0, column=j, value=x)
    style_header(wfi, r0, 6)
    step = 4
    th, tc = hot["trace"], cold["trace"]
    nrow = max(len(th["t"]), len(tc["t"])) // step + 1
    for i in range(nrow):
        k = i * step
        if k < len(th["t"]):
            wfi.cell(row=r0 + 1 + i, column=1, value=th["t"][k]); wfi.cell(row=r0 + 1 + i, column=2, value=th["p"][k])
            wfi.cell(row=r0 + 1 + i, column=3, value=th["s_mm"][k])
        if k < len(tc["t"]):
            wfi.cell(row=r0 + 1 + i, column=4, value=tc["t"][k]); wfi.cell(row=r0 + 1 + i, column=5, value=tc["p"][k])
            wfi.cell(row=r0 + 1 + i, column=6, value=tc["s_mm"][k])
    ch = ScatterChart(); ch.title = "Chamber pressure during fill (hot / cold)"; ch.x_axis.title = "t s"; ch.y_axis.title = "p bar"
    nh = len(th["t"][::step]); nc = len(tc["t"][::step])
    for xc, yc, n, name in ((1, 2, nh, "hot"), (4, 5, nc, "cold")):
        s = Series(Reference(wfi, min_col=yc, min_row=r0 + 1, max_row=r0 + n), Reference(wfi, min_col=xc, min_row=r0 + 1, max_row=r0 + n), title=name)
        ch.series.append(s)
    wfi.add_chart(ch, "H2")

    # ---------------------------------------------------------------- Passages (step 5)
    wpa = wb.create_sheet("Passages")
    h = ["Passage", "Q L/min", "d mm", "L mm", "ΣK", "T °C", "ν mm²/s", "v m/s", "Re", "f", "Δp bar"]
    for j, x in enumerate(h, 1):
        wpa.cell(row=1, column=j, value=x)
    style_header(wpa, 1, len(h))
    r = 2
    for p in c["passages"]:
        for T in (c["T_hot"], -20.0):
            wpa.cell(row=r, column=1, value=p["name"])
            for col, v in ((2, p["Q"]), (3, p["d_mm"]), (4, p["L_mm"]), (5, p["K"]), (6, T)):
                mark_input(wpa.cell(row=r, column=col, value=v))
            wpa.cell(row=r, column=7, value="=" + nu(f"F{r}"))
            wpa.cell(row=r, column=8, value=f"=B{r}/60000/(PI()/4*(C{r}/1000)^2)")
            wpa.cell(row=r, column=9, value=f"=H{r}*C{r}/1000/(G{r}*1E-6)")
            wpa.cell(row=r, column=10, value=f"=IF(I{r}<2300,64/I{r},0.316*I{r}^-0.25)")
            wpa.cell(row=r, column=11, value=f"=(J{r}*D{r}/C{r}+E{r})*rho*H{r}^2/2/100000")
            if T == c["T_hot"] and p["name"].startswith("lube"):
                r_lube = r
            r += 1
    wpa.cell(row=r + 1, column=1, value="Step 5 lube reach at hot idle: far-bearing pressure = lube supply − passage loss ≥ CAL_S15_dp_lube_min")
    wpa.cell(row=r + 2, column=1, value="p_far bar"); wpa.cell(row=r + 2, column=2, value=f"=lube_p-K{r_lube}")
    wpa.cell(row=r + 3, column=1, value="limit bar"); wpa.cell(row=r + 3, column=2, value="=dp_lube_min")
    wpa.cell(row=r + 4, column=1, value="status"); wpa.cell(row=r + 4, column=2, value=f'=IF(B{r + 2}>=B{r + 3},"PASS","FAIL")')
    define_name(wb, "p_far", "Passages", f"$B${r + 2}")

    # ---------------------------------------------------------------- CoolerLube (step 7)
    wc = wb.create_sheet("CoolerLube")
    h = ["Consumer", "d_or mm", "P_heat kW", "ΔT_allow K (if stated)", "Q L/min", "Q_min L/min", "status", "ΔT at Q K (§126(b), to S19/S12)"]
    for j, x in enumerate(h, 1):
        wc.cell(row=1, column=j, value=x)
    style_header(wc, 1, len(h))
    for r, cn_ in enumerate(c["lube"], start=2):
        wc.cell(row=r, column=1, value=cn_["name"])
        mark_input(wc.cell(row=r, column=2, value=cn_["d_or_mm"])); mark_input(wc.cell(row=r, column=3, value=cn_["P_heat_kW"]))
        if "dT_allow" in cn_:
            mark_input(wc.cell(row=r, column=4, value=cn_["dT_allow"]))
        wc.cell(row=r, column=5, value=f"=Cd*PI()/4*(B{r}/1000)^2*SQRT(2*lube_p*100000/rho)*60000")
        wc.cell(row=r, column=6, value=f'=IF(D{r}="","",C{r}*1000/(rho*c_p*D{r})*60000)')
        wc.cell(row=r, column=7, value=f'=IF(D{r}="","INFO",IF(E{r}>=F{r},"PASS","FAIL"))')
        wc.cell(row=r, column=8, value=f"=C{r}*1000/(rho*c_p*E{r}/60000)")

    # ---------------------------------------------------------------- Accumulator + e-pump (values)
    wa = wb.create_sheet("Accumulator")
    acc = R["accumulator"]
    wa["A1"] = "Step 6 spring accumulator ramp (module values)"; wa["A2"] = "ramp complete at t s"; wa["B2"] = acc["t_ramp"]
    for j, x in enumerate(["t s", "p bar", "clutch torque Nm"], 1):
        wa.cell(row=4, column=j, value=x)
    style_header(wa, 4, 3)
    for i, k in enumerate(range(0, len(acc["t"]), 10)):
        wa.cell(row=5 + i, column=1, value=acc["t"][k]); wa.cell(row=5 + i, column=2, value=acc["p"][k]); wa.cell(row=5 + i, column=3, value=acc["T"][k])
    ep = R["epump"]
    wa["E1"] = "Step 8 e-pump idle-stop budget (Confidence Medium; live)"
    wa["G1"] = "Module value"
    leak = "(nu_hot/nu_ref)^(-leak_a)"
    for r, (k, f, v) in enumerate((("Q L/min", f"=n_cl_held*leak_c_Q*p_hold/leak_c_p*{leak}+n_sp_held*leak_v_Q*p_hold/leak_c_p*{leak}+Q_lube_stop", ep["Q_Lpm"]),
                                   ("P kW", "=p_hold*F2/(600*eta_epump)", ep["P_kW"]),
                                   ("E per stop kJ", "=F3*t_stop", ep["E_kJ_per_stop"])), start=2):
        wa.cell(row=r, column=5, value=k); wa.cell(row=r, column=6, value=f); wa.cell(row=r, column=7, value=v)

    # ---------------------------------------------------------------- Benchmark + Calibrations
    wbm = wb.create_sheet("Benchmark")
    wbm["A1"] = "Benchmark: algebraic rows live; the run record of the simulation rows follows (04_Benchmarks/results/S15.json)"
    hb = ["Check", "Ours (live)", "Public", "Deviation", "Tolerance", "Status", "Module value", "Note"]
    for j, x in enumerate(hb, 1):
        wbm.cell(row=3, column=j, value=x)
    style_header(wbm, 3, len(hb))
    live = [("β_eff at x_air 0.6 %, p = 1 bar (L02-057 eq. 4.4)", "=1/(1/beta_oil+0.006/(1*n_poly))", 165.0, 0.01, M.beta_eff(1.0, 0.006), "ruling §112(b)"),
            ("β_eff at 3 % air near atmospheric (β_oil/500)", "=1/(1/beta_oil+0.03/(1*n_poly))", "=beta_oil/500", 0.02, M.beta_eff(1.0, 0.03), "L02-057 p. 57")]
    for fac, x in [(100, 0.006), (230, 0.014), (330, 0.02), (500, 0.03), (700, 0.042)]:
        live.append((f"air fraction for reduction factor {fac}", f"={fac}/beta_oil-1/beta_oil", x, 0.03, M.air_from_reduction_factor(fac), "L02-057 p. 57 table, 2 significant figures"))
    # series restriction hand value: Δp back from the solved Q (K₁ 2.0 L/min/bar, Ø1.8 mm, 4 bar)
    Qh = M.fill_flow_Lpm(4.0, 1.8, 2.0)
    live.append(("S15.3 series restriction: Δp from the solved Q", f"={Qh!r}/2+rho*({Qh!r}/60000)^2/(2*Cd^2*(PI()/4*0.0018^2)^2)/100000", 4.0, 1e-9, 4.0,
                 "Q is the module's closed-form root; the formula recomputes Δp from it"))
    for k, v in M.APPENDIX_C.items():
        live.append((f"spring floor F_initial/A_N, {k} (L02-024 Appendix C)", f"={v['F_initial_N']}/{v['A_N_m2']}/100000", v["p_kiss_held_bar"], 0.10,
                     M.pressure_floor_bar(0.0, {"F0": v["F_initial_N"], "k": 0.0, "A_p": v["A_N_m2"]}), "held kiss pressure; the part of the fill case that runs (§7, §161(b))"))
    for r, (nm, f, pub, tol, mod, note) in enumerate(live, start=4):
        wbm.cell(row=r, column=1, value=nm); wbm.cell(row=r, column=2, value=f); wbm.cell(row=r, column=3, value=pub)
        wbm.cell(row=r, column=4, value=f"=B{r}/C{r}-1"); wbm.cell(row=r, column=5, value=tol)
        wbm.cell(row=r, column=6, value=f'=IF(ABS(D{r})<=E{r},"PASS","FAIL")'); wbm.cell(row=r, column=7, value=mod); wbm.cell(row=r, column=8, value=note)
    wbm.column_dimensions["A"].width = 60; wbm.column_dimensions["H"].width = 80
    record_row = 4 + len(live) + 2
    if entries is None:
        try:
            with open(RESULTS, encoding="utf-8") as f:
                entries = json.load(f)["runs"]
        except OSError:
            entries = []
    h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
    wbm.cell(row=record_row - 1, column=1, value="Run record (values): simulation, numerical-integral and NOT_RUN rows")
    for j, x in enumerate(h, 1):
        wbm.cell(row=record_row, column=j, value=x)
    style_header(wbm, record_row, len(h))
    r = record_row + 1
    for e in entries:
        for ck in e["checks"]:
            if ck["name"].startswith(LIVE_PREFIXES):
                continue
            vals = [e["application"], ck["name"], ck["ours"] if not isinstance(ck["ours"], (dict, list)) else json.dumps(ck["ours"]),
                    ck["public"], ck["deviation"], ck["tolerance"], ck["status"], ck["note"]]
            for j, v in enumerate(vals, 1):
                wbm.cell(row=r, column=j, value=v if not isinstance(v, bool) else str(v))
            r += 1
    wcal = wb.create_sheet("Calibrations")
    write_calibrations(wcal, M.CALIBRATIONS)
    return wb, R


def save(path=OUT, entries=None):
    wb, R = build(path, entries=entries)
    wb.save(path)
    return path, R


if __name__ == "__main__":
    print(save()[0])
