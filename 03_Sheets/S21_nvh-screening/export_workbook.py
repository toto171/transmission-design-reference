"""Writes S21_nvh-screening.xlsx from the module. Every computed cell is a live formula registered with the module's value
(`Book.expect`); the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC §10 'Workbook:' line, compared as a set): Cover, Inputs, Orders, Campbell (chart), Coincidences, Whine, Rattle, Clunk,
EDrive, TestMatrix, Benchmark, Calibrations; plus Imports (S11 and S14 engine values; SPEC_CONVENTIONS 'Built means', ignored by the
tab-set check)."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s21_nvh as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S21_nvh-screening.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S21.json")
TABS = ["Cover", "Inputs", "Imports", "Orders", "Campbell", "Coincidences", "Whine", "Rattle", "Clunk", "EDrive", "TestMatrix", "Benchmark", "Calibrations"]


class Book:
    def __init__(self):
        self.wb = Workbook()
        self.wb.remove(self.wb.active)
        self.expect = {}

    def sheet(self, t):
        return self.wb.create_sheet(t)

    def put(self, ws, r, c, v, inp=False):
        cell = ws.cell(row=r, column=c, value=v)
        if inp:
            mark_input(cell)
        return cell

    def f(self, ws, r, c, formula, expected):
        cell = ws.cell(row=r, column=c, value=formula)
        self.expect[(ws.title, cell.coordinate)] = expected
        return cell

    def name(self, nm, ws, r, c=2):
        from openpyxl.utils import get_column_letter
        define_name(self.wb, nm, ws.title, f"${get_column_letter(c)}${r}")


def header(B, ws, r, cols):
    for j, h in enumerate(cols, 1):
        ws.cell(row=r, column=j, value=h)
    style_header(ws, r, len(cols))


def bench_summary(entries=None):
    if entries is None:
        try:
            with open(RESULTS, encoding="utf-8") as fh:
                entries = json.load(fh)["runs"]
        except OSError:
            return "not yet run"
    return "; ".join(f"{e['benchmark']} {e['application'][:50]}: {e['status']}" for e in entries)


def yn(b):
    return "FLAG" if b else ""


def bench_record(B, bw, entries, r0):
    """Run record (results/S21.json) with the deviation and status cells live (Fable-2 §236(e)); I, J hold the numeric tolerance or the range
    ends. INFO and NOT_RUN rows (no 'ours') keep the recorded status as text. Every live cell is registered with the recorded value, so the
    agreement test checks that the recalculated status equals the recorded one."""
    header(B, bw, r0, ["Benchmark · application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note", "Tol (rel) / lo", "hi"])
    r = r0 + 1
    for e in entries:
        for ck in e["checks"]:
            tol, ours, pub, st = ck["tolerance"], ck["ours"], ck["public"], ck["status"]
            vals = [f"{e['benchmark']} · {e['application']}", ck["name"], ours, pub, None, tol, None, ck["note"]]
            for j, v in enumerate(vals, 1):
                bw.cell(row=r, column=j, value=json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list, tuple)) else v)
            num = isinstance(ours, (int, float)) and not isinstance(ours, bool)
            if st not in ("PASS", "FAIL") or ours is None:
                bw.cell(row=r, column=7, value=st)
            elif num and isinstance(tol, str) and tol.startswith("±") and isinstance(pub, (int, float)) and pub:
                bw.cell(row=r, column=9, value=float(tol[1:].replace("%", "").strip()) / 100.0)
                B.f(bw, r, 5, f"=C{r}/D{r}-1", ours / pub - 1.0)
                B.f(bw, r, 7, f'=IF(ABS(E{r})<=I{r},"PASS","FAIL")', st)
            elif num and isinstance(tol, str) and tol.startswith("["):
                lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
                bw.cell(row=r, column=9, value=lo); bw.cell(row=r, column=10, value=hi)
                B.f(bw, r, 7, f'=IF(AND(OR(I{r}="",C{r}>=I{r}),OR(J{r}="",C{r}<=J{r})),"PASS","FAIL")', st)
            elif isinstance(ours, bool):
                B.f(bw, r, 7, f'=IF(C{r},"PASS","FAIL")', st)
            else:
                bw.cell(row=r, column=7, value=st)
            r += 1
    return r


def build(path=OUT, entries=None):
    case = BC.workbook_case()
    R = M.run(case)
    B = Book()
    s11, s14 = case["s11"], case["s14"]
    for t in TABS:
        B.sheet(t)
    cov, inp, imp = B.wb["Cover"], B.wb["Inputs"], B.wb["Imports"]
    write_cover(cov, code="S21", title="NVH screening", version=f"{M.VERSION} (SPEC v{M.SPEC_VERSION})",
                purpose="Screens gear whine, rattle/clunk and e-drive tonal noise before any test: order map, coincidences, targets; "
                        "a screening sheet, not a sound-pressure prediction.",
                inputs="Inputs tab (blue cells); S11 DMF values and S14 8HP speeds on the Imports tab",
                benchmark=bench_summary(entries), open_cals=[c.name for c in M.list_calibrations()],
                equations=["S21.1", "S21.2", "S21.3", "S21.4", "step 6 plate estimate"], module="s21_nvh.py",
                spec="03_Sheets/S21_nvh-screening/SPEC.md")

    # ---------------------------------------------------------------- Calibrations (named cells)
    cw = B.wb["Calibrations"]
    write_calibrations(cw, M.CALIBRATIONS)
    for i, c in enumerate(M.CALIBRATIONS.values(), start=2):
        if c.default is None:
            cw.cell(row=i, column=2, value=None)
        B.name(c.name, cw, i)
    r = len(M.CALIBRATIONS) + 3
    cw.cell(row=r - 1, column=1, value="Numeric sub-values of the marks above (named <mark>_<key>; formulas read these)")
    for c in M.CALIBRATIONS.values():
        if isinstance(c.default, dict):
            for k, v in c.default.items():
                cw.cell(row=r, column=1, value=f"{c.name}.{k}")
                mark_calibrate(cw.cell(row=r, column=2, value=v))
                cw.cell(row=r, column=3, value=c.unit)
                cw.cell(row=r, column=4, value=f"{k} value of {c.name}")
                B.name(f"{c.name}_{k}", cw, r)
                r += 1

    # ---------------------------------------------------------------- Inputs
    header(B, inp, 1, ["Input", "Value", "Unit", "Source"])
    rows = [("in_n_min", "input speed range, low", case["n_range"][0], "rpm", "case input (illustrative; S01 supplies)"),
            ("in_n_max", "input speed range, high", case["n_range"][1], "rpm", "case input (illustrative; S01 supplies)"),
            ("in_k_order", "engine excitation order k_order", case["k_order"], "-", "L11-045 p. 74: 2nd engine order"),
            ("in_n_e", "engine speed examined n_e", case["n_e"], "rpm", "L11-045 p. 74: base speed 1,400 rpm"),
            ("in_engine", "engine type for the CAL_S21_engine_irreg default (petrol / diesel)", case["engine"], "-",
             "four-cylinder; L11-045 pp. 16–17 limits 500 / 1,000 rad/s² (illustrative choice)"),
            ("in_th_ddot", "θ̈ at the gearbox input, given directly (blank: next route)", case["th_ddot"], "rad/s2",
             "user / test (route 1, RULINGS round 12 §275(c))"),
            ("in_theta_hat", "θ̂ torsional amplitude at the gearbox input (blank: next route)", case["theta_hat"], "rad", "S11 / test (route 2)"),
            ("in_th_ddot_1", "θ̈_1 primary (crank) amplitude (blank: CAL default)", case["th_ddot_1"], "rad/s2", "engine data (route 3, with S11's TR(f_e))"),
            ("in_a", "panel side a", case["panel"]["a_mm"], "mm", "case input (illustrative; S22 supplies)"),
            ("in_b", "panel side b", case["panel"]["b_mm"], "mm", "case input (illustrative; S22 supplies)"),
            ("in_h", "panel thickness h", case["panel"]["h_mm"], "mm", "case input (illustrative; S22 supplies)"),
            ("in_E", "Young's modulus E", case["panel"]["E_GPa"], "GPa", "case input (die-cast Al, illustrative; S24 supplies)"),
            ("in_nu", "Poisson ratio ν", case["panel"]["nu"], "-", "case input (illustrative; S24 supplies)"),
            ("in_rho", "density ρ", case["panel"]["rho"], "kg/m3", "case input (illustrative; S24 supplies)"),
            ("in_J_crank", "crank-train inertia J_crank (input, no default; blank: J_e = J_1 + J_2, flagged)", case["J_parts"]["J_crank"], "kg m2",
             "user (RULINGS round 12 §275(i))"),
            ("in_J_eng", "S01 J_eng 'engine and clutch inertia' (used alone, never with the sum)", case["J_parts"]["J_eng"], "kg m2", "S01 (blank here)"),
            ("in_J_in", "gearbox input-side inertia J_in", case["shuffle"]["J_in"], "kg m2", "case input (illustrative; S11/S13)"),
            ("in_i_k", "engaged-gear ratio i_k", case["shuffle"]["i_k"], "-", "case input (illustrative; S03)"),
            ("in_i_fd", "final-drive ratio i_fd", case["shuffle"]["i_fd"], "-", "case input (illustrative; S08)"),
            ("in_m", "vehicle mass m", case["shuffle"]["m"], "kg", "case input (illustrative; S01)"),
            ("in_r_dyn", "dynamic tyre radius r_dyn", case["shuffle"]["r_dyn"], "m", "case input (illustrative; S01)"),
            ("in_J_wh", "wheel inertia J_wheels", case["shuffle"]["J_wheels"], "kg m2", "case input (illustrative; S01)"),
            ("in_k_shaft", "driveshaft stiffness at the wheel", case["shuffle"]["k_list"][0], "Nm/rad", "case input (illustrative; S06)"),
            ("in_k_half", "halfshafts stiffness at the wheel", case["shuffle"]["k_list"][1], "Nm/rad", "case input (illustrative; S06/S08)"),
            ("in_k_tyre", "tyre stiffness at the wheel k_tyre", None, "Nm/rad", "CAL_S21_k_tyre: no default; blank = S21.4 not evaluated"),
            ("in_J_eff", "effective inertia at lash crossing J_eff", case["J_eff"], "kg m2", "case input (illustrative)"),
            ("in_dthd", "speed difference at lash crossing Δθ̇", case["dtheta_dot"], "rad/s",
             "input from a driveline simulation or test (L11-099; RULINGS round 12 §275(e)); illustrative value"),
            ("in_n_idle", "engine idle speed (start of the engine-order-½ check range)", case["n_e_range"][0], "rpm", "S11 §8 case idle 700 rpm (S01 supplies)"),
            ("in_n_e_max", "engine speed range, high", case["n_e_range"][1], "rpm", "case input (illustrative; S01 supplies)"),
            ("in_pp", "motor pole pairs p", case["pole_pairs"], "-", "case input (illustrative; S17)")]
    for r, (nm, lab, v, u, src) in enumerate(rows, start=2):
        B.put(inp, r, 1, lab); B.put(inp, r, 2, v, True); B.put(inp, r, 3, u); B.put(inp, r, 4, src)
        B.name(nm, inp, r)
    inp.column_dimensions["A"].width = 44; inp.column_dimensions["D"].width = 60

    # ---------------------------------------------------------------- Imports
    header(B, imp, 1, ["Value name", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by"])
    r = 2
    for k, v in s11["values"].items():
        for j, x in enumerate([f"S11 dmf {k}", v, s11["units"][k], "S11", s11["version"], s11["run_id"], s11["date"], "S21"], 1):
            imp.cell(row=r, column=j, value=x)
        B.name(f"imp_{k}", imp, r)
        r += 1
    zref, wref = {}, {}
    for k, z in s14["sets"].items():
        for key in ("z_s", "z_r", "n_p"):
            for j, x in enumerate([f"S14 B3 {k} {key} (synthesised)", z[key], "teeth", "S14", s14["version"], s14["row_run_id"], s14["row_date"], "S21 (results row)"], 1):
                imp.cell(row=r, column=j, value=x)
            zref[(k, key)] = f"Imports!$B${r}"
            r += 1
    for g, ss in s14["speeds"].items():
        for k, w in ss.items():
            for m in ("s", "r", "c"):
                for j, x in enumerate([f"S14 gear {g} {k} ω_{m} per unit input", w[m], "-", "S14", s14["version"], s14["run_id"], s14["date"], "S21"], 1):
                    imp.cell(row=r, column=j, value=x)
                wref[(g, k, m)] = f"Imports!$B${r}"
                r += 1
    imp.column_dimensions["A"].width = 40; imp.column_dimensions["F"].width = 16

    # ---------------------------------------------------------------- Orders
    od = B.wb["Orders"]
    B.put(od, 1, 1, "S21.1 planetary mesh orders per input revolution from S14's speeds: q_r = z_r |ω_r − ω_c|, q_s = z_s |ω_s − ω_c|; f = q n/60")
    header(B, od, 2, ["Gear", "Set", "z_s", "z_r", "ω_s", "ω_r", "ω_c", "q_r", "q_s", "check", "q_c", "f at n_min [Hz]", "f at n_max [Hz]"])
    qref = {}
    for i, o in enumerate(case["order_map"], start=3):
        B.put(od, i, 1, o["gear"]); B.put(od, i, 2, o["set"])
        B.f(od, i, 3, "=" + zref[(o["set"], "z_s")], o["z_s"]); B.f(od, i, 4, "=" + zref[(o["set"], "z_r")], o["z_r"])
        for c, m, key in ((5, "s", "w_s"), (6, "r", "w_r"), (7, "c", "w_c")):
            B.f(od, i, c, "=" + wref[(o["gear"], o["set"], m)], o[key])
        B.f(od, i, 8, f"=D{i}*ABS(F{i}-G{i})", o["q_r"]); B.f(od, i, 9, f"=C{i}*ABS(E{i}-G{i})", o["q_s"])
        B.f(od, i, 10, f'=IF(ABS(H{i}-I{i})<=1E-9*MAX(1,H{i}),"OK","MISMATCH")', "OK")
        B.f(od, i, 11, f"=ABS(G{i})", o["q_c"])
        B.f(od, i, 12, f"=H{i}*in_n_min/60", o["q_r"] * case["n_range"][0] / 60)
        B.f(od, i, 13, f"=H{i}*in_n_max/60", o["q_r"] * case["n_range"][1] / 60)
        qref[(o["gear"], o["set"])] = f"Orders!$H${i}"
    last_od = 2 + len(case["order_map"])
    r = last_od + 2
    B.put(od, r, 1, "engine order f_e = k_order n_e/60 [Hz]"); B.f(od, r, 2, "=in_k_order*in_n_e/60", R["f_e"]); B.name("f_e", od, r)

    # ---------------------------------------------------------------- Rattle (before Coincidences: f_e, panel f_1 names)
    ra = B.wb["Rattle"]
    ex = R["excitation"]
    B.put(ra, 1, 1, "S21.3 rattle criterion: M_r = (T_drag,i/J_i)/|θ̈| ≥ CAL_S21_rattle_margin; θ̈ = the engine-order angular-acceleration amplitude at "
                    "the gearbox input (RULINGS round 12 §275(c)). Routes in order: θ̈ given; θ̂ given; θ̈_1 given (× S11's TR(f_e)); else CAL_S21_engine_irreg.")
    th_r = "" if case["theta_hat"] is None else M.theta_ddot(R["f_e"], case["theta_hat"])
    tr_r = "" if case["th_ddot_1"] is None else case["TR"] * case["th_ddot_1"]
    B.put(ra, 3, 1, "route θ̂: (2π f_e)² θ̂ [rad/s²] (blank when θ̂ is not given)")
    B.f(ra, 3, 2, '=IF(ISNUMBER(in_theta_hat),(2*PI()*f_e)^2*in_theta_hat,"")', th_r)
    B.put(ra, 4, 1, "TR(f_e): S11.5 transmissibility at f_e (S11 engine call, Imports)"); B.f(ra, 4, 2, "=imp_TR_fe", case["TR"])
    B.put(ra, 5, 1, "route TR: TR(f_e) θ̈_1 [rad/s²] (blank when θ̈_1 is not given)"); B.f(ra, 5, 2, '=IF(ISNUMBER(in_th_ddot_1),B4*in_th_ddot_1,"")', tr_r)
    B.put(ra, 6, 1, "CAL_S21_engine_irreg for the engine type [rad/s²] (L11-045 pp. 16–17, DMF secondary side)")
    B.f(ra, 6, 2, '=IF(in_engine="diesel",CAL_S21_engine_irreg_diesel,CAL_S21_engine_irreg_petrol)', M.cal("CAL_S21_engine_irreg")[case["engine"]])
    B.put(ra, 7, 1, "θ̈ used [rad/s²]"); B.f(ra, 7, 2, "=IF(ISNUMBER(in_th_ddot),in_th_ddot,IF(ISNUMBER(B3),B3,IF(ISNUMBER(B5),B5,B6)))", ex["th_ddot"])
    B.name("th_ddot", ra, 7)
    B.put(ra, 8, 1, "route that set θ̈")
    B.f(ra, 8, 2, f'=IF(ISNUMBER(in_th_ddot),"{M.ROUTE_INPUT}",IF(ISNUMBER(B3),"{M.ROUTE_THETA_HAT}",IF(ISNUMBER(B5),"{M.ROUTE_TR}",'
                  f'"CAL_S21_engine_irreg ("&in_engine&")")))', ex["route"])
    B.put(ra, 9, 1, "n_e inside coast 1,000–2,000 rpm"); B.f(ra, 9, 2, '=IF(AND(in_n_e>=1000,in_n_e<=2000),"yes","no")', "yes")
    header(B, ra, 11, ["Loose gear", "J_i [kg m2]", "T_drag,i [Nm]", "T_drag/J [rad/s2]", "M_r", "rattles (M_r < 1)", "M_r ≥ margin", "source"])
    ra0 = 12
    for i, (g, res) in enumerate(zip(case["loose_gears"], R["rattle"]), start=ra0):
        B.put(ra, i, 1, g["name"]); B.put(ra, i, 2, g["J"], True); B.put(ra, i, 3, g["T_drag"], True)
        B.f(ra, i, 4, f"=C{i}/B{i}", res["threshold"]); B.f(ra, i, 5, f"=D{i}/ABS(th_ddot)", res["M_r"])
        B.f(ra, i, 6, f'=IF(E{i}<1,"RATTLES","")', "RATTLES" if res["rattles"] else "")
        B.f(ra, i, 7, f'=IF(E{i}>=CAL_S21_rattle_margin,"ok","")', "ok" if res["ok"] else "")
        B.put(ra, i, 8, "J: L11-092 Table 5 (book III-8.24); T_drag illustrative")
    ra_last = ra0 - 1 + len(case["loose_gears"])
    ra.column_dimensions["A"].width = 60

    # ---------------------------------------------------------------- Coincidences
    co = B.wb["Coincidences"]
    B.put(co, 1, 1, "Step 1 coincidences: window [60 f_lo (1 − band)/q, 60 f_hi (1 + band)/q] ∩ [n_min, n_max]; FLAG when non-empty and w_time > 0")
    B.put(co, 2, 1, "housing panel f_1 (step 6) [Hz]")
    B.f(co, 2, 2, "=PI()/2*((1/(in_a/1000))^2+(1/(in_b/1000))^2)*SQRT((in_E*1E9*(in_h/1000)^3/(12*(1-in_nu^2)))/(in_rho*in_h/1000))", R["housing"]["f_1"])
    B.name("f_pan", co, 2)
    B.put(co, 3, 1, "plate stiffness D [Nm]"); B.f(co, 3, 2, "=in_E*1E9*(in_h/1000)^3/(12*(1-in_nu^2))", R["housing"]["D"])
    modes = [("housing panel f_1 (step 6)", "f_pan", "f_pan", R["housing"]["f_1"], R["housing"]["f_1"]),
             ("DMF f_res (S11)", "imp_f_res", "imp_f_res", s11["values"]["f_res"], s11["values"]["f_res"]),
             ("DMF f_res,2 (S11)", "imp_f_res_2", "imp_f_res_2", s11["values"]["f_res_2"], s11["values"]["f_res_2"]),
             ("driveline torsional band", "40", "80", 40.0, 80.0)]
    mlist = [{"name": n, "f_lo": lo, "f_hi": hi} for n, _, _, lo, hi in modes]
    allr = M.coincidences(case["lines"], mlist, case["n_range"], all_rows=True)
    header(B, co, 5, ["Order line", "Gear", "harmonic", "q", "w_time", "Mode", "f_lo [Hz]", "f_hi [Hz]", "n_lo [rpm]", "n_hi [rpm]", "flag",
                      "n_cross [rpm]", "severity rank"])
    B.put(co, 4, 12, "rank of the flagged rows: w_time descending, then harmonic, then n_cross, ties in row order (RULINGS round 12 §275(b))")
    i = 6
    k = 0
    cl_ = 5 + len(allr)
    K_, E_, C_, L_ = (f"{x}$6:{x}${cl_}" for x in "KECL")
    for L in case["lines"]:
        g, st = L["gear"], L["name"].split()[1]
        for (mn, flo, fhi, _, _) in modes:
            row = allr[k]; k += 1
            B.put(co, i, 1, L["name"]); B.put(co, i, 2, g); B.put(co, i, 3, L["harmonic"], True)
            B.f(co, i, 4, f"=C{i}*{qref[(g, st)]}", row["q"]); B.put(co, i, 5, L["w_time"], True); B.put(co, i, 6, mn)
            B.f(co, i, 7, "=" + flo, mlist[[m[0] for m in modes].index(mn)]["f_lo"])
            B.f(co, i, 8, "=" + fhi, mlist[[m[0] for m in modes].index(mn)]["f_hi"])
            B.f(co, i, 9, f"=MAX(60*G{i}*(1-CAL_S21_coinc_band)/D{i},in_n_min)", row["n_lo"])
            B.f(co, i, 10, f"=MIN(60*H{i}*(1+CAL_S21_coinc_band)/D{i},in_n_max)", row["n_hi"])
            B.f(co, i, 11, f'=IF(AND(I{i}<=J{i},E{i}>0),"FLAG","")', yn(row["flag"]))
            B.f(co, i, 12, f"=60*0.5*(G{i}+H{i})/D{i}", row["n_cross"])
            B.f(co, i, 13, f'=IF(K{i}="FLAG",1+SUMPRODUCT(({K_}="FLAG")*(({E_}>E{i})+({E_}=E{i})*({C_}<C{i})+({E_}=E{i})*({C_}=C{i})*({L_}<L{i})'
                           f'+({E_}=E{i})*({C_}=C{i})*({L_}=L{i})*(ROW({L_})<ROW(L{i})))),"")', row["severity_rank"])
            i += 1
    co_last = i - 1
    i += 1
    B.put(co, i, 1, "Step 3 order-½ check (CAL_S21_subharmonic, n = 2 only, RULINGS round 12 §275(d)): flag |f_mode/(f_exc/2) − 1| ≤ band, f_exc = f_e"); i += 1
    header(B, co, i, ["Mode", "f_mode [Hz]", "n", "f_exc/n [Hz]", "deviation", "flag"]); i += 1
    srcs = {"DMF f_res (S11)": "=imp_f_res", "DMF f_res,2 (S11)": "=imp_f_res_2", "driveline 40 Hz": "=40"}
    for s in R["subharmonic"]:
        B.put(co, i, 1, s["mode"]); B.f(co, i, 2, srcs[s["mode"]], s["f_mode"]); B.put(co, i, 3, s["n"])
        B.f(co, i, 4, f"=f_e/C{i}", s["f_target"]); B.f(co, i, 5, f"=B{i}/D{i}-1", s["dev"])
        B.f(co, i, 6, f'=IF(ABS(E{i})<=CAL_S21_coinc_band,"FLAG","")', yn(s["flag"])); i += 1
    co.column_dimensions["A"].width = 40; co.column_dimensions["F"].width = 28

    # ---------------------------------------------------------------- Campbell
    cb = B.wb["Campbell"]
    B.put(cb, 1, 1, "Campbell diagram: fundamental mesh order lines f = q n/60 (Orders) and mode lines; SVG from s21_nvh.campbell()")
    header(B, cb, 2, ["Line", "f at n_min [Hz]", "f at n_max [Hz]"])
    B.put(cb, 3, 1, "n [rpm]"); B.f(cb, 3, 2, "=in_n_min", case["n_range"][0]); B.f(cb, 3, 3, "=in_n_max", case["n_range"][1])
    i = 4
    fund = [o for o in case["order_map"] if o["q_r"] > 1e-9]
    for o in fund:
        B.put(cb, i, 1, f"G{o['gear']} {o['set']}")
        B.f(cb, i, 2, f"={qref[(o['gear'], o['set'])]}*B$3/60", o["q_r"] * case["n_range"][0] / 60)
        B.f(cb, i, 3, f"={qref[(o['gear'], o['set'])]}*C$3/60", o["q_r"] * case["n_range"][1] / 60); i += 1
    for nm, ref, val in (("housing panel f_1", "f_pan", R["housing"]["f_1"]), ("DMF f_res,2", "imp_f_res_2", s11["values"]["f_res_2"])):
        B.put(cb, i, 1, nm); B.f(cb, i, 2, "=" + ref, val); B.f(cb, i, 3, "=" + ref, val); i += 1
    ch = ScatterChart(); ch.title = "S21 Campbell diagram"; ch.x_axis.title = "input speed [rpm]"; ch.y_axis.title = "f [Hz]"
    xs = Reference(cb, min_col=2, max_col=3, min_row=3)
    for rr in range(4, i):
        s = Series(Reference(cb, min_col=2, max_col=3, min_row=rr), xs, title=cb.cell(rr, 1).value)
        ch.series.append(s)
    ch.width, ch.height = 22, 14
    cb.add_chart(ch, "E3")

    # ---------------------------------------------------------------- Whine
    wh = B.wb["Whine"]
    B.put(wh, 1, 1, "S21.2 whine rules per pair: F_dyn = TE_pp c_γ b; R_w = F̂_dyn w_coinc w_time; ε_γ ≥ 2.5 and (|ε_β − round ε_β| ≤ 0.1 or |ε_α − 2| ≤ CAL_S21_eps_alpha_tol)")
    cols = ["Pair", "TE_pp [µm]", "c_γ [N/(µm mm)]", "b [mm]", "ε_α", "ε_β", "ε_γ", "z_1", "z_2", "w_coinc", "w_time",
            "F_dyn [N]", "TE ≤ target", "ε_β int", "ε_α ≈ 2", "contact ok", "hunting", "F̂_dyn", "R_w", "rank"]
    header(B, wh, 3, cols)
    n = len(case["pairs"]); last = 3 + n
    for i, (p, res) in enumerate(zip(case["pairs"], R["whine"]), start=4):
        B.put(wh, i, 1, p["name"])
        for c, key in enumerate(["TE_pp", "c_gamma", "b", "eps_alpha", "eps_beta", "eps_gamma", "z_1", "z_2", "w_coinc", "w_time"], 2):
            B.put(wh, i, c, p[key], True)
        B.f(wh, i, 12, f"=B{i}*C{i}*D{i}", res["F_dyn"])
        B.f(wh, i, 13, f'=IF(B{i}<=CAL_S21_TE_target,"yes","no")', "yes" if res["TE_ok"] else "no")
        B.f(wh, i, 14, f'=IF(ABS(F{i}-ROUND(F{i},0))<=0.1,"yes","no")', "yes" if res["eps_beta_int"] else "no")
        B.f(wh, i, 15, f'=IF(ABS(E{i}-2)<=CAL_S21_eps_alpha_tol,"yes","no")', "yes" if res["eps_alpha_2"] else "no")
        B.f(wh, i, 16, f'=IF(AND(G{i}>=2.5,OR(N{i}="yes",O{i}="yes")),"yes","no")', "yes" if res["contact_ok"] else "no")
        B.f(wh, i, 17, f'=IF(GCD(H{i},I{i})=1,"yes","no")', "yes" if res["hunting"] else "no")
        B.f(wh, i, 18, f"=L{i}/MAX(L$4:L${last})", res["F_hat"])
        B.f(wh, i, 19, f"=R{i}*J{i}*K{i}", res["R_w"])
        B.f(wh, i, 20, f"=RANK(S{i},S$4:S${last},0)", res["rank"])
    i = last + 2
    B.put(wh, i, 1, "Planetary phasing (S14 sets; sequential when z/n_p is non-integer)")
    header(B, wh, i + 1, ["Set", "z_s", "z_r", "n_p", "sun sequential", "ring sequential"]); i += 2
    for k in s14["sets"]:
        ph = M.phasing(s14["sets"][k]["z_s"], s14["sets"][k]["z_r"], s14["sets"][k]["n_p"])
        B.put(wh, i, 1, k)
        for c, key in ((2, "z_s"), (3, "z_r"), (4, "n_p")):
            B.f(wh, i, c, "=" + zref[(k, key)], s14["sets"][k][key])
        B.f(wh, i, 5, f'=IF(MOD(B{i},D{i})<>0,"yes","no")', "yes" if ph["sun_sequential"] else "no")
        B.f(wh, i, 6, f'=IF(MOD(C{i},D{i})<>0,"yes","no")', "yes" if ph["ring_sequential"] else "no"); i += 1

    # ---------------------------------------------------------------- Clunk
    cl = B.wb["Clunk"]
    B.put(cl, 1, 1, "Step 4 clunk: total lash at the wheel Σ lash_i/i_i [deg]; E = ½ J_eff Δθ̇² [J]; S21.4 shuffle mode")
    header(B, cl, 3, ["Element", "j_t [mm]", "d_w [mm]", "lash at own shaft [deg]", "ratio to wheel", "lash at wheel [deg]"])
    gl = [(0.1, 60.0), (0.15, 180.0), (None, None)]
    for i, (x, (j, d)) in enumerate(zip(case["lash"], gl), start=4):
        B.put(cl, i, 1, x["name"])
        if j is None:
            B.put(cl, i, 4, x["lash_deg"], True)
        else:
            B.put(cl, i, 2, j, True); B.put(cl, i, 3, d, True); B.f(cl, i, 4, f"=DEGREES(2*B{i}/C{i})", x["lash_deg"])
        B.put(cl, i, 5, x["i_to_wheel"], True); B.f(cl, i, 6, f"=D{i}/E{i}", x["lash_deg"] / x["i_to_wheel"])
    lr = 3 + len(case["lash"])
    B.put(cl, lr + 1, 1, "total lash at the wheel [deg]"); B.f(cl, lr + 1, 6, f"=SUM(F4:F{lr})", R["clunk"]["lash_wheel_deg"])
    B.put(cl, lr + 2, 1, "crossing energy E = ½ J_eff Δθ̇² [J]"); B.f(cl, lr + 2, 6, "=0.5*in_J_eff*in_dthd^2", R["clunk"]["E_impact"])
    sh = R["shuffle"]; je = R["J_e"]; r0 = lr + 4
    B.put(cl, r0, 1, "S21.4 shuffle; J_e = J_crank + J_1 + J_2 (crank train to DMF secondary), or S01's J_eng alone (RULINGS round 12 §275(i))")
    items = [("J_e [kg m2]", '=IF(AND(ISNUMBER(in_J_eng),ISNUMBER(in_J_crank)),"refused: S01 J_eng or the sum, never both",'
                             'IF(ISNUMBER(in_J_eng),in_J_eng,IF(ISNUMBER(in_J_crank),in_J_crank,0)+imp_J_1+imp_J_2))', je["J_e"]),
             ("J_e route", '=IF(ISNUMBER(in_J_eng),"S01 J_eng",IF(ISNUMBER(in_J_crank),"J_crank + J_1 + J_2","J_1 + J_2 (S11)"))', je["route"]),
             ("J_e flag", f'=IF(AND(NOT(ISNUMBER(in_J_eng)),NOT(ISNUMBER(in_J_crank))),"{M.FLAG_NO_CRANK}","")', je["flag"]),
             ("J_ref = (J_e + J_in)(i_k i_fd)²", f"=(B{r0+1}+in_J_in)*(in_i_k*in_i_fd)^2", sh["J_ref"]),
             ("J_veh = m r_dyn² + J_wheels", "=in_m*in_r_dyn^2+in_J_wh", sh["J_veh"]),
             ("J_eq = J_ref J_veh/(J_ref + J_veh)", f"=B{r0+4}*B{r0+5}/(B{r0+4}+B{r0+5})", sh["J_eq"]),
             ("k_ds (series, at the wheel) [Nm/rad]", '=IF(ISBLANK(in_k_tyre),"",1/(1/in_k_shaft+1/in_k_half+1/in_k_tyre))', "" if sh["k_ds"] is None else sh["k_ds"]),
             ("f_shuffle [Hz]", f'=IF(ISBLANK(in_k_tyre),"CAL_S21_k_tyre not filled",SQRT(B{r0+7}/B{r0+6})/(2*PI()))',
              "CAL_S21_k_tyre not filled" if sh["f_shuffle"] is None else sh["f_shuffle"])]
    for j, (lab, fml, v) in enumerate(items, start=1):
        B.put(cl, r0 + j, 1, lab); B.f(cl, r0 + j, 2, fml, v)
    fs = r0 + len(items)
    B.put(cl, fs + 1, 1, "INFO"); B.put(cl, fs + 1, 2, sh["info"])
    q = fs + 3
    sc = R["shuffle_check"]
    band = M.cal("CAL_S21_coinc_band")
    NE = "not evaluated (CAL_S21_k_tyre)"
    if sc is None:
        e_ns, e_lo, e_hi, e_fl = NE, "", "", NE
    else:
        e_ns = sc["n_star"]
        e_lo, e_hi = max(sc["n_star"] / (1 + band), case["n_e_range"][0]), min(sc["n_star"] / (1 - band), case["n_e_range"][1])
        e_fl = "INFO FLAG" if sc["flag"] else ""
    B.put(cl, q, 1, "Step 4: f_shuffle against engine order ½, f = n_e/120, idle to n_e,max; INFO (L06-082 p. 6, Fig. 1; RULINGS round 12 §275(d))")
    chk = [("engine order ½ at idle, n_idle/120 [Hz]", "=in_n_idle/120", M.engine_order_half(case["n_e_range"][0])),
           ("coincidence speed n* = 120 f_shuffle [rpm]", f'=IF(ISNUMBER(B{fs}),120*B{fs},"{NE}")', e_ns),
           ("window low = max(n*/(1 + band), n_idle) [rpm]", f'=IF(ISNUMBER(B{q+2}),MAX(B{q+2}/(1+CAL_S21_coinc_band),in_n_idle),"")', e_lo),
           ("window high = min(n*/(1 − band), n_e,max) [rpm]", f'=IF(ISNUMBER(B{q+2}),MIN(B{q+2}/(1-CAL_S21_coinc_band),in_n_e_max),"")', e_hi),
           ("flag (INFO)", f'=IF(ISNUMBER(B{q+2}),IF(B{q+3}<=B{q+4},"INFO FLAG",""),"{NE}")', e_fl)]
    for j, (lab, fml, v) in enumerate(chk, start=1):
        B.put(cl, q + j, 1, lab); B.f(cl, q + j, 2, fml, v)
    cl.column_dimensions["A"].width = 60

    # ---------------------------------------------------------------- EDrive
    ed = B.wb["EDrive"]
    B.put(ed, 1, 1, "Step 5: mesh orders vs motor orders (6k × p, L09-026 p. 60; radial 2p); flag |q_mesh/q_motor − 1| ≤ CAL_S21_order_sep; 7.1 % upper reference (L10-024 p. 14)")
    header(B, ed, 3, ["Motor order", "k", "q_motor"])
    mo = M.motor_orders(case["pole_pairs"]); mref = {}
    for i, o in enumerate(mo, start=4):
        B.put(ed, i, 1, o["name"])
        if o["name"].startswith("radial"):
            B.f(ed, i, 3, "=2*in_pp", o["q"])
        else:
            kk = int(o["name"].split("·")[1]); B.put(ed, i, 2, kk, True); B.f(ed, i, 3, f"=6*B{i}*in_pp", o["q"])
        mref[o["name"]] = f"$C${i}"
    i = 4 + len(mo) + 1
    header(B, ed, i, ["Mesh", "q_mesh", "Motor order", "q_motor", "separation", "flag (≤ order_sep)", "within 7.1 %"]); i += 1
    for e in R["ev"]:
        B.put(ed, i, 1, e["mesh"]); B.put(ed, i, 2, e["q_mesh"], True); B.put(ed, i, 3, e["motor"])
        B.f(ed, i, 4, "=" + mref[e["motor"]], e["q_motor"]); B.f(ed, i, 5, f"=B{i}/D{i}-1", e["sep"])
        B.f(ed, i, 6, f'=IF(ABS(E{i})<=CAL_S21_order_sep,"FLAG","")', yn(e["flag"]))
        B.f(ed, i, 7, f'=IF(ABS(E{i})<={M.UPPER_ORDER_SEP},"yes","")', "yes" if e["within_upper_ref"] else ""); i += 1
    ed_lo, ed_hi = 4 + len(mo) + 2, i - 1
    ed.column_dimensions["A"].width = 40

    # ---------------------------------------------------------------- TestMatrix
    tm = B.wb["TestMatrix"]
    B.put(tm, 1, 1, "Step 7 test matrix (module list); live counts from the screen tabs")
    B.put(tm, 2, 1, "flagged coincidences"); B.f(tm, 2, 2, f'=COUNTIF(Coincidences!K6:K{co_last},"FLAG")', sum(r["flag"] for r in allr))
    B.put(tm, 3, 1, "min M_r"); B.f(tm, 3, 2, f"=MIN(Rattle!E{ra0}:E{ra_last})", min(x["M_r"] for x in R["rattle"]))
    B.put(tm, 4, 1, "e-drive order pairs inside CAL_S21_order_sep"); B.f(tm, 4, 2, f'=COUNTIF(EDrive!F{ed_lo}:F{ed_hi},"FLAG")', sum(x["flag"] for x in R["ev"]))
    header(B, tm, 6, ["Test", "Item", "Why"])
    for i, t in enumerate(R["test_matrix"], start=7):
        B.put(tm, i, 1, t["test"]); B.put(tm, i, 2, t["item"]); B.put(tm, i, 3, t["why"])
    tm.column_dimensions["A"].width = 50; tm.column_dimensions["B"].width = 40

    # ---------------------------------------------------------------- Benchmark
    bw = B.wb["Benchmark"]
    entries = entries if entries is not None else BC.all_cases()
    B.put(bw, 1, 1, "Live rows (formulas on this workbook's case), then the run record (results/S21.json)")
    header(B, bw, 2, ["Check", "Ours", "Expected", "Status"])
    B.put(bw, 3, 1, "B3: Orders rows with z_r |ω_r − ω_c| = z_s |ω_s − ω_c|"); B.f(bw, 3, 2, f'=COUNTIF(Orders!J3:J{last_od},"OK")', len(case["order_map"]))
    B.put(bw, 3, 3, len(case["order_map"])); B.f(bw, 3, 4, '=IF(B3=C3,"PASS","FAIL")', "PASS")
    B.put(bw, 4, 1, "L11-045: f_e at 1,400 rpm, order 2 (hand 46.667 Hz)"); B.f(bw, 4, 2, "=f_e", R["f_e"])
    B.put(bw, 4, 3, 2 * 1400 / 60); B.f(bw, 4, 4, '=IF(ABS(B4/C4-1)<=1E-9,"PASS","FAIL")', "PASS")
    lim = BC.L11_045_LIMITS[case["engine"]]
    B.put(bw, 5, 1, f"L11-045 pp. 16–17: rattle-free limit at the DMF secondary, four-cylinder {case['engine']} = {lim:,.0f} rad/s² (CAL_S21_engine_irreg)")
    B.f(bw, 5, 2, "=Rattle!B6", M.cal("CAL_S21_engine_irreg")[case["engine"]])
    B.put(bw, 5, 3, lim); B.f(bw, 5, 4, '=IF(ABS(B5/C5-1)<=1E-12,"PASS","FAIL")', "PASS")
    bench_record(B, bw, entries, 7)
    bw.column_dimensions["A"].width = 60; bw.column_dimensions["B"].width = 70; bw.column_dimensions["H"].width = 80

    if path:
        B.wb.save(path)
    return B, R


def formula_counts(B):
    return {ws.title: sum(1 for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value.startswith("=")) for ws in B.wb.worksheets}


def save(entries=None, path=OUT):
    build(path=path, entries=entries)
    svg = M.run(BC.workbook_case())["campbell_svg"]
    with open(os.path.join(HERE, "S21_campbell.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return path


if __name__ == "__main__":
    B, _ = build()
    print(OUT)
    print(formula_counts(B))
