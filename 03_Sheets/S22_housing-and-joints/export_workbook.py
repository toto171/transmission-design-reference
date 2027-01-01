"""Writes S22_housing-and-joints.xlsx from the module. Every computed cell is a live formula registered with the module's value for it
(`Book.expect`); the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC v0.5.0 §10 tab line, compared as a set): Cover, Inputs, Bores, Rules, FEA_Cases, Joint_<name> (Joint_L07-081 for the
benchmark joint, Joint_SplitLine for an illustrative Al split-line joint with the thermal cases), RingGearBolts, ThermalFits, Modes, Mass,
Benchmark, Calibrations; plus Imports (S06 bore reactions; SPEC_CONVENTIONS 'Built means', Imports tab 2026-11-07)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s22_housing_joints as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

OUT = os.path.join(HERE, "S22_housing-and-joints.xlsx")
JOINT_TABS = list(M.JOINTS)
NUM_CALS = ["CAL_S22_C_bore", "CAL_S22_burst_factor", "CAL_S22_mu_T", "CAL_S22_alpha_A", "CAL_S22_fZ", "CAL_S22_p_seal", "CAL_S22_S_slip"]
WALL_KEYS = ["wall_fail", "wall_warn", "fillet_fail", "fillet_warn"]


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
        self.ref[key] = f"'{ws.title}'!${get_column_letter(c)}${r}"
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


def head(B, ws, title):
    B.put(ws, 1, 1, title)
    for j, h in enumerate(["Quantity", "Value", "Unit", "Source / note"], 1):
        ws.cell(row=2, column=j, value=h)
    style_header(ws, 2, 4)
    for col, w in zip("ABCDEFGH", (60, 16, 10, 90, 12, 12, 12, 14)):
        ws.column_dimensions[col].width = w


def joint_tab(B, jn, jj, J):
    """Joint_<name>: VDI 2230 single-bolt joint, SPEC v0.5.0 step 4 / S22.2 / S22.3, live formulas throughout."""
    wj = B.wb.create_sheet(f"Joint_{jn}")
    bench = jn == "L07-081"
    src = "L07-081 pdf pp. 12–15" if bench else "illustrative user value (labelled)"
    head(B, wj, f"Step 4: VDI 2230 single-bolt joint {jn} — " +
         ("L07-081 §6 piston/piston rod, DIN 912 M12x60 10.9 (SPEC §7(a))" if bench else
          "illustrative Al split-line joint, M8 10.9 steel bolt (user values, not a benchmark)"))
    a = {}
    r = [3]

    def inp(key, label, unit, note=src, value=None):
        v = jj[key] if value is None else value
        kv(B, wj, r[0], label, v, unit, note)
        a[key] = f"B{r[0]}"
        r[0] += 1

    def fml(key, label, unit, form, expected, note):
        kv(B, wj, r[0], label, expected, unit, note, key=f"{jn}.{key}", formula=form.format(**a))
        a[key] = f"B{r[0]}"
        r[0] += 1

    inp("d", "d thread nominal diameter", "mm")
    inp("P", "P (global P_th) pitch", "mm", "ISO 724")
    inp("d_2", "d_2 pitch diameter", "mm", "ISO 724 (not printed on the page)" if bench else "ISO 724")
    inp("d_W", "d_W outer diameter of the head bearing surface", "mm")
    inp("d_h", "d_h clearance-hole diameter", "mm")
    inp("A_d3", "A_d3 thread minor-diameter area", "mm²")
    inp("A_N", "A_N shank area", "mm²")
    inp("E_S", "E_S bolt modulus", "MPa")
    inp("E_P", "E_P clamped-part modulus", "MPa")
    sec = []
    for k, (l, A) in enumerate(jj["sections"], 1):
        kv(B, wj, r[0], f"l_{k} bolt section length", l, "mm", src)
        kv(B, wj, r[0] + 1, f"A_{k} section area (A_N shank, A_d3 free thread)", A, "mm²", src)
        sec.append((f"B{r[0]}", f"B{r[0] + 1}"))
        r[0] += 2
    inp("l_K", "l_K clamping length", "mm")
    inp("D_A", "D_A outer diameter of the clamped part", "mm")
    inp("mu_G", "μ_G,min thread friction (M_A, F_M,max)", "–", src + "; L07-014 p. 800")
    inp("mu_K", "μ_K,min head friction (M_A, F_M,max)", "–", src + "; L07-014 p. 800")
    inp("alpha_A", "α_A tightening factor" + (" (example: indicating torque wrench, 1986 band)" if bench else ""), "–")
    inp("F_Q", "F_Q transverse working load per bolt", "N")
    inp("q_F", "q_F friction interfaces", "–")
    inp("mu_T", "μ_T interface friction", "–")
    inp("p_seal", "p_seal sealing pressure", "MPa")
    inp("A_seal", "A_seal sealed area per bolt" + (" (so that F_K,P = F_KR = 1 kN)" if bench else ""), "mm²")
    inp("n_bolts", "n_bolts", "–")
    inp("F_KA", "F_K,A clamp against one-sided opening, eccentric loading only (0 concentric)", "N",
        src + ("; concentric" if bench else "") + " (fable-4 §276)")
    inp("F_A", "F_A axial working load per bolt", "N")
    inp("n", "n load-introduction factor (required input, no default)", "–", src + " (R12 §276(d))")
    inp("f_Z", "f_Z embedding amount", "µm")
    inp("alpha_P", "α_P clamped part", "1/K")
    inp("alpha_S", "α_S bolt", "1/K")
    inp("F_M_zul", "F_M,zul permissible assembly preload (input, tabulated)", "N",
        ("L07-081 pdf p. 13: Table 1 at μ_G 0.14" if bench else "user (stands for VDI 2230:2015 Table A1, cited, not held)") +
        f"; at ν = {jj['nu']} and μ_G,min = {jj['mu_G']} (R12 §276(c))")
    inp("nu", "ν utilisation of R_p0.2 behind F_M,zul (echo)", "–", "L07-014 pp. 783, 798; 0.9 default, up to 1.0 yield/angle control")
    if "R_p02_bolt" in jj:
        inp("R_p02_bolt", "R_p0.2 bolt", "MPa", "L07-081 pdf p. 15 (DIN ISO 898-1)")
        inp("A_S", "A_S stress area", "mm²", "L07-081 pdf p. 15")
    r[0] += 1
    bo, cl = J["bolt"], J["clamp"]
    fml("D_Km", "D_Km = (d_W + d_h)/2", "mm", "=({d_W}+{d_h})/2", J["D_Km"], "S22.3 symbol row")
    fml("delta_K", "δ_K = 0.4 d/(E_S A_N)", "mm/N", "=0.4*{d}/({E_S}*{A_N})", bo["delta_K"], "L07-081 pdf p. 13")
    di = []
    for k, ((lc, Ac), v) in enumerate(zip(sec, bo["delta_i"]), 1):
        fml(f"delta_{k}", f"δ_{k} = l_{k}/(E_S A_{k})", "mm/N", "=" + lc + "/({E_S}*" + Ac + ")", v, "L07-081 pdf p. 13")
        di.append(a[f"delta_{k}"])
    fml("l_G", "l_G = 0.5 d", "mm", "=0.5*{d}", bo["l_G"], "L07-081 pdf p. 13")
    fml("l_M", "l_M = 0.4 d", "mm", "=0.4*{d}", bo["l_M"], "L07-081 pdf p. 13")
    fml("delta_GM", "δ_GM = l_G/(E_S A_d3) + l_M/(E_S A_N)", "mm/N", "={l_G}/({E_S}*{A_d3})+{l_M}/({E_S}*{A_N})", bo["delta_GM"],
        "L07-081 pdf p. 13")
    fml("delta_S", "δ_S = δ_K + Σ δ_i + δ_GM", "mm/N", "={delta_K}+" + "+".join(di) + "+{delta_GM}", J["delta_S"], "L07-081 pdf p. 13 (2.99e-6 in §6)")
    fml("D_A_used", "D_A used = d_W + l_K (form valid for D_A ≥ d_W + l_K)", "mm", "={d_W}+{l_K}", cl["D_A_used"], "L07-081 pdf p. 14; R12 §276(d)")
    fml("D_A_ok", "D_A ≥ d_W + l_K", "", '=IF({D_A}>={D_A_used},"PASS","δ_P must be given")', "PASS", "otherwise VDI 2230:2015 §5.1.2 (cited, not held)")
    fml("x", "x = ∛(l_K d_W/D_A²)", "–", "=({l_K}*{d_W}/{D_A_used}^2)^(1/3)", cl["x"], "L07-081 pdf p. 14")
    fml("A_ers", "A_ers = (π/4)(d_W² − d_h²) + (π/8) d_W l_K [(x + 1)² − 1]", "mm²",
        "=PI()/4*({d_W}^2-{d_h}^2)+PI()/8*{d_W}*{l_K}*(({x}+1)^2-1)", cl["A_ers"], "L07-081 pdf p. 14")
    fml("delta_P", "δ_P = l_K/(A_ers E_P)", "mm/N", "={l_K}/({A_ers}*{E_P})", J["delta_P"], "L07-081 pdf p. 14 (0.39e-6 in §6)")
    fml("Phi_K", "Φ_K = δ_P/(δ_S + δ_P)", "–", "={delta_P}/({delta_S}+{delta_P})", J["Phi_K"], "L07-081 R4")
    fml("Phi_n", "Φ_n = n Φ_K", "–", "={n}*{Phi_K}", J["Phi_n"], "L07-081 R4")
    fml("F_Z", "F_Z = f_Z/(δ_S + δ_P)", "N", "={f_Z}/1000/({delta_S}+{delta_P})", J["F_Z"], "SPEC step 4")
    fml("F_KQ", "F_K,Q = F_Q/(q_F μ_T)", "N", "={F_Q}/({q_F}*{mu_T})", J["F_KQ"], "SPEC step 4")
    fml("F_KP", "F_K,P = p_seal A_seal/n_bolts", "N", "={p_seal}*{A_seal}/{n_bolts}", J["F_KP"], "SPEC step 4")
    fml("F_Kreq", "F_K,req = max(F_K,Q, F_K,P, F_K,A)", "N", "=MAX({F_KQ},{F_KP},{F_KA})", J["F_Kreq"], "SPEC step 4; fable-4 §276")
    fml("F_Kreq_2015", "INFO F_K,req VDI 2230:2015 form = max(F_K,A + F_K,P, F_K,Q)", "N", "=MAX({F_KA}+{F_KP},{F_KQ})", J["F_Kreq_2015"],
        "L07-014 p. 785 eq. 42.4; BACKLOG 291 (escalated, open)")
    fml("F_Mmin_ambient", "F_M,min at ambient = F_K,req + (1 − Φ_n) F_A + F_Z", "N", "={F_Kreq}+(1-{Phi_n})*{F_A}+{F_Z}", J["F_Mmin_ambient"],
        "S22.2 with ΔF_Vth = 0")
    # thermal cases
    r[0] += 1
    B.put(wj, r[0], 1, "Thermal cases (S22.2; R12 §290(a)): ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P), positive for a loss; a gain is credited "
                       "only when the working load acts only at that temperature. " + M.THERMAL_FORM_NOTE)
    r[0] += 1
    hdr = ["case", "ΔT [K]", "working load (1/0)", "load only here (1/0)", "ΔF_Vth [N]", "credited [N]", "counted (1/0)", "F_M,min candidate [N]"]
    for k, h in enumerate(hdr, 1):
        wj.cell(row=r[0], column=k, value=h)
    style_header(wj, r[0], len(hdr))
    r[0] += 1
    rows = J["thermal"]
    t0 = r[0]
    tl = t0 + len(rows) - 1
    only_row = tl + 1
    only = f"$B${only_row}"
    for k, tr in enumerate(rows):
        rr = t0 + k
        B.put(wj, rr, 1, tr["name"])
        if k == 0:
            B.put(wj, rr, 2, 0.0)
            B.f(wj, rr, 3, f"=IF({only}=0,1,0)", 1 if tr["working_load"] else 0)
            B.put(wj, rr, 4, 0)
        else:
            B.put(wj, rr, 2, tr["dT"], "i")
            B.put(wj, rr, 3, 1 if tr["working_load"] else 0, "i")
            B.put(wj, rr, 4, 1 if tr["load_only_here"] else 0, "i")
        B.f(wj, rr, 5, f"=({a['alpha_S']}-{a['alpha_P']})*B{rr}*{a['l_K']}/({a['delta_S']}+{a['delta_P']})", tr["dF_Vth"])
        B.f(wj, rr, 6, f"=IF(OR(E{rr}>0,D{rr}=1),E{rr},0)", tr["credited"])
        B.f(wj, rr, 7, f"=IF(AND(C{rr}=1,OR({only}=0,D{rr}=1)),1,0)", 1 if tr["counted"] else 0)
        B.f(wj, rr, 8, f"={a['F_Mmin_ambient']}+F{rr}", tr["F_Mmin"])
    only_val = 1 if any(t["working_load"] and t["load_only_here"] for t in rows[1:]) else 0
    B.put(wj, only_row, 1, "working load acts only at a flagged temperature (1/0)")
    B.f(wj, only_row, 2, f"=IF(SUMPRODUCT(C{t0 + 1}:C{tl},D{t0 + 1}:D{tl})>0,1,0)" if len(rows) > 1 else "=0", only_val)
    r[0] = only_row + 2
    a["T_rng"] = f"A{t0}:A{tl}"
    fml("F_Mmin", "F_M,min = largest counted candidate (S22.2)", "N", f"=SUMPRODUCT(MAX(G{t0}:G{tl}*H{t0}:H{tl}))", J["F_Mmin"],
        "S22.2; R12 §290(a); L07-014 p. 805")
    fml("governing", "governing case", "", f"=INDEX(A{t0}:A{tl},MATCH({{F_Mmin}},H{t0}:H{tl},0))", J["governing_case"], "")
    fml("dF_Vth", "ΔF_Vth of the governing case", "N", f"=INDEX(E{t0}:E{tl},MATCH({{F_Mmin}},H{t0}:H{tl},0))", J["dF_Vth"], "")
    fml("F_Mmax", "F_M,max = α_A F_M,min", "N", "={alpha_A}*{F_Mmin}", J["F_Mmax"], "S22.2")
    fml("preload_ok", "F_M,max ≤ F_M,zul", "", '=IF({F_Mmax}<={F_M_zul},"PASS","FAIL")', "PASS" if J["preload_ok"] else "FAIL", "S22.2")
    fml("gain", "preload gain carried to F_S,max = max(0, −min ΔF_Vth)", "N", f"=MAX(0,-MIN(E{t0}:E{tl}))", J["gain_to_F_Smax"],
        "a loss is zeroed there (L07-014 p. 791; R12 §290(a))")
    fml("F_Smax", "INFO F_S,max = F_M,zul + Φ_n F_A + gain", "N", "={F_M_zul}+{Phi_n}*{F_A}+{gain}", J["F_Smax"],
        "base form VDI 2230:2015 R8 (cited, not held); BACKLOG")
    tt = J["torque_terms"]
    fml("t_pitch", "S22.3 term 0.16 P", "mm", "=0.16*{P}", tt["pitch"], "S22.3")
    fml("t_thread", "S22.3 term 0.58 d_2 μ_G", "mm", "=0.58*{d_2}*{mu_G}", tt["thread"], "S22.3")
    fml("t_head", "S22.3 term (D_Km/2) μ_K", "mm", "={D_Km}/2*{mu_K}", tt["head"], "S22.3")
    mt = J["M_A_terms"]
    fml("M_pitch", "M_A share of the pitch term at F_M,zul", "Nm", "={F_M_zul}*{t_pitch}/1000", mt["pitch"], "visible for lane D (fable-4 §276)")
    fml("M_thread", "M_A share of the thread-friction term at F_M,zul", "Nm", "={F_M_zul}*{t_thread}/1000", mt["thread"], "")
    fml("M_head", "M_A share of the head-friction term at F_M,zul", "Nm", "={F_M_zul}*{t_head}/1000", mt["head"], "")
    fml("M_A_zul", "M_A at F_M,zul (design tightening torque, μ_G,min, μ_K,min)", "Nm", "={M_pitch}+{M_thread}+{M_head}", J["M_A_zul"],
        "S22.3; L07-081 pdf p. 14; L07-014 p. 800")
    fml("M_A_max", "M_A at F_M,max (beside it)", "Nm", "={F_Mmax}*({t_pitch}+{t_thread}+{t_head})/1000", J["M_A_max"], "S22.3")
    fml("sigma_a", "σ_a = Φ_n F_A/(2 A_d3)", "MPa", "={Phi_n}*{F_A}/(2*{A_d3})", J["sigma_a"], "L07-081 R9; R12 §276(e)")
    fml("sigma_ASV", "σ_ASV = 0.85 (150/d + 45), N_D 2e6", "MPa", "=0.85*(150/{d}+45)", J["sigma_ASV"], "CAL_S22_sigma_AS (VDI 2230:2015, cited)")
    fml("sigma_AS_L07068", "σ_ASV,L07-068 = 0.75 (180/d + 52), 1e7", "MPa", "=0.75*(180/{d}+52)", J["sigma_AS_L07068"], "L07-068")
    fml("S_D", "S_D = σ_ASV/σ_a (designed on)", "–", "={sigma_ASV}/{sigma_a}", J["S_D"], "SPEC step 4")
    fml("S_D_L07068", "S_D,L07-068 (its own cycle basis)", "–", "={sigma_AS_L07068}/{sigma_a}", J["S_D_L07068"], "SPEC step 4")
    if "F_SA_add" in J:
        fml("F_SA_add", "R7 additional bolt load Φ_n F_A", "N", "={Phi_n}*{F_A}", J["F_SA_add"], "L07-081 pdf p. 15 R7")
        fml("F_SA_add_lim", "R7 limit 0.1 R_p0.2 A_S", "N", "=0.1*{R_p02_bolt}*{A_S}", J["F_SA_add_lim"], "L07-081 pdf p. 15 R7")
        fml("R7_ok", "Φ_n F_A ≤ 0.1 R_p0.2 A_S", "", '=IF({F_SA_add}<={F_SA_add_lim},"PASS","FAIL")', "PASS" if J["R7_ok"] else "FAIL",
            "L07-081 pdf p. 15 R7")


def build(path=OUT, case=None, entries=None):
    c = case or M.illustrative_case()
    imports = BC.s06_imports()
    R = M.run(c, imports={i["key"]: i["value"] for i in imports})
    B = Book()
    ws = B.wb.active
    ws.title = "Cover"
    entries = entries if entries is not None else BC.all_cases()
    write_cover(ws, code="S22", title="Housing and joints", version=M.VERSION,
                purpose="Bore stiffness and bore misalignment f_housing (S22.1) for S05, die-cast wall/rib rules, FEA load cases and acceptance, "
                        "VDI 2230 single-bolt joint (S22.2 with the thermal cases, S22.3, thread endurance), ring-gear friction-grip bolts, "
                        "bearing-bore thermal fit (S22.4), first panel mode (S21) and mass estimate (S26).",
                inputs="Joint_L07-081: L07-081 §6 VDI 2230 worked example. Joint_SplitLine and the other tabs: an illustrative housing "
                       "(user values, labelled), bore reactions imported from S06 (Imports tab).",
                benchmark="; ".join(f"{e['application'][:70]}: {e['status']}" for e in entries),
                open_cals=[k.name for k in M.list_calibrations()],
                equations=["S22.1", "S22.2", "S22.3", "S22.4"], module="s22_housing_joints.py",
                spec=f"03_Sheets/S22_housing-and-joints/SPEC.md v{M.SPEC_VERSION}")

    # ---------------------------------------------------------------- Inputs (shared material data)
    wi = B.wb.create_sheet("Inputs")
    head(B, wi, "Shared inputs (illustrative housing; user / S24 values)")
    b = c["bores"]
    kv(B, wi, 3, "E housing alloy", b["E"], "MPa", "die-cast AlSi9Cu3/AlSi10Mg 70–75 GPa (SPEC §3, S24)", "E")
    kv(B, wi, 4, "ν housing alloy", c["panel"]["nu"], "–", "user", "nu")
    kv(B, wi, 5, "ρ housing alloy", c["panel"]["rho"], "kg/m³", "user / S24", "rho")
    kv(B, wi, 6, "R_p0.2 housing alloy", c["fea"]["R_p02"], "MPa", "CAL_S22_alloy default (AlSi9Cu3)", "Rp", kind="c")
    kv(B, wi, 7, "α_housing", 23e-6, "1/K", "SPEC §4 symbol table (Al ≈ 23e-6)", "a_h")
    kv(B, wi, 8, "α_steel", 12e-6, "1/K", "SPEC §4 symbol table (steel ≈ 12e-6)", "a_s")

    # ---------------------------------------------------------------- Imports
    wm = B.wb.create_sheet("Imports")
    hdr = ["Key", "Value", "Unit", "Source sheet", "Version", "Run id", "Date", "Item"]
    B.put(wm, 1, 1, "Values imported from another sheet's engine (SPEC_CONVENTIONS 'Built means'; run id per RULINGS round 8 'Imported results' (c))")
    for j, h in enumerate(hdr, 1):
        wm.cell(row=2, column=j, value=h)
    style_header(wm, 2, len(hdr))
    for i, im in enumerate(imports, start=3):
        for j, k in enumerate(["key", "value", "unit", "source_sheet", "version", "run_id", "date", "item"], 1):
            B.put(wm, i, j, im[k])
        B.name("imp." + im["key"], wm, i)
    wm.column_dimensions["H"].width = 100

    # ---------------------------------------------------------------- Bores
    wb_ = B.wb.create_sheet("Bores")
    head(B, wb_, "Step 1: bore stiffness and bore misalignment (S22.1); illustrative geometry, S06 reactions")
    E = B.ref["E"]
    kv(B, wb_, 3, "t wall at the bore", b["t"], "mm", "user", "t")
    kv(B, wb_, 4, "b_w width of the bore region", b["b_w"], "mm", "user", "bw")
    kv(B, wb_, 5, "d_bore,1", b["d_1"], "mm", "user", "d1")
    kv(B, wb_, 6, "d_bore,2", b["d_2"], "mm", "user", "d2")
    kv(B, wb_, 7, "C_bore", M.CALS["CAL_S22_C_bore"].default, "–", "CAL_S22_C_bore", "C", formula="=CAL_S22_C_bore")
    kv(B, wb_, 8, "b face width", b["b"], "mm", "user / S03", "b")
    kv(B, wb_, 9, "L_span bore span", b["L_span"], "mm", "S06 L07-054 example a_I + a_II = 70 + 100", "L")
    kv(B, wb_, 10, "F_1 bore reaction in the plane of action", imports[0]["value"], "N", "Imports (S06)", "F1", formula="=" + B.ref["imp.F_1"])
    kv(B, wb_, 11, "F_2 bore reaction in the plane of action", imports[1]["value"], "N", "Imports (S06)", "F2", formula="=" + B.ref["imp.F_2"])
    kv(B, wb_, 12, "k_1 (global k_bore,1) = E t b_w/(C_bore d_bore,1)", R["k_1"], "N/µm", "SPEC step 1", "k1",
       formula=f"={E}*B3*B4/(B7*B5)/1000")
    kv(B, wb_, 13, "k_2 (global k_bore,2)", R["k_2"], "N/µm", "SPEC step 1", "k2", formula=f"={E}*B3*B4/(B7*B6)/1000")
    kv(B, wb_, 14, "δ_bore,1 = F_1/k_1", R["delta_1"], "µm", "S22.1", formula="=B10/B12")
    kv(B, wb_, 15, "δ_bore,2 = F_2/k_2", R["delta_2"], "µm", "S22.1", formula="=B11/B13")
    kv(B, wb_, 16, "f_housing = |δ_1 − δ_2| b/L_span", R["f_housing"], "µm", "S22.1 (to S05)", formula="=ABS(B14-B15)*B8/B9")
    kv(B, wb_, 17, "k_1 ≥ 50 N/µm (target 50–200)", "PASS" if R["k_1"] >= 50 else "BELOW TARGET", "", "SPEC step 1",
       formula='=IF(B12>=50,"PASS","BELOW TARGET")')
    kv(B, wb_, 18, "k_2 ≥ 50 N/µm", "PASS" if R["k_2"] >= 50 else "BELOW TARGET", "", "SPEC step 1",
       formula='=IF(B13>=50,"PASS","BELOW TARGET")')
    kv(B, wb_, 19, "f_housing ≤ 20 µm (10–20 µm target)", "PASS" if R["f_housing"] <= 20 else "FAIL", "", "SPEC step 1",
       formula='=IF(B16<=20,"PASS","FAIL")')

    # ---------------------------------------------------------------- Rules
    wr = B.wb.create_sheet("Rules")
    head(B, wr, "Step 2: die-cast wall and rib rules (Al HPDC; §9 thread engagement); illustrative geometry; band edges CAL_S22_wall_rules")
    g = c["geometry"]
    for i, t in enumerate(g["walls"]):
        kv(B, wr, 3 + i, f"wall thickness {i + 1}", t, "mm", "user")
    n = len(g["walls"])
    wr_ = f"B3:B{2 + n}"
    r0 = 3 + n
    kv(B, wr, r0, "t_rib", g["t_rib"], "mm", "user")
    kv(B, wr, r0 + 1, "h_rib", g["h_rib"], "mm", "user")
    kv(B, wr, r0 + 2, "draft", g["draft_deg"], "°", "user")
    kv(B, wr, r0 + 3, "fillet radius", g["fillet"], "mm", "user")
    kv(B, wr, r0 + 4, "boss wall", g["boss_wall"], "mm", "user")
    kv(B, wr, r0 + 5, "d_bolt", g["d_bolt"], "mm", "user")
    kv(B, wr, r0 + 6, "largest unsupported flat panel", g["panel_max"], "mm", "user")
    kv(B, wr, r0 + 7, "thread engagement length", g["engagement"], "mm", "user")
    rr = r0 + 9
    for j, h in enumerate(["Rule", "Value", "Limit", "Status"], 1):
        wr.cell(row=rr, column=j, value=h)
    style_header(wr, rr, 4)
    tr, hr, dr, fr, bwr, dbr, pr, er = (f"B{r0 + k}" for k in range(8))
    mean = f"AVERAGE({wr_})"
    forms = [
        (f"=MIN({wr_})", '=IF(B{r}<CAL_S22_wall_fail,"FAIL",IF(B{r}<CAL_S22_wall_warn,"WARN","PASS"))'),
        (f"=MAX(MAX({wr_})-{mean},{mean}-MIN({wr_}))/{mean}", '=IF(B{r}<=0.25,"PASS","FAIL")'),
        (f"={tr}/{mean}", '=IF(AND(B{r}>=0.6,B{r}<=0.8),"PASS","FAIL")'),
        (f"={hr}/{tr}", '=IF(B{r}<=5,"PASS","FAIL")'),
        (f"={dr}", '=IF(B{r}>=1,"PASS","FAIL")'),
        (f"={fr}", '=IF(B{r}<CAL_S22_fillet_fail,"FAIL",IF(B{r}<CAL_S22_fillet_warn,"WARN","PASS"))'),
        (f"={bwr}/{dbr}", '=IF(B{r}>=1.5,"PASS","FAIL")'),
        (f"={pr}", '=IF(B{r}<=100,"PASS","FAIL")'),
        (f"={er}/{dbr}", '=IF(B{r}>=2,"PASS","FAIL")'),
        (f"=MIN({wr_})", None),
        (f"={fr}", None),
    ]
    for k, (row, (fv, fs)) in enumerate(zip(R["rules"], forms)):
        r = rr + 1 + k
        B.put(wr, r, 1, row["rule"])
        B.f(wr, r, 2, fv, row["value"])
        B.put(wr, r, 3, row["limit"])
        if fs is None:
            B.put(wr, r, 4, "INFO")
        else:
            B.f(wr, r, 4, fs.format(r=r), row["status"])
    B.put(wr, rr + len(forms) + 2, 1, "Guidance: NADCA L07-094 (held; a looser general floor, INFO rows above); aluminium-association casting "
                                      "design guides (cited); collection 12 for the cost side.")

    # ---------------------------------------------------------------- FEA_Cases
    wf = B.wb.create_sheet("FEA_Cases")
    head(B, wf, "Step 3: FEA load cases and acceptance criteria (the FE analysis must show these)")
    fe = c["fea"]
    kv(B, wf, 3, "T_max", fe["T_max"], "Nm", "user / S02")
    kv(B, wf, 4, "gearbox mass", fe["m_gearbox"], "kg", "user / S26")
    kv(B, wf, 5, "clutch-dump factor", 1.8, "–", "CAL_S02_p_misuse (RULINGS round 5 §105(a))")
    kv(B, wf, 6, "burst factor", M.CALS["CAL_S22_burst_factor"].default, "× T_max", "CAL_S22_burst_factor", formula="=CAL_S22_burst_factor")
    kv(B, wf, 7, "mount load low / g", 3.0, "g", "SPEC step 3 (3–5 g)")
    kv(B, wf, 8, "mount load high / g", 5.0, "g", "SPEC step 3")
    kv(B, wf, 9, "g_0", 9.80665, "m/s²", "standard gravity")
    F = R["fea"]
    rr = 11
    for j, h in enumerate(["Case", "Load", "Unit", "Description"], 1):
        wf.cell(row=rr, column=j, value=h)
    style_header(wf, rr, 4)
    lf = {0: "=B3", 1: "=B5*B3", 2: "=B6*B3", 3: "=B7*B9*B4", 4: "=B8*B9*B4"}
    for k, (cid, desc, val, unit, note) in enumerate(F["cases"]):
        r = rr + 1 + k
        B.put(wf, r, 1, f"({cid}) {desc}")
        if k in lf:
            B.f(wf, r, 2, lf[k], val)
        B.put(wf, r, 3, unit)
        B.put(wf, r, 4, note)
    ra = rr + len(F["cases"]) + 2
    B.put(wf, ra, 1, "Acceptance")
    B.put(wf, ra + 1, 1, F["acceptance"][0][0])
    B.f(wf, ra + 1, 2, f"={B.ref['Rp']}/1.2", F["sigma_vM_allow"])
    B.put(wf, ra + 1, 3, "MPa")
    for k, (lab, v, u) in enumerate(F["acceptance"][1:], start=2):
        B.put(wf, ra + k, 1, lab)
        B.put(wf, ra + k, 2, v)
        B.put(wf, ra + k, 3, u)

    # ---------------------------------------------------------------- Joint_<name>
    for jn in JOINT_TABS:
        joint_tab(B, jn, M.JOINTS[jn](), R["joints"][jn])

    # ---------------------------------------------------------------- RingGearBolts
    wg = B.wb.create_sheet("RingGearBolts")
    head(B, wg, "Step 5: ring-gear bolts, friction grip (illustrative S08 case)")
    rg = c["ring"]
    kv(B, wg, 3, "T ring-gear torque", rg["T"], "Nm", "S08 (illustrative)")
    kv(B, wg, 4, "D_bc bolt circle", rg["D_bc"], "mm", "S08 (illustrative)")
    kv(B, wg, 5, "n_b bolt count", rg["n_b"], "–", "S08 (illustrative)")
    kv(B, wg, 6, "F_K residual clamp load per bolt", rg["F_K"], "N", "user")
    kv(B, wg, 7, "q_F", rg["q_F"], "–", "user")
    kv(B, wg, 8, "μ_T", R["ring"]["mu_T"], "–", "CAL_S22_mu_T", formula="=CAL_S22_mu_T")
    kv(B, wg, 9, "S_req (band 1.3–1.5)", R["ring"]["S_req"], "–", "CAL_S22_S_slip (R12 §276(g))", formula="=CAL_S22_S_slip")
    kv(B, wg, 10, "F_Q = 2T/(D_bc n_b)", R["ring"]["F_Q"], "N", "SPEC step 5", formula="=2*B3*1000/(B4*B5)")
    kv(B, wg, 11, "S_slip = F_K q_F μ_T/F_Q", R["ring"]["S_slip"], "–", "SPEC step 5", formula="=B6*B7*B8/B10")
    kv(B, wg, 12, "F_K,req = S_req F_Q/(q_F μ_T)", R["ring"]["F_K_req"], "N", "SPEC step 5", formula="=B9*B10/(B7*B8)")
    kv(B, wg, 13, "S_slip ≥ S_req", "PASS" if R["ring"]["S_slip"] >= R["ring"]["S_req"] else "FAIL", "", "", formula='=IF(B11>=B9,"PASS","FAIL")')
    B.put(wg, 14, 1, "Alternative: " + R["ring"]["note"])
    B.put(wg, 16, 1, "Safety scales with clamp load (SPEC §8)")
    for k, fct in enumerate([0.5, 1.0, 1.5, 2.0]):
        r = 17 + k
        B.put(wg, r, 1, f"F_K × {fct}")
        B.f(wg, r, 2, f"=B6*{fct}*B7*B8/B10", rg["F_K"] * fct * rg["q_F"] * R["ring"]["mu_T"] / R["ring"]["F_Q"])

    # ---------------------------------------------------------------- ThermalFits
    wt = B.wb.create_sheet("ThermalFits")
    head(B, wt, "Step 6: bearing-bore fit vs temperature (S22.4), outer ring in an Al bore; hands over to S23")
    fi = c["fit"]
    kv(B, wt, 3, "d bore / outer-ring diameter", fi["d"], "mm", "illustrative (SPEC §7(c) d)")
    kv(B, wt, 4, "interference at 20 °C (e.g. P6/N6)", fi["interference_20"], "µm", "user / S23")
    hdr = ["T [°C]", "Δd_fit [µm]", "fit [µm] (+ interference)", "state"]
    for j, h in enumerate(hdr, 1):
        wt.cell(row=6, column=j, value=h)
    style_header(wt, 6, 4)
    for k, T in enumerate(fi["T"]):
        r = 7 + k
        x = R["fits"][T]
        B.put(wt, r, 1, T, "i")
        B.f(wt, r, 2, f"=({B.ref['a_h']}-{B.ref['a_s']})*$B$3*(A{r}-20)*1000", x["delta_d_fit"])
        B.f(wt, r, 3, f"=$B$4-B{r}", x["fit"])
        B.f(wt, r, 4, f'=IF(C{r}>0,"interference","clearance")', x["state"])
        if T == 120.0:
            B.name("fit120", wt, r, 2)

    # ---------------------------------------------------------------- Modes
    wo = B.wb.create_sheet("Modes")
    head(B, wo, "Step 7: first panel mode (simply supported plate; the S21 step-6 form; Leissa, NASA SP-160, cited, not held)")
    p = c["panel"]
    kv(B, wo, 3, "a panel side", p["a"], "mm", "user")
    kv(B, wo, 4, "b panel side", p["b"], "mm", "user")
    kv(B, wo, 5, "h panel thickness", p["h"], "mm", "user")
    hm = p["h"] / 1000
    Dval = p["E"] * 1e6 * hm ** 3 / (12 * (1 - p["nu"] ** 2))
    kv(B, wo, 6, "D = E h³/(12(1 − ν²))", Dval, "N m", "plate bending stiffness", formula=f"={B.ref['E']}*1E6*(B5/1000)^3/(12*(1-{B.ref['nu']}^2))")
    kv(B, wo, 7, "f_1 = (π/2)[(1/a)² + (1/b)²] √(D/(ρ h))", R["f_1"], "Hz", "to S21",
       formula=f"=PI()/2*((1000/B3)^2+(1000/B4)^2)*SQRT(B6/({B.ref['rho']}*B5/1000))")
    B.put(wo, 9, 1, "Bore-to-bore beam mode: not built in v1.0 (no held page gives its formula or boundary conditions); it comes from FE "
                    "(R12 §276(j)). Order of magnitude for S21; FE replaces.")

    # ---------------------------------------------------------------- Mass
    wa = B.wb.create_sheet("Mass")
    head(B, wa, "Step 8: housing mass estimate (to S26)")
    m = c["mass"]
    kv(B, wa, 3, "A_wall", m["A_wall"], "mm²", "user")
    kv(B, wa, 4, "t_wall", m["t_wall"], "mm", "user")
    kv(B, wa, 5, "V_bosses", m["V_bosses"], "mm³", "user")
    L_, h_, t_ = m["ribs"][0]
    kv(B, wa, 6, "rib total length", L_, "mm", "user")
    kv(B, wa, 7, "rib height", h_, "mm", "user")
    kv(B, wa, 8, "rib thickness", t_, "mm", "user")
    kv(B, wa, 9, "mass = ρ (A t + V_bosses + L h t_rib)", R["mass"], "kg", "SPEC step 8 (to S26)", key="mass",
       formula=f"={B.ref['rho']}*(B3*B4+B5+B6*B7*B8)*1E-9")

    # ---------------------------------------------------------------- Benchmark
    wk = B.wb.create_sheet("Benchmark")
    hdr = ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
    B.put(wk, 1, 1, "Benchmark rows: L07-081 and §7(c) rows are live links with live deviation and status; the rest is the run record (results/S22.json)")
    for j, h in enumerate(hdr, 1):
        wk.cell(row=3, column=j, value=h)
    style_header(wk, 3, len(hdr))
    recs = {ch["name"]: ch for e in entries for ch in e["checks"]}
    live = [(nm, B.ref[f"L07-081.{k}"], pub, tol, note) for nm, k, pub, tol, note in BC.LIVE]
    tn = "Δd_fit, d = 80 mm, ΔT = 100 K (S22.4)"
    live.append((tn, B.ref["fit120"], 88.0, 1e-9, "SPEC §7(c)"))
    r = 4
    for name, ref, pub, tol, note in live:
        rec = recs[name]
        B.put(wk, r, 1, name)
        B.f(wk, r, 2, "=" + ref, rec["ours"])
        B.put(wk, r, 3, pub)
        B.f(wk, r, 4, f"=B{r}/C{r}-1", rec["ours"] / pub - 1)
        if tol is None:
            B.put(wk, r, 5, "INFO")
            B.put(wk, r, 6, "INFO")
        else:
            B.put(wk, r, 5, tol)
            B.f(wk, r, 6, f'=IF(ABS(D{r})<=E{r},"PASS","FAIL")', rec["status"])
        B.put(wk, r, 7, note)
        r += 1
    rec = recs[BC.BOOL_ROW]
    B.put(wk, r, 1, BC.BOOL_ROW)
    B.f(wk, r, 2, "=" + B.ref["L07-081.preload_ok"], rec["status"])
    B.f(wk, r, 6, "=B" + str(r), rec["status"])
    B.put(wk, r, 7, rec["note"])
    names = {x[0] for x in live} | {BC.BOOL_ROW}
    B.live_rows = len(live) + 1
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
                v = ch[k]
                wk.cell(row=r, column=j, value=json.dumps(v) if isinstance(v, (dict, list, bool)) else v)
            r += 1
    wk.column_dimensions["A"].width = 70
    wk.column_dimensions["G"].width = 90

    # ---------------------------------------------------------------- Calibrations
    wc = B.wb.create_sheet("Calibrations")
    write_calibrations(wc, M.CALS)
    for i, k in enumerate(M.CALS, start=2):
        if k in NUM_CALS:
            define_name(B.wb, k, "Calibrations", f"$B${i}")
    rw = len(M.CALS) + 3
    wc.cell(row=rw, column=1, value="CAL_S22_wall_rules band edges (named cells used on Rules)")
    for k, key in enumerate(WALL_KEYS, start=rw + 1):
        wc.cell(row=k, column=1, value=f"CAL_S22_wall_rules.{key}")
        wc.cell(row=k, column=2, value=M.CALS["CAL_S22_wall_rules"].default[key])
        mark_calibrate(wc.cell(row=k, column=2))
        wc.cell(row=k, column=3, value="mm")
        define_name(B.wb, f"CAL_S22_{key}", "Calibrations", f"$B${k}")

    order = ["Cover", "Inputs", "Bores", "Rules", "FEA_Cases"] + [f"Joint_{k}" for k in JOINT_TABS] + \
            ["RingGearBolts", "ThermalFits", "Modes", "Mass", "Benchmark", "Calibrations", "Imports"]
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
