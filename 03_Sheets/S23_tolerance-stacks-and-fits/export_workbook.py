"""S23 workbook export (the module writes the workbook). Live formulas on every calculation tab; inputs are named cells (in_*), calibration
defaults named cells (cal_*), imported results named cells (imp_*) on Imports.
Tabs (SPEC §10, compared as a set): Cover, Inputs, Fits, Stack_Carrier, Shims, Backlash, f_ma, Capability, ToleranceTable, Benchmark, Calibrations,
and Imports (allowed beyond the SPEC line). The Monte Carlo percentiles are simulation values (seeded); everything else is formulas."""
import datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s23_tolerances as M  # noqa: E402
from sheetkit import write_cover, style_header, mark_input, mark_calibrate, define_name, run_id  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402

XLSX = os.path.join(HERE, "S23_tolerance-stacks-and-fits.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S23.json")
IT_ROW = {5: 7, 6: 10, 7: 16, 8: 25, 9: 40}
LAST = {}          # rows of the Benchmark tab whose status is a live formula (row -> recorded status), set by build()


def _row(ws, r, vals, c0=1):
    for j, v in enumerate(vals):
        ws.cell(row=r, column=c0 + j, value=v)


def _name(wb, ws, name, r, c):
    define_name(wb, name, ws.title, f"${L(c)}${r}")


def dev_formula(kind, letter, grade, D, i, hi):
    """Excel text for (upper, lower) deviations of a hole ('hole') or shaft ('shaft') given cells D, i (tolerance unit), hi (range upper bound)."""
    ITg = f"{IT_ROW[grade]}*{i}"
    P = f"INDEX(tb_P,MATCH({hi},tb_hi,0))"
    J = f"INDEX(tb_J,MATCH({hi},tb_hi,0))"
    if kind == "shaft":
        ei = {"k": f"0.6*{D}^(1/3)", "m": f"6*{i}", "n": f"5*{D}^0.34", "p": P, "j": J}.get(letter)
        if letter == "h":
            return "=0", f"=-{ITg}"
        if letter == "js":
            return f"={ITg}/2", f"=-{ITg}/2"
        return f"=({ei})+{ITg}", f"={ei}"
    if letter == "H":
        return f"={ITg}", "=0"
    if letter == "JS":
        return f"={ITg}/2", f"=-{ITg}/2"
    if letter == "J":
        es = f"INDEX(tb_JH{grade},MATCH({hi},tb_hi,0))"
        return f"={es}", f"={es}-{ITg}"
    ei = {"K": f"0.6*{D}^(1/3)", "M": f"6*{i}", "N": f"5*{D}^0.34", "P": P}[letter]
    es = f"-({ei})+({IT_ROW[grade]}-{IT_ROW[grade - 1]})*{i}"
    return f"={es}", f"={es}-{ITg}"


def build(path=XLSX, entries=None, res=None):
    res = res or M.run()
    c = res["case"]
    today = datetime.date.today().isoformat()
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"

    # ---------------------------------------------------------------- Calibrations
    wc = wb.create_sheet("Calibrations")
    _row(wc, 1, ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder", "Cell name"]); style_header(wc, 1, 7)
    nm = {("CAL_S23_Cp_process", "grinding"): "cal_Cp_grind", ("CAL_S23_Cp_process", "machining"): "cal_Cp_mach", ("CAL_S23_Cp_process", "casting"): "cal_Cp_cast",
          ("CAL_S23_fit_reduction", "inner"): "cal_f_in", ("CAL_S23_fit_reduction", "outer"): "cal_f_out", ("CAL_S23_shim_step", None): "cal_step",
          ("CAL_S23_meas_error", None): "cal_meas", ("CAL_S23_bore_position", None): "cal_pos", ("CAL_S23_f_bearing", None): "cal_fbearing",
          ("CAL_S23_bearing_tol", "bore_d50"): None, ("CAL_S23_sn_allowance", "E_sns"): "cal_Esns", ("CAL_S23_sn_allowance", "E_sni"): "cal_Esni"}
    pc = {"grinding": "cap_grinding", "hard_turning": "cap_hard_turning", "bore_size": "cap_bore_size", "bore_position": "cap_bore_position", "as_cast": "cap_as_cast"}
    r = 1
    cap_rows = {}
    for cal in M.CALIBRATIONS.values():
        d = cal.default
        subs = list(d.items()) if isinstance(d, dict) else [(None, d)]
        for key, v in subs:
            r += 1
            name = nm.get((cal.name, key), "")
            if cal.name == "CAL_S23_bearing_tol":
                name = {"bore_d50": "cal_bore50", "od_D90": "cal_od90"}[key]
            _row(wc, r, [cal.name + (f".{key}" if key else ""), json.dumps(v) if isinstance(v, list) else v, cal.unit, cal.basis, cal.fills_with,
                         "yes" if cal.added_by_builder else "", name])
            mark_calibrate(wc.cell(row=r, column=2))
            if cal.name == "CAL_S23_process_capability":
                cap_rows[key] = r
                wc.cell(row=r, column=2, value=v[0]); wc.cell(row=r, column=8, value=v[1])
                _name(wb, wc, pc[key] + "_lo", r, 2); _name(wb, wc, pc[key] + "_hi", r, 8)
            elif cal.name == "CAL_S23_bearing_tol":
                wc.cell(row=r, column=2, value=v[0]); wc.cell(row=r, column=8, value=v[1])
                _name(wb, wc, name + "_up", r, 2); _name(wb, wc, name + "_lo", r, 8)
            elif name:
                _name(wb, wc, name, r, 2)
    wc.cell(row=1, column=8, value="Upper / second value"); style_header(wc, 1, 8)
    for col, w in zip("ABCDEFGH", (36, 14, 12, 70, 36, 8, 16, 14)):
        wc.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Imports
    wim = wb.create_sheet("Imports")
    _row(wim, 1, ["Value", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by", "Cell name"]); style_header(wim, 1, 9)
    r = 1
    g = res["case"]["geometry"]
    for lab, v, u, rec, n in (("centre distance a (S03 geometry())", g["a"], "mm", c["imports"]["S03"], "imp_a"),
                              ("α_t transverse pressure angle", g["alpha_t"], "rad", c["imports"]["S03"], "imp_at"),
                              ("α_wt working pressure angle", g["alpha_wt"], "rad", c["imports"]["S03"], "imp_awt"),
                              ("β_b base helix angle", g["beta_b"], "rad", c["imports"]["S03"], "imp_betab"),
                              ("housing wall temperature T_house (S19 coupled_point())", c["T_house"], "°C", c["imports"]["S19"], "imp_Thouse"),
                              ("internals (gear/shaft) temperature T_int (S19)", c["T_int"], "°C", c["imports"]["S19"], "imp_Tint")):
        r += 1
        _row(wim, r, [lab, v, u, rec["sheet"], rec["sheet_version"], run_id(rec), today, rec["called_by"], n]); _name(wb, wim, n, r, 2)
    wim.cell(row=r + 2, column=1, value="Engine calls inside this sheet's run: S03 geometry() (z 25/55, m_n 2, β 0), S19 coupled_point() (its illustrative base case). "
             "S07 has no bearing-tilt engine function: f_bearing is CAL_S23_f_bearing.")
    wim.column_dimensions["A"].width = 60

    # ---------------------------------------------------------------- Inputs
    wi = wb.create_sheet("Inputs")
    _row(wi, 1, ["Input", "Value", "Unit", "Source", "Cell name"]); style_header(wi, 1, 5)
    ri = [1]

    def inp(label, v, unit, src, n, formula=False):
        ri[0] += 1
        _row(wi, ri[0], [label, v, unit, src, n])
        if not formula:
            mark_input(wi.cell(row=ri[0], column=2))
        _name(wb, wi, n, ri[0], 2)
    inp("α_Al", M.ALPHA_AL, "1/K", "SPEC §4 symbol table", "in_alAl")
    inp("α_st", M.ALPHA_ST, "1/K", "SPEC §4 symbol table", "in_alSt")
    inp("α_n normal pressure angle", 20.0, "deg", "S03 (standard rack)", "in_an")
    inp("assembly temperature", M.T_REF, "°C", "ISO 286 reference", "in_Tref")
    inp("tooth-thickness allowance E_sns (upper), each gear", "=cal_Esns", "µm", "CAL_S23_sn_allowance", "in_Esns", True)
    inp("tooth-thickness allowance E_sni (lower), each gear", "=cal_Esni", "µm", "CAL_S23_sn_allowance", "in_Esni", True)
    inp("radial runout F_r, gear 1", c["backlash"]["Fr"][0], "µm", "ISO 1328 grade (illustrative)", "in_Fr1")
    inp("radial runout F_r, gear 2", c["backlash"]["Fr"][1], "µm", "ISO 1328 grade (illustrative)", "in_Fr2")
    inp("bore parallelism tolerance t_par", c["fma"]["t_par"], "µm over the span", "user (illustrative)", "in_tpar")
    inp("bore span L", c["fma"]["span"], "mm", "user (illustrative)", "in_span")
    inp("face width b", c["fma"]["b"], "mm", "S03 (illustrative)", "in_b")
    inp("f_Hβ gear 1", c["fma"]["f_Hb"][0], "µm", "SPEC §4: Q6 ≈ 7-9 at b 20-40 mm", "in_fHb1")
    inp("f_Hβ gear 2", c["fma"]["f_Hb"][1], "µm", "SPEC §4: Q6 ≈ 7-9 at b 20-40 mm", "in_fHb2")
    inp("target clearance band, lower", c["shim"]["c_lo"], "µm", "S07 (illustrative operating band)", "in_clo")
    inp("target clearance band, upper", c["shim"]["c_hi"], "µm", "S07 (illustrative operating band)", "in_chi")
    inp("spec example: a", 80.0, "mm", "SPEC step 4 example", "in_ex_a")
    inp("spec example: ΔT", c["backlash"]["dT_spec"], "K", "SPEC step 4 example", "in_ex_dT")
    for col, w in zip("ABCDE", (52, 14, 16, 46, 12)):
        wi.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Fits
    wf = wb.create_sheet("Fits")
    # size range and tabulated deviation tables at the right (columns P..T)
    tcol = 17
    _row(wf, 1, ["range over", "up to", "p ei", "j ei", "J6 ES", "J7 ES"], tcol); style_header(wf, 1, 6, tcol)
    for k, (lo, hi) in enumerate(M.RANGES, 2):
        _row(wf, k, [lo, hi, M._P_EI.get(hi), M._J_EI.get(hi), M._JH_ES[6].get(hi), M._JH_ES[7].get(hi)], tcol)
    nR = len(M.RANGES)
    for n_, cc in (("tb_lo", tcol), ("tb_hi", tcol + 1), ("tb_P", tcol + 2), ("tb_J", tcol + 3), ("tb_JH6", tcol + 4), ("tb_JH7", tcol + 5)):
        define_name(wb, n_, "Fits", f"${L(cc)}$2:${L(cc)}${nR + 1}")
    wf.cell(row=nR + 3, column=tcol, value="p, j, J columns: CAL_S23_iso286_tables (transcribed, unverified; BACKLOG). h, js, k, m, n, H, JS, K, M, N are formulae.")

    def size_cells(r, d_cell):
        _row(wf, r, [f"=INDEX(tb_lo,MATCH({d_cell}-1E-9,tb_lo,1))", f"=INDEX(tb_hi,MATCH({d_cell}-1E-9,tb_lo,1))"], 2)
        # B lo, C hi, D D=sqrt(max(lo,1) hi), E i
        wf.cell(row=r, column=4, value=f"=SQRT(MAX(B{r},1)*C{r})")
        wf.cell(row=r, column=5, value=f"=0.45*D{r}^(1/3)+0.001*D{r}")
    _row(wf, 1, ["d [mm]", "range over", "up to", "D [mm]", "i [µm]"]); style_header(wf, 1, 5)
    # (1) IT at three sizes
    wf.cell(row=2, column=1, value="IT grades (S23.1) at three sizes; d = 24, 40, 150 mm")
    _row(wf, 3, ["d [mm]", "range over", "up to", "D [mm]", "i [µm]", "IT5", "IT6", "IT7"]); style_header(wf, 3, 8)
    for k, d in enumerate((24.0, 40.0, 150.0)):
        r = 4 + k
        wf.cell(row=r, column=1, value=d); mark_input(wf.cell(row=r, column=1))
        size_cells(r, f"A{r}")
        _row(wf, r, [f"=7*E{r}", f"=10*E{r}", f"=16*E{r}"], 6)
    fr = {"IT": 4}
    # (2) H7/k5 at 50 mm
    wf.cell(row=8, column=1, value="H7/k5 at 50 mm (SPEC §7)")
    _row(wf, 9, ["d [mm]", "range over", "up to", "D [mm]", "i [µm]", "ES", "EI", "es", "ei", "c_min", "c_max"]); style_header(wf, 9, 11)
    wf.cell(row=10, column=1, value=50.0); mark_input(wf.cell(row=10, column=1))
    size_cells(10, "A10")
    ES, EI = dev_formula("hole", "H", 7, "D10", "E10", "C10")
    es, ei = dev_formula("shaft", "k", 5, "D10", "E10", "C10")
    _row(wf, 10, [ES, EI, es, ei, "=G10-H10", "=F10-I10"], 6)
    # (3) inner ring fits
    wf.cell(row=12, column=1, value="Inner ring on the shaft: bearing bore (CAL_S23_bearing_tol) against the shaft zone; interference = −clearance; ΔC = 0.8 × interference")
    _row(wf, 13, ["d [mm]", "range over", "up to", "D [mm]", "i [µm]", "shaft", "es", "ei", "c_min", "c_max", "interference max", "interference min", "ΔC max", "ΔC min"])
    style_header(wf, 13, 14)
    for k, f in enumerate(res["inner"]):
        r = 14 + k
        code = f["fit"].split("/")[1]
        wf.cell(row=r, column=1, value=50.0); mark_input(wf.cell(row=r, column=1))
        size_cells(r, f"A{r}")
        l_, g_ = M.parse_fit(code)
        es, ei = dev_formula("shaft", l_, g_, f"D{r}", f"E{r}", f"C{r}")
        _row(wf, r, [code, es, ei, f"=cal_bore50_lo-G{r}", f"=cal_bore50_up-H{r}", f"=MAX(0,-I{r})", f"=MAX(0,-J{r})", f"=cal_f_in*K{r}", f"=cal_f_in*L{r}"], 6)
    # (4) outer ring in the housing, three temperatures
    r0 = 20
    wf.cell(row=r0 - 1, column=1, value="Outer ring in the Al housing at three temperatures (SPEC §9): housing bore grows (α_Al − α_st) d ΔT relative to the ring; ΔC = 0.7 × interference")
    _row(wf, r0, ["d [mm]", "range over", "up to", "D [mm]", "i [µm]", "bore", "ES", "EI", "T [°C]", "shift [µm]", "c_min", "c_max", "interference max", "interference min", "ΔC max", "ΔC min"])
    style_header(wf, r0, 16)
    r = r0
    for f in res["outer"]:
        code = f["fit"].split("/")[0]
        l_, g_ = M.parse_fit(code)
        for t in f["temps"]:
            r += 1
            wf.cell(row=r, column=1, value=90.0); mark_input(wf.cell(row=r, column=1))
            size_cells(r, f"A{r}")
            ES, EI = dev_formula("hole", l_, g_, f"D{r}", f"E{r}", f"C{r}")
            wf.cell(row=r, column=9, value=t["T"]); mark_input(wf.cell(row=r, column=9))
            _row(wf, r, [code, ES, EI], 6)
            _row(wf, r, [f"=A{r}*1000*(in_alAl-in_alSt)*(I{r}-in_Tref)", f"=H{r}-cal_od90_up+J{r}", f"=G{r}-cal_od90_lo+J{r}", f"=MAX(0,-K{r})", f"=MAX(0,-L{r})",
                         f"=cal_f_out*M{r}", f"=cal_f_out*N{r}"], 10)
    wf._fit_rows = (r0 + 1, r)
    wf.cell(row=r + 2, column=1, value="Ring outside diameter deviations: CAL_S23_bearing_tol (upper 0, lower −15 µm). Ring and housing at the same temperature.")

    # ---------------------------------------------------------------- Stack_Carrier
    wst = wb.create_sheet("Stack_Carrier")
    _row(wst, 1, ["contributor", "nominal [µm]", "+tol", "−tol", "sign", "distribution", "C_p", "tol t_i = (+ + −)/2", "lower limit contribution", "upper limit contribution"])
    style_header(wst, 1, 10)
    obj = res["stack"]["obj"]
    n_ = len(obj.c)
    for k, x in enumerate(obj.c, 2):
        _row(wst, k, [x["name"], x["nom"], x["plus"], x["minus"], x["sign"], x["dist"], x["Cp"], f"=(C{k}+D{k})/2",
                      f"=MIN(E{k}*(B{k}-D{k}),E{k}*(B{k}+C{k}))", f"=MAX(E{k}*(B{k}-D{k}),E{k}*(B{k}+C{k}))"])
        for cc in range(2, 8):
            mark_input(wst.cell(row=k, column=cc))
    last = 1 + n_
    r = last + 2
    rows = [("nominal A = Σ s_i nom_i [µm]", f"=SUMPRODUCT(E2:E{last},B2:B{last})", "st_nom"),
            ("worst case lower [µm]", f"=SUM(I2:I{last})", "st_wc_lo"), ("worst case upper [µm]", f"=SUM(J2:J{last})", "st_wc_hi"),
            ("RSS centre [µm]", f"=SUMPRODUCT(E2:E{last},B2:B{last}+(C2:C{last}-D2:D{last})/2)", "st_rss_mid"),
            ("RSS half-width √Σ t_i² [µm]", f"=SQRT(SUMSQ(H2:H{last}))", "st_rss_half"),
            ("WC half-width (upper − lower)/2 [µm]", "=(st_wc_hi-st_wc_lo)/2", "st_wc_half"),
            ("WC ≥ RSS", "=IF(st_wc_half>=st_rss_half,1,0)", "st_order")]
    for k, (lab, f, n) in enumerate(rows):
        _row(wst, r + k, [lab, f]); _name(wb, wst, n, r + k, 2)
    mc, mcs = res["stack"]["mc"], res["stack"]["mc_shift"]
    r2 = r + len(rows) + 1
    wst.cell(row=r2, column=1, value="Monte Carlo (simulation values; 10,000 samples, seeded; normal σ = t/(3 C_p), uniform as flagged; value cells, not formulas)")
    _row(wst, r2 + 1, ["", "P1 [µm]", "P99 [µm]", "mean", "sd"]); style_header(wst, r2 + 1, 5)
    _row(wst, r2 + 2, ["centred", mc["P1"], mc["P99"], mc["mean"], mc["sd"]])
    _row(wst, r2 + 3, ["long-term +1.5σ shift on normal contributors", mcs["P1"], mcs["P99"], mcs["mean"], mcs["sd"]])
    _name(wb, wst, "st_p1", r2 + 2, 2); _name(wb, wst, "st_p99", r2 + 2, 3)
    wst.cell(row=r2 + 5, column=1, value="Ordering WC ≥ RSS ≥ (P99 − P1)/2 holds for symmetric normal contributors; with uniform contributors the MC half-range can exceed the RSS value.")
    wst.column_dimensions["A"].width = 62

    # ---------------------------------------------------------------- Shims
    wsh = wb.create_sheet("Shims")
    sh, shs = res["shim"], res["shim_stat"]
    _row(wsh, 1, ["Quantity", "Worst case", "Statistical (MC P1/P99)", "unit"]); style_header(wsh, 1, 4)
    rows = [("A lower (loop without the shim)", "=st_wc_lo", "=st_p1", "µm"), ("A upper", "=st_wc_hi", "=st_p99", "µm"),
            ("target clearance mid", "=(in_clo+in_chi)/2", "=(in_clo+in_chi)/2", "µm"),
            ("shim lower = A_lo − c_mid", "=B2-B4", "=C2-C4", "µm"), ("shim upper = A_hi − c_mid", "=B3-B4", "=C3-C4", "µm"),
            ("shim range", "=B6-B5", "=C6-C5", "µm"), ("step", "=cal_step*1000", "=cal_step*1000", "µm"),
            ("classes = range/step rounded up", "=ROUNDUP(B7/B8-1E-12,0)", "=ROUNDUP(C7/C8-1E-12,0)", "–"),
            ("residual scatter ± (step/2 + measurement error)", "=B8/2+cal_meas", "=C8/2+cal_meas", "µm"),
            ("feasible: 2 × residual ≤ target band", "=IF(2*B10<=in_chi-in_clo+0.000000001,1,0)", "=IF(2*C10<=in_chi-in_clo+0.000000001,1,0)", "1 = yes")]
    for k, row in enumerate(rows, 2):
        _row(wsh, k, list(row))
    define_name(wb, "sh_classes_wc", "Shims", "$B$9"); define_name(wb, "sh_classes_mc", "Shims", "$C$9")
    wsh.cell(row=13, column=1, value="Selection rule: measure A with the master shim, pick the class nearest A − c_mid. Statistical column: MC percentiles (value cells) feed the same formulas.")
    wsh.column_dimensions["A"].width = 52

    # ---------------------------------------------------------------- Backlash
    wbk = wb.create_sheet("Backlash")
    _row(wbk, 1, ["Quantity", "Value", "Unit", "Note"]); style_header(wbk, 1, 4)
    jn = "SIN(RADIANS(bk_awt))*COS(RADIANS(bk_betab))/COS(RADIANS(bk_an))"
    tw = "COS(RADIANS(bk_an))/(COS(RADIANS(bk_awt))*COS(RADIANS(bk_betab)))"
    rows = [("centre distance a (S03)", "=imp_a", "mm", "Imports", "bk_a"), ("α_wt", "=DEGREES(imp_awt)", "deg", "Imports", "bk_awt"),
            ("α_t", "=DEGREES(imp_at)", "deg", "Imports", "bk_at"), ("α_n", "=in_an", "deg", "", "bk_an"),
            ("β_b base helix angle", "=DEGREES(imp_betab)", "deg", "Imports", "bk_betab"),
            ("Δa_tol RSS of both bore positions", "=SQRT(2*cal_pos^2)", "µm", "SPEC step 4", "bk_rss"), ("Δa_tol worst case", "=2*cal_pos", "µm", "", "bk_wc"),
            ("ΔT housing = T_house − 20", "=imp_Thouse-in_Tref", "K", "S19 (Imports)", "bk_dTh"), ("ΔT gears = T_int − 20", "=imp_Tint-in_Tref", "K", "S19 (Imports)", "bk_dTg"),
            ("Δa_th = (α_Al ΔT_h − α_st ΔT_g) a", "=(in_alAl*bk_dTh-in_alSt*bk_dTg)*bk_a*1000", "µm", "SPEC step 4, general form", "bk_dath"),
            ("runout term ± (F_r1 + F_r2) on j_n", "=in_Fr1+in_Fr2", "µm", "S23.3; fable-4 §279", "bk_run"),
            ("j_n min cold = Σ|E_sns| + 2 (−Δa_tol) sin α_wt cos β_b/cos α_n − (F_r1 + F_r2)", "=2*ABS(in_Esns)+2*(-bk_wc)*" + jn + "-bk_run", "µm", "S23.3", "bk_jnmin_c"),
            ("j_n max cold = Σ|E_sni| + 2 Δa_tol sin α_wt cos β_b/cos α_n + (F_r1 + F_r2)", "=2*ABS(in_Esni)+2*bk_wc*" + jn + "+bk_run", "µm", "S23.3", "bk_jnmax_c"),
            ("j_n min hot (Δa − Δa_tol + Δa_th)", "=2*ABS(in_Esns)+2*(-bk_wc+bk_dath)*" + jn + "-bk_run", "µm", "S23.3 + Δa_th", "bk_jnmin_h"),
            ("j_n max hot", "=2*ABS(in_Esni)+2*(bk_wc+bk_dath)*" + jn + "+bk_run", "µm", "S23.3 + Δa_th", "bk_jnmax_h"),
            ("j_bn min cold = j_n cos α_n", "=bk_jnmin_c*COS(RADIANS(bk_an))", "µm", "S23.3 (= S03.9 form)", "bk_jbnmin_c"),
            ("j_bn max cold", "=bk_jnmax_c*COS(RADIANS(bk_an))", "µm", "S23.3", "bk_jbnmax_c"),
            ("j_bn min hot", "=bk_jnmin_h*COS(RADIANS(bk_an))", "µm", "S23.3", "bk_jbnmin_h"),
            ("j_bn max hot", "=bk_jnmax_h*COS(RADIANS(bk_an))", "µm", "S23.3", "bk_jbnmax_h"),
            ("j_t,w min cold = j_bn/(cos α_wt cos β_b)", "=bk_jnmin_c*" + tw, "µm", "step 4; L07-014 p. 392 (round 12 §289)", "bk_jtwmin_c"),
            ("j_t,w max cold", "=bk_jnmax_c*" + tw, "µm", "step 4", "bk_jtwmax_c"),
            ("j_t,w min hot", "=bk_jnmin_h*" + tw, "µm", "step 4", "bk_jtwmin_h"),
            ("j_t,w max hot", "=bk_jnmax_h*" + tw, "µm", "step 4", "bk_jtwmax_h"),
            ("zero tolerances: j_n from the allowances only = Σ|E_sn|", "=ABS(in_Esns)+ABS(in_Esns)", "µm", "SPEC §8 (no division by cos α_n)", "bk_zero"),
            ("SPEC example: Δa_th = (α_Al − α_st) a ΔT at 80 mm, 100 K", "=(in_alAl-in_alSt)*in_ex_a*1000*in_ex_dT", "µm", "SPEC step 4 (88 µm)", "bk_ex_da"),
            ("SPEC example: j_t = 2 Δa_th tan 20° (the centre-distance term of j_t,w)", "=2*bk_ex_da*TAN(RADIANS(20))", "µm", "SPEC step 4 (≈ 64 µm); §4 j_t row", "bk_ex_j")]
    for k, (lab, f, u, note, n) in enumerate(rows, 2):
        _row(wbk, k, [lab, f, u, note]); _name(wb, wbk, n, k, 2)
    wbk.column_dimensions["A"].width = 60

    # ---------------------------------------------------------------- f_ma
    wfm = wb.create_sheet("f_ma")
    _row(wfm, 1, ["Term", "µm over b", "Note"]); style_header(wfm, 1, 3)
    rows = [("bore parallelism over the face width: t_par b/L", "=in_tpar*in_b/in_span", "", "fm_par"), ("f_Hβ gear 1", "=in_fHb1", "ISO 1328", "fm_h1"),
            ("f_Hβ gear 2", "=in_fHb2", "ISO 1328", "fm_h2"), ("f_bearing", "=cal_fbearing", "CAL_S23_f_bearing (round 6 §128(b))", "fm_br"),
            ("f_ma,rss = √Σ t_i²", "=SQRT(SUMSQ(B2:B5))", "S23.2; S05 rating, S04 f_ma,rss", "fm_rss"), ("f_ma,wc = Σ |t_i|", "=SUMPRODUCT(ABS(B2:B5))", "S23.2; S05 edge check, S04 static", "fm_wc")]
    for k, (lab, f, note, n) in enumerate(rows, 2):
        _row(wfm, k, [lab, f, note]); _name(wb, wfm, n, k, 2)
    wfm.column_dimensions["A"].width = 56

    # ---------------------------------------------------------------- Capability
    wcp = wb.create_sheet("Capability")
    _row(wcp, 1, ["Feature", "required ± tol [µm]", "process", "band low", "band high", "flag"]); style_header(wcp, 1, 6)
    tolf = {"bore-to-bore length (carrier loop)": "=Stack_Carrier!C2", "face position": "=Stack_Carrier!C3", "carrier width": "=Stack_Carrier!C5",
            "bearing seat size 90 H7/J6": "=(Fits!G21-Fits!H21)/2", "centre distance": "=bk_wc/2", "carrier loop total (±)": "=st_wc_hi-st_nom"}
    for k, f in enumerate(res["capability"], 2):
        _row(wcp, k, [f["name"], tolf[f["name"]], f["process"], f"={pc[f['process']]}_lo", f"={pc[f['process']]}_hi",
                      f"=IF(B{k}<D{k},\"tighter\",IF(B{k}<E{k},\"marginal\",\"ok\"))"])
    wcp.cell(row=len(res["capability"]) + 3, column=1, value="Flag: tighter than the process band (shim, selective assembly, process or design change, S26 cost); marginal inside the band; ok above it. "
             "Bands are the SPEC step 6 text (S24 not built).")
    wcp.column_dimensions["A"].width = 46

    # ---------------------------------------------------------------- ToleranceTable
    wtt = wb.create_sheet("ToleranceTable")
    _row(wtt, 1, ["Feature", "nominal [mm]", "grade", "upper deviation [µm]", "lower deviation [µm]", "loop"]); style_header(wtt, 1, 6)
    refs = {"bearing seat (inner ring) 50 mm": ("=Fits!G14", "=Fits!H14", None), "bearing seat (outer ring) 90 mm": ("=Fits!G21", "=Fits!H21", None),
            "housing bore-to-bore length": ("=Stack_Carrier!C2", "=-Stack_Carrier!D2", None), "carrier width": ("=Stack_Carrier!C5", "=-Stack_Carrier!D5", None),
            "centre distance": ("=bk_wc", "=-bk_wc", None)}
    for k, t in enumerate(res["table"], 2):
        up, lo, _ = refs[t["feature"]]
        _row(wtt, k, [t["feature"], t["nominal_mm"], t["grade"], up, lo, t["loop"]])
    wtt.column_dimensions["A"].width = 40

    # ---------------------------------------------------------------- Benchmark
    wbm = wb.create_sheet("Benchmark")
    if entries is None and os.path.exists(RESULTS):
        with open(RESULTS, encoding="utf-8") as f:
            entries = json.load(f)["runs"]
    entries = entries or []
    _row(wbm, 1, ["benchmark / application", "check", "ours", "public", "deviation", "tolerance", "status", "note", "tol / lo", "hi"]); style_header(wbm, 1, 10)
    rr = 1
    live = {}
    for e in entries:
        for ck in e["checks"]:
            rr += 1
            o = ck["ours"]
            _row(wbm, rr, [f"{e['benchmark']}: {e['application']}", ck["name"], o if not isinstance(o, bool) else str(o),
                           ck["public"], ck["deviation"], ck["tolerance"], ck["status"], ck["note"]])
            # comparison cells live where the check has a closed form (Fable-2 §236(e)); the module record supplies 'ours' as a value
            tol = ck["tolerance"]
            num = isinstance(o, (int, float)) and not isinstance(o, bool)
            if ck["status"] in ("PASS", "FAIL") and num and isinstance(tol, str) and tol.startswith("±") and ck["public"] not in (None, 0):
                t = float(tol[1:].replace("%", "").strip()) / 100.0
                wbm.cell(row=rr, column=9, value=t)
                wbm.cell(row=rr, column=5, value=f"=C{rr}/D{rr}-1")
                wbm.cell(row=rr, column=7, value=f'=IF(ABS(E{rr})<=I{rr}+1E-15,"PASS","FAIL")')
                live[rr] = ck["status"]
            elif ck["status"] in ("PASS", "FAIL") and num and isinstance(tol, str) and tol.startswith("["):
                lo, hi = (float(x) for x in tol.strip("[]").split(","))
                wbm.cell(row=rr, column=9, value=lo); wbm.cell(row=rr, column=10, value=hi)
                wbm.cell(row=rr, column=7, value=f'=IF(AND(C{rr}>=I{rr},C{rr}<=J{rr}),"PASS","FAIL")')
                live[rr] = ck["status"]
    LAST["bench_live"] = live
    summ = "; ".join(f"{e['benchmark']} {e['application'][:40]}: {e['status']}" for e in entries) or "not run"

    write_cover(ws, code="S23", title="Tolerance stacks and fits", version=M.VERSION,
                purpose="ISO 286 fits with the three-temperature check, axial stacks (worst case, RSS, Monte Carlo), shim plan, backlash stack, "
                        "manufacturing misalignment f_ma (rss and wc), capability flags and the tolerance table.",
                inputs="Illustrative a = 80 mm pair (S03 engine), 50 mm shaft and 90 mm housing bearing seats, a taper-pair carrier loop; housing and gear temperatures "
                       "from S19's engine (Imports tab).",
                benchmark=summ, open_cals=[x.name for x in M.CALIBRATIONS.values()], equations=["S23.1", "S23.2", "S23.3"], module="s23_tolerances.py",
                spec=f"SPEC.md v{M.SPEC_VERSION} + RULINGS round 5 §95, round 6 §128, round 9 §194(c), fable-4 §279, round 12 §289")
    order = ["Cover", "Inputs", "Fits", "Stack_Carrier", "Shims", "Backlash", "f_ma", "Capability", "ToleranceTable", "Imports", "Benchmark", "Calibrations"]
    wb._sheets = [wb[n] for n in order]
    wb.save(path)
    return path


def save(entries=None, path=XLSX, res=None):
    return build(path, entries, res)


if __name__ == "__main__":
    print(build())
