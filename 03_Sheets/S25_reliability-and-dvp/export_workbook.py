"""Writes S25_reliability-and-dvp.xlsx from the module. Every computed cell is a live formula registered with the module's value for
it (`Book.expect`); the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC §10 'Workbook:' line, compared as a set): Cover, Inputs, Targets, SampleSize, TestSpectrum, Rigs, DVPR, DFMEA, Coverage,
FieldFit, Benchmark, Calibrations; plus Imports (S02 engine call: gear-2 spectrum bins, per-gear omission, T_max, k_F, k_H; run id per
RULINGS round 8 'Imported results' (c); SPEC_CONVENTIONS 'Built means', Imports tab 2026-11-07)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s25_reliability_dvp as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402

OUT = os.path.join(HERE, "S25_reliability-and-dvp.xlsx")
MODES = list(M.cal("CAL_S25_beta").keys())
N_CAND = 120          # candidate sample sizes for the allowed-failures search
N_NEWTON = 12         # MLE Newton iterations written on FieldFit
BETA0_MLE = 1.0       # start of the workbook's Newton iterations


class Book:
    def __init__(self):
        self.wb = Workbook()
        self.expect = {}
        self.ref = {}

    def put(self, ws, r, c, v, kind=None):
        cell = ws.cell(row=r, column=c, value=v)
        if kind == "i":
            mark_input(cell)
        elif kind == "c":
            mark_calibrate(cell)
        return cell

    def f(self, ws, r, c, formula, expected):
        cell = ws.cell(row=r, column=c, value=formula)
        self.expect[(ws.title, cell.coordinate)] = expected
        return cell

    def name(self, key, ws, r, c=2):
        self.ref[key] = f"'{ws.title}'!${L(c)}${r}"
        return self.ref[key]


def kv(B, ws, r, label, value, unit, note="", key=None, kind="i", formula=None):
    B.put(ws, r, 1, label)
    if formula is None:
        B.put(ws, r, 2, value, kind)
    else:
        B.f(ws, r, 2, formula, value)
    B.put(ws, r, 3, unit)
    if note:
        B.put(ws, r, 4, note)
    if key:
        B.name(key, ws, r)
    return f"B{r}"


def head(B, ws, title, cols=("Quantity", "Value", "Unit", "Source / note"), widths=(52, 16, 10, 90)):
    B.put(ws, 1, 1, title)
    for j, h in enumerate(cols, 1):
        ws.cell(row=2, column=j, value=h)
    style_header(ws, 2, len(cols))
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[L(j)].width = w


def hdr(ws, r, names):
    for j, h in enumerate(names, 1):
        ws.cell(row=r, column=j, value=h)
    style_header(ws, r, len(names))


def det_text(f):
    return ", ".join(f["detection_dvp"]) or "none"


def build(path=OUT, entries=None):
    case = BC.programme_case()
    imp = BC.s02_import()
    R = M.run(case)
    B = Book()
    entries = entries if entries is not None else BC.all_cases()
    RC = M.cal("CAL_S25_R_C")
    betas = M.cal("CAL_S25_beta")
    lim = M.cal("CAL_S25_AF_limits")

    ws = B.wb.active
    ws.title = "Cover"
    write_cover(ws, code="S25", title="Reliability and DVP", version=M.VERSION,
                purpose="Weibull/B-life translation of the life target (S25.1), success-run sample sizes over the β range with allowed "
                        "failures and the Beyer-Lauster option (S25.2), the damage-equivalent block programme and acceleration factor with "
                        "its limits (S25.3; omission by S02's engine), rig specifications, the DVP&R matrix, the DFMEA template with its "
                        "verification links, the gate-G4 coverage check, and the Weibull fit of test or field data (step 6). "
                        "Illustrative programme on the S02 benchmark car (L11-009): S, O, D and AP ratings are template examples.",
                inputs="R_t, L_t, C (CAL_S25_R_C), β per mode (CAL_S25_beta), t_0 (CAL_S25_t0), L_v, test torque levels; S02 spectrum "
                       "and omission (Imports tab); DVP and DFMEA lines (user); failure/suspension times (user).",
                benchmark="; ".join(f"{e['benchmark']} {e['application'][:60]}: {e['status']}" for e in entries),
                open_cals=[k.name for k in M.list_calibrations()],
                equations=["S25.1", "S25.2", "S25.3"], module="s25_reliability_dvp.py",
                spec=f"03_Sheets/S25_reliability-and-dvp/SPEC.md v{M.SPEC_VERSION}")

    # ---------------------------------------------------------------- Calibrations (numeric components named for the formulas)
    wc = B.wb.create_sheet("Calibrations")
    write_calibrations(wc, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 3
    B.put(wc, r, 1, "Numeric components of the marks (the cells the formulas read)")
    comps = [(f"beta.{m}", f"CAL_S25_beta.{m}", b, "–") for m, b in betas.items()] + [
        ("t0", "CAL_S25_t0", M.cal("CAL_S25_t0"), "km"),
        ("R", "CAL_S25_R_C.R", RC["R"], "–"), ("C", "CAL_S25_R_C.C_component", RC["C_component"], "–"),
        ("C_safety", "CAL_S25_R_C.C_safety", RC["C_safety"], "–"),
        ("AF_gear", "CAL_S25_AF_limits.gear_T_test_over_T_max", lim["gear_T_test_over_T_max"], "–"),
        ("AF_brg", "CAL_S25_AF_limits.bearing_C_over_P_min", lim["bearing_C_over_P_min"], "–"),
        ("omission", "CAL_S25_omission", M.cal("CAL_S25_omission"), "–")]
    for k, (key, label, v, u) in enumerate(comps, start=r + 1):
        B.put(wc, k, 1, label)
        B.put(wc, k, 2, v, "c")
        B.put(wc, k, 3, u)
        B.name("cal." + key, wc, k)
    cr = B.ref

    # ---------------------------------------------------------------- Imports
    wm = B.wb.create_sheet("Imports")
    cols = ["Key", "Value", "Unit", "Source sheet", "Version", "Run id", "Date", "Item"]
    B.put(wm, 1, 1, "Values imported from S02's engine, called inside S25's run (SPEC_CONVENTIONS 'Built means'; run id per RULINGS round 8 "
                    "'Imported results' (c): record = {sheet S02, sheet_version, called_by S25, inputs, outputs})")
    hdr(wm, 2, cols)
    for i, im in enumerate(imp["imports"], start=3):
        for j, k in enumerate(["key", "value", "unit", "source_sheet", "version", "run_id", "date", "item"], 1):
            B.put(wm, i, j, im[k])
        B.name("imp." + im["key"], wm, i)
    wm.column_dimensions["A"].width = 12
    wm.column_dimensions["H"].width = 90
    v = imp["values"]

    # ---------------------------------------------------------------- Inputs
    wi = B.wb.create_sheet("Inputs")
    head(B, wi, "Programme inputs (user; illustrative programme on the S02 benchmark car)")
    kv(B, wi, 3, "L_t life target", case["L_t"], "km", "SPEC §3 example; S02 §7 life", "L_t")
    kv(B, wi, 4, "B10 target (for the R-at-life conversion)", case["B10_target"], "km", "SPEC §3 example 'B10 ≥ 300,000 km'", "B10t")
    kv(B, wi, 5, "L_v of the gear test (DVP-01)", case["L_v_gear"], "–", "illustrative user choice (test twice the life-equivalent block)",
       "Lv_gear")
    kv(B, wi, 6, "R, classic examples", case["classic"]["R"], "–", "SPEC step 2 and §8", "R_cl")
    kv(B, wi, 7, "C (P_A), classic examples", case["classic"]["C"], "–", "SPEC step 2 and §8", "C_cl")
    kv(B, wi, 8, "r allowed failures", case["allowed"]["r"], "–", "SPEC §8 (r = 1 → 38)", "r_af")
    kv(B, wi, 9, "R0 predecessor reliability at P_A 63.2 % (Beyer-Lauster)", case["bayes"]["R0"], "–",
       "illustrative user input (L11-001 p. 7)", "R0")
    kv(B, wi, 10, "ψ previous-information factor", case["bayes"]["psi"], "–", "L11-001 p. 8: 0 = no prior information (gives classic n)",
       "psi")
    kv(B, wi, 11, "C_γ = γ/η, gears 1973-2000 (INFO, not a default)", case["L11015"]["C_gamma"], "–", "L11-015 Table IV p. 21; BACKLOG 259",
       "Cg")
    kv(B, wi, 12, "T_max,customer", v["T_max"], "N m", "from Imports (S02 benchmark car)", "Tmax", formula="=" + B.ref["imp.T_max"])
    kv(B, wi, 13, "k_F (bending; S25's p)", v["k_F"], "–", "from Imports (CAL_S02_exponents)", "kF", formula="=" + B.ref["imp.k_F"])
    kv(B, wi, 14, "k_H (pitting)", v["k_H"], "–", "from Imports (CAL_S02_exponents)", "kH", formula="=" + B.ref["imp.k_H"])
    kv(B, wi, 15, "life hours (240,000 km, customer mix)", v["life_h"], "h", "from Imports (S02 step 2)", "life_h",
       formula="=" + B.ref["imp.life_h"])
    ref = B.ref

    # ---------------------------------------------------------------- Targets
    wt = B.wb.create_sheet("Targets")
    B.put(wt, 1, 1, "Step 1, S25.1: R(t) = exp[-((t - t_0)/η)^β]; η = (L_t - t_0)/(-ln R_t)^(1/β); B_q = t_0 + η(-ln(1-q))^(1/β); "
                    "mean t_0 + η Γ(1 + 1/β). B10 and R-at-life print with the β used (SPEC §9).")
    hdr(wt, 3, ["Mode", "β", "R_t", "L_t [km]", "t_0 [km]", "η [km]", "B10 [km]", "B1 [km]", "mean [km]",
                "R(L_t) from the B10 target", "B10/L_t"])
    tg = {t["mode"]: t for t in R["targets"]}
    for i, m in enumerate(MODES, start=4):
        t = tg[m]
        B.put(wt, i, 1, m)
        B.f(wt, i, 2, "=" + cr["cal.beta." + m], t["beta"])
        B.f(wt, i, 3, "=" + cr["cal.R"], t["R_t"])
        B.f(wt, i, 4, "=" + ref["L_t"], t["L_t"])
        B.f(wt, i, 5, "=" + cr["cal.t0"], t["t0"])
        B.f(wt, i, 6, f"=(D{i}-E{i})/(-LN(C{i}))^(1/B{i})", t["eta"])
        B.f(wt, i, 7, f"=E{i}+F{i}*(-LN(0.9))^(1/B{i})", t["B10"])
        B.f(wt, i, 8, f"=E{i}+F{i}*(-LN(0.99))^(1/B{i})", t["B1"])
        B.f(wt, i, 9, f"=E{i}+F{i}*EXP(GAMMALN(1+1/B{i}))", t["mean"])
        B.f(wt, i, 10, f"=EXP(-((D{i}/({ref['B10t']}/(-LN(0.9))^(1/B{i})))^B{i}))", t["R_at_L_t_from_B10_target"])
        B.f(wt, i, 11, f"=G{i}/D{i}", t["B10"] / t["L_t"])
    r0 = 4 + len(MODES) + 1
    B.put(wt, r0, 1, "INFO: L11-015 three-parameter reading at β = CAL_S25_beta.pitting (t_0 = C_γ η, eq. [3] p. 7). Not a default: "
                     "CAL_S25_t0 stays 0 (BACKLOG 259). Ratios to η.")
    hdr(wt, r0 + 1, ["Quantity", "Value", "Form"])
    bp = betas["pitting"]
    Cg = case["L11015"]["C_gamma"]
    x10, x1 = M.b_life(0.10, bp, 1.0), M.b_life(0.01, bp, 1.0)
    rows = [("B10/η, t_0 = 0", f"=(-LN(0.9))^(1/{cr['cal.beta.pitting']})", x10, "S25.1"),
            ("B10/η, t_0 = C_γ η", f"={ref['Cg']}+B{r0 + 2}", M.b_life(0.10, bp, 1.0, Cg), "S25.1 with t_0"),
            ("B1/η, t_0 = 0", f"=(-LN(0.99))^(1/{cr['cal.beta.pitting']})", x1, "S25.1"),
            ("B1/η, t_0 = C_γ η", f"={ref['Cg']}+B{r0 + 4}", M.b_life(0.01, bp, 1.0, Cg), "S25.1 with t_0"),
            ("B1 three-/two-parameter ratio", f"=B{r0 + 5}/B{r0 + 4}", M.b_life(0.01, bp, 1.0, Cg) / x1, ""),
            ("t_0/B10 of that fit", f"={ref['Cg']}/B{r0 + 3}", Cg / M.b_life(0.10, bp, 1.0, Cg),
             "γ over the three-parameter B10; not the bearing t_0/B10 0.7-0.9 of step 1"),
            ("B10/η at β 1.5 (SPEC §8: 0.2231)", "=(-LN(0.9))^(1/1.5)", M.b_life(0.10, 1.5, 1.0), "S25.1")]
    for k, (lab, fm, val, note) in enumerate(rows, start=r0 + 2):
        B.put(wt, k, 1, lab)
        B.f(wt, k, 2, fm, val)
        B.put(wt, k, 3, note)
    B.name("b10_15", wt, r0 + 8)
    for col, w in zip("ABCDEFGHIJK", (34, 10, 8, 12, 10, 14, 14, 14, 14, 18, 10)):
        wt.column_dimensions[col].width = w

    # ---------------------------------------------------------------- SampleSize
    wsz = B.wb.create_sheet("SampleSize")
    B.put(wsz, 1, 1, "Step 2, S25.2: n = ln(1 - C)/(L_v^β ln R), zero failures; table over β and L_v (SPEC §9: show n for the β range). "
                     "C is the global P_A.")
    kv(B, wsz, 2, "R", RC["R"], "–", "CAL_S25_R_C", "sz.R", formula="=" + cr["cal.R"])
    kv(B, wsz, 3, "C", RC["C_component"], "–", "CAL_S25_R_C component", "sz.C", formula="=" + cr["cal.C"])
    s = case["sample"]
    bl, lvl = s["betas"], s["L_vs"]
    r1 = 5
    B.put(wsz, r1, 1, "n exact")
    B.put(wsz, r1 + len(bl) + 2, 1, "n (rounded up)")
    for blk, top in ((0, r1), (1, r1 + len(bl) + 2)):
        B.put(wsz, top, 2, "β \\ L_v")
        for j, Lv in enumerate(lvl, start=3):
            B.put(wsz, top, j, Lv, "i")
        for i, b in enumerate(bl, start=top + 1):
            B.put(wsz, i, 2, b, "i")
            for j, Lv in enumerate(lvl, start=3):
                n = M.success_run_n(RC["R"], RC["C_component"], Lv, b)
                c = L(j)
                if blk == 0:
                    B.f(wsz, i, j, f"=LN(1-$B$3)/({c}${top}^$B{i}*LN($B$2))", n["n_exact"])
                else:
                    B.f(wsz, i, j, f"=ROUNDUP({c}{i - len(bl) - 2}-1E-9,0)", n["n"])
    r2 = r1 + 2 * (len(bl) + 2) + 1
    B.put(wsz, r2, 1, "Classic examples, allowed failures and the Beyer-Lauster option")
    ncl = M.success_run_n(case["classic"]["R"], case["classic"]["C"])
    kv(B, wsz, r2 + 1, "n, R 0.9, C 0.9, L_v 1 (SPEC §8: 22)", ncl["n"], "–", "S25.2", "n22",
       formula=f"=ROUNDUP(LN(1-{ref['C_cl']})/LN({ref['R_cl']})-1E-9,0)")
    by = R["bayes"]
    kv(B, wsz, r2 + 2, "n Beyer-Lauster, R0, ψ (Inputs), L_v 1, β 1", by["n_exact"], "–",
       "L11-001 pp. 7-8: n = (1/L_v^b)[ln(1-P_A)/ln R - ψ/ln(1/R0)]; assumptions: " + "; ".join(by["assumptions"]), "nbayes",
       formula=f"=(LN(1-{ref['C_cl']})/LN({ref['R_cl']})-{ref['psi']}/LN(1/{ref['R0']}))/1^1")
    af = R["allowed"]
    kv(B, wsz, r2 + 3, "n with r allowed failures (binomial; SPEC §8: 38)", af["n"], "–",
       "smallest n with BINOMDIST(r, n, 1-R, TRUE) ≤ 1 - C, counted over the candidate column", "n38",
       formula=f"={ref['r_af']}+1+COUNTIF(B{r2 + 6}:B{r2 + 5 + N_CAND},\">\"&(1-{ref['C_cl']}))")
    hdr(wsz, r2 + 5, ["candidate n", "P(≤ r failures)"])
    for k in range(N_CAND):
        rr = r2 + 6 + k
        n = af["r"] + 1 + k
        B.f(wsz, rr, 1, f"={ref['r_af']}+1+{k}", n)
        B.f(wsz, rr, 2, f"=BINOMDIST({ref['r_af']},A{rr},1-{ref['R_cl']},TRUE)", M.binomial_tail(n, af["r"], case["allowed"]["R"]))
    wsz.column_dimensions["A"].width = 46
    wsz.column_dimensions["D"].width = 12

    # ---------------------------------------------------------------- TestSpectrum
    wts = B.wb.create_sheet("TestSpectrum")
    B.put(wts, 1, 1, f"Step 3, S25.3 on gear {imp['gear']} of the S02 benchmark car: Σ_j T_j^p N_j (test) = Σ_i T_i^p N_i (life) at the "
                     "governing p = k_F; damage at the other exponent k_H reported (SPEC §9). Life bins from the Imports tab.")
    hdr(wts, 3, ["bin", "T_i [N m]", "N_i [rev]", "t_i [s]", "T^k_F N", "T^k_H N"])
    bins = imp["bins"]
    b0 = 4
    for i, b in enumerate(bins, start=1):
        rr = b0 + i - 1
        B.put(wts, rr, 1, i)
        B.f(wts, rr, 2, "=" + B.ref[f"imp.bin{i}.T"], b["T"])
        B.f(wts, rr, 3, "=" + B.ref[f"imp.bin{i}.N"], b["N"])
        B.f(wts, rr, 4, "=" + B.ref[f"imp.bin{i}.t"], b["time_s"])
        B.f(wts, rr, 5, f"=B{rr}^{ref['kF']}*C{rr}", b["T"] ** v["k_F"] * b["N"])
        B.f(wts, rr, 6, f"=B{rr}^{ref['kH']}*C{rr}", b["T"] ** v["k_H"] * b["N"])
    bl_ = b0 + len(bins) - 1
    rs_ = bl_ + 1
    B.put(wts, rs_, 1, "Σ")
    sums = {"C": sum(b["N"] for b in bins), "D": sum(b["time_s"] for b in bins),
            "E": sum(b["T"] ** v["k_F"] * b["N"] for b in bins), "F": sum(b["T"] ** v["k_H"] * b["N"] for b in bins)}
    for c, val in sums.items():
        B.f(wts, rs_, " ABCDEF".index(c), f"=SUM({c}{b0}:{c}{bl_})", val)
    # block programme cases
    c0 = 8
    B.put(wts, 3, c0, "Block programme (single level)")
    labels = ["T_test/T_max (input)", "T_test [N m]", "N_test [rev]", "AF_cycles = N_life/N_test", "rig speed = Σ N/Σ t [rpm]",
              "T_test [h]", "T_L [h]", "AF = T_L/T_test (S25.3)", "Σ T^k_F N, test (= life)", "pitting damage of the test / life's",
              "limit T_test/T_max ≤ CAL_S25_AF_limits", "limit status", "static/yield and S-N knee (S04)"]
    for k, lab in enumerate(labels, start=5):
        B.put(wts, k, c0, lab)
    for j, (cname, fac) in enumerate(BC.LEVEL_CASES.items()):
        col = c0 + 1 + j
        cl = L(col)
        blk = R["blocks"][cname]
        lv = blk["levels"][0]
        limr = R["limits"][cname][0]
        B.put(wts, 4, col, f"case {cname}")
        B.put(wts, 5, col, fac, "i")
        B.f(wts, 6, col, f"={cl}5*{ref['Tmax']}", lv["T"])
        B.f(wts, 7, col, f"=$E${rs_}/{cl}6^{ref['kF']}", blk["N_test"])
        B.f(wts, 8, col, f"=$C${rs_}/{cl}7", blk["AF_cycles"])
        B.f(wts, 9, col, f"=$C${rs_}/$D${rs_}*60", lv["n_rpm"])
        B.f(wts, 10, col, f"={cl}7/{cl}9*60/3600", blk["T_test_h"])
        B.f(wts, 11, col, f"=$D${rs_}/3600", blk["T_L_h"])
        B.f(wts, 12, col, f"={cl}11/{cl}10", blk["AF"])
        B.f(wts, 13, col, f"={cl}6^{ref['kF']}*{cl}7", blk["D_test"])
        B.f(wts, 14, col, f"={cl}6^{ref['kH']}*{cl}7/$F${rs_}", blk["other_ratio"])
        B.f(wts, 15, col, f"={cl}6/{ref['Tmax']}", limr["value"])
        B.f(wts, 16, col, f'=IF({cl}15<={cr["cal.AF_gear"]}+1E-12,"PASS","FAIL")', limr["status"])
        B.put(wts, 17, col, "NOT_CHECKED (no S04 values for this car)")
        B.name(f"blk.{cname}.T", wts, 6, col)
        B.name(f"blk.{cname}.N", wts, 7, col)
        B.name(f"blk.{cname}.n", wts, 9, col)
        B.name(f"blk.{cname}.h", wts, 10, col)
    # omission per gear
    o0 = 20
    B.put(wts, o0, c0, "Omission (S02 step 9 engine at CAL_S25_omission; Imports): compressed rig time per gear")
    hdr_cells = ["gear", "T_L [h]", "T_c at k_F [h]", "T_c at k_H [h]", "AF_omission k_F", "AF_omission k_H"]
    for j, h in enumerate(hdr_cells):
        wts.cell(row=o0 + 1, column=c0 + j, value=h)
    style_header(wts, o0 + 1, len(hdr_cells), c0)
    om = imp["omission"]
    for k, (g, d) in enumerate(sorted(om.items()), start=o0 + 2):
        B.put(wts, k, c0, g)
        B.f(wts, k, c0 + 1, "=" + B.ref[f"imp.g{g}.T_L"], d["T_L_h"])
        B.f(wts, k, c0 + 2, "=" + B.ref[f"imp.g{g}.T_cF"], d["T_cF_h"])
        B.f(wts, k, c0 + 3, "=" + B.ref[f"imp.g{g}.T_cH"], d["T_cH_h"])
        B.f(wts, k, c0 + 4, f"={L(c0 + 1)}{k}/{L(c0 + 2)}{k}", d["T_L_h"] / d["T_cF_h"])
        B.f(wts, k, c0 + 5, f"={L(c0 + 1)}{k}/{L(c0 + 3)}{k}", d["T_L_h"] / d["T_cH_h"])
    ke = o0 + 1 + len(om)
    ks = ke + 1
    B.put(wts, ks, c0, "Σ gearbox")
    tot = {1: sum(d["T_L_h"] for d in om.values()), 2: sum(d["T_cF_h"] for d in om.values()), 3: sum(d["T_cH_h"] for d in om.values())}
    for j, val in tot.items():
        B.f(wts, ks, c0 + j, f"=SUM({L(c0 + j)}{o0 + 2}:{L(c0 + j)}{ke})", val)
    lo, hi = BC.BAND_RIG_H
    B.put(wts, ks + 1, c0, f"SPEC §7(b) band {lo:.0f}-{hi:.0f} h (unsourced, BACKLOG 259(c))")
    for j in (2, 3):
        x = tot[j]
        B.f(wts, ks + 1, c0 + j, f'=IF(AND({L(c0 + j)}{ks}>={lo},{L(c0 + j)}{ks}<={hi}),"PASS","FAIL")',
            "PASS" if lo <= x <= hi else "FAIL")
    B.name("rig.TcF", wts, ks, c0 + 2)
    B.name("rig.TcH", wts, ks, c0 + 3)
    for col, w in zip("ABCDEFGHIJ", (6, 12, 14, 12, 14, 14, 3, 40, 16, 16)):
        wts.column_dimensions[col].width = w
    wts.column_dimensions["K"].width = 14
    wts.column_dimensions["L"].width = 16
    wts.column_dimensions["M"].width = 16

    # ---------------------------------------------------------------- DVPR (built before Rigs so Rigs can link both ways)
    dvp = R["dvp"]
    wd = B.wb.create_sheet("DVPR")
    wr = B.wb.create_sheet("Rigs")
    B.put(wd, 1, 1, "Step 5 DVP&R matrix: duration = samples × hours per sample (step 4); samples by S25.2 at CAL_S25_R_C (component C) "
                    "with the mode's β and the test's L_v; acceptance from the sheet that owns the failure mode (not 'no failure').")
    dcols = ["ID", "Test", "Purpose", "Specification / procedure", "β used", "L_v", "Samples", "Hours per sample", "Duration [h]",
             "Acceptance quantity", "Acceptance value", "Unit", "Acceptance source", "Failure modes covered", "FMEA IDs", "Status",
             "Report"]
    hdr(wd, 3, dcols)
    beta_of = {"DVP-01": "bending", "DVP-02": "bearing", "DVP-03": "synchro_wear"}
    d0 = 4
    for i, d in enumerate(dvp):
        rr = d0 + i
        B.put(wd, rr, 1, d["id"])
        for j, k in ((2, "test"), (3, "purpose"), (4, "procedure")):
            B.put(wd, rr, j, d[k])
        mode = beta_of.get(d["id"])
        if mode:
            B.f(wd, rr, 5, "=" + cr["cal.beta." + mode], betas[mode])
            B.f(wd, rr, 6, "=" + ref["Lv_gear"], case["L_v_gear"])
            B.f(wd, rr, 7, f"=ROUNDUP(LN(1-{cr['cal.C']})/(F{rr}^E{rr}*LN({cr['cal.R']}))-1E-9,0)", d["samples"])
        else:
            B.put(wd, rr, 5, "–")
            B.put(wd, rr, 6, "–")
            B.put(wd, rr, 7, d["samples"], "i")
        if d["hours_per_sample"] is not None:
            B.f(wd, rr, 8, f"='Rigs'!E{4 + i}", d["hours_per_sample"])
        else:
            B.put(wd, rr, 8, "not supplied")
        B.f(wd, rr, 9, f'=IF(AND(ISNUMBER(G{rr}),ISNUMBER(H{rr})),G{rr}*H{rr},"n/a")',
            d["duration_h"] if d["duration_h"] is not None else "n/a")
        B.put(wd, rr, 10, d["acceptance_quantity"])
        if d["acceptance_value"] is not None:
            B.f(wd, rr, 11, f"='Rigs'!D{4 + i}", d["acceptance_value"])
        else:
            B.put(wd, rr, 11, "not supplied")
        B.put(wd, rr, 12, d["acceptance_unit"])
        B.put(wd, rr, 13, d["acceptance_source"])
        B.put(wd, rr, 14, d["modes"])
        B.put(wd, rr, 15, ", ".join(d["fmea_refs"]))
        B.put(wd, rr, 16, d["status"])
        B.put(wd, rr, 17, d["report"])
    d1 = d0 + len(dvp) - 1
    for col, w in zip("ABCDEFGHIJKLMNOPQ", (9, 40, 30, 40, 8, 6, 9, 14, 12, 40, 16, 8, 26, 34, 14, 10, 10)):
        wd.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Rigs
    B.put(wr, 1, 1, "Rig specifications per DVP line (step 4): torque, speed, cycles and hours per sample from the owning sheet; "
                    "DVP-01 from S25.3 case A × L_v.")
    hdr(wr, 3, ["DVP ID", "Torque [N m]", "Speed [rpm]", "Cycles per sample [rev]", "Hours per sample [h]", "Oil / temperature",
                "Profile", "Instrumentation", "Pass criterion"])
    for i, d in enumerate(dvp):
        rr = 4 + i
        B.f(wr, rr, 1, f"='DVPR'!A{d0 + i}", d["id"])
        if d["id"] == "DVP-01":
            blk = R["blocks"]["A"]
            B.f(wr, rr, 2, "=" + B.ref["blk.A.T"], blk["levels"][0]["T"])
            B.f(wr, rr, 3, "=" + B.ref["blk.A.n"], blk["levels"][0]["n_rpm"])
            B.f(wr, rr, 4, f"={ref['Lv_gear']}*{B.ref['blk.A.N']}", d["acceptance_value"])
            B.f(wr, rr, 5, f"={ref['Lv_gear']}*{B.ref['blk.A.h']}", d["hours_per_sample"])
            B.put(wr, rr, 6, "not supplied (S19/S20 for this car)")
            B.put(wr, rr, 7, "single level, case A of TestSpectrum, repeated L_v times")
            B.put(wr, rr, 8, "torque, speed, oil temperature, vibration/debris for pitting onset")
            B.put(wr, rr, 9, "complete the cycles per sample at T_test (survival of all samples, S25.2)")
        else:
            for j in range(2, 6):
                B.put(wr, rr, j, "not supplied")
            B.put(wr, rr, 6, "not supplied")
            B.put(wr, rr, 7, d["procedure"])
            B.put(wr, rr, 8, "—")
            B.put(wr, rr, 9, d["acceptance_quantity"] + " — value from " + d["acceptance_source"])
    for col, w in zip("ABCDEFGHI", (9, 14, 12, 18, 16, 30, 50, 50, 60)):
        wr.column_dimensions[col].width = w

    # ---------------------------------------------------------------- DFMEA
    wf = B.wb.create_sheet("DFMEA")
    B.put(wf, 1, 1, "Step 5 DFMEA template (AIAG-VDA structure, C11-001 cited; MIL-STD-1629A L11-026 held as the public-domain form). "
                    "S, O, D and AP are illustrative user ratings; AP is an input (the AIAG-VDA AP table is not held). "
                    "The detection cell lists DVP IDs.")
    fcols = ["ID", "Function", "Failure mode", "Effect", "S", "Cause", "O", "Prevention control", "Detection: DVP IDs", "D", "AP",
             "S × O", "Needs a DVP line (S ≥ 8 or AP High)"]
    hdr(wf, 3, fcols)
    fm = case["fmea"]
    cov = R["coverage"]
    f0 = 4
    for i, f in enumerate(fm):
        rr = f0 + i
        for j, k in ((1, "id"), (2, "function"), (3, "failure_mode"), (4, "effect"), (6, "cause"), (8, "prevention")):
            B.put(wf, rr, j, f[k])
        B.put(wf, rr, 5, f["S"], "i")
        B.put(wf, rr, 7, f["O"], "i")
        B.put(wf, rr, 9, det_text(f), "i")
        B.put(wf, rr, 10, f["D"], "i")
        B.put(wf, rr, 11, f["AP"], "i")
        B.f(wf, rr, 12, f"=E{rr}*G{rr}", f["S"] * f["O"])
        B.f(wf, rr, 13, f'=IF(OR(E{rr}>={M.S_THRESHOLD},K{rr}="High"),"yes","no")', "yes" if cov["fmea"][i]["needs_test"] else "no")
    f1 = f0 + len(fm) - 1
    for col, w in zip("ABCDEFGHIJKLM", (8, 28, 30, 22, 5, 26, 5, 22, 18, 5, 8, 7, 22)):
        wf.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Coverage
    wv = B.wb.create_sheet("Coverage")
    B.put(wv, 1, 1, "Step 5 coverage check (gate G4): every failure mode with S ≥ 8 or AP = High has a DVP line; every DVP line has a "
                    "numeric acceptance value derived from a sheet, not 'no failure'.")
    hdr(wv, 3, ["FMEA ID", "Needs a DVP line", "DVP IDs named", "DVP lines found", "Status"])
    for i, fc in enumerate(cov["fmea"]):
        rr = 4 + i
        fr = f0 + i
        B.f(wv, rr, 1, f"='DFMEA'!A{fr}", fc["id"])
        B.f(wv, rr, 2, f"='DFMEA'!M{fr}", "yes" if fc["needs_test"] else "no")
        B.f(wv, rr, 3, f"='DFMEA'!I{fr}&\"\"", det_text(fm[i]))
        B.f(wv, rr, 4, f"=SUMPRODUCT(--ISNUMBER(SEARCH('DVPR'!$A${d0}:$A${d1},C{rr})))", len(fc["dvp_found"]))
        B.f(wv, rr, 5, f'=IF(AND(B{rr}="yes",D{rr}=0),"FAIL","PASS")', fc["status"])
    v0 = 4 + len(fm) + 1
    hdr(wv, v0, ["DVP ID", "Numeric acceptance value", "Derived from a sheet (S<nn>)", "'no failure' wording", "Status"])
    for i, dc in enumerate(cov["dvp"]):
        rr = v0 + 1 + i
        dr = d0 + i
        B.f(wv, rr, 1, f"='DVPR'!A{dr}", dc["id"])
        B.f(wv, rr, 2, f'=IF(ISNUMBER(\'DVPR\'!K{dr}),"yes","no")', "yes" if dc["numeric"] else "no")
        src = f"'DVPR'!M{dr}"
        B.f(wv, rr, 3, f'=IF(OR(ISNUMBER(FIND("S0",{src})),ISNUMBER(FIND("S1",{src})),ISNUMBER(FIND("S2",{src}))),"yes","no")',
            "yes" if dc["sheet_derived"] else "no")
        nof = bool(M.NO_FAILURE.search(str(dvp[i]["acceptance_quantity"] or "")))
        B.f(wv, rr, 4, f'=IF(ISNUMBER(SEARCH("no failure",\'DVPR\'!J{dr})),"yes","no")', "yes" if nof else "no")
        B.f(wv, rr, 5, f'=IF(AND(B{rr}="yes",C{rr}="yes",D{rr}="no"),"PASS","FAIL")', dc["status"])
    ve = v0 + len(cov["dvp"])
    B.put(wv, ve + 2, 1, "Gate G4")
    B.f(wv, ve + 2, 2, f'=IF(COUNTIF(E4:E{ve},"FAIL")=0,"PASS","FAIL")', cov["gate_G4"])
    B.put(wv, ve + 2, 3, "Illustration: DVP-02 to DVP-04 have no acceptance values because S07, S09 and S19 were not run for this car; "
                         "FM-06 (S 9) has no DVP line. The check is meant to fail here.")
    for col, w in zip("ABCDE", (10, 24, 26, 22, 10)):
        wv.column_dimensions[col].width = w

    # ---------------------------------------------------------------- FieldFit
    wx = B.wb.create_sheet("FieldFit")
    B.put(wx, 1, 1, "Step 6 Weibull fit. (1) MIL-HDBK-338B §8.3 example, 20 failures (L11-003 pdf p. 552): Benard ranks, least squares "
                    "on the Weibull plot both ways. (2) NIST §8.4.1.3 (L11-002): 10 failures, 10 suspended at 500 h; modified "
                    "Kaplan-Meier positions (§8.2.1.5, pdf p. 104) and the MLE by Newton iterations.")
    hdr(wx, 3, ["i", "t [h]", "F = (i-0.3)/(n+0.4)", "x = ln t", "y = ln(-ln(1-F))"])
    T = BC.MIL_338B_T
    n = len(T)
    x0 = 4
    for i, t in enumerate(T, start=1):
        rr = x0 + i - 1
        F = (i - 0.3) / (n + 0.4)
        B.put(wx, rr, 1, i)
        B.put(wx, rr, 2, t, "i")
        B.f(wx, rr, 3, f"=(A{rr}-0.3)/(COUNT($B${x0}:$B${x0 + n - 1})+0.4)", F)
        B.f(wx, rr, 4, f"=LN(B{rr})", math.log(t))
        B.f(wx, rr, 5, f"=LN(-LN(1-C{rr}))", math.log(-math.log(1 - F)))
    xe = x0 + n - 1
    rx, ry = M.weibull_fit(T, method="rrx"), M.weibull_fit(T, method="rry")
    g0 = 7
    B.put(wx, 3, g0, "Fit")
    B.put(wx, 3, g0 + 1, "β")
    B.put(wx, 3, g0 + 2, "η [h]")
    B.put(wx, 3, g0 + 3, "B10 [h]")
    B.put(wx, 4, g0, "regression x on y (default)")
    B.f(wx, 4, g0 + 1, f"=1/SLOPE(D{x0}:D{xe},E{x0}:E{xe})", rx["beta"])
    B.f(wx, 4, g0 + 2, f"=EXP(INTERCEPT(D{x0}:D{xe},E{x0}:E{xe}))", rx["eta"])
    B.f(wx, 4, g0 + 3, f"={L(g0 + 2)}4*(-LN(0.9))^(1/{L(g0 + 1)}4)", rx["B10"])
    B.put(wx, 5, g0, "regression y on x")
    B.f(wx, 5, g0 + 1, f"=SLOPE(E{x0}:E{xe},D{x0}:D{xe})", ry["beta"])
    B.f(wx, 5, g0 + 2, f"=EXP(-INTERCEPT(E{x0}:E{xe},D{x0}:D{xe})/{L(g0 + 1)}5)", ry["eta"])
    B.f(wx, 5, g0 + 3, f"={L(g0 + 2)}5*(-LN(0.9))^(1/{L(g0 + 1)}5)", ry["B10"])
    B.put(wx, 6, g0, "MIL-HDBK-338B printed: β 1.53, η 739.41 h")
    B.name("fit.rrx.beta", wx, 4, g0 + 1)
    B.name("fit.rrx.eta", wx, 4, g0 + 2)
    # NIST censored set
    n0 = xe + 3
    B.put(wx, n0, 1, "NIST §8.2.2.1 / §8.4.1.3 data: modified Kaplan-Meier positions R = (n+0.7)/(n+0.4) Π (n-j+0.7)/(n-j+1.7)")
    hdr(wx, n0 + 1, ["j", "t [h]", "failed (1/0)", "factor", "Π", "F (failures)"])
    units = sorted([(t, 1) for t in BC.NIST_T] + [(t, 0) for t in BC.NIST_S], key=lambda u: (u[0], -u[1]))
    nn = len(units)
    pp = M.plotting_positions(BC.NIST_T, BC.NIST_S)
    prod, kf = 1.0, 0
    u0 = n0 + 2
    for j, (t, fl) in enumerate(units, start=1):
        rr = u0 + j - 1
        fac = (nn - j + 0.7) / (nn - j + 1.7) if fl else 1.0
        prod *= fac
        B.put(wx, rr, 1, j)
        B.put(wx, rr, 2, t, "i")
        B.put(wx, rr, 3, fl, "i")
        B.f(wx, rr, 4, f"=IF(C{rr}=1,(COUNT($B${u0}:$B${u0 + nn - 1})-A{rr}+0.7)/(COUNT($B${u0}:$B${u0 + nn - 1})-A{rr}+1.7),1)", fac)
        B.f(wx, rr, 5, f"=D{rr}" if j == 1 else f"=E{rr - 1}*D{rr}", prod)
        if fl:
            B.f(wx, rr, 6, f"=1-(COUNT($B${u0}:$B${u0 + nn - 1})+0.7)/(COUNT($B${u0}:$B${u0 + nn - 1})+0.4)*E{rr}", pp[kf]["F"])
            kf += 1
    ue = u0 + nn - 1
    B.name("fit.pp10", wx, u0 + len(BC.NIST_T) - 1, 6)
    # MLE Newton iterations
    m0 = ue + 3
    rng_t, rng_f = f"$B${u0}:$B${ue}", f"$C${u0}:$C${ue}"
    B.put(wx, m0, 1, "MLE with right censoring, Newton on g(β) = Σt^β ln t/Σt^β - 1/β - mean(ln t_fail); η = (Σt^β/r)^(1/β)")
    hdr(wx, m0 + 1, ["k", "β_k", "Σ t^β", "Σ t^β ln t", "Σ t^β (ln t)²", "g", "g'", "β_k+1"])
    tr = M.weibull_mle_trace(BC.NIST_T, BC.NIST_S, BETA0_MLE, N_NEWTON)
    mean_cell = f"(SUMPRODUCT({rng_f},LN({rng_t}))/SUM({rng_f}))"
    for k, it in enumerate(tr):
        rr = m0 + 2 + k
        B.put(wx, rr, 1, k)
        if k == 0:
            B.put(wx, rr, 2, BETA0_MLE, "i")
        else:
            B.f(wx, rr, 2, f"=H{rr - 1}", it["beta"])
        B.f(wx, rr, 3, f"=SUMPRODUCT({rng_t}^B{rr})", it["S0"])
        B.f(wx, rr, 4, f"=SUMPRODUCT({rng_t}^B{rr}*LN({rng_t}))", it["S1"])
        B.f(wx, rr, 5, f"=SUMPRODUCT({rng_t}^B{rr}*LN({rng_t})^2)", it["S2"])
        B.f(wx, rr, 6, f"=D{rr}/C{rr}-1/B{rr}-{mean_cell}", it["g"])
        B.f(wx, rr, 7, f"=(E{rr}*C{rr}-D{rr}^2)/C{rr}^2+1/B{rr}^2", it["dg"])
        B.f(wx, rr, 8, f"=B{rr}-F{rr}/G{rr}", it["beta_next"])
    me = m0 + 2 + len(tr) - 1
    bm = tr[-1]["beta_next"]
    allt = BC.NIST_T + BC.NIST_S
    eta_m = (sum(t ** bm for t in allt) / len(BC.NIST_T)) ** (1 / bm)
    kv(B, wx, me + 2, "β (MLE)", bm, "–", "NIST printed 1.7208", "fit.mle.beta", formula=f"=H{me}")
    kv(B, wx, me + 3, "η (MLE)", eta_m, "h", "NIST printed 606.5280", "fit.mle.eta",
       formula=f"=(SUMPRODUCT({rng_t}^B{me + 2})/SUM({rng_f}))^(1/B{me + 2})")
    for col, w in zip("ABCDEFGHIJ", (6, 10, 20, 12, 18, 14, 30, 14, 14, 14)):
        wx.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Benchmark
    wk = B.wb.create_sheet("Benchmark")
    cols = ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
    B.put(wk, 1, 1, "Benchmark rows: rows computed on this workbook are live links (deviation and status are formulas); "
                    "the rest is the run record (results/S25.json)")
    hdr(wk, 3, cols)
    recs = {ch["name"]: ch for e in entries for ch in e["checks"]}
    live = [("β, MIL-HDBK-338B 20 failures, median-rank regression x on y (1.53)", B.ref["fit.rrx.beta"], "rel"),
            ("η, MIL-HDBK-338B, regression x on y (739.41 h)", B.ref["fit.rrx.eta"], "rel"),
            ("β, NIST 10 failures + 10 suspended at 500 h, MLE (1.7208)", B.ref["fit.mle.beta"], "rel"),
            ("η, NIST, MLE (606.5280 h)", B.ref["fit.mle.eta"], "rel"),
            ("plotting position F(t_10), NIST §8.2.2.1 (0.475)", B.ref["fit.pp10"], "rel"),
            ("n, R 0.9, C 0.9, L_v 1 (SPEC step 2/§8: 22)", B.ref["n22"], "rel"),
            ("n, one failure allowed, R 0.9, C 0.9 (SPEC §8: 38)", B.ref["n38"], "rel"),
            ("B10/η at β 1.5 (SPEC §8: 0.2231)", B.ref["b10_15"], "rel"),
            ("Σ_gears compressed rig time, omission at k_H (pitting) [h]", B.ref["rig.TcH"], "range"),
            ("Σ_gears compressed rig time, omission at k_F (bending) [h]", B.ref["rig.TcF"], "range")]
    tols = {"β, MIL-HDBK-338B 20 failures, median-rank regression x on y (1.53)": BC.TOL_FIT,
            "η, MIL-HDBK-338B, regression x on y (739.41 h)": BC.TOL_FIT, "β, NIST 10 failures + 10 suspended at 500 h, MLE (1.7208)":
            BC.TOL_FIT, "η, NIST, MLE (606.5280 h)": BC.TOL_FIT, "plotting position F(t_10), NIST §8.2.2.1 (0.475)": 0.002,
            "n, R 0.9, C 0.9, L_v 1 (SPEC step 2/§8: 22)": 0.0, "n, one failure allowed, R 0.9, C 0.9 (SPEC §8: 38)": 0.0,
            "B10/η at β 1.5 (SPEC §8: 0.2231)": 0.0005}
    r = 4
    for name, cref, kind in live:
        rec = recs[name]
        B.put(wk, r, 1, name)
        B.f(wk, r, 2, "=" + cref, rec["ours"])
        if kind == "rel":
            pub = rec["public"]
            B.put(wk, r, 3, pub)
            B.f(wk, r, 4, f"=B{r}/C{r}-1", rec["ours"] / pub - 1)
            B.put(wk, r, 5, tols[name])
            B.f(wk, r, 6, f'=IF(ABS(D{r})<=E{r}+1E-12,"PASS","FAIL")', rec["status"])
        else:
            B.put(wk, r, 3, "band")
            B.put(wk, r, 4, "n/a")
            B.put(wk, r, 5, f"[{lo:.0f}, {hi:.0f}]")
            B.f(wk, r, 6, f'=IF(AND(B{r}>={lo},B{r}<={hi}),"PASS","FAIL")', rec["status"])
        B.put(wk, r, 7, rec["note"])
        r += 1
    names = {x[0] for x in live}
    r += 2
    B.put(wk, r, 1, "Run record (other rows)")
    r += 1
    for e in entries:
        B.put(wk, r, 1, f"{e['benchmark']} · {e['application']} — {e['status']}")
        r += 1
        for ch in e["checks"]:
            if ch["name"] in names:
                continue
            for j, k in enumerate(["name", "ours", "public", "deviation", "tolerance", "status", "note"], 1):
                val = ch[k]
                wk.cell(row=r, column=j, value=json.dumps(val) if isinstance(val, (dict, list, bool)) else val)
            r += 1
    wk.column_dimensions["A"].width = 70
    wk.column_dimensions["G"].width = 90

    order = ["Cover", "Inputs", "Targets", "SampleSize", "TestSpectrum", "Rigs", "DVPR", "DFMEA", "Coverage", "FieldFit", "Benchmark",
             "Calibrations", "Imports"]
    B.wb._sheets = [B.wb[t] for t in order]
    if path:
        B.wb.save(path)
    return B, R


def formula_counts(B):
    return {ws.title: sum(1 for row in ws.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("="))
            for ws in B.wb.worksheets}


def save(entries=None, path=OUT):
    build(path=path, entries=entries)
    return path


if __name__ == "__main__":
    B, _ = build()
    print(OUT)
    print(formula_counts(B))
