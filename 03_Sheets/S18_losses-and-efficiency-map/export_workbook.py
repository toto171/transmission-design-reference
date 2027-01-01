"""S18 workbook export (the module writes the workbook). Live formulas on every calculation tab; inputs are named cells (in_*), calibration
defaults named cells (cal_*) on Calibrations, imported results named cells (imp_*) on Imports (RULINGS round 8 'Imported results').
Tabs (SPEC §10, compared as a set): Cover, Inputs, Mesh, Churning, Bearings, Seals, Elements_Pump, Map_<gear> (Map_1, Map_2), NoLoad,
Cycle, Levers, Benchmark, Calibrations, and Imports (BACKLOG row to lane E: the SPEC line lacks it)."""
import datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s18_losses as M  # noqa: E402
from sheetkit import write_cover, style_header, mark_input, mark_calibrate, define_name, run_id  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402
from openpyxl.chart import ScatterChart, PieChart, Reference, Series  # noqa: E402

XLSX = os.path.join(HERE, "S18_losses-and-efficiency-map.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S18.json")
W = "2*PI()/60"
WHEEL_COLS = ["ω [rad/s]", "θ [rad]", "S_m [m²]", "γ [m²/s]", "Re_c", "Fr", "C_m", "P_ch [kW]"]


def _name(wb, ws, name, r, c):
    define_name(wb, name, ws.title, f"${L(c)}${r}")


def _row(ws, r, vals, c0=1):
    for j, v in enumerate(vals):
        ws.cell(row=r, column=c0 + j, value=v)


# --------------------------------------------------------------------------- formula builders
def f_mesh(T, n, g, nu="in_nu", XL="cal_XL_mineral"):
    """(S18.1)/(S18.2) P_VZP [kW] at T [N m], n [rpm] references, gear g."""
    mu = (f"0.048*((2000*{T}/imp_db1_{g}/in_b_{g})/(2*({n}*{W})*mesh_rC1_{g}/1000*mesh_rho_{g}))^0.2"
          f"*{nu}^-0.05*in_Ra_{g}^0.25*{XL}")
    return f"IF(OR({T}<=0,{n}<=0),0,{T}*{n}*{W}/1000*{mu}*mesh_HV_{g})"


def write_point(ws, r, c0, g, T, n, case, h_d="0", nu="in_nu", XL="cal_XL_mineral", seal_f=None, grr_f="1"):
    """One operating point as helper cells from column c0: P_mesh, per wheel the S18.3 chain, P_churn, P_bearings, P_seals, P_total.
    T, n: cell refs [N m, rpm input]. Returns {key: address}."""
    a = {}
    c = c0
    ws.cell(row=r, column=c, value="=" + f_mesh(T, n, g, nu, XL)); a["mesh"] = f"{L(c)}{r}"; c += 1
    pch = []
    for k, w in enumerate(case["wheels"], 1):
        h = f"(w_h_{k}+{h_d})"
        cw, cth, csm, cg, cre, cfr, ccm = (f"{L(c + i)}{r}" for i in range(7))
        R, b, m = f"w_R_{k}", f"w_b_{k}", f"w_m_{k}"
        low = (f"IF({cre}<4000,0.812*{cre}^-0.21,0.142)*({h}/{R})^0.45*(w_V0_{k}/{R}^3)^0.1*{cfr}^-0.6*({b}/{R})^0.21")
        high = (f"IF({cre}<4000,22.29*{cre}^-0.21,3.906)*({h}/{R})^0.1*(w_V0_{k}/{R}^3)^-0.35*{cfr}^-0.88*({b}/{R})^0.85")
        f = [f"={n}/in_u_{w['gear']}*{W}",
             f"=2*ACOS(({R}-{h})/{R})",
             f"={R}^2*({cth}-SIN({cth}))+{R}*{cth}*{b}+2*w_Ht_{k}*{b}*w_Z_{k}/(COS(RADIANS(w_al_{k}))*COS(RADIANS(w_be_{k})))*{cth}/(2*PI())",
             f"={cw}^2*({R}*{b}*{m})^(1/3)",
             f"={cw}*{R}*{b}/({nu}*1E-6)",
             f"={cw}^2*{R}/9.81",
             f"=IF({cg}<=750,{low},IF({cg}>=1250,{high},(1-({cg}-750)/500)*{low}+({cg}-750)/500*{high}))",
             f"=IF(OR({n}<=0,{h}<=0),0,0.5*in_rho*{cw}^2*{csm}*{R}^3*{ccm}*cal_churn_geometry*{cw}/1000)"]
        for i, v in enumerate(f):
            ws.cell(row=r, column=c + i, value=v)
        pch.append(f"{L(c + 7)}{r}")
        c += 8
    ws.cell(row=r, column=c, value="=" + "+".join(pch)); a["churning"] = f"{L(c)}{r}"; c += 1
    terms = []
    for j, bb in enumerate(case["bearings"], 1):
        N = n if bb["shaft"] == "in" else f"({n}/in_u_{g})"
        terms.append(f"IF({N}>0,(cal_phi_ish*cal_phi_rs*br_Grr_{j}*{grr_f}*({nu}*{N})^0.6+br_Gsl_{j}*br_mu_{j})*{N}*{W}*0.001/1000,0)")
    ws.cell(row=r, column=c, value="=" + "+".join(terms)); a["bearings"] = f"{L(c)}{r}"; c += 1
    terms = []
    for j, s in enumerate(case["seals"], 1):
        N = n if s["shaft"] == "in" else f"({n}/in_u_{g})"
        fac = seal_f or f"sl_f_{j}"
        terms.append(f"cal_seal_coef*sl_d_{j}^2*{N}*{fac}/1000")
    ws.cell(row=r, column=c, value="=" + "+".join(terms)); a["seals"] = f"{L(c)}{r}"; c += 1
    ws.cell(row=r, column=c, value=f"={a['mesh']}+{a['churning']}+{a['bearings']}+{a['seals']}"); a["total"] = f"{L(c)}{r}"
    a["next"] = c + 1
    return a


def point_header(ws, r, c0, case):
    h = ["P_mesh [kW]"]
    for k in range(1, len(case["wheels"]) + 1):
        h += [f"w{k} {x}" for x in WHEEL_COLS]
    h += ["P_churn [kW]", "P_bearings [kW]", "P_seals [kW]", "P_loss [kW]"]
    _row(ws, r, h, c0)
    return len(h)


# --------------------------------------------------------------------------- workbook

def write_benchmark_rows(wbm, entries, label=lambda e: e["application"], first_row=4, header_row=3):
    """Run record with the deviation and status as live formulas (Fable-2 236(e)); I, J hold the numeric tolerance or range ends.
    INFO, NOT_RUN and overridden-status rows keep the recorded status as text. Returns the row index after the last row."""
    h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note", "Tol (rel) / lo", "hi"]
    for j, x in enumerate(h, 1):
        wbm.cell(row=header_row, column=j, value=x)
    style_header(wbm, header_row, len(h))
    r = first_row
    for e in entries:
        for ck in e["checks"]:
            tol, ours, pub = ck["tolerance"], ck["ours"], ck["public"]
            vals = [label(e), ck["name"], ours, pub, None, tol, None, ck["note"]]
            for j, v in enumerate(vals, 1):
                wbm.cell(row=r, column=j, value=str(v) if isinstance(v, (dict, list, tuple)) else v)
            st = ck["status"]
            num = isinstance(ours, (int, float)) and not isinstance(ours, bool)
            if st not in ("PASS", "FAIL") or ours is None:
                wbm.cell(row=r, column=7, value=st)
            elif num and isinstance(tol, str) and tol.startswith("±") and isinstance(pub, (int, float)) and pub:
                wbm.cell(row=r, column=9, value=float(tol[1:].replace("%", "").strip()) / 100.0)
                wbm.cell(row=r, column=5, value=f"=C{r}/D{r}-1")
                wbm.cell(row=r, column=7, value=f'=IF(ABS(E{r})<=I{r},"PASS","FAIL")')
            elif num and isinstance(tol, str) and tol.startswith("["):
                lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
                wbm.cell(row=r, column=9, value=lo)
                wbm.cell(row=r, column=10, value=hi)
                wbm.cell(row=r, column=7, value=f'=IF(AND(OR(I{r}="",C{r}>=I{r}),OR(J{r}="",C{r}<=J{r})),"PASS","FAIL")')
            elif isinstance(ours, bool):
                wbm.cell(row=r, column=7, value=f'=IF(C{r},"PASS","FAIL")')
            else:
                wbm.cell(row=r, column=7, value=st)
            r += 1
    wbm.column_dimensions["B"].width = 60
    wbm.column_dimensions["H"].width = 80
    return r


def build(path=XLSX, entries=None):
    case = M.illustrative_case()
    res = M.run(case)
    today = datetime.date.today().isoformat()
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"

    # Calibrations
    wc = wb.create_sheet("Calibrations")
    _row(wc, 1, ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder", "Cell name"])
    style_header(wc, 1, 7)
    r = 1
    for c in M.CALIBRATIONS.values():
        d = c.default
        subs = list(d.items()) if isinstance(d, dict) else [(None, d)]
        for key, v in subs:
            r += 1
            nm = {"CAL_S18_XL": f"cal_XL_{key}", "CAL_S18_seal": {"coef_W": "cal_seal_coef", "PTFE_factor": "cal_seal_PTFE"}.get(key),
                  }.get(c.name, "cal_" + c.name[len("CAL_S18_"):])
            _row(wc, r, [c.name + (f".{key}" if key else ""), v, c.unit, c.basis, c.fills_with, "yes" if c.added_by_builder else "", nm])
            mark_calibrate(wc.cell(row=r, column=2))
            _name(wb, wc, nm, r, 2)
    for col, w in zip("ABCDEFG", (34, 14, 12, 70, 40, 8, 22)):
        wc.column_dimensions[col].width = w

    # Imports
    wim = wb.create_sheet("Imports")
    _row(wim, 1, ["Value", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by", "Cell name"])
    style_header(wim, 1, 9)
    r = 1
    units = {"alpha_t": "rad", "alpha_wt": "rad", "beta_b": "rad", "eps_alpha": "–"}
    for g, gd in case["gears"].items():
        rec = gd["import"]
        for k in ("d2", "db1", "db2", "da1", "da2", "alpha_t", "alpha_wt", "beta_b", "m_t", "eps_alpha"):
            r += 1
            nm = f"imp_{k.replace('alpha_', 'a').replace('beta_b', 'betab').replace('eps_alpha', 'epsa')}_{g}"
            _row(wim, r, [f"gear {g} {k}", rec["outputs"][k], units.get(k, "mm"), rec["sheet"], rec["sheet_version"], run_id(rec), today, rec["called_by"], nm])
            _name(wb, wim, nm, r, 2)
    rec = res["step5"]["import"]
    for k in ("eta_vol", "eta_pump"):
        r += 1
        _row(wim, r, [k, rec["outputs"][k], "–", rec["sheet"], rec["sheet_version"], run_id(rec), today, rec["called_by"], f"imp_{k}"])
        _name(wb, wim, f"imp_{k}", r, 2)
    wim.cell(row=r + 2, column=1, value="Engine calls inside this sheet's run (S03 geometry(), S15 eta_vol()/eta_pump() with "
             f"n_pump {case['step5']['n_pump']:g} rpm, n_idle {case['step5']['n_idle']:g} rpm); the workbook does not re-implement them.")
    for col, w in zip("AFI", (22, 16, 16)):
        wim.column_dimensions[col].width = w

    # Inputs
    wi = wb.create_sheet("Inputs")
    _row(wi, 1, ["Input", "Value", "Unit", "Source", "Cell name"]); style_header(wi, 1, 5)
    r = 1

    def inp(label, v, unit, src, nm, formula=False):
        nonlocal r
        r += 1
        _row(wi, r, [label, v, unit, src, nm])
        if not formula:
            mark_input(wi.cell(row=r, column=2))
        _name(wb, wi, nm, r, 2)
    for g, gd in case["gears"].items():
        p = gd["pair"]
        inp(f"gear {g} z1 (pinion, input shaft)", p["z1"], "–", "S03 (illustrative pair)", f"in_z1_{g}")
        inp(f"gear {g} z2 (wheel)", p["z2"], "–", "S03 (illustrative pair)", f"in_z2_{g}")
        inp(f"gear {g} m_n", p["mn"], "mm", "S03 (illustrative pair)", f"in_mn_{g}")
        inp(f"gear {g} β", p["beta"], "deg", "S03 (illustrative pair)", f"in_beta_{g}")
        inp(f"gear {g} b", p["b"], "mm", "S03 (illustrative pair)", f"in_b_{g}")
        inp(f"gear {g} R_a (mean of both flanks)", p["Ra"], "µm", "S03/S05 (illustrative)", f"in_Ra_{g}")
        inp(f"gear {g} u = z2/z1", f"=in_z2_{g}/in_z1_{g}", "–", "formula", f"in_u_{g}", True)
    inp("ν at T_oil", case["oil"]["nu"], "mm²/s", "S20 (illustrative, 90 °C)", "in_nu")
    inp("ρ", case["oil"]["rho"], "kg/m³", "S20 (illustrative)", "in_rho")
    inp("T_oil (fixed; S19 iteration in the module)", case["oil"]["T_oil"], "°C", "S19 (illustrative)", "in_Toil")
    for k, w in enumerate(case["wheels"], 1):
        g = w["gear"]
        inp(f"wheel {k} R_p = d2/2 (gear {g})", f"=imp_d2_{g}/2000", "m", "S03 (Imports)", f"w_R_{k}", True)
        inp(f"wheel {k} b", f"=in_b_{g}/1000", "m", "S03", f"w_b_{k}", True)
        inp(f"wheel {k} m", f"=in_mn_{g}/1000", "m", "S03", f"w_m_{k}", True)
        inp(f"wheel {k} Z", f"=in_z2_{g}", "–", "S03", f"w_Z_{k}", True)
        inp(f"wheel {k} H_dent = (h_aP* + h_fP*) m_n", f"=(1+1.25)*in_mn_{g}/1000", "m", "S03 basic rack h_aP* 1.0, h_fP* 1.25", f"w_Ht_{k}", True)
        inp(f"wheel {k} α_n", w["alpha_deg"], "deg", "S03", f"w_al_{k}")
        inp(f"wheel {k} β", f"=in_beta_{g}", "deg", "S03", f"w_be_{k}", True)
        inp(f"wheel {k} immersion depth h", w["h"], "m", "user (illustrative)", f"w_h_{k}")
        inp(f"wheel {k} oil volume V_0", w["V0"], "m³", "user (illustrative)", f"w_V0_{k}")
    for j, bb in enumerate(case["bearings"], 1):
        inp(f"bearing {bb['name']} G_rr ({bb['shaft']} shaft)", bb["G_rr"], "SKF units", "user (SKF constants not held, C07-022; illustrative)", f"br_Grr_{j}")
        inp(f"bearing {bb['name']} G_sl", bb["G_sl"], "SKF units", "user (illustrative)", f"br_Gsl_{j}")
        inp(f"bearing {bb['name']} μ_sl", bb["mu_sl"], "–", "user (illustrative)", f"br_mu_{j}")
    for j, s in enumerate(case["seals"], 1):
        inp(f"seal {s['name']} d ({s['shaft']} shaft)", s["d"], "mm", "user (illustrative)", f"sl_d_{j}")
        inp(f"seal {s['name']} type factor ({s['kind']})", "=cal_seal_PTFE" if s["kind"] == "PTFE" else 1, "–",
            "elastomer 1; PTFE CAL_S18_seal", f"sl_f_{j}", s["kind"] == "PTFE")
    inp("Mesh tab reference torque T_in", 100.0, "N m", "user", "in_Tref")
    inp("Mesh tab reference speed n_in", 3000.0, "rpm", "user", "in_nref")
    inp("lever: oil level step", 0.010, "m", "SPEC step 8 (±10 mm)", "in_lever_dh")
    inp("lever: ν of the alternative grade at T_oil", case["levers"]["nu_alt"], "mm²/s", "S20 (illustrative)", "in_nu_alt")
    inp("lever: G_rr factor of the alternative bearing type", case["levers"]["G_rr_factor"], "–", "user (illustrative)", "in_lever_Grr")
    inp("cycle distance", case["distance_km"], "km", "S02 (illustrative)", "in_dist")
    for col, w in zip("ABCDE", (44, 12, 12, 52, 14)):
        wi.column_dimensions[col].width = w

    # Mesh
    wm = wb.create_sheet("Mesh")
    hdr = ["gear", "T_in [N m]", "n_in [rpm]", "ε_1", "ε_2", "ε_α (= ε_1 + ε_2)", "ε_α S03", "H_V (S18.1)", "r_C1 [mm]", "ρ_redC [mm]",
           "F_bt/b [N/mm]", "v_ΣC [m/s]", "μ_mz (S18.2)", "P_in [kW]", "P_VZP [kW]", "module μ_mz", "module P_VZP"]
    _row(wm, 1, hdr); style_header(wm, 1, len(hdr))
    for i, (g, gd) in enumerate(case["gears"].items(), 2):
        pbt = f"(PI()*imp_m_t_{g}*COS(imp_at_{g}))"
        ml = M.mesh_loss(gd["pair"], gd["geo"], 100.0, 3000.0, case["oil"]["nu"])
        _row(wm, i, [g, "=in_Tref", "=in_nref",
                     f"=(SQRT((imp_da2_{g}/2)^2-(imp_db2_{g}/2)^2)-imp_db2_{g}/2*TAN(imp_awt_{g}))/{pbt}",
                     f"=(SQRT((imp_da1_{g}/2)^2-(imp_db1_{g}/2)^2)-imp_db1_{g}/2*TAN(imp_awt_{g}))/{pbt}",
                     f"=D{i}+E{i}", f"=imp_epsa_{g}",
                     f"=PI()*(in_u_{g}+1)/(in_z1_{g}*in_u_{g}*COS(imp_betab_{g}))*(1-F{i}+D{i}^2+E{i}^2)",
                     f"=imp_db1_{g}/2*TAN(imp_awt_{g})",
                     f"=I{i}*(imp_db2_{g}/2*TAN(imp_awt_{g}))/(I{i}+imp_db2_{g}/2*TAN(imp_awt_{g}))/COS(imp_betab_{g})",
                     f"=2000*B{i}/imp_db1_{g}/in_b_{g}", f"=2*C{i}*{W}*I{i}/1000",
                     f"=0.048*(K{i}/(L{i}*J{i}))^0.2*in_nu^-0.05*in_Ra_{g}^0.25*cal_XL_mineral",
                     f"=B{i}*C{i}*{W}/1000", "=" + f_mesh(f"B{i}", f"C{i}", g), ml["mu_mz"], ml["P_kW"]])
        _name(wb, wm, f"mesh_HV_{g}", i, 8); _name(wb, wm, f"mesh_rC1_{g}", i, 9); _name(wb, wm, f"mesh_rho_{g}", i, 10)
    wm.cell(row=5, column=1, value="Pitch-point quantities as S04 step 8 forms them; ν in mm²/s as SPEC S18.2 writes it (L05-098 eq. 9 prints "
            "η_oil in mPa s: BACKLOG). Zero profile shift at the standard centre distance (α_wt = α_t).")

    # Churning (wheels at the reference speed)
    wch = wb.create_sheet("Churning")
    _row(wch, 1, ["n_in [rpm]", "=in_nref"]); define_name(wb, "ch_n", "Churning", "$B$1")
    n0 = point_header(wch, 3, 1, case)
    pt = write_point(wch, 4, 1, "1", "0", "ch_n", case)
    wch.cell(row=6, column=1, value="Changenet et al. as reproduced in L09-105 pp. 59–60 eqs. 34–43; 750 < γ < 1250 m²/s: CAL_S18_churn_transition "
             "(builder rule, BACKLOG). Windage: off below CAL_S18_windage (pitch-line speeds of the case < 30 m/s).")
    _row(wch, 8, ["module P_churn [kW]", sum(M.churning(w, 3000.0 / case["gears"][w["gear"]]["u"], case["oil"]["nu"], case["oil"]["rho"])["P_kW"]
                                             for w in case["wheels"])])
    wch._s18 = pt

    # Bearings, Seals (at the reference speed, gear 1 and gear 2 output speeds)
    wbr = wb.create_sheet("Bearings")
    _row(wbr, 1, ["bearing", "shaft", "gear", "n [rpm]", "M_rr [N mm]", "M_sl [N mm]", "M (S18.4) [N mm]", "P [kW]", "module P [kW]"])
    style_header(wbr, 1, 9)
    r = 1
    for g in case["gears"]:
        for j, bb in enumerate(case["bearings"], 1):
            r += 1
            N = "in_nref" if bb["shaft"] == "in" else f"in_nref/in_u_{g}"
            n_v = 3000.0 if bb["shaft"] == "in" else 3000.0 / case["gears"][g]["u"]
            _row(wbr, r, [bb["name"], bb["shaft"], g, f"={N}", f"=br_Grr_{j}*(in_nu*D{r})^0.6", f"=br_Gsl_{j}*br_mu_{j}",
                          f"=cal_phi_ish*cal_phi_rs*E{r}+F{r}", f"=D{r}*{W}*0.001*G{r}/1000",
                          M.bearing_friction_skf(bb["G_rr"], bb["G_sl"], bb["mu_sl"], case["oil"]["nu"], n_v)["P_kW"]])
    wbr.cell(row=r + 2, column=1, value="SKF four-term model (SPEC step 3; L04-030 eq. 14). G_rr, G_sl from the SKF catalogue formulas are user inputs: "
             "the constants R1…, S1… are not held (C07-022). φ_ish, φ_rs: builder CALIBRATE marks at 1.0. M_seal, M_drag of the bearing: 0 in the case.")
    wse = wb.create_sheet("Seals")
    _row(wse, 1, ["seal", "shaft", "gear", "d [mm]", "n [rpm]", "type factor", "P_seal (S18.5) [W]", "module P [W]"])
    style_header(wse, 1, 8)
    r = 1
    for g in case["gears"]:
        for j, s in enumerate(case["seals"], 1):
            r += 1
            N = "in_nref" if s["shaft"] == "in" else f"in_nref/in_u_{g}"
            n_v = 3000.0 if s["shaft"] == "in" else 3000.0 / case["gears"][g]["u"]
            _row(wse, r, [s["name"], s["shaft"], g, f"=sl_d_{j}", f"={N}", f"=sl_f_{j}", f"=cal_seal_coef*D{r}^2*E{r}*F{r}",
                          M.seal_loss(s["d"], n_v, s["kind"]) * 1000])
    wse.cell(row=r + 2, column=1, value="S18.5 with d² as the SPEC writes it; the held reproduction L04-030 eq. 10 prints d to the first power (BACKLOG).")

    # Elements_Pump (step 5 at one CVT-hybrid point)
    wep = wb.create_sheet("Elements_Pump")
    s5 = case["step5"]
    rows = [("P_in [kW]", s5["P_in"], "input (illustrative)", True), ("η_var (S16 map)", s5["eta_var"], "S16 (illustrative)", True),
            ("P_loss,var = P_in (1 − η_var) [kW]", "=B2*(1-B3)", "S16 step 5", False),
            ("p_clamp [bar]", s5["p_clamp"], "S16 v0.2.1 example (67.2 bar)", True), ("Q_CVT [L/min]", s5["Q_cvt"], "S16/S15 (illustrative)", True),
            ("η_pump = η_vol η_mech", "=imp_eta_pump", "S15 engine (Imports)", False),
            ("P_pump,var = p_clamp Q_CVT/(600 η_pump) [kW] (S18.6)", "=B5*B6/(600*B7)", "S18.6", False),
            ("P_el [kW]", s5["P_el"], "input (illustrative)", True), ("η_el (S17 map)", s5["eta_el"], "S17 engine not called in v0.1.0: illustrative input", True),
            ("P_loss,el = P_el (1 − η_el) [kW]", "=B9*(1-B10)", "round 8 §183", False),
            ("zero-speed reaction torque loss [kW]", "=IF(ISBLANK(cal_reaction_loss),\"\",cal_reaction_loss)", "CAL_S18_reaction_loss (empty)", False),
            ("Σ step 5 [kW] (reaction loss not summed)", "=B4+B8+B11", "S18 step 5", False)]
    _row(wep, 1, ["Quantity", "Value", "Source", "module value"]); style_header(wep, 1, 4)
    e5 = res["step5"]["elements"]
    mod = [None, None, e5["variator"], None, None, res["step5"]["import"]["outputs"]["eta_pump"], e5["pump_var"], None, None, e5["electrical"], None,
           res["step5"]["sum"]["total"]]
    for i, (lab, v, src, is_in) in enumerate(rows, 2):
        _row(wep, i, [lab, v, src, mod[i - 2]])
        if is_in:
            mark_input(wep.cell(row=i, column=2))
    wep.cell(row=15, column=1, value="Clutch drag (S12), pump at the line pressure (S15), converter (S13): none in the layshaft case; element_losses() "
             "sums them when given. Mode-change machine speed swing: S14 step 10.")
    wep.column_dimensions["A"].width = 52

    # NoLoad per gear
    wnl = wb.create_sheet("NoLoad")
    nl_rows = {}
    r = 1
    for g in case["gears"]:
        wnl.cell(row=r, column=1, value=f"gear {g}: T_in = 0")
        _row(wnl, r + 1, ["n_in [rpm]"])
        nc = point_header(wnl, r + 1, 2, case)
        _row(wnl, r + 1, ["T_0 [N m]", "module T_0 [N m]"], 2 + nc)
        nl_rows[g] = {}
        for i, n in enumerate(case["n_grid"]):
            rr = r + 2 + i
            wnl.cell(row=rr, column=1, value=n); mark_input(wnl.cell(row=rr, column=1))
            a = write_point(wnl, rr, 2, g, "0", f"A{rr}", case)
            wnl.cell(row=rr, column=a["next"], value=f"={a['total']}*1000/(A{rr}*{W})")
            wnl.cell(row=rr, column=a["next"] + 1, value=res["noload"][g][i]["T0_Nm"])
            nl_rows[g][n] = a
        r += len(case["n_grid"]) + 4

    # Map_<gear>
    for g in case["gears"]:
        wmp = wb.create_sheet(f"Map_{g}")
        wmp.cell(row=1, column=1, value=f"P_loss [kW], gear {g}: rows T_in [N m], columns n_in [rpm] (P_mesh + NoLoad sum)")
        wmp.cell(row=2, column=1, value="T \\ n")
        for j, n in enumerate(case["n_grid"], 2):
            wmp.cell(row=2, column=j, value=n)
        nT = len(case["T_grid"])
        r_eta = 2 + nT + 3
        wmp.cell(row=r_eta - 1, column=1, value="η = (P_in − P_loss)/P_in")
        wmp.cell(row=r_eta, column=1, value="T \\ n")
        for i, T in enumerate(case["T_grid"], 3):
            wmp.cell(row=i, column=1, value=T)
            wmp.cell(row=r_eta + i - 2, column=1, value=f"=A{i}")
            for j, n in enumerate(case["n_grid"], 2):
                cl = L(j)
                wmp.cell(row=r_eta, column=j, value=f"={cl}2")
                wmp.cell(row=i, column=j, value=f"={f_mesh(f'$A{i}', f'{cl}$2', g)}+NoLoad!{nl_rows[g][n]['total']}")
                wmp.cell(row=r_eta + i - 2, column=j, value=f"=IF($A{i}<=0,\"\",($A{i}*{cl}$2*{W}/1000-{cl}{i})/($A{i}*{cl}$2*{W}/1000))")
        ch = ScatterChart(); ch.title = f"Loss map, gear {g}"; ch.x_axis.title = "n_in [rpm]"; ch.y_axis.title = "P_loss [kW]"
        xs = Reference(wmp, min_col=2, max_col=1 + len(case["n_grid"]), min_row=2)
        for i in range(3, 3 + nT):
            s = Series(Reference(wmp, min_col=2, max_col=1 + len(case["n_grid"]), min_row=i), xs, title=f"T {case['T_grid'][i - 3]:g} N m")
            ch.series.append(s)
        wmp.add_chart(ch, f"A{r_eta + nT + 3}")

    # Cycle
    wcy = wb.create_sheet("Cycle")
    _row(wcy, 1, ["gear", "T_in [N m]", "n_in [rpm]", "t [s]"])
    nc = point_header(wcy, 1, 5, case)
    style_header(wcy, 1, 4 + nc)
    cols = {}
    for i, b in enumerate(case["bins"], 2):
        _row(wcy, i, [b["gear"], b["T"], b["n"], b["t_s"]])
        for c in range(1, 5):
            mark_input(wcy.cell(row=i, column=c))
        cols = write_point(wcy, i, 5, b["gear"], f"B{i}", f"C{i}", case)
    last = 1 + len(case["bins"])
    rS = last + 3
    _row(wcy, rS, ["source", "E [kJ]", "share", "module E [kJ]"])
    srcs = ["mesh", "churning", "bearings", "seals"]
    for k, s in enumerate(srcs, rS + 1):
        col = "".join(ch for ch in cols[s] if ch.isalpha())
        _row(wcy, k, [s, f"=SUMPRODUCT({col}2:{col}{last},$D$2:$D${last})", f"=B{k}/B{rS + 5}", res["cycle"]["by_source_kJ"][s]])
    tcol = "".join(ch for ch in cols["total"] if ch.isalpha())
    _row(wcy, rS + 5, ["E_cycle (Σ P_loss t)", f"=SUMPRODUCT({tcol}2:{tcol}{last},$D$2:$D${last})", f"=SUM(C{rS + 1}:C{rS + 4})", res["cycle"]["E_kJ"]])
    _row(wcy, rS + 6, ["Wh/km (EV)", f"=B{rS + 5}/3.6/in_dist", None, res["Wh_per_km"]])
    _row(wcy, rS + 7, ["ΔFC per 1 % Δη [% fuel] (ICE rule)", "=cal_fuel_sens", None, M.fuel_impact(1.0, 100.0)])
    define_name(wb, "cy_E", "Cycle", f"$B${rS + 5}")
    pie = PieChart(); pie.title = "Cycle loss by source"
    pie.add_data(Reference(wcy, min_col=2, min_row=rS + 1, max_row=rS + 4)); pie.set_categories(Reference(wcy, min_col=1, min_row=rS + 1, max_row=rS + 4))
    wcy.add_chart(pie, f"F{rS}")
    wcy._s18 = {"rS": rS}

    # Levers
    wl = wb.create_sheet("Levers")
    scen = [("baseline", {}), ("oil level −10 mm", {"h_d": "(-in_lever_dh)"}), ("oil level +10 mm", {"h_d": "in_lever_dh"}),
            ("viscosity grade (ν alt)", {"nu": "in_nu_alt"}), ("bearing type (G_rr factor)", {"grr_f": "in_lever_Grr"}),
            ("seals PTFE", {"seal_f": "cal_seal_PTFE"}), ("X_L synthetic FM", {"XL": "cal_XL_synthetic_FM"})]
    nb = len(case["bins"])
    _row(wl, 1, ["lever", "E_cycle [kJ]", "ΔE [%]", "module ΔE [%]"]); style_header(wl, 1, 4)
    r0 = len(scen) + 8
    mod_lv = {x["lever"]: x for x in res["levers"]}
    for si, (nm, kw) in enumerate(scen):
        rb = r0 + si * (nb + 3)
        wl.cell(row=rb, column=1, value=nm)
        _row(wl, rb + 1, ["gear", "T_in", "n_in", "t [s]"]); point_header(wl, rb + 1, 5, case)
        for i, b in enumerate(case["bins"]):
            rr = rb + 2 + i
            _row(wl, rr, [f"=Cycle!A{2 + i}", f"=Cycle!B{2 + i}", f"=Cycle!C{2 + i}", f"=Cycle!D{2 + i}"])
            a = write_point(wl, rr, 5, b["gear"], f"B{rr}", f"C{rr}", case, **kw)
        tc = "".join(ch for ch in a["total"] if ch.isalpha())
        _row(wl, 2 + si, [nm, f"=SUMPRODUCT({tc}{rb + 2}:{tc}{rb + 1 + nb},D{rb + 2}:D{rb + 1 + nb})", f"=(B{2 + si}/$B$2-1)*100", mod_lv[nm]["dE_pct"]])
    for k, nm in enumerate(("clutch gap +0.1 mm", "pump fixed → variable", "lock-up earlier"), 2 + len(scen)):
        _row(wl, k, [nm, None, None, "n/a: no such element in the case"])
    wl.column_dimensions["A"].width = 30

    # Benchmark
    wbm = wb.create_sheet("Benchmark")
    if entries is None and os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as f:
            entries = json.load(f)["runs"]
    entries = entries or []
    write_benchmark_rows(wbm, entries, label=lambda e: f"{e['benchmark']}: {e['application']}", first_row=2, header_row=1)
    summ = "; ".join(f"{e['benchmark']} {e['application'][:40]}: {e['status']}" for e in entries) or "not run"

    write_cover(ws, code="S18", title="Losses and efficiency map", version=M.VERSION,
                purpose="Power loss of the whole transmission as a map over input torque, speed and gear from physical sub-models (mesh, churning, "
                        "bearings, seals, elements and pump), the no-load torque, the cycle energy and the lever ranking.",
                inputs="Illustrative two-gear constant-mesh layshaft box (geometry from S03's engine, Imports tab); oil at 90 °C (S20 stand-in); "
                       "bearings with user G_rr, G_sl (SKF constants not held); three lip seals; step 5 at one CVT-hybrid point with η_pump from S15.",
                benchmark=summ, open_cals=[c.name for c in M.CALIBRATIONS.values()],
                equations=["S18.1", "S18.2", "S18.3", "S18.4", "S18.5", "S18.6"], module="s18_losses.py",
                spec=f"SPEC.md v{M.SPEC_VERSION} + RULINGS round 6 §153(b), round 7 §161(c), round 8 §183, Fable §216(c)")
    order = ["Cover", "Inputs", "Mesh", "Churning", "Bearings", "Seals", "Elements_Pump"] + [f"Map_{g}" for g in case["gears"]] + \
            ["NoLoad", "Cycle", "Levers", "Imports", "Benchmark", "Calibrations"]
    wb._sheets = [wb[n] for n in order]
    wb.save(path)
    return path


def save(entries=None, path=XLSX):
    return build(path, entries)


if __name__ == "__main__":
    print(build())
