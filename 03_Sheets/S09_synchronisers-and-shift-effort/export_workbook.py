"""Writes S09_synchronisers-and-shift-effort.xlsx from the module: live formulas for S09.1–S09.6, step 6, the blocking
sweep, the preselection case and the shift-effort profile (S09.6, ShiftEffort tab, with a chart)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s09_synchronisers as M  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S09_synchronisers-and-shift-effort.xlsx")
PRESEL = {"i_odd": 3.462, "i_even": 2.050, "n_e": 6000.0, "J_shaft": 0.030, "J_gear": 0.002, "t": 0.3,
          "n_idle_A": 500.0, "T_cl_in": 5.0, "d_c": 70.0, "alpha": 6.5, "F_s": 1000.0, "mu_c": 0.09}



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


def build(entries=None):
    c = M.guide_case()
    R = M.run(c)
    wb = Workbook()
    ws = wb.active; ws.title = "Cover"
    write_cover(ws, code="S09", title="Synchronisers and shift effort", version=M.VERSION,
                purpose="Cone torque, blocking safety (lowest μ_c and μ_z), synchronisation time and energy up/down hot/cold (e, q against CAL_S09_e_perm, q_perm), "
                        "lining loads e, q, p_c,i, v_s, PV, required sleeve force, DCT preselection case, knob-force profile, kinematic and durability inputs.",
                inputs="Synchroniser guide §8 case (2nd-gear single cone, EK73 geometry); DCT preselection case of Book RevB ch 15; illustrative linkage",
                benchmark="Guide worked example (§7(a)): PASS incl. v_s 4.11 m/s at d_c + b sin α; §7(c) blocking formula PASS and design FAIL at μ_z,min as expected; B2: NOT_RUN",
                open_cals=[k.name for k in M.list_calibrations()], equations=["S09.1", "S09.2", "S09.3", "S09.4", "S09.5", "S09.6"],
                module="s09_synchronisers.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS_2026-11-02_round5 §96, §113(d); round6 §123, §137(g), §149")
    wi = wb.create_sheet("Inputs")
    pp = M.cal("CAL_S09_p_perm")["brass"]
    rows = [("i_1", c["i"][1], "–", "guide §8 (assumed)", "i"), ("i_2", c["i"][2], "–", "", "i"), ("i_3", c["i"][3], "–", "", "i"),
            ("n_s", c["n_shift_rpm"], "rpm", "shift speed in 1st", "i"), ("J_in", c["J_in"], "kg·m²", "input side at the input shaft", "i"),
            ("t_tgt", c["t_target"], "s", "target synchronisation time", "i"), ("d_c", c["d_c"], "mm", "cone mean diameter (EK73)", "i"),
            ("b_w", c["b"], "mm", "cone width (EK73)", "i"), ("alpha_c", c["alpha"], "°", "cone half-angle", "i"),
            ("mu_c", c["mu_c"], "–", "design cone μ (guide)", "i"), ("mu_c_min", c["mu_c_min"], "–", "worst-case cone μ (guide)", "i"),
            ("mu_z", c["mu_z"], "–", "nominal chamfer μ (guide)", "i"), ("mu_z_min", c["mu_z_min"], "–", "worst-case chamfer μ (guide)", "i"),
            ("d_z", c["d_z"], "mm", "chamfer pitch diameter", "i"), ("beta_ch", c["beta"], "°", "chamfer roof angle (included)", "i"),
            ("T_drag_in", c["T_drag_in"], "Nm", "drag at the input shaft, hot (CAL_S09_T_drag 1 Nm)", "c"),
            ("cold_f", M.cal("CAL_S09_T_drag")["cold_factor"], "–", "cold drag factor (CAL_S09_T_drag)", "c"),
            ("p_perm", pp["p"], "N/mm²", "CAL_S09_p_perm brass", "c"), ("v_perm", pp["v"], "m/s", "CAL_S09_p_perm brass", "c"),
            ("PV_perm", pp["PV"], "N/(mm·s)", "CAL_S09_p_perm brass", "c"), ("eta_link", M.cal("CAL_S09_eta_link"), "–", "CAL_S09_eta_link", "c"),
            ("F_fric", M.cal("CAL_S09_F_fric"), "N", "CAL_S09_F_fric", "c"), ("Sb_min", M.cal("CAL_S09_Sb_min")["brass"], "–", "CAL_S09_Sb_min brass (step 4 rule)", "c"),
            ("e_perm", M.cal("CAL_S09_e_perm")["brass"], "J/mm²", "CAL_S09_e_perm brass", "c"), ("q_perm", M.cal("CAL_S09_q_perm")["brass"], "W/mm²", "CAL_S09_q_perm brass", "c"),
            ("F_int", M.EFFORT_CASE["F_interlock"], "N", "detent: interlock/self-locking resistance at the sleeve, constant (L06-098)", "i"),
            ("i_lev", M.EFFORT_CASE["i_lev"], "–", "lever ratio knob/sleeve (held 5.47, L06-098 p. 9; typical 5–12)", "i")]
    for j, h in enumerate(["Name", "Value", "Unit", "Note"], 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 4)
    for r, (nm, v, u, n, k) in enumerate(rows, start=2):
        wi.cell(row=r, column=1, value=nm); cl = wi.cell(row=r, column=2, value=v); wi.cell(row=r, column=3, value=u); wi.cell(row=r, column=4, value=n)
        (mark_calibrate if k == "c" else mark_input)(cl)
        define_name(wb, nm, "Inputs", f"$B${r}")
    wi.column_dimensions["D"].width = 50

    # Inertia (S09.1)
    wn = wb.create_sheet("Inertia")
    for j, h in enumerate(["Part", "J_p kg·m²", "ω_p/ω_sleeve", "J_p (ω_p/ω_sleeve)²"], 1):
        wn.cell(row=1, column=j, value=h)
    style_header(wn, 1, 4)
    wn["A2"] = "input side (guide J_in)"; wn["B2"] = "=J_in"; wn["C2"] = "=i_2"; wn["D2"] = "=B2*C2^2"
    wn["A4"] = "J_red (S09.1)"; wn["D4"] = "=SUM(D2:D3)"
    define_name(wb, "J_red", "Inertia", "$D$4")
    wn["A5"] = "A_lining = π d_c b mm²"; wn["D5"] = "=PI()*d_c*b_w"; define_name(wb, "A_lin", "Inertia", "$D$5")

    # Gear_2 (S09.2–S09.5, step 6)
    wg = wb.create_sheet("Gear_2")
    cols = ["hot up 1→2", "hot down 3→2", "cold up 1→2", "cold down 3→2"]
    wg["A1"] = "Quantity"
    for j, h in enumerate(cols, 2):
        wg.cell(row=1, column=j, value=h)
    style_header(wg, 1, 5)
    lines = [("Δω at the gear rad/s (S09.2; down ends at n_s in 2nd)", ["=n_s*PI()/30/i_1*(i_1-i_2)/i_2", "=n_s*PI()/30/i_2*ABS(i_3-i_2)/i_2"] * 2),
             ("drag sign (+ helps)", [1, -1, 1, -1]),
             ("T_drag at the synchroniser Nm", ["=T_drag_in*i_2", "=T_drag_in*i_2", "=T_drag_in*i_2*cold_f", "=T_drag_in*i_2*cold_f"]),
             ("H = sign × T_drag", ["={c}3*{c}4"] * 4),
             ("F_s design (drag neglected, hot up) N", ["=2*SIN(RADIANS(alpha_c))*J_red*$B$2/t_tgt/(mu_c*d_c/1000)"] * 4),
             ("T_c (S09.3) Nm", ["=mu_c*{c}6*d_c/1000/(2*SIN(RADIANS(alpha_c)))"] * 4),
             ("T_z (S09.4) Nm", ["={c}6*d_z/2000*(COS(RADIANS(beta_ch/2))-mu_z*SIN(RADIANS(beta_ch/2)))/(SIN(RADIANS(beta_ch/2))+mu_z*COS(RADIANS(beta_ch/2)))"] * 4),
             ("S_b = T_c/T_z", ["={c}7/{c}8"] * 4),
             ("t_s s (S09.5)", ['=IF({c}7+{c}5>0,J_red*{c}2/({c}7+{c}5),"cannot synchronise")'] * 4),
             ("E J", ['=IF({c}7+{c}5>0,0.5*J_red*{c}2^2*{c}7/({c}7+{c}5),"")'] * 4),
             ("e J/mm²", ['=IF(ISNUMBER({c}11),{c}11/A_lin,"")'] * 4),
             ("q W/mm²", ['=IF(ISNUMBER({c}11),{c}11/(A_lin*{c}10),"")'] * 4),
             ("p_c N/mm²", ["={c}6/(SIN(RADIANS(alpha_c))*A_lin)"] * 4),
             ("v_s m/s (large end of the face, d_c + b sin α, S09.5)", ["={c}2*(d_c+b_w*SIN(RADIANS(alpha_c)))/2000"] * 4),
             ("PV N/(mm·s)", ["={c}14*{c}15*1000"] * 4),
             ("cone loading vs CAL_S09_p_perm", ['=IF(AND({c}14<=p_perm,{c}15<=v_perm,{c}16<=PV_perm),"PASS","FAIL")'] * 4),
             ("F_s,req for t_tgt (step 6) N", ["=2*SIN(RADIANS(alpha_c))*(J_red*{c}2/t_tgt-{c}5)/(mu_c*d_c/1000)"] * 4),
             ("e vs CAL_S09_e_perm", ['=IF(ISNUMBER({c}12),IF({c}12<=e_perm,"PASS","FAIL"),"")'] * 4),
             ("q vs CAL_S09_q_perm", ['=IF(ISNUMBER({c}13),IF({c}13<=q_perm,"PASS","FAIL"),"")'] * 4)]
    for r, (lab, fs) in enumerate(lines, start=2):
        wg.cell(row=r, column=1, value=lab)
        for j, f in enumerate(fs):
            cl = chr(ord("B") + j)
            v = f.format(c=cl) if isinstance(f, str) else f
            cell = wg.cell(row=r, column=2 + j, value=v)
            if not isinstance(f, str):
                mark_input(cell)
    wg.column_dimensions["A"].width = 38

    # Blocking sweep
    wb_ = wb.create_sheet("Blocking")
    for j, h in enumerate(["β °", "S_b nominal (μ_c, μ_z)", "S_b worst (μ_c,min, μ_z,min)", f"S_b CAL design (μ_c {M.cal('CAL_S09_mu_c')['brass']['min']}, μ_z {M.cal('CAL_S09_mu_z')['min']})", "design check"], 1):
        wb_.cell(row=1, column=j, value=h)
    style_header(wb_, 1, 5)
    Sb = lambda mc, mz, b: (f"=({mc}*d_c/SIN(RADIANS(alpha_c)))*(SIN(RADIANS({b}/2))+{mz}*COS(RADIANS({b}/2)))"   # noqa: E731
                            f"/(d_z*(COS(RADIANS({b}/2))-{mz}*SIN(RADIANS({b}/2))))")
    mcd, mzd = M.cal("CAL_S09_mu_c")["brass"]["min"], M.cal("CAL_S09_mu_z")["min"]
    for r, b in enumerate(range(90, 145, 5), start=2):
        mark_input(wb_.cell(row=r, column=1, value=b))
        wb_.cell(row=r, column=2, value=Sb("mu_c", "mu_z", f"A{r}"))
        wb_.cell(row=r, column=3, value=Sb("mu_c_min", "mu_z_min", f"A{r}"))
        wb_.cell(row=r, column=4, value=Sb(mcd, mzd, f"A{r}"))
        wb_.cell(row=r, column=5, value=f'=IF(D{r}>=Sb_min,"PASS","FAIL")')

    # Preselection (book RevB ch15 case)
    wp = wb.create_sheet("Preselection")
    P = PRESEL
    prow = [("i odd (1st)", P["i_odd"]), ("i even (2nd)", P["i_even"]), ("n_e rpm", P["n_e"]), ("J idle shaft+hub+plates kg·m²", P["J_shaft"]),
            ("J gear kg·m²", P["J_gear"]), ("t target s", P["t"]), ("idle start A rpm (Rev A)", P["n_idle_A"]),
            ("open-clutch drag at input Nm", P["T_cl_in"]), ("d_c mm", P["d_c"]), ("α °", P["alpha"]), ("F_s N", P["F_s"]), ("μ_c", P["mu_c"])]
    for r, (k, v) in enumerate(prow, start=1):
        wp.cell(row=r, column=1, value=k); mark_input(wp.cell(row=r, column=2, value=v))
    f = [("target speed at the even input rpm", "=B3/B1*B2"), ("J_red at the countershaft (S09.1)", "=B5+B2^2*B4"),
         ("case A: Δω_pre at the gear rad/s", "=(B13-B7)*PI()/30/B2"), ("case A: helping drag H Nm", "=0"),
         ("case A: T_c,req = J Δω/t − H", "=B14*B15/B6-B16"),
         ("case B (engine-speed start): Δω_pre rad/s", "=(B3-B13)*PI()/30/B2"), ("case B: H = −i T_d,cl (opposes)", "=-B2*B8"),
         ("case B: T_c,req", "=B14*B18/B6-B19"), ("single cone T_c at F_s (S09.3)", "=B12*B11*B9/1000/(2*SIN(RADIANS(B10)))")]
    for r, (k, v) in enumerate(f, start=13):
        wp.cell(row=r, column=1, value=k); wp.cell(row=r, column=2, value=v)
    wp["A23"] = "Default ω_idle without S12.5 drag data: 0.2 n_e (CAL_S09_idle_shaft_speed, Low)"; wp["B23"] = "=0.2*B3"
    wp.column_dimensions["A"].width = 44

    # ShiftEffort (S09.6): live formulas. The sleeve force per phase, the Gaussian detent and F_knob = (F_s + F_det)/(i_lev eta_link) + F_fric
    # are cell formulas; the sleeve-travel grid is accumulated x + dx as the module does. The illustrative linkage numbers are input cells.
    we = wb.create_sheet("ShiftEffort")
    ef, E = R["effort"], M.EFFORT_CASE
    we["A1"] = "S09.6 knob force vs travel, live formulas (lever 5.47 held; interlock 40 N held; strut illustrative; F_s,req the hot maximum of Gear_2 row 18)"
    P = E["phases"]
    srows = [("presync", "pre-synchronisation starts, sleeve mm", P["presync"]), ("sync", "synchronisation starts, sleeve mm", P["sync"]),
             ("unblock", "unblocking starts, sleeve mm", P["unblock"]), ("engage", "engagement starts, sleeve mm", P["engage"]),
             ("end", "end of travel, sleeve mm", P["end"]), ("Fstrut", "pre-synchro strut force at the sleeve, N (100–300 typical; illustrative input)", E["F_strut"]),
             ("Fbump", "second-bump force at the sleeve, N (0 when none)", E["F_bump"]), ("Fint", "detent interlock/self-locking resistance at the sleeve, N, constant (L06-098)", E["F_interlock"]),
             ("dxs", "step dx, mm", E["dx"])]
    for r, (nm, lab, v) in enumerate(srows, start=3):
        we.cell(row=r, column=1, value=lab); mark_input(we.cell(row=r, column=2, value=v))
        define_name(wb, "se_" + nm, "ShiftEffort", f"$B${r}")
    r_fs = 3 + len(srows)
    we.cell(row=r_fs, column=1, value="F_s,req N (hot maximum, Gear_2 row 18)"); we.cell(row=r_fs, column=2, value="=MAX(Gear_2!B18:C18)")
    define_name(wb, "se_Fsreq", "ShiftEffort", f"$B${r_fs}")
    n = len(ef["x_sleeve"])
    h0, d0 = r_fs + 7, r_fs + 8                      # header row and first data row of the table
    dl = d0 + n - 1
    res = [("peak knob force N", f"=MAX(D{d0}:D{dl})", "se_peak"),
           ("plateau knob force N (mean over the synchronisation phase)", f'=AVERAGEIFS(D{d0}:D{dl},A{d0}:A{dl},">="&se_sync,A{d0}:A{dl},"<"&se_unblock)', "se_plateau"),
           ("knob travel mm", f"=B{dl}", "se_knobtravel")]
    for k, (lab, f, nm) in enumerate(res, start=r_fs + 2):
        we.cell(row=k, column=1, value=lab); we.cell(row=k, column=2, value=f)
        define_name(wb, nm, "ShiftEffort", f"$B${k}")
    for j_, h in enumerate(["sleeve x mm", "knob x mm", "F_sleeve N (F_s + F_det)", "F_knob N"], 1):
        we.cell(row=h0, column=j_, value=h)
    style_header(we, h0, 4)
    for k in range(n):
        r = d0 + k
        if k == 0:
            we.cell(row=r, column=1, value=0.0); we.cell(row=r, column=2, value=0.0)
        else:
            we.cell(row=r, column=1, value=f"=A{r-1}+se_dxs")
            we.cell(row=r, column=2, value=f"=B{r-1}+i_lev*se_dxs")
        fs = f"IF(A{r}<se_presync-1E-9,0,IF(A{r}<se_sync-1E-9,se_Fstrut,IF(A{r}<se_unblock-1E-9,se_Fsreq,IF(A{r}<se_engage-1E-9,0,se_Fbump))))"
        we.cell(row=r, column=3, value=f"={fs}+se_Fint")
        we.cell(row=r, column=4, value=f"=C{r}/(i_lev*eta_link)+F_fric")
    we.column_dimensions["A"].width = 52
    ch = ScatterChart(); ch.title = "Knob force vs knob travel"; ch.x_axis.title = "mm"; ch.y_axis.title = "N"
    ch.series.append(Series(Reference(we, min_col=4, min_row=d0, max_row=dl), Reference(we, min_col=2, min_row=d0, max_row=dl), title="F_knob"))
    we.add_chart(ch, "F2")
    SE_ROWS = (d0, dl)

    # Durability (formulas)
    wd = wb.create_sheet("Durability")
    wd["A1"] = "Step 9 cumulative specific energy (illustrative counts; S02 supplies N_shift and preselections)"
    wd["A2"] = "N_shift 1→2"; mark_input(wd.cell(row=2, column=2, value=150000))
    wd["A3"] = "e per shift J/mm² (hot up)"; wd["B3"] = "=Gear_2!B12"
    wd["A4"] = "cumulative J/mm²"; wd["B4"] = "=B2*B3"
    wd["A5"] = "wear"; wd["B5"] = "NOT_RUN (CAL_S09_wear_rate unknown)"
    wd["A6"] = "radial wear reserve per mm of axial gap (gap tan α)"; wd["B6"] = "=TAN(RADIANS(alpha_c))"
    wd["A7"] = "axial travel per mm of radial reserve = 1/tan α (step 8, L06-092 p. 19)"; wd["B7"] = "=1/TAN(RADIANS(alpha_c))"
    wd["A8"] = "radial wear reserve (input, illustrative)"; mark_input(wd.cell(row=8, column=2, value=0.1))
    wd["A9"] = "axial travel it allows = radial reserve / tan α"; wd["B9"] = "=B8/TAN(RADIANS(alpha_c))"

    wbm = wb.create_sheet("Benchmark")
    wbm["A1"] = "Benchmark runs (04_Benchmarks/benchmarks.json, sheet S09)"
    if entries:
        write_benchmark_rows(wbm, entries)
    write_calibrations(wb.create_sheet("Calibrations"), M.CALIBRATIONS)
    wb.se_rows = SE_ROWS
    return wb, R


def save(path=OUT, entries=None):
    wb, R = build(entries)
    wb.save(path)
    return path, R


if __name__ == "__main__":
    print(save()[0])
