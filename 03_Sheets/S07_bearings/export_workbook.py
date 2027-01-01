"""S07 workbook export (the module writes the workbook). Tab list = SPEC v0.3.4 'Workbook:' line, per-item tabs instantiated:
Cover, Catalogue, Loads, Bearing_<pos> (one per position), TaperPairs, Summary, Benchmark, Calibrations.

Live formulas: per-position equivalent load, L_10h, nu_1, kappa, a_ISO (ball; roller in both readings), L_nm, S_0, n·d_m (Bearing_<pos>);
the taper-pair rule, the wave-spring case and the preload/clearance stack (TaperPairs); the per-position table, the spectrum mean load,
the a_ISO check against the digitised chart, the centrifugal ball load and the electrical screening (Summary).
Values: catalogue data (with source); Loads (reactions imported from S06 with source sheet, version, run id and date, SPEC_CONVENTIONS
'Built means', third cell category); chart points; the module's own numbers placed beside the formulas as the comparison column."""
import datetime as dt
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s07_bearings as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402

XLSX = os.path.join(HERE, "S07_bearings.xlsx")
CAT = M.load_catalogue(os.path.join(HERE, "catalogue.json"))
CAT_ROW = {k: i for i, k in enumerate(CAT, start=2)}          # Catalogue rows: header in row 1
NU_OP = 10.0
# positions instantiated for the benchmark case: key -> (part, label, source of the load)
POSITIONS = {"I": ("32907XU", "NTN ex. 4 bearing I (S06 reaction)", "S06"),
             "II": ("32908XU", "NTN ex. 4 bearing II (S06 reaction)", "S06"),
             "ex2": ("6208", "NTN ex. 2 deep-groove ball, combined load", "L07-054 ex. 2")}
OTHER_LOADS = {"ex2": (3200.0, 1800.0, 650.0)}
N_TAPER = 2000.0
ILLUSTRATIVE = {"U_cm": 100.0, "h_film_um": 0.5}                 # electrical screening inputs: illustrative, not sourced


def sheet_name(key):
    return f"Bearing_{key}"


def s06_import():
    """S06 -> S07: the NTN ex. 4 shaft solved by the S06 module (reaction split 5.98/4.18 kN). Returns (reactions, record), the record
    being the run-id record of RULINGS round 8 'Imported results' (c) for an engine called inside this sheet's run."""
    import dataclasses
    import importlib.util
    d = os.path.join(HERE, "..", "S06_shafts-and-splines")
    sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location("s06_benchmark_cases", os.path.join(d, "benchmark_cases.py"))
    bc = importlib.util.module_from_spec(spec)
    sys.modules["s06_benchmark_cases"] = bc
    spec.loader.exec_module(bc)
    import s06_shafts_splines as S6
    m, loads, _ = bc.ntn_ex4_model()
    rx = {b["bearing"]: b for b in S6.bearing_loads(m, S6.beam_solve(m, loads))}
    rec = {"sheet": "S06", "sheet_version": S6.VERSION, "called_by": "S07",
           "inputs": {"engine": "bearing_loads(beam_solve(model, loads))", "case": "ntn_ex4_model",
                      "model": dataclasses.asdict(m), "loads": [dataclasses.asdict(x) for x in loads]},
           "outputs": {k: {"F_r": rx[k]["F_r"]} for k in ("I", "II")}}
    return rx, rec


def s06_reactions():
    return s06_import()[0]


def _cals(wb, ws):
    write_calibrations(ws, M.CALIBRATIONS)
    for i, c in enumerate(M.CALIBRATIONS.values(), start=2):
        if c.default is None:
            ws.cell(row=i, column=2).value = None                 # visible empty cell (SPEC §6: no held default)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for c in M.CALIBRATIONS.values():
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            if v is None:
                continue
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm)
            ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2))
            define_name(wb, nm, ws.title, f"$B${r}")
            r += 1


AISO_BALL = ("0.1*(1-MAX(2.5671-IF({k}<0.4,2.2649/{k}^0.054381,1.9987/{k}^IF({k}<1,0.19087,0.071739)),0)^0.83*{x}^(1/3))^(-9.3)")
AISO_R_SPEC = ("0.1*(1-MAX(1.5859-IF({k}<0.4,1.3993/{k}^0.054381,1.2348/{k}^IF({k}<1,0.19087,0.071739)),0)^0.4*{x}^(1/3))^(-9.185)")
AISO_R_PRINT = ("0.1*(1-MAX(1.5859-IF({k}<0.4,1.3993/{k}^0.054381,1.2348/{k}^IF({k}<1,0.19087,0.071739)),0)*{x}^0.4)^(-9.185)")


def aiso_cell(kind_ref, k, x, form="spec"):
    kk = f"MIN(MAX({k},0.1),4)"
    xx = f"MIN({x},5)"
    roller = AISO_R_SPEC if form == "spec" else AISO_R_PRINT
    return f'=MIN(50,IF({kind_ref}="ball",{AISO_BALL.format(k=kk, x=xx)},{roller.format(k=kk, x=xx)}))'


def bearing_rows(key):
    """(row key, label, formula template with [row key] references, number format hint). Returns the ordered list."""
    part, label, src = POSITIONS[key]
    cr = CAT_ROW[part]
    lr = 2 + list(POSITIONS).index(key)
    tp_fa = {"I": "TaperPairs!$I$2", "II": "TaperPairs!$J$2"}.get(key)
    f0 = f"Catalogue!$L${cr}"
    xr, e_ball, y_ball = "Catalogue!$Q$3:$Q$11", "Catalogue!$R$3:$R$11", "Catalogue!$S$3:$S$11"
    lin = lambda col: (f"(INDEX({col},[idx])+([xf]-INDEX({xr},[idx]))*(INDEX({col},[idx]+1)-INDEX({col},[idx]))"
                       f"/(INDEX({xr},[idx]+1)-INDEX({xr},[idx])))")
    nd = M.ND_M_LIMITS
    return [
        ("part", "part", part, None),
        ("kind", "kind", f"=Catalogue!$B${cr}", None),
        ("Fr", "F_r [N]", f"=Loads!$C${lr}", None),
        ("Fa", "F_a [N]" + (" (taper rule, TaperPairs)" if tp_fa else ""), f"={tp_fa}" if tp_fa else f"=Loads!$D${lr}", None),
        ("n", "n [rpm]", f"=Loads!$E${lr}", None),
        ("nu_op", "nu_op [mm2/s]", f"=Loads!$F${lr}", None),
        ("eC", "e_C (CAL_S07_eC)", "=CAL_S07_eC_filtered_AT_DCT", None),
        ("a1", "a_1 (CAL_S07_a1)", "=CAL_S07_a1_general", None),
        ("C", "C [N]", f"=Catalogue!$F${cr}", None),
        ("C0", "C0 [N]", f"=Catalogue!$G${cr}", None),
        ("Cu", "Cu [N]", f"=Catalogue!$H${cr}", None),
        ("d_m", "d_m [mm]", f"=Catalogue!$E${cr}", None),
        ("n_lim", "n_lim [rpm]", f"=Catalogue!$M${cr}", None),
        ("ratio", "F_a/F_r", "=IF([Fr]>0,[Fa]/[Fr],0)", None),
        ("xf", "deep-groove f0 Fa/C0 (clamped to the table)", f'=IF([kind]="ball",MIN(MAX({f0}*[Fa]/[C0],Catalogue!$Q$3),Catalogue!$Q$11),0)', None),
        ("idx", "table index", f'=IF([kind]="ball",MIN(MATCH([xf],{xr},1),8),1)', None),
        ("e_ball", "e (deep-groove table, L07-054 B-27)", f'=IF([kind]="ball",IF([Fa]>0,{lin(e_ball)},0),0)', None),
        ("Y_ball", "Y (deep-groove table)", f'=IF([kind]="ball",IF([Fa]>0,{lin(y_ball)},0),0)', None),
        ("e_used", "e used", f'=IF([kind]="ball",[e_ball],IF([kind]="taper",Catalogue!$I${cr},0))', None),
        ("X", "X", '=IF([kind]="ball",IF(AND([Fa]>0,[ratio]>[e_used]),0.56,1),IF([kind]="taper",IF([ratio]>[e_used],0.4,1),1))', None),
        ("Yc", "Y used", f'=IF([X]=1,0,IF([kind]="ball",[Y_ball],Catalogue!$J${cr}))', None),
        ("P", "P = X F_r + Y F_a [N] (S07.1)", "=[X]*[Fr]+[Yc]*[Fa]", None),
        ("p", "life exponent p", '=IF([kind]="ball",3,10/3)', None),
        ("L10h", "L_10h [h] (S07.2)", "=1000000/(60*[n])*([C]/[P])^[p]", None),
        ("nu1", "nu_1 [mm2/s]", "=IF([n]<1000,45000*[n]^-0.83*[d_m]^-0.5,4500*[n]^-0.5*[d_m]^-0.5)", None),
        ("kappa", "kappa = nu_op/nu_1", "=[nu_op]/[nu1]", None),
        ("x", "e_C Cu/P", "=[eC]*[Cu]/[P]", None),
        ("aiso", "a_ISO, sheet's form (ball L05-048; roller L07-057 printed, ruling §116) (S07.3)", aiso_cell("[kind]", "[kappa]", "[x]", "printed"), None),
        ("aiso_sup", "a_ISO roller, superseded round-2 form", aiso_cell("[kind]", "[kappa]", "[x]", "spec"), None),
        ("aiso_claim", "a_ISO claimed (cap CAL_S07_aiso_claim_cap)", "=MIN([aiso],CAL_S07_aiso_claim_cap)", None),
        ("Lnmh", "L_nmh [h] = a_1 a_ISO,claimed L_10h", "=[a1]*[aiso_claim]*[L10h]", None),
        ("P0", "P_0 [N] (step 5)", f'=IF([kind]="ball",MAX(0.6*[Fr]+0.5*[Fa],[Fr]),IF([kind]="taper",MAX(0.5*[Fr]+Catalogue!$K${cr}*[Fa],[Fr]),[Fr]))', None),
        ("S0", "S_0 = C0/P_0", "=[C0]/[P0]", None),
        ("ndm", "n d_m [mm/min]", "=[n]*[d_m]", None),
        ("ndm_lim", "n d_m limit (held: L10-084 ball, L05-075 taper)", f'=IF([kind]="ball",{nd["ball_conventional"][0]},{nd["taper_conventional"][0]})', None),
        ("ndm_ok", "n d_m within the limit", "=[ndm]<=[ndm_lim]", None),
        ("m_L10h", "module: L_10h", None, None),
        ("m_aiso", "module: a_ISO", None, None),
        ("m_P", "module: P", None, None),
        ("m_Lnmh", "module: L_nmh", None, None),
    ]


def build_bearing_sheet(wb, key, loads):
    part, label, src = POSITIONS[key]
    ws = wb.create_sheet(sheet_name(key))
    rows = bearing_rows(key)
    where = {k: 3 + i for i, (k, *_r) in enumerate(rows)}
    ws["A1"] = f"{sheet_name(key)}: {label}"
    ws["A2"] = "single-point calculation: equivalent load, ISO 281 life, a_ISO, static safety, speed (SPEC steps 1-3, 5, 8)"
    b = CAT[part]
    Fr, Fa, n = loads[key]
    eq = M.equivalent_load(b, Fr, Fa)
    ln = M.l_nm(b, eq["P"], n, NU_OP / M.nu1(n, b.d_m), M.cal("CAL_S07_eC")["filtered_AT_DCT"])
    mod = {"m_L10h": M.l10h(b, eq["P"], n), "m_aiso": ln["a_ISO"], "m_P": eq["P"], "m_Lnmh": ln["Lnmh"]}
    for k, lab, f, _ in rows:
        r = where[k]
        ws.cell(row=r, column=1, value=lab)
        if k in mod:
            ws.cell(row=r, column=2, value=mod[k])
            continue
        if isinstance(f, str) and f.startswith("="):
            for kk, rr in where.items():
                f = f.replace(f"[{kk}]", f"$B${rr}")
        ws.cell(row=r, column=2, value=f)
    ws.column_dimensions["A"].width = 70
    ws.column_dimensions["B"].width = 16
    return ws, where


def build(path=XLSX, F_ws=None, electrical=None):
    electrical = electrical or ILLUSTRATIVE
    rx, rec = s06_import()
    today = dt.date.today().isoformat()
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"

    # Catalogue
    wcat = wb.create_sheet("Catalogue")
    hdr = ["Part", "kind", "d", "D", "d_m", "C [N]", "C0 [N]", "Cu [N]", "e", "Y", "Y0", "f0", "n_lim [rpm]", "source"]
    wcat.append(hdr)
    style_header(wcat, 1, len(hdr))
    for b in CAT.values():
        wcat.append([b.name, b.kind, b.d, b.D, b.d_m, b.C, b.C0, b.Cu, b.e, b.Y, b.Y0, b.f0, b.n_lim, b.source])
    wcat.column_dimensions["N"].width = 90
    wcat["Q1"], wcat["R1"], wcat["S1"] = "f0 Fa/C0r", "e", "Y (X = 0.56)"
    wcat["Q2"] = "deep-groove ball table, L07-054 B-27"
    for k, (a, e, y) in enumerate(M.DGBB_TABLE, start=3):
        wcat[f"Q{k}"], wcat[f"R{k}"], wcat[f"S{k}"] = a, e, y

    # Loads (imports from S06 are plain numbers with their provenance; the other rows are catalogue-example inputs)
    wl = wb.create_sheet("Loads")
    hdr = ["Position", "part", "F_r [N]", "F_a [N]", "n [rpm]", "nu_op [mm2/s]", "Source sheet", "Source version", "Run id", "Date", "Note"]
    wl.append(hdr)
    style_header(wl, 1, len(hdr))
    loads = {}
    for i, (key, (part, label, src)) in enumerate(POSITIONS.items(), start=2):
        if src == "S06":
            Fr, Fa, n = rx[key]["F_r"], None, N_TAPER
            wl.append([key, part, Fr, None, n, NU_OP, "S06", rec["sheet_version"], M.run_id(rec), today,
                       "F_r imported from S06 (NTN ex. 4 shaft); F_a from the taper-pair rule on TaperPairs; called by S07"])
            tp = M.taper_pair(CAT["32907XU"], CAT["32908XU"], rx["I"]["F_r"], rx["II"]["F_r"], 0.0)
            Fa = tp["F_aA"] if key == "I" else tp["F_aB"]
        else:
            Fr, Fa, n = OTHER_LOADS[key]
            wl.append([key, part, Fr, Fa, n, NU_OP, src, None, None, None, "catalogue example input (not an import)"])
        loads[key] = (Fr, Fa, n)
        for j in (3, 4, 5, 6):
            if wl.cell(row=i, column=j).value is not None:
                mark_input(wl.cell(row=i, column=j))
    r = len(POSITIONS) + 3
    wl.cell(row=r, column=1, value="Run id = <source sheet>-<h8> (RULINGS round 8, 'Imported results' (c)); record hashed (S06 engine called inside S07's run):")
    wl.cell(row=r + 1, column=1, value=json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")))
    wl.column_dimensions["K"].width = 80
    wl.column_dimensions["I"].width = 16

    # Bearing_<pos>
    WH = {}
    for key in POSITIONS:
        _ws, WH[key] = build_bearing_sheet(wb, key, loads)

    # TaperPairs: rule, wave-spring case, preload stack
    wt = wb.create_sheet("TaperPairs")
    wt.append(["Pair", "F_rA", "F_rB", "Y_A", "Y_B", "K_a (towards B)", "F_ind,A", "F_ind,B", "F_aA", "F_aB", "loaded", "F_aB module"])
    style_header(wt, 1, 12)
    tp = M.taper_pair(CAT["32907XU"], CAT["32908XU"], rx["I"]["F_r"], rx["II"]["F_r"], 0.0)
    wt.append(["NTN ex. 4 (S06 reactions)", "=Loads!C2", "=Loads!C3", f"=Catalogue!$J${CAT_ROW['32907XU']}", f"=Catalogue!$J${CAT_ROW['32908XU']}", 0.0])
    mark_input(wt["F2"])
    wt["G2"], wt["H2"] = "=B2/(2*D2)", "=C2/(2*E2)"
    wt["I2"], wt["J2"] = "=IF(G2+F2>=H2,G2,H2-F2)", "=IF(G2+F2>=H2,G2+F2,H2)"
    wt["K2"], wt["L2"] = '=IF(G2+F2>=H2,"B","A")', tp["F_aB"]
    wt["A4"] = "Wave-spring preload case (S07.4 variant, SPEC v0.3.4): F_ws is an input to the split F_A - F_B = F_ext; none is defaulted (L10-020 withholds its values)"
    wt["A5"], wt["B5"] = "F_ws [N] (input; blank = NOT_RUN)", F_ws
    mark_input(wt["B5"])
    wt["A6"], wt["B6"] = "F_ext [N]", "=F2"
    wt["A7"], wt["B7"] = "F_B = F_ws (spring on B, constant force; reading built as written, BACKLOG)", '=IF(ISBLANK(B5),"NOT_RUN: no wave-spring preload entered",B5)'
    wt["A8"], wt["B8"] = "F_A = F_ws + F_ext", '=IF(ISBLANK(B5),"NOT_RUN: no wave-spring preload entered",B5+B6)'
    wt["A9"], wt["B9"] = "status", '=IF(ISBLANK(B5),"NOT_RUN",IF(B8>=0,"OK","A_unloaded"))'
    wt["C7"] = M.wave_spring_split(0.0, F_ws)["F_B"] if F_ws is not None else "NOT_RUN: no wave-spring preload entered"
    wt["C8"] = M.wave_spring_split(0.0, F_ws)["F_A"] if F_ws is not None else "NOT_RUN: no wave-spring preload entered"
    wt["C6"] = "module"
    wt["A11"] = "Preload / clearance stack (S07.4): s_op = s_0 - Delta_fit - Delta_th"
    hdr = ["Pair", "s_0 [um]", "span [mm]", "dT housing-shaft [K]", "alpha_housing", "alpha_shaft", "interference inner [um]", "contact angle [deg]",
           "d_m [mm]", "dT inner-outer [K]", "arrangement", "Delta_fit [um]", "span growth [um]", "Delta_span [um]", "Delta_io [um]", "s_op cold", "s_op hot", "module hot"]
    for j, h in enumerate(hdr, 1):
        wt.cell(row=12, column=j, value=h)
    style_header(wt, 12, 18)
    pin = dict(s0_um=30.0, span_mm=150.0, dT_housing_shaft_K=80.0, interference_inner_um=15.0, contact_angle_deg=15.0, d_m=60.0, arrangement="X")
    ps = M.preload_stack(**pin)
    vals = ["illustrative cross-located taper pair, Al housing (SPEC step 6 thermal example)", pin["s0_um"], pin["span_mm"], pin["dT_housing_shaft_K"],
            23e-6, 12e-6, pin["interference_inner_um"], pin["contact_angle_deg"], pin["d_m"], "=CAL_S07_dT_bearing", "X"]
    for j, v in enumerate(vals, 1):
        wt.cell(row=13, column=j, value=v)
    wt["L13"] = "=2*CAL_S07_fit_reduction*G13/(2*TAN(RADIANS(H13)))"
    wt["M13"] = "=(E13-F13)*D13*C13*1000"
    wt["N13"] = '=IF(K13="X",-M13,M13)'
    wt["O13"] = "=2*F13*J13*I13*1000/(2*TAN(RADIANS(H13)))"
    wt["P13"] = "=B13-L13"
    wt["Q13"] = "=P13-N13-O13"
    wt["R13"] = ps["s_op_hot_um"]
    wt.column_dimensions["A"].width = 60

    # Summary
    wsu = wb.create_sheet("Summary")
    hdr = ["Position", "part", "P [N]", "L_10h [h]", "a_ISO", "L_nmh [h]", "S_0", "n d_m ok", "module L_10h", "module a_ISO"]
    wsu.append(["Per-position results (links to the Bearing_<pos> tabs)"])
    wsu.append(hdr)
    style_header(wsu, 2, len(hdr))
    for i, key in enumerate(POSITIONS, start=3):
        w, sn = WH[key], sheet_name(key)
        wsu.append([key, f"={sn}!B{w['part']}", f"={sn}!B{w['P']}", f"={sn}!B{w['L10h']}", f"={sn}!B{w['aiso']}", f"={sn}!B{w['Lnmh']}",
                    f"={sn}!B{w['S0']}", f"={sn}!B{w['ndm_ok']}", f"={sn}!B{w['m_L10h']}", f"={sn}!B{w['m_aiso']}"])
    r0 = 3 + len(POSITIONS) + 1
    e5 = B.NTN["ex5"]
    wsu.cell(row=r0, column=1, value="Spectrum equivalent, NTN ex. 5 (23932EMD1): P_m = [sum P^p n t / sum n t]^(1/p), p = 10/3 (S07.2)")
    for j, h in enumerate(["i", "t [%]", "F_r [N]", "F_a [N]", "n [rpm]", "P = 0.67 F_r + 5.81 F_a", "P^p n t", "n t"], 1):
        wsu.cell(row=r0 + 1, column=j, value=h)
    style_header(wsu, r0 + 1, 8)
    for i in range(5):
        r = r0 + 2 + i
        for j, v in enumerate([i + 1, e5["phi"][i], e5["Fr"][i], e5["Fa"][i], e5["n"][i], f"=0.67*C{r}+5.81*D{r}", f"=F{r}^(10/3)*E{r}*B{r}", f"=E{r}*B{r}"], 1):
            wsu.cell(row=r, column=j, value=v)
    a, z = r0 + 2, r0 + 6
    SP = r0 + 8
    wsu.cell(row=SP, column=1, value="P_m [N]"); wsu.cell(row=SP, column=2, value=f"=(SUM(G{a}:G{z})/SUM(H{a}:H{z}))^(3/10)")
    wsu.cell(row=SP + 1, column=1, value="printed (L07-054 ex. 5)"); wsu.cell(row=SP + 1, column=2, value=e5["printed"]["F_m"])
    wsu.cell(row=SP + 2, column=1, value="module")
    wsu.cell(row=SP + 2, column=2, value=M.spectrum_equivalent([0.67 * x + 5.81 * y for x, y in zip(e5["Fr"], e5["Fa"])], e5["n"], e5["phi"], 10 / 3)["P_m"])
    A0 = SP + 4
    ch = B.chart_points()["charts"]
    wsu.cell(row=A0, column=1, value="a_ISO check, kappa = 1: formula (live) vs NTN chart (L07-054 Figs. 3.3/3.4, digitised)")
    for j, h in enumerate(["eC Cu/P", "kind", "kappa", "a_ISO (sheet: L05-048 ball, L07-057 printed roller)", "roller round-2 form (superseded)", "chart",
                           "sheet / chart - 1", "superseded / chart - 1"], 1):
        wsu.cell(row=A0 + 1, column=j, value=h)
    style_header(wsu, A0 + 1, 8)
    r = A0 + 2
    AROWS = []
    for kind in ("ball", "roller"):
        pts = {"0.1": ch[kind]["a_ISO_chart"], **ch[kind]["kappa1_other_points"]}
        for x in sorted(pts, key=float):
            for j, v in enumerate([float(x), kind, 1.0], 1):
                wsu.cell(row=r, column=j, value=v)
            wsu[f"D{r}"] = aiso_cell(f"B{r}", f"C{r}", f"A{r}", "printed")
            wsu[f"E{r}"] = aiso_cell(f"B{r}", f"C{r}", f"A{r}", "spec") if kind == "roller" else None
            wsu[f"F{r}"] = pts[x]
            wsu[f"G{r}"] = f"=D{r}/F{r}-1"
            wsu[f"H{r}"] = f'=IF(B{r}="roller",E{r}/F{r}-1,"")'
            AROWS.append(r)
            r += 1
    C0 = r + 1
    kb = M.BALL_K_B["6207"][0]
    fc = M.centrifugal_ball_load(18100.0)
    wsu.cell(row=C0, column=1, value="Centrifugal ball load F_c = K_B n^2 (step 8; SPEC v0.3.4): K_B(6207) = 25.5e-8 N/rpm^2, 84 N at 18,100 rpm (L07-053 pp. 250-251)")
    for k, (lab, v) in enumerate([("K_B(6207) [N/rpm^2]", kb), ("n [rpm]", 18100.0), ("F_c [N]", f"=B{C0 + 1}*B{C0 + 2}^2"), ("printed [N]", 84.0), ("module F_c [N]", fc["F_c"])], start=1):
        wsu.cell(row=C0 + k, column=1, value=lab); wsu.cell(row=C0 + k, column=2, value=v)
    E0 = C0 + 7
    es = M.electrical_screening(electrical["U_cm"], electrical["h_film_um"])
    wsu.cell(row=E0, column=1, value="Electrical screening (step 11, S07.11): U_b = BVR U_cm; withstand 15 V/um x S20 film (L10-052 p. 9; L10-074 p. 3). U_cm and the film are illustrative inputs")
    lines = [("U_cm [V] (input, illustrative)", electrical["U_cm"]), ("S20 film h_film [um] (input, illustrative)", electrical["h_film_um"]),
             ("withstand [V/um]", M.FILM_WITHSTAND_V_PER_UM[0]), ("BVR min (CAL_S07_BVR)", "=CAL_S07_BVR_min"), ("BVR max (CAL_S07_BVR)", "=CAL_S07_BVR_max"),
             ("U_b at BVR min [V]", f"=B{E0 + 4}*B{E0 + 1}"), ("U_b at BVR max [V]", f"=B{E0 + 5}*B{E0 + 1}"), ("U withstand [V]", f"=B{E0 + 3}*B{E0 + 2}"),
             ("flag at BVR min", f"=B{E0 + 6}>B{E0 + 8}"), ("flag at BVR max", f"=B{E0 + 7}>B{E0 + 8}"), ("flag (either end)", f"=OR(B{E0 + 9},B{E0 + 10})"),
             ("damage criterion and mitigation choice", "recorded at G3 (open); insulating only the motor bearings moves the path to the reducer bearings (L10-029 p. 2)")]
    for k, (lab, v) in enumerate(lines, start=1):
        wsu.cell(row=E0 + k, column=1, value=lab); c = wsu.cell(row=E0 + k, column=2, value=v)
        if k in (1, 2):
            mark_input(c)
    wsu.column_dimensions["A"].width = 60
    for col in "BCDEFGHIJ":
        wsu.column_dimensions[col].width = 16

    wb_ = wb.create_sheet("Benchmark")
    wb_.append(["S07 benchmark (SPEC §7/§8) - full rows in 04_Benchmarks/benchmarks.json"])
    wb_.append(["(a) NTN examples 1, 2, 4, 5, 6 (L10 part)", "13/13 within 1 %; no catalogue a_ISO example held"])
    wb_.append(["§8 a_ISO point", "ball 2.43 / chart 2.58 PASS (15 %); roller 0.399 (L07-057 printed form, ruling §116) / chart 0.406 PASS (5 %); superseded round-2 form 2.84 printed beside - see Summary"])
    wb_.append(["step 8 centrifugal ball load", "K_B(6207) n^2 at 18,100 rpm = 83.5 N vs 84 N printed (L07-053) PASS at 1 %"])
    wb_.append(["(b) B3 8HP bearings", "NOT_RUN: no bearing list in the pack; S14 not built"])
    wb_.append(["(c) Timken spin-right shim increment", "0.2286 mm = 0.009 in PASS"])
    wb_.column_dimensions["A"].width = 44
    wb_.column_dimensions["B"].width = 100

    wc = wb.create_sheet("Calibrations")
    _cals(wb, wc)
    write_cover(ws, code="S07", title="Bearings", version=M.VERSION,
                purpose="Selects and checks rolling bearings: ISO 281 basic and modified life over the spectrum, static safety, taper pairs and preload, "
                        "speed limits (held n·d_m values), centrifugal ball load, electrical screening, stiffness for S06/S05, planet bearings.",
                inputs="Catalogue parts (catalogue.json, sourced), reactions per gear from S06 (here the NTN ex. 4 shaft solved by S06; Loads tab carries source sheet, version, run id, date), "
                       "spectrum (S02), viscosity (S20), temperature (S19), fits (S23).",
                benchmark="(a) NTN examples 13/13 within 1 %; §8 a_ISO: ball PASS, roller 0.399 vs chart 0.406 PASS at 5 % (ruling §116); "
                          "centrifugal ball load PASS; (b) NOT_RUN; (c) PASS",
                open_cals=[c.name for c in M.CALIBRATIONS.values()], equations=["S07.1", "S07.2", "S07.3", "S07.4", "S07.5", "S07.11"],
                module="s07_bearings.py (+ catalogue.json, digitise_aiso_chart.py)", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 5 §116, round 8 §183")
    wb.save(path)
    build.layout = {"bearing_rows": WH, "summary": {"per_position_first_row": 3, "spectrum_row": SP, "aiso_rows": AROWS, "fc_row": C0, "elec_row": E0}}
    return path


if __name__ == "__main__":
    print(build())
