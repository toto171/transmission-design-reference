"""S05 workbook writer: S05_micro-geometry-and-misalignment.xlsx from the module, live formulas.
Sheets: Cover, Inputs, Budget (S05.1 per torque), Crown_Relief (helix correction, S05.2, c', S05.3, relief lengths),
StripModel (S05.5 per torque, Delta by 60 bisection steps in cells), TE (S05.4 module values and chart), KChart,
Benchmark, Calibrations. The TE solve (positions x face slices x pairs with contact check) is a module value
(CHANGES.md)."""
from __future__ import annotations

import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s05_micro_geometry as M  # noqa: E402
from sheetkit import define_name, mark_input, mark_calibrate, style_header, write_cover  # noqa: E402

OUT = os.path.join(HERE, "S05_micro-geometry-and-misalignment.xlsx")
NSTRIP, NBIS = 40, 60


class Block:
    def __init__(self, wb, ws, prefix, col=1, row=3):
        self.wb, self.ws, self.prefix, self.col, self.r = wb, ws, prefix, col, row

    def add(self, nm, val, unit="", note="", inp=False, cal=False):
        self.ws.cell(row=self.r, column=self.col, value=nm)
        c = self.ws.cell(row=self.r, column=self.col + 1, value=val)
        if inp:
            mark_input(c)
        if cal:
            mark_calibrate(c)
        self.ws.cell(row=self.r, column=self.col + 2, value=unit)
        self.ws.cell(row=self.r, column=self.col + 3, value=note)
        define_name(self.wb, self.prefix + nm, self.ws.title, f"${chr(ord('A') + self.col)}${self.r}")
        self.r += 1

    def gap(self, title=None):
        self.r += 1
        if title:
            self.ws.cell(row=self.r, column=self.col, value=title)
            self.r += 1


def sheet_inputs(wb, p, g, bd, label):
    wi = wb.create_sheet("Inputs", 1)
    wi["A1"] = f"Inputs. Case: {label}"
    I = Block(wb, wi, "in_")
    I.gap("Geometry from S03 (module values)")
    for nm, v, u in [("z1", p.z1, "-"), ("z2", p.z2, "-"), ("mn", p.mn, "mm"), ("beta", p.beta, "deg"), ("alphan", p.alpha_n, "deg"),
                     ("hfP", p.hfP, "x m_n"), ("x1", g["x1"], "-"), ("x2", g["x2"], "-"), ("a", g["a"], "mm"),
                     ("d1", g["d1"], "mm"), ("d2", g["d2"], "mm"), ("db1", g["db1"], "mm"), ("db2", g["db2"], "mm"),
                     ("da1", g["da1"], "mm"), ("da2", g["da2"], "mm"), ("dw1", g["dw1"], "mm"), ("at", g["alpha_t"], "rad"),
                     ("awt", g["alpha_wt"], "rad"), ("bb", g["beta_b"], "rad"), ("ea", g["eps_alpha"], "-"),
                     ("eb", g["eps_beta"], "-"), ("b", g["b_min"], "mm")]:
        I.add(nm, v, u, inp=True)
    I.gap("Budget (S06, S07, S22, S23, S19)")
    for nm, v, u, note in [("Tmax", bd.T_max, "Nm", ""), ("side", bd.side, "+1/-1", "flank side for the radial slope"),
                           ("tors", bd.tors_um_at_Tmax, "um", "pinion wind-up over b at T_max"),
                           ("hsign", bd.housing_sign, "+1/-1", ""), ("fma", bd.f_ma, "um", "S23 f_ma,rss (ruling §95)"),
                           ("fmawc", bd.f_ma_wc, "um", "S23 f_ma,wc (ruling §95)"),
                           ("fHb1", bd.f_Hb1, "um", "crown lower bound"), ("fHb2", bd.f_Hb2, "um", ""),
                           ("fpt", bd.f_pt, "um", "pitch deviation (S05.3)"), ("Tdes", bd.T_design, "Nm", "blank: CAL_S05_T_design x T_max")]:
        I.add(nm, v, u, note, inp=True)
    C = M.CALIBRATIONS
    for nm, v, u, note in [("fhous", bd.f_housing if bd.f_housing is not None else C["CAL_S05_f_housing"].default, "um over 25 mm", "CAL_S05_f_housing"),
                           ("fth", bd.f_thermal if bd.f_thermal is not None else C["CAL_S05_thermal_parallel"].default, "um", "CAL_S05_thermal_parallel"),
                           ("tdf", C["CAL_S05_T_design"].default, "x T_max", "CAL_S05_T_design")]:
        I.add(nm, v, u, note, cal=True)
    I.gap("Shaft slopes at the mesh, pinion minus wheel (S06): T Nm, theta_t urad, theta_r urad (ascending T)")
    r0 = I.r
    pts = sorted(bd.slopes) if bd.slopes else [(0.0, 0.0, 0.0)]
    if len(pts) == 1:
        pts = pts + [(pts[0][0] + 1.0, pts[0][1], pts[0][2])]
    for j, (T, a, b) in enumerate(pts):
        for k, v in enumerate((T, a, b), 1):
            mark_input(wi.cell(row=r0 + j, column=k, value=v))
    r1 = r0 + len(pts) - 1
    define_name(wb, "sl_tq", "Inputs", f"$A${r0}:$A${r1}")
    define_name(wb, "sl_tt", "Inputs", f"$B${r0}:$B${r1}")
    define_name(wb, "sl_tr", "Inputs", f"$C${r0}:$C${r1}")
    define_name(wb, "sl_n", "Inputs", f"$E${r0}")
    wi.cell(row=r0, column=4, value="rows"); wi.cell(row=r0, column=5, value=len(pts))
    wi.column_dimensions["A"].width = 12; wi.column_dimensions["D"].width = 46


def interp(T, col):
    """Linear interpolation of the slope table in cells, held at the ends."""
    i = f"MAX(1,MIN(sl_n-1,MATCH({T},sl_tq,1)))"
    t0, t1 = f"INDEX(sl_tq,{i})", f"INDEX(sl_tq,{i}+1)"
    a0, a1 = f"INDEX({col},{i})", f"INDEX({col},{i}+1)"
    return (f"IF({T}<=INDEX(sl_tq,1),INDEX({col},1),IF({T}>=INDEX(sl_tq,sl_n),INDEX({col},sl_n),"
            f"{a0}+({T}-{t0})/({t1}-{t0})*({a1}-{a0})))")


def budget_rows(B, T):
    """S05.1 rows for one torque (block prefix b<k>_)."""
    P = B.prefix
    B.add("t", T if not isinstance(T, str) else T, "Nm")
    B.add("tht", "=" + interp(P + "t", "sl_tt"), "urad")
    B.add("thr", "=" + interp(P + "t", "sl_tr"), "urad")
    B.add("fsh", f"=in_b*({P}tht*COS(in_awt)+in_side*{P}thr*SIN(in_awt))/1000", "um")
    B.add("ftors", f"=in_tors*{P}t/in_Tmax", "um")
    B.add("fhd", f"=in_hsign*in_fhous*(in_b/25)*{P}t/in_Tmax", "um")
    B.add("fdet", f"={P}fsh+{P}ftors+{P}fhd+in_fth", "um")
    B.add("fbx", f"=ABS({P}fdet)+fmarss", "um", "S05.1 (f_ma RSS)")
    B.add("fbxwc", f"=ABS({P}fdet)+fmaworst", "um", "worst case")


def sheet_budget(wb, torques):
    ws = wb.create_sheet("Budget", 2)
    ws["A1"] = "S05.1 misalignment budget per torque (header v0.3: f_ma from S23 carries every tolerance term)"
    B = Block(wb, ws, "", row=3)
    B.add("fmarss", "=in_fma", "um", "S23 f_ma,rss (ruling §95)")
    B.add("fmaworst", "=in_fmawc", "um", "S23 f_ma,wc (ruling §95)")
    for k, T in enumerate(["=cr_tdes"] + list(torques)):
        Bk = Block(wb, ws, f"b{k}_", col=1 + 5 * k, row=7)
        ws.cell(row=6, column=1 + 5 * k, value="T_design" if k == 0 else f"torque {k}")
        budget_rows(Bk, T)


def sheet_crown_relief(wb, torques):
    ws = wb.create_sheet("Crown_Relief", 3)
    ws["A1"] = "Helix correction (step 2), lead crown (S05.2), c' (ISO 6336-1 via S04), tip relief (S05.3) and lengths"
    C = Block(wb, ws, "cr_")
    rows = [("tdes", "=IF(ISNUMBER(in_Tdes),in_Tdes,in_tdf*in_Tmax)", "Nm"), ("fhc", "=b0_fdet", "um"), ("lcorr", "=-cr_fhc", "um over b")]
    rows += [(f"res{k}", f"=ABS(b{k}_fdet-cr_fhc)+fmarss", "um") for k in range(1, len(torques) + 1)]   # ruling §95: RSS for the crown
    rows += [("fbxres", "=MAX(" + ",".join(f"cr_res{k}" for k in range(1, len(torques) + 1)) + ")", "um"),
             ("cbraw", "=0.5*cr_fbxres", "um"), ("lo", "=MAX(5,0.5*MAX(in_fHb1,in_fHb2))", "um"),
             ("cbeta", "=MIN(MAX(cr_cbraw,cr_lo),40)", "um"), ("bfac", "=IF(cr_cbraw<=40,0.5,1)", "B1 = B2"),
             ("be", "=RADIANS(in_beta)", "rad"), ("zn1", "=in_z1/(COS(in_bb)^2*COS(cr_be))", "-"),
             ("zn2", "=in_z2/(COS(in_bb)^2*COS(cr_be))", "-"),
             ("qp", "=0.04723+0.15551/cr_zn1+0.25791/cr_zn2-0.00635*in_x1-0.11654*in_x1/cr_zn1-0.00193*in_x2-0.24188*in_x2/cr_zn2+0.00529*in_x1^2+0.00182*in_x2^2", "mm um/N"),
             ("cb", "=(1+0.5*(1.2-in_hfP))*(1-0.02*(20-in_alphan))", "-"),
             ("cprime", "=1/cr_qp*0.8*cr_cb*COS(cr_be)", "N/(mm um)"), ("cga", "=cr_cprime*(0.75*in_ea+0.25)", "N/(mm um)"),
             ("cgb", "=0.85*cr_cga", "N/(mm um)"), ("ftdes", "=2000*cr_tdes/in_dw1", "N"),
             ("delta", "=cr_ftdes/in_b/cr_cprime", "um"), ("ca", "=cr_delta+in_fpt", "um (S05.3)"),
             ("t1t2", "=in_a*SIN(in_awt)", "mm"), ("ga", "=cr_t1t2-SQRT((in_da2/2)^2-(in_db2/2)^2)", "mm"),
             ("ge", "=SQRT((in_da1/2)^2-(in_db1/2)^2)", "mm"), ("pbt", "=PI()*in_mn/COS(cr_be)*COS(in_at)", "mm"),
             ("eap", "=(cr_ge-cr_ga)/cr_pbt", "-"), ("lshort", "=(cr_eap-1)*cr_pbt", "mm"),
             ("llong", "=(cr_eap/COS(in_bb)^2-1)*cr_pbt", "mm"),
             ("ds1short", "=2*SQRT((in_db1/2)^2+MAX(cr_ge-cr_lshort,0)^2)", "mm"),
             ("ds2short", "=2*SQRT((in_db2/2)^2+MAX(cr_t1t2-cr_ga-cr_lshort,0)^2)", "mm"),
             ("ds1long", "=2*SQRT((in_db1/2)^2+MAX(cr_ge-cr_llong,0)^2)", "mm"),
             ("ds2long", "=2*SQRT((in_db2/2)^2+MAX(cr_t1t2-cr_ga-cr_llong,0)^2)", "mm")]
    for nm, fx, u in rows:
        C.add(nm, fx, u)
    ws.column_dimensions["A"].width = 12; ws.column_dimensions["B"].width = 18


def sheet_strip(wb, torques):
    ws = wb.create_sheet("StripModel", 4)
    ws["A1"] = (f"S05.5 strip model per torque: {NSTRIP} strips, gap = F_bx z/b + C_beta (2z/b - 1)^2 shifted to zero, "
                f"Delta by {NBIS} bisection steps (SUMPRODUCT of the contact force)")
    for k in range(1, len(torques) + 1):
        c0 = 1 + 6 * (k - 1)
        L = lambda j: chr(ord("A") + c0 - 1 + j)
        S = Block(wb, ws, f"s{k}_", col=c0, row=3)
        S.add("ft", f"=2000*b{k}_t/in_dw1", "N")
        S.add("fbx", f"=ABS(b{k}_fdet-cr_fhc)+fmarss", "um")
        r0 = S.r + 1
        for j, h in enumerate(("i", "z/b", "raw", "gap"), 0):
            ws.cell(row=r0, column=c0 + j, value=h)
        for i in range(NSTRIP):
            r = r0 + 1 + i
            ws.cell(row=r, column=c0, value=i)
            ws.cell(row=r, column=c0 + 1, value=f"=({L(0)}{r}+0.5)/{NSTRIP}")
            ws.cell(row=r, column=c0 + 2, value=f"=s{k}_fbx*{L(1)}{r}+cr_cbeta*(2*{L(1)}{r}-1)^2")
        g1, g2 = r0 + 1, r0 + NSTRIP
        for i in range(NSTRIP):
            r = r0 + 1 + i
            ws.cell(row=r, column=c0 + 3, value=f"={L(2)}{r}-MIN(${L(2)}${g1}:${L(2)}${g2})")
        G = f"${L(3)}${g1}:${L(3)}${g2}"
        b0 = g2 + 2
        for j, h in enumerate(("step", "lo", "hi", "mid", "F(mid)"), 0):
            ws.cell(row=b0, column=c0 + j, value=h)
        for s in range(NBIS):
            r = b0 + 1 + s
            ws.cell(row=r, column=c0, value=s)
            if s == 0:
                ws.cell(row=r, column=c0 + 1, value=0)
                ws.cell(row=r, column=c0 + 2, value=f"=MAX({G})+s{k}_ft/(cr_cgb*in_b)*10+1")
            else:
                ws.cell(row=r, column=c0 + 1, value=f"=IF({L(4)}{r - 1}<s{k}_ft,{L(3)}{r - 1},{L(1)}{r - 1})")
                ws.cell(row=r, column=c0 + 2, value=f"=IF({L(4)}{r - 1}<s{k}_ft,{L(2)}{r - 1},{L(3)}{r - 1})")
            ws.cell(row=r, column=c0 + 3, value=f"=({L(1)}{r}+{L(2)}{r})/2")
            ws.cell(row=r, column=c0 + 4, value=f"=cr_cgb*in_b/{NSTRIP}*SUMPRODUCT(({L(3)}{r}-{G}>0)*({L(3)}{r}-{G}))")
        last = b0 + NBIS
        S.r = last + 2
        S.add("delta", f"={L(3)}{last}", "um")
        S.add("khb", f"=cr_cgb*s{k}_delta/(s{k}_ft/in_b)", "-", "K_Hbeta,strip = p_max/p_mean")


def sheet_te(wb, res):
    ws = wb.create_sheet("TE", 5)
    ws["A1"] = "S05.4 loaded TE over one base pitch (module values; the contact solve is not in cells) — unmodified and with the K-chart micro-geometry"
    rows = res["te_curves"]
    hdr = ["phi"] + [f"T{k} unmod" for k in range(1, len(rows) + 1)] + [f"T{k} mod" for k in range(1, len(rows) + 1)]
    for j, h in enumerate(hdr, 1):
        ws.cell(row=3, column=j, value=h)
    style_header(ws, 3, len(hdr))
    n = len(rows[0][0])
    for i in range(n):
        ws.cell(row=4 + i, column=1, value=i / n)
        for k, (u, m) in enumerate(rows):
            ws.cell(row=4 + i, column=2 + k, value=u[i])
            ws.cell(row=4 + i, column=2 + len(rows) + k, value=m[i])
    ch = LineChart()
    ch.title = "Loaded TE over one base pitch"
    ch.y_axis.title = "TE (um)"
    ch.x_axis.title = "roll position (base pitches)"
    ch.add_data(Reference(ws, min_col=2, max_col=1 + 2 * len(rows), min_row=3, max_row=3 + n), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=4, max_row=3 + n))
    ws.add_chart(ch, f"{chr(ord('A') + 2 * len(rows) + 2)}3")
    r = 6 + n
    ws.cell(row=r, column=1, value="TE_pp (um)")
    for k, t in enumerate(res["run"]["by_torque"]):
        ws.cell(row=r + 1 + k, column=1, value=t["T"])
        ws.cell(row=r + 1 + k, column=2, value=t["TE_pp_unmodified"])
        ws.cell(row=r + 1 + k, column=3, value=t["TE_pp_modified"])


def sheet_kchart(wb, res):
    ws = wb.create_sheet("KChart", 6)
    ws["A1"] = "Micro-geometry specification per gear (step 8; module values)"
    kc = res["run"]["k_chart"]
    keys = list(kc["gear1"].keys())
    ws.cell(row=3, column=1, value="item"); ws.cell(row=3, column=2, value="pinion"); ws.cell(row=3, column=3, value="wheel")
    style_header(ws, 3, 3)
    for i, k in enumerate(keys, start=4):
        ws.cell(row=i, column=1, value=k)
        ws.cell(row=i, column=2, value=kc["gear1"][k])
        ws.cell(row=i, column=3, value=kc["gear2"][k])
    ws.column_dimensions["A"].width = 34


def export(case=None, path=OUT, benchmark_rows=None, benchmark_summary="not run"):
    from benchmark_cases import workbook_case
    if case is None:
        case = workbook_case()
        benchmark_rows, benchmark_summary = _benchmark_record()
    p, bd, label = case
    g = M.S03.geometry(p)
    run = M.run(p, bd)
    torques = [r["T"] for r in run["by_torque"]]
    hc, crown, rel = run["helix_correction"], run["crown"], run["relief"]
    L = rel["L_" + rel["recommended"]]
    curves = []
    for r in run["by_torque"]:
        resid = abs(r["residual_det"]) + r["budget"]["f_ma"]
        curves.append((M.te_estimate(g, p, r["T"])["TE"],
                        M.te_estimate(g, p, r["T"], rel["C_a"] / 2, L, rel["C_a"] / 2, L, 1, crown["C_beta"], resid)["TE"]))
    res = {"run": run, "te_curves": curves}
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"
    wc = wb.create_sheet("Calibrations")
    for j, h in enumerate(["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"], 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, 6)
    for i, c in enumerate(M.list_calibrations(), start=2):
        wc.cell(row=i, column=1, value=c.name)
        mark_calibrate(wc.cell(row=i, column=2, value=c.default))
        wc.cell(row=i, column=3, value=c.unit); wc.cell(row=i, column=4, value=c.basis); wc.cell(row=i, column=5, value=c.fills_with)
        wc.cell(row=i, column=6, value="yes" if c.added_by_builder else "")
    sheet_inputs(wb, p, g, bd, label)
    sheet_budget(wb, torques)
    sheet_crown_relief(wb, torques)
    sheet_strip(wb, torques)
    sheet_te(wb, res)
    sheet_kchart(wb, res)
    wbm = wb.create_sheet("Benchmark", 7)
    wbm["A1"] = "Benchmark record (copied from 04_Benchmarks/benchmarks.json)"
    bh = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note"]
    for j, h in enumerate(bh, 1):
        wbm.cell(row=3, column=j, value=h)
    style_header(wbm, 3, len(bh))
    for i, row in enumerate(benchmark_rows or [], start=4):
        for j, key in enumerate(bh, 1):
            v = row.get(key)
            wbm.cell(row=i, column=j, value=v if isinstance(v, (int, float, str)) or v is None else json.dumps(v))
    write_cover(cov, code="S05", title="Micro-geometry and misalignment", version=M.VERSION,
                purpose=("Mesh misalignment budget, helix correction, lead crown, tip relief, loaded transmission-error "
                         "estimate, strip-model load distribution and the micro-geometry specification (gate G3)."),
                inputs=f"Inputs (blue: S03 geometry, budget sources, slope table; yellow: CALIBRATE). Case: {label}",
                benchmark=benchmark_summary, open_cals=[c.name for c in M.list_calibrations()],
                equations=["S05.1", "S05.2", "S05.3", "S05.4", "S05.5"], module="s05_micro_geometry.py",
                spec="SPEC.md v0.3.2 (2026-11-02, rulings §95, §120)")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        runs = [r for r in json.load(open(p, encoding="utf-8")).get("runs", []) if r.get("sheet") == "S05"]
        for r in runs:
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"]))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:40]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export())
