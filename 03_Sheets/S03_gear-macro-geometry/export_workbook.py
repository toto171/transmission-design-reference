"""S03 workbook writer: S03_gear-macro-geometry.xlsx from the module, live formulas.
Sheets: Cover, Inputs (pre-sizing), Pair_<k> (one per pair), Summary, Forces, Checks, Benchmark, Calibrations.
The inverse involute (step 4, x given) is 8 Newton steps in cells; with a given, alpha_wt is closed-form (S03.3)."""
from __future__ import annotations

import json
import os
import sys
from math import radians

from openpyxl import Workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s03_gear_macro_geometry as M  # noqa: E402
from sheetkit import define_name, mark_input, mark_calibrate, style_header, write_cover  # noqa: E402

OUT = os.path.join(HERE, "S03_gear-macro-geometry.xlsx")
GEO_KEYS = ["alpha_t", "m_t", "d1", "d2", "db1", "db2", "a_d", "beta_b", "alpha_wt", "x_sum", "x1", "x2", "a", "k",
            "da1", "da2", "da1_unshortened", "da2_unshortened", "df1", "df2", "dw1", "dw2", "u", "eps_alpha",
            "eps_beta", "eps_gamma", "zeta_f1", "zeta_a1", "zeta_f2", "zeta_a2", "s_an1", "s_an2", "dFf1", "dFf2",
            "dNf1", "dNf2", "zn1", "zn2", "zn_min1", "zn_min2", "clearance1", "clearance2",
            "clearance1_unshortened", "clearance2_unshortened", "j_bn"]


def pair_sheet(wb, k, p: M.GearPair, T1, n1, omega=1, pinion_drives=True):
    ws = wb.create_sheet(f"Pair_{k}")
    P = f"p{k}_"
    ws["A1"] = f"Pair {k}: {p.name}"
    r = [3]

    def row(nm, val, unit="", note="", inp=False):
        i = r[0]
        ws.cell(row=i, column=1, value=nm)
        c = ws.cell(row=i, column=2, value=val)
        if inp:
            mark_input(c)
        ws.cell(row=i, column=3, value=unit)
        ws.cell(row=i, column=4, value=note)
        define_name(wb, P + nm, ws.title, f"$B${i}")
        r[0] += 1
    n = lambda s: P + s
    inputs = [("z1", p.z1, "-"), ("z2", p.z2, "-"), ("mn", p.mn, "mm"), ("beta", p.beta, "deg"),
              ("alpha_n", p.alpha_n, "deg"), ("x1_in", p.x1 if p.x1 is not None else M.geometry(p)["x1"], "-"), ("x2_in", p.x2 if p.a is None else None, "-"),
              ("a_in", p.a, "mm"), ("b1", p.b1, "mm"), ("b2", p.b2, "mm"), ("haP", p.haP, "-"), ("hfP", p.hfP, "-"),
              ("rhofP", p.rhofP, "-"), ("Esn1", p.E_sn1, "mm"), ("Esn2", p.E_sn2, "mm"), ("da_tol", p.da_tol, "mm"),
              ("hand1", 1 if p.hand1.upper() == "R" else -1, "+1 R / -1 L"), ("T1", T1, "Nm"), ("n1", n1, "rpm"),
              ("omega", omega, "+1 CCW from +z"), ("pin_drives", 1 if pinion_drives else 0, "0/1"),
              ("i_target", p.i_target, "-")]
    for nm, v, u in inputs:
        row(nm, v, u, "input (x1_in from the module's balanced-sliding split when a is given)" if nm == "x1_in" and p.a else "", True)
    r[0] += 1
    f = [
        ("an", f"=RADIANS({n('alpha_n')})"), ("be", f"=RADIANS({n('beta')})"),
        ("alpha_t", f"=ATAN(TAN({n('an')})/COS({n('be')}))"), ("m_t", f"={n('mn')}/COS({n('be')})"),
        ("d1", f"={n('z1')}*{n('m_t')}"), ("d2", f"={n('z2')}*{n('m_t')}"),
        ("db1", f"={n('d1')}*COS({n('alpha_t')})"), ("db2", f"={n('d2')}*COS({n('alpha_t')})"),
        ("a_d", f"={n('m_t')}*({n('z1')}+{n('z2')})/2"), ("beta_b", f"=ASIN(SIN({n('be')})*COS({n('an')}))"),
        ("inv_at", f"=TAN({n('alpha_t')})-{n('alpha_t')}"),
        ("awt_a", f'=IF(ISNUMBER({n("a_in")}),ACOS({n("a_d")}/{n("a_in")}*COS({n("alpha_t")})),"")'),
        ("xs_a", f'=IF(ISNUMBER({n("a_in")}),({n("z1")}+{n("z2")})*((TAN({n("awt_a")})-{n("awt_a")})-{n("inv_at")})/(2*TAN({n("an")})),"")'),
        ("xs_x", f"=N({n('x1_in')})+N({n('x2_in')})"),
        ("y_inv", f"={n('inv_at')}+2*{n('xs_x')}*TAN({n('an')})/({n('z1')}+{n('z2')})"),
        ("w0", f"={n('alpha_t')}")]
    for j in range(1, 9):
        w = n(f"w{j-1}")
        f.append((f"w{j}", f"={w}-(TAN({w})-{w}-{n('y_inv')})/TAN({w})^2"))
    isa = f"ISNUMBER({n('a_in')})"
    f += [
        ("alpha_wt", f"=IF({isa},{n('awt_a')},{n('w8')})"), ("x_sum", f"=IF({isa},{n('xs_a')},{n('xs_x')})"),
        ("a", f"=IF({isa},{n('a_in')},{n('a_d')}*COS({n('alpha_t')})/COS({n('alpha_wt')}))"),
        ("x1", f"=N({n('x1_in')})"), ("x2", f"=IF({isa},{n('x_sum')}-{n('x1')},N({n('x2_in')}))"),
        ("k", f"={n('x_sum')}-({n('a')}-{n('a_d')})/{n('mn')}"),
        ("da1", f"={n('d1')}+2*{n('mn')}*({n('haP')}+{n('x1')}-{n('k')})"),
        ("da2", f"={n('d2')}+2*{n('mn')}*({n('haP')}+{n('x2')}-{n('k')})"),
        ("da1_unshortened", f"={n('d1')}+2*{n('mn')}*({n('haP')}+{n('x1')})"),
        ("da2_unshortened", f"={n('d2')}+2*{n('mn')}*({n('haP')}+{n('x2')})"),
        ("df1", f"={n('d1')}-2*{n('mn')}*({n('hfP')}-{n('x1')})"), ("df2", f"={n('d2')}-2*{n('mn')}*({n('hfP')}-{n('x2')})"),
        ("dw1", f"=2*{n('a')}*{n('z1')}/({n('z1')}+{n('z2')})"), ("dw2", f"=2*{n('a')}*{n('z2')}/({n('z1')}+{n('z2')})"),
        ("u", f"={n('z2')}/{n('z1')}"),
        ("T1T2", f"={n('a')}*SIN({n('alpha_wt')})"),
        ("g1", f"=SQRT(({n('da1')}/2)^2-({n('db1')}/2)^2)"), ("g2", f"=SQRT(({n('da2')}/2)^2-({n('db2')}/2)^2)"),
        ("eps_alpha", f"=(2*{n('g1')}+2*{n('g2')}-2*{n('a')}*SIN({n('alpha_wt')}))/(2*PI()*{n('m_t')}*COS({n('alpha_t')}))"),
        ("b_min", f'=IF(COUNT({n("b1")},{n("b2")})=0,"",MIN({n("b1")},{n("b2")}))'),
        ("eps_beta", f'=IF(ISNUMBER({n("b_min")}),{n("b_min")}*SIN({n("be")})/(PI()*{n("mn")}),0)'),
        ("eps_gamma", f"={n('eps_alpha')}+{n('eps_beta')}"),
        ("rho1A", f"={n('T1T2')}-{n('g2')}"), ("rho2E", f"={n('T1T2')}-{n('g1')}"),
        ("zeta_f1", f"=1-{n('g2')}/({n('u')}*{n('rho1A')})"), ("zeta_a1", f"=1-{n('rho2E')}/({n('u')}*{n('g1')})"),
        ("zeta_f2", f"=1-{n('u')}*{n('g1')}/{n('rho2E')}"), ("zeta_a2", f"=1-{n('u')}*{n('rho1A')}/{n('g2')}")]
    for s, x in (("1", "x1"), ("2", "x2")):
        d, db, da = n("d" + s), n("db" + s), n("da" + s)
        f += [(f"st{s}", f"={n('m_t')}*(PI()/2+2*{n(x)}*TAN({n('an')}))"), (f"aat{s}", f"=ACOS({db}/{da})"),
              (f"sat{s}", f"={da}*({n('st'+s)}/{d}+{n('inv_at')}-(TAN({n('aat'+s)})-{n('aat'+s)}))"),
              (f"s_an{s}", f"={n('sat'+s)}*COS(ATAN(TAN({n('be')})*{da}/{d}))"),
              (f"dFf{s}", f"=SQRT({db}^2+({d}*SIN({n('alpha_t')})-2*({n('hfP')}-{n(x)}-{n('rhofP')}*(1-SIN({n('an')})))*{n('mn')}/SIN({n('alpha_t')}))^2)"),
              (f"zn{s}", f"={n('z'+s)}/(COS({n('beta_b')})^2*COS({n('be')}))"),
              (f"zn_min{s}", f"=2*({n('haP')}-{n(x)})/SIN({n('an')})^2")]
    f += [("dNf1", f"=2*SQRT(({n('db1')}/2)^2+MAX({n('rho1A')},0)^2)"),
          ("dNf2", f"=2*SQRT(({n('db2')}/2)^2+MAX({n('rho2E')},0)^2)"),
          ("clearance1", f"={n('a')}-{n('da1')}/2-{n('df2')}/2"), ("clearance2", f"={n('a')}-{n('da2')}/2-{n('df1')}/2"),
          ("clearance1_unshortened", f"={n('a')}-{n('da1_unshortened')}/2-{n('df2')}/2"),
          ("clearance2_unshortened", f"={n('a')}-{n('da2_unshortened')}/2-{n('df1')}/2"),
          ("j_bn", f"=(ABS({n('Esn1')})+ABS({n('Esn2')}))*COS({n('an')})+2*{n('da_tol')}*SIN({n('alpha_wt')})*COS({n('beta_b')})"),
          ("F_t", f'=IF(ISNUMBER({n("T1")}),2000*{n("T1")}/{n("dw1")},"")'),
          ("F_r", f'=IF(ISNUMBER({n("F_t")}),{n("F_t")}*TAN({n("alpha_wt")}),"")'),
          ("F_a", f'=IF(ISNUMBER({n("F_t")}),{n("F_t")}*TAN({n("be")}),"")'),
          ("F_a1_dir", f'=IF({n("beta")}=0,0,{n("hand1")}*{n("omega")}*IF({n("pin_drives")}=1,1,-1))'),
          ("v_t", f"=PI()*{n('dw1')}*N({n('n1')})/60000")]
    for nm, fx in f:
        row(nm, fx)
    ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 18; ws.column_dimensions["D"].width = 60
    return ws


def export(pairs=None, T1=None, n1=None, presize=None, path=OUT, case_label="", benchmark_rows=None, benchmark_summary="not run"):
    if pairs is None:
        from benchmark_cases import workbook_case
        pairs, T1, n1, presize, case_label = workbook_case()
        benchmark_rows, benchmark_summary = _benchmark_record()
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"
    # Calibrations
    wc = wb.create_sheet("Calibrations")
    hdr = ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"]
    for j, h in enumerate(hdr, 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, 6)
    B = M.CALIBRATIONS["CAL_S03_bands"].default
    cells = [("CAL_S03_K_prelim", "CAL_S03_K_prelim", 1.6), ("CAL_S03_psi_d", "CAL_S03_psi_d", 0.8),
             ("CAL_S03_tip_min", "CAL_S03_tip_thickness_min", 0.4),
             ("CAL_S03_sigma_HP", "CAL_S03_sigma_HP_prelim", 1400.0),
             ("CAL_S03_eps_a_pre", "CAL_S03_eps_prelim", 1.5), ("CAL_S03_eps_b_pre", "CAL_S03_eps_prelim", 1.0),
             ("CAL_S03_beta_pre", "CAL_S03_beta_prelim", 25.0), ("CAL_S03_peak_N", "CAL_S03_peak_cycles", 1.0e6),
             ("band_eps_a_min", "CAL_S03_bands", B["eps_alpha_min"]), ("band_eps_g_min", "CAL_S03_bands", B["eps_gamma_min"]),
             ("band_zeta_max", "CAL_S03_bands", B["zeta_max"]), ("band_xs_lo", "CAL_S03_bands", B["x_sum"][0]),
             ("band_xs_hi", "CAL_S03_bands", B["x_sum"][1]), ("band_z1_min", "CAL_S03_bands", B["z1_min"])]
    for i, (nm, ph, v) in enumerate(cells, start=2):
        c = M.CALIBRATIONS[ph]
        wc.cell(row=i, column=1, value=f"{ph} ({nm})")
        mark_calibrate(wc.cell(row=i, column=2, value=v))
        wc.cell(row=i, column=3, value=c.unit); wc.cell(row=i, column=4, value=c.basis)
        wc.cell(row=i, column=5, value=c.fills_with); wc.cell(row=i, column=6, value="yes" if c.added_by_builder else "")
        define_name(wb, nm, "Calibrations", f"$B${i}")
    # Inputs: pre-sizing (S03.1 and the layshaft constant-mesh search)
    wi = wb.create_sheet("Inputs", 1)
    ps = presize or {"T_in": 810.0, "i_overall": 2.29, "alpha_n": 20.0, "basis": "peak"}
    rows = [("case", case_label), ("T_in", ps["T_in"]), ("i_overall", ps["i_overall"]), ("alpha_n_pre", ps["alpha_n"]),
            ("Z_E", M.Z_E_STEEL), ("basis_peak", 1 if ps.get("basis", "spectrum") == "peak" else 0)]
    for i, (nm, v) in enumerate(rows, start=2):
        wi.cell(row=i, column=1, value=nm); mark_input(wi.cell(row=i, column=2, value=v))
        define_name(wb, nm, "Inputs", f"$B${i}")
    d = [("be_pre", "=RADIANS(CAL_S03_beta_pre)"), ("an_pre", "=RADIANS(alpha_n_pre)"),
         ("at_pre", "=ATAN(TAN(an_pre)/COS(be_pre))"), ("bb_pre", "=ASIN(SIN(be_pre)*COS(an_pre))"),
         ("ZH_pre", "=SQRT(2*COS(bb_pre)*COS(at_pre)/(COS(at_pre)^2*SIN(at_pre)))"),
         ("Zeps_pre", "=IF(CAL_S03_eps_b_pre<1,SQRT((4-CAL_S03_eps_a_pre)/3*(1-CAL_S03_eps_b_pre)+CAL_S03_eps_b_pre/CAL_S03_eps_a_pre),SQRT(1/CAL_S03_eps_a_pre))"),
         ("Zb_pre", "=1/SQRT(COS(be_pre))"),
         ("Zprod2", "=(Z_E*ZH_pre*Zeps_pre*Zb_pre)^2"),
         # ruling §106: peak-rating basis, Z_NT(CAL_S03_peak_cycles) on the Eh S-N line, log-log 1.6 @1e5 .. 1.0 @5e7
         ("ZNT_pre", "=IF(basis_peak=1,IF(CAL_S03_peak_N<=1E5,1.6,IF(CAL_S03_peak_N>=5E7,1,"
                     "1.6*(CAL_S03_peak_N/1E5)^(LN(1/1.6)/LN(500)))),1)"),
         ("sHP_eff", "=CAL_S03_sigma_HP*ZNT_pre")]
    r0 = len(rows) + 3
    for i, (nm, fx) in enumerate(d, start=r0):
        wi.cell(row=i, column=1, value=nm); wi.cell(row=i, column=2, value=fx)
        define_name(wb, nm, "Inputs", f"$B${i}")
    g0 = r0 + len(d) + 2
    for j, h in enumerate(["i_cm", "d1 const mesh (S03.1)", "a const mesh", "d1 1st pair", "a 1st pair", "a_req"], 1):
        wi.cell(row=g0, column=j, value=h)
    style_header(wi, g0, 6)
    grid = [1.0 + 0.01 * j for j in range(1, int((ps["i_overall"] - 1.0) / 0.01))]
    d1f = lambda T, u: f"(2*({T})*1000*CAL_S03_K_prelim*(({u})+1)*Zprod2/(CAL_S03_psi_d*({u})*sHP_eff^2))^(1/3)"
    for j, icm in enumerate(grid, start=g0 + 1):
        wi.cell(row=j, column=1, value=icm)
        wi.cell(row=j, column=2, value="=" + d1f("T_in", f"A{j}"))
        wi.cell(row=j, column=3, value=f"=B{j}*(1+A{j})/2")
        wi.cell(row=j, column=4, value="=" + d1f(f"T_in*A{j}", f"i_overall/A{j}"))
        wi.cell(row=j, column=5, value=f"=D{j}*(1+i_overall/A{j})/2")
        wi.cell(row=j, column=6, value=f"=MAX(C{j},E{j})")
    last = g0 + len(grid)
    res = [("a_req_min", f"=MIN(F{g0+1}:F{last})"), ("a_sized", "=ROUNDUP(a_req_min,0)"),
           ("i_cm_best", f"=INDEX(A{g0+1}:A{last},MATCH(a_req_min,F{g0+1}:F{last},0))")]
    for i, (nm, fx) in enumerate(res, start=2):
        wi.cell(row=i, column=4, value=nm); wi.cell(row=i, column=5, value=fx)
        define_name(wb, nm, "Inputs", f"$E${i}")
    wi.column_dimensions["A"].width = 14
    # pairs
    for k, p in enumerate(pairs, start=1):
        pair_sheet(wb, k, p, T1[k - 1] if T1 else None, n1[k - 1] if n1 else 0.0)
    # Summary / Forces / Checks
    ws = wb.create_sheet("Summary", 2)
    keys = ["z1", "z2", "mn", "beta", "x1", "x2", "a", "alpha_wt", "d1", "d2", "da1", "da2", "df1", "df2", "dw1", "dw2",
            "eps_alpha", "eps_beta", "eps_gamma", "s_an1", "s_an2", "zeta_f1", "zeta_f2", "j_bn"]
    ws.cell(row=1, column=1, value="quantity")
    for k in range(1, len(pairs) + 1):
        ws.cell(row=1, column=k + 1, value=f"Pair_{k}")
    style_header(ws, 1, len(pairs) + 1)
    for i, key in enumerate(keys, start=2):
        ws.cell(row=i, column=1, value=key)
        for k in range(1, len(pairs) + 1):
            ws.cell(row=i, column=k + 1, value=f"=p{k}_{key}")
    wf = wb.create_sheet("Forces", 3)
    for j, h in enumerate(["pair", "F_t (N)", "F_r (N)", "F_a (N)", "F_a on pinion (+z / -z)", "v_t (m/s)"], 1):
        wf.cell(row=1, column=j, value=h)
    style_header(wf, 1, 6)
    for k in range(1, len(pairs) + 1):
        for j, key in enumerate(["F_t", "F_r", "F_a", "F_a1_dir", "v_t"], 2):
            wf.cell(row=k + 1, column=j, value=f"=p{k}_{key}")
        wf.cell(row=k + 1, column=1, value=k)
    wk = wb.create_sheet("Checks", 4)
    chk = [("undercut pinion (FLAG)", "p{k}_zn1>=p{k}_zn_min1"), ("undercut wheel (FLAG)", "p{k}_zn2>=p{k}_zn_min2"),
           ("interference pinion (FLAG)", "p{k}_dNf1>=p{k}_dFf1-1E-9"), ("interference wheel (FLAG)", "p{k}_dNf2>=p{k}_dFf2-1E-9"),
           ("tip thickness pinion >= min (INFO)", "p{k}_s_an1>=CAL_S03_tip_min*p{k}_mn"),
           ("tip thickness wheel >= min (INFO)", "p{k}_s_an2>=CAL_S03_tip_min*p{k}_mn"),
           ("eps_alpha >= min (INFO)", "p{k}_eps_alpha>=band_eps_a_min"), ("eps_gamma >= min (INFO)", "p{k}_eps_gamma>=band_eps_g_min"),
           ("x_sum in band (INFO)", "AND(p{k}_x_sum>=band_xs_lo,p{k}_x_sum<=band_xs_hi)"),
           ("zeta_f1 <= max (INFO)", "ABS(p{k}_zeta_f1)<=band_zeta_max"), ("zeta_f2 <= max (INFO)", "ABS(p{k}_zeta_f2)<=band_zeta_max"),
           ("z1 >= z1_min (INFO)", "p{k}_z1>=band_z1_min")]
    wk.cell(row=1, column=1, value="check (CAL_S03_bands, INFO; FLAG = geometric)")
    for k in range(1, len(pairs) + 1):
        wk.cell(row=1, column=k + 1, value=f"Pair_{k}")
    style_header(wk, 1, len(pairs) + 1)
    for i, (nm, fx) in enumerate(chk, start=2):
        wk.cell(row=i, column=1, value=nm)
        for k in range(1, len(pairs) + 1):
            wk.cell(row=i, column=k + 1, value="=" + fx.format(k=k))
    wk.column_dimensions["A"].width = 40
    # Benchmark
    wbm = wb.create_sheet("Benchmark", 5)
    wbm["A1"] = "Benchmark record (copied from 04_Benchmarks/benchmarks.json)"
    bh = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note"]
    for j, h in enumerate(bh, 1):
        wbm.cell(row=3, column=j, value=h)
    style_header(wbm, 3, len(bh))
    for i, row in enumerate(benchmark_rows or [], start=4):
        for j, key in enumerate(bh, 1):
            v = row.get(key)
            wbm.cell(row=i, column=j, value=v if isinstance(v, (int, float, str)) or v is None else json.dumps(v))
    write_cover(cov, code="S03", title="Gear macro-geometry", version=M.VERSION,
                purpose=("Layout of cylindrical gear pairs: preliminary centre distance, module and tooth counts, profile "
                         "shift from the centre distance, diameters with tip shortening, tip thickness, contact ratios, "
                         "specific sliding, checks, mesh forces and backlash (gate G3)."),
                inputs=(f"Inputs (pre-sizing; basis_peak = 1: peak rating with Z_NT at CAL_S03_peak_cycles, 0: T_eq against the "
                        f"endurance sigma_HP) and the blue cells on each Pair sheet. Case: {case_label}"),
                benchmark=benchmark_summary, open_cals=[c.name for c in M.list_calibrations()],
                equations=["S03.1", "S03.2", "S03.3", "S03.4", "S03.5", "S03.9"],
                module="s03_gear_macro_geometry.py", spec="SPEC.md v0.3.1 (2026-11-02) + RULINGS_2026-11-02_round5 §106")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        runs = [r for r in json.load(open(p, encoding="utf-8")).get("runs", []) if r.get("sheet") == "S03"]
        for r in runs:
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"]))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:40]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export())
