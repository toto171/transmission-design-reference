"""Writes S24_materials-and-heat-treatment.xlsx from the module. Every computed cell is a live formula registered with the module's
value for it (`Book.expect`); the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC §10 'Workbook:' line, compared as a set): Cover, Inputs, Classes, Cards, CaseDepth, Profiles (chart), Steels, Finishing,
Peening, CostIndex, Benchmark, Calibrations. No Imports tab: S24 calls no other sheet's engine (b_H of the NASA case is derived from
L07-022's printed contact on the Inputs tab; BACKLOG). Classes, Steels and Finishing hold transcribed tables; Classes and Steels also
carry live formulas (σ_F,lim, peened σ_FE, the section rule)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s24_materials as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402

OUT = os.path.join(HERE, "S24_materials-and-heat-treatment.xlsx")
NUM_CALS = ["CAL_S24_peen_factor", "CAL_S24_residual_stress", "CAL_S24_k_carb", "CAL_S24_f_eff", "CAL_S24_hv_shape"]
TABLE_TABS = ("Cover", "Calibrations", "Finishing")       # tabs that carry no formulas by design (transcriptions / record)
N_PROFILE = 31
DEPTH_FACTOR = 3.0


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


def header(ws, row, names, widths=None):
    for j, h in enumerate(names, 1):
        ws.cell(row=row, column=j, value=h)
    style_header(ws, row, len(names))
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[L(j)].width = w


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


def build(path=OUT, case=None, entries=None):
    c = case or M.illustrative_case()
    bH_nasa = BC.nasa_b_H()
    R = M.run(c, b_H={"P2 NASA AISI 9310 test gear": bH_nasa})
    parts = R["parts"]
    gears = [p for p in parts if p.get("kind") != "shaft"]
    entries = entries if entries is not None else BC.all_cases()
    B = Book()
    ws = B.wb.active
    ws.title = "Cover"
    write_cover(ws, code="S24", title="Materials and heat treatment", version=M.VERSION,
                purpose="Material cards per part: ISO 6336-5 class allowables (σ_H,lim, σ_FE named so) for S04, case-depth rule S24.1 "
                        "(0.15–0.3 m_n, 2.1/3.2 y_τmax, tip cap) with Harris carburising time, hardness and residual-stress profiles for "
                        "S04 flank fracture, steel selection, heat-treatment route, finishing capability (S23/S05), peening, process "
                        "cost index (S26).",
                inputs="P1 L05-017 Table 1 FZG gear; P2 NASA AISI 9310 gear (L07-022, §7(b)); P3 B1/B2-class gear and P4 shaft seat: "
                       "illustrative user values, labelled. No Imports: S24 calls no other sheet's engine.",
                benchmark="; ".join(f"{e['application'][:70]}: {e['status']}" for e in entries),
                open_cals=[k.name for k in M.list_calibrations()],
                equations=["S24.1"], module="s24_materials.py",
                spec=f"03_Sheets/S24_materials-and-heat-treatment/SPEC.md v{M.SPEC_VERSION}")

    # ---------------------------------------------------------------- Inputs
    wi = B.wb.create_sheet("Inputs")
    B.put(wi, 1, 1, "Constants of the method text (SPEC §5.2, S24.1) and per-part inputs")
    header(wi, 2, ["Quantity", "Value", "Unit", "Source / note"], (52, 16, 10, 90))
    consts = [
        ("lo", "CHD lower bound per m_n", M.CHD_LO_PER_MN, "–", "SPEC §5.2, S24.1 (0.15 m_n)"),
        ("hi", "CHD upper bound per m_n", M.CHD_HI_PER_MN, "–", "SPEC §5.2, S24.1 (0.3 m_n)"),
        ("tip", "tip cap per m_n", M.CHD_TIP_PER_MN, "–", "SPEC §5.2, S24.1 (0.4 m_n − tip rule)"),
        ("ytau", "y_τmax / b_H", M.Y_TAU_PER_BH, "–", "SPEC §5.2 (line contact)"),
        ("hzMQ", "Hertz multiple MQ/ME", M.HERTZ_MULTIPLE["MQ"], "–", "ISO 6336-5 cl. 5.6.2.c via L07-027 Table 2"),
        ("hzML", "Hertz multiple ML", M.HERTZ_MULTIPLE["ML"], "–", "ISO 6336-5 cl. 5.6.2.c via L07-027 Table 2"),
        ("Tref", "k(T) reference temperature", M.K_T_REF_K, "K", "SPEC §3 k_carb_T, CAL_S24_k_carb"),
        ("Bk", "k(T) Q/2R", M.K_T_B_K, "K", "SPEC §6 CAL_S24_k_carb basis"),
        ("HV550", "CHD criterion", M.HV_CHD, "HV", "SPEC §5.2, §9 (550 HV1)"),
        ("YST", "Y_ST", M.Y_ST, "–", "L07-014 p. 242 (σ_FE = Y_ST σ_F,lim)"),
        ("shlo", "shaft CHD min at seats/splines", M.SHAFT_CHD[0], "mm", "SPEC §5.2"),
        ("shhi", "shaft CHD max at seats/splines", M.SHAFT_CHD[1], "mm", "SPEC §5.2"),
        ("secmn", "20MnCr5 section limit m_n", M.SECTION_LIMIT["m_n"], "mm", "SPEC §5.4 (~m_n 3)"),
    ]
    for i, (k, lab, v, u, s) in enumerate(consts, start=3):
        kv(B, wi, i, lab, v, u, s, key=k)
    r0 = 3 + len(consts) + 1
    B.put(wi, r0, 1, "NASA contact (L07-022 appendix), benchmark-input derivation of b_H for P2")
    nasa = [("nS", "S_max", BC.NASA["S_max"], "MPa", "L07-022 p. 4"), ("nR", "R (reduced radius)", BC.NASA["R"], "mm", "L07-022 appendix"),
            ("nE", "E", BC.NASA["E"], "MPa", "L07-022 appendix"), ("nnu", "ν", BC.NASA["nu"], "–", "L07-022 appendix")]
    for i, (k, lab, v, u, s) in enumerate(nasa, start=r0 + 1):
        kv(B, wi, i, lab, v, u, s, key=k)
    rb = r0 + 1 + len(nasa)
    kv(B, wi, rb, "b_H = 4 R (1 − ν²) S_max / E", bH_nasa, "mm", "L07-022 eqs. A5–A11 (b_H is S04's; BACKLOG)", key="nbH",
       formula=f"=4*{B.ref['nR']}*(1-{B.ref['nnu']}^2)*{B.ref['nS']}/{B.ref['nE']}")

    rp = rb + 2
    B.put(wi, rp, 1, "Parts (blue = input). b_H for P2 links to the derivation above; blank b_H: Hertz minimum not evaluated")
    pcols = ["Part", "kind", "m_n [mm]", "b_H [mm]", "quality", "steel", "route", "HV_surf", "HV_core", "CHD target [mm]",
             "core [HRC]", "finishing", "peened (1/0)", "T_carb [°C]", "tip reduction [mm]", "aerospace (1/0)"]
    header(wi, rp + 1, pcols)
    prow = {}
    for i, p in enumerate(parts, start=rp + 2):
        prow[p["name"]] = i
        vals = [p["name"], p.get("kind", "gear"), p.get("m_n"), None, p.get("quality"), p.get("steel"), p.get("route"), p.get("HV_surf"),
                p.get("HV_core"), p.get("CHD"), p.get("core_HRC"), p.get("finishing"), 1 if p.get("peened") else 0, p.get("T_C"),
                p.get("tip_reduction", 0.0), 1 if p.get("steel") == "SAE 9310" else 0]
        for j, v in enumerate(vals, 1):
            if v is not None:
                B.put(wi, i, j, v, "i" if j > 2 else None)
        if p.get("b_H") is not None:
            B.f(wi, i, 4, "=" + B.ref["nbH"], p["b_H"])
    for col, w in zip("EFGHIJKLMNOP", (9, 16, 9, 9, 9, 12, 10, 22, 10, 11, 12, 12)):
        wi.column_dimensions[col].width = w
    PI = lambda name, col: f"Inputs!${col}${prow[name]}"  # noqa: E731

    # ---------------------------------------------------------------- Classes
    wc = B.wb.create_sheet("Classes")
    B.put(wc, 1, 1, "ISO 6336-5 class values as transcribed (SPEC §5.1; CAL_S24_iso6336_5_table). σ_FE is named so; σ_F,lim = σ_FE/Y_ST "
                    "for reading only. RA/IGO blank until C07-001 (CAL_S24_class_limits).")
    header(wc, 3, ["Class", "Quality", "σ_H,lim [MPa]", "σ_FE [MPa]", "σ_FE band lo", "σ_FE band hi", "core band lo [HRC]",
                   "core band hi [HRC]", "σ_F,lim = σ_FE/Y_ST", "σ_FE peened = σ_FE × peen factor", "Hertz multiple", "RA max",
                   "IGO max", "requirements", "source", "confidence"],
           (8, 8, 12, 11, 11, 11, 11, 11, 14, 16, 10, 10, 10, 60, 60, 20))
    eh = M.TABLE["classes"]["Eh"]
    for i, qn in enumerate(["ML", "MQ", "ME"], start=4):
        q = eh["qualities"][qn]
        al = M.allowables("Eh", qn)
        B.put(wc, i, 1, "Eh")
        B.put(wc, i, 2, qn)
        B.put(wc, i, 3, q["sigma_Hlim"], "c")
        B.put(wc, i, 4, q["sigma_FE"], "c")
        if "sigma_FE_band" in q:
            B.put(wc, i, 5, q["sigma_FE_band"][0], "c")
            B.put(wc, i, 6, q["sigma_FE_band"][1], "c")
        if "core_HRC_band" in q:
            B.put(wc, i, 7, q["core_HRC_band"][0], "i")
            B.put(wc, i, 8, q["core_HRC_band"][1], "i")
        B.f(wc, i, 9, f"=D{i}/{B.ref['YST']}", al["sigma_FE"] / M.Y_ST)
        B.f(wc, i, 10, f"=D{i}*CAL_S24_peen_factor", M.allowables("Eh", qn, peened=True)["sigma_FE"])
        B.f(wc, i, 11, f'=IF(B{i}="ML",{B.ref["hzML"]},{B.ref["hzMQ"]})', M.HERTZ_MULTIPLE[qn])
        B.put(wc, i, 12, "blank (CAL_S24_class_limits)")
        B.put(wc, i, 13, "blank (CAL_S24_class_limits)")
        B.put(wc, i, 14, q["requirements"])
        B.put(wc, i, 15, eh["source"])
        B.put(wc, i, 16, eh["confidence"])
    for i, cl in enumerate(["IF", "NT", "NV", "V"], start=7):
        t = M.TABLE["classes"][cl]
        B.put(wc, i, 1, cl)
        B.put(wc, i, 2, "—")
        B.put(wc, i, 14, t["name"] + ": no values transcribed in the spec ('with their own values'); NOT_RUN")
        B.put(wc, i, 15, t["source"])
    B.put(wc, 12, 1, "Surface hardness (Eh)")
    B.put(wc, 12, 2, "58–62 (64) HRC; 680–740 HV (SPEC §5.1, §5.2)")
    B.put(wc, 13, 1, "Core hardness")
    B.put(wc, 13, 2, "gears 30–45 HRC at the tooth root centre; shafts 25–40 HRC (SPEC §5.2, §9)")
    B.put(wc, 14, 1, "Criterion")
    B.put(wc, 14, 2, "CHD at 550 HV1 (ISO/DIN); 'effective case depth at 50 HRC' ≈ 513 HV is a different depth (SPEC §9)")
    CL = lambda col: f"Classes!${col}$4:${col}$6"  # noqa: E731

    # ---------------------------------------------------------------- CaseDepth
    wd = B.wb.create_sheet("CaseDepth")
    B.put(wd, 1, 1, "S24.1 case-depth rule per gear and the Harris carburising time (k(T): CAL_S24_k_carb; f_eff: CAL_S24_f_eff)")
    dcols = ["Part", "m_n", "b_H", "quality", "0.15 m_n", "0.3 m_n", "0.4 m_n − tip", "y_τmax = 0.78 b_H", "multiple",
             "Hertz min", "CHD_min", "CHD_max", "feasible", "CHD target", "status", "T_carb [K]", "k(T) [mm/√h]", "t_carb [h]",
             "d_tot = k √t", "CHD back = f_eff d_tot"]
    header(wd, 3, dcols, [36] + [11] * 19)
    drow = {}
    for i, p in enumerate(gears, start=4):
        n = p["name"]
        drow[n] = i
        rr = R["rules"][n]
        B.f(wd, i, 1, "=" + PI(n, "A"), n)
        B.f(wd, i, 2, "=" + PI(n, "C"), p["m_n"])
        B.f(wd, i, 4, "=" + PI(n, "E"), p["quality"])
        B.f(wd, i, 5, f"=B{i}*{B.ref['lo']}", rr["lo_mn"])
        B.f(wd, i, 6, f"=B{i}*{B.ref['hi']}", rr["hi_mn"])
        B.f(wd, i, 7, f"=B{i}*{B.ref['tip']}-{PI(n, 'O')}", rr["tip_cap"])
        B.f(wd, i, 9, f'=IF(D{i}="ML",{B.ref["hzML"]},{B.ref["hzMQ"]})', rr["hertz_multiple"])
        if p.get("b_H") is not None:
            B.f(wd, i, 3, "=" + PI(n, "D"), p["b_H"])
            B.f(wd, i, 8, f"=C{i}*{B.ref['ytau']}", rr["y_tau_max"])
            B.f(wd, i, 10, f"=I{i}*H{i}", rr["hertz_min"])
            B.f(wd, i, 11, f"=MAX(E{i},J{i})", rr["CHD_min"])
        else:
            B.put(wd, i, 3, "— (S04)")
            B.put(wd, i, 8, "—")
            B.put(wd, i, 10, "—")
            B.f(wd, i, 11, f"=E{i}", rr["CHD_min"])
        B.f(wd, i, 12, f"=MIN(F{i},G{i})", rr["CHD_max"])
        B.f(wd, i, 13, f'=IF(K{i}<=L{i},"yes","NO")', "yes" if rr["feasible"] else "NO")
        B.f(wd, i, 14, "=" + PI(n, "J"), p["CHD"])
        B.f(wd, i, 15, f'=IF(AND(N{i}>=K{i},N{i}<=L{i}),"PASS",IF(N{i}<K{i},"BELOW MIN","ABOVE MAX"))', rr["status"])
        if p.get("T_C") is not None:
            TK = p["T_C"] + 273.15
            k = M.carb_coefficient(TK)
            t = M.carb_time(p["CHD"], TK)
            B.f(wd, i, 16, f"={PI(n, 'N')}+273.15", TK)
            B.f(wd, i, 17, f"=CAL_S24_k_carb*EXP(-{B.ref['Bk']}*(1/P{i}-1/{B.ref['Tref']}))", k)
            B.f(wd, i, 18, f"=(N{i}/(CAL_S24_f_eff*Q{i}))^2", t)
            B.f(wd, i, 19, f"=Q{i}*SQRT(R{i})", M.case_depth_total(TK, t))
            B.f(wd, i, 20, f"=CAL_S24_f_eff*S{i}", M.chd_from_time(TK, t))
    B.ref["P2.lo"] = f"'CaseDepth'!$E${drow['P2 NASA AISI 9310 test gear']}"
    B.ref["P2.hi"] = f"'CaseDepth'!$F${drow['P2 NASA AISI 9310 test gear']}"
    rk = 4 + len(gears) + 2
    B.put(wd, rk, 1, "k(T) at the spec's printed points (SPEC §3/§6)")
    header(wd, rk + 1, ["T [°C]", "T [K]", "k(T) [mm/√h]", "spec"])
    for j, (T, kp) in enumerate(BC.K_T_SPEC):
        r = rk + 2 + j
        B.put(wd, r, 1, T, "i")
        B.f(wd, r, 2, f"=A{r}+273.15", T + 273.15)
        B.f(wd, r, 3, f"=CAL_S24_k_carb*EXP(-{B.ref['Bk']}*(1/B{r}-1/{B.ref['Tref']}))", M.carb_coefficient(T + 273.15))
        B.put(wd, r, 4, kp)
        B.ref[f"k{int(T)}"] = f"'CaseDepth'!$C${r}"
    rs = rk + 2 + len(BC.K_T_SPEC) + 1
    B.put(wd, rs, 1, "Shafts (SPEC §5.2): CHD 0.6–1.2 mm at bearing seats/splines; surface 58–62 HRC; core 25–40 HRC")

    # ---------------------------------------------------------------- Profiles
    wp = B.wb.create_sheet("Profiles")
    B.put(wp, 1, 1, "Step 3: HV(y) = HV_core + (HV_surf − HV_core) exp[−c (y/CHD)^n], c = ln[(HV_surf − HV_core)/(550 − HV_core)], "
                    "n = CAL_S24_hv_shape (builder stand-in; ISO/TS 6336-4 Annex shape not held). σ_RS(y) = CAL_S24_residual_stress "
                    "(1 − y/CHD) to y = CHD (reading). τ_per(y) ∝ HV(y) in S04 (CAL_S04_Ktau_per).")
    prof = [p for p in gears if p["name"] in R["profiles"]]
    chart = ScatterChart()
    chart.title = "Hardness profile HV(y)"
    chart.x_axis.title = "depth y [mm]"
    chart.y_axis.title = "HV"
    chart.style = 13
    for b, p in enumerate(prof):
        col0 = 1 + b * 5
        n = p["name"]
        B.put(wp, 3, col0, n)
        B.put(wp, 4, col0, "HV_surf")
        B.f(wp, 4, col0 + 1, "=" + PI(n, "H"), p["HV_surf"])
        B.put(wp, 5, col0, "HV_core")
        B.f(wp, 5, col0 + 1, "=" + PI(n, "I"), p["HV_core"])
        B.put(wp, 6, col0, "CHD")
        B.f(wp, 6, col0 + 1, "=" + PI(n, "J"), p["CHD"])
        B.put(wp, 7, col0, "c")
        cc = L(col0 + 1)
        B.f(wp, 7, col0 + 1, f"=LN(({cc}4-{cc}5)/({B.ref['HV550']}-{cc}5))", M.hv_shape_c(p["HV_surf"], p["HV_core"]))
        header_row = 9
        for j, h in enumerate(["y [mm]", "HV(y)", "σ_RS(y) [MPa]"]):
            B.put(wp, header_row, col0 + j, h)
        style_header(wp, header_row, 3, col0)
        tab = R["profiles"][n]
        yc, hc, sc = L(col0), L(col0 + 1), L(col0 + 2)
        for k, row in enumerate(tab):
            r = header_row + 1 + k
            B.f(wp, r, col0, f"=${cc}$6*{DEPTH_FACTOR}*{k}/{N_PROFILE - 1}", row["y"])
            B.f(wp, r, col0 + 1, f"=${cc}$5+(${cc}$4-${cc}$5)*EXP(-${cc}$7*({yc}{r}/${cc}$6)^CAL_S24_hv_shape)", row["HV"])
            B.f(wp, r, col0 + 2, f"=CAL_S24_residual_stress*MAX(0,1-{yc}{r}/${cc}$6)", row["sigma_RS"])
        xs = Reference(wp, min_col=col0, min_row=header_row + 1, max_row=header_row + N_PROFILE)
        ys = Reference(wp, min_col=col0 + 1, min_row=header_row + 1, max_row=header_row + N_PROFILE)
        s = Series(ys, xs, title=n[:2])
        chart.series.append(s)
        # check points for the §8 acceptance (y = 0, y = CHD, y = 3 CHD): rows 10, 20, 40
        B.ref[f"prof.{n}.HV0"] = f"'Profiles'!${hc}${header_row + 1}"
        B.ref[f"prof.{n}.HVCHD"] = f"'Profiles'!${hc}${header_row + 1 + (N_PROFILE - 1) // int(DEPTH_FACTOR)}"
        B.ref[f"prof.{n}.cols"] = (yc, hc, sc, header_row)
    chart.height, chart.width = 10, 18
    wp.add_chart(chart, f"{L(1 + 5 * max(len(prof), 1))}3")

    # ---------------------------------------------------------------- Steels
    wst = B.wb.create_sheet("Steels")
    B.put(wst, 1, 1, "Step 4: candidates and equivalents (SPEC §3, §5.4); composition ranges and Jominy bands not held (SPEC §9: "
                     "equivalents are not identical)")
    header(wst, 3, ["Steel", "Family", "Use / rule", "Equivalents", "Cost", "Source"], (20, 30, 60, 60, 30, 16))
    for i, s in enumerate(M.TABLE["steels"], start=4):
        for j, k in enumerate(["steel", "family", "use", "equivalents", "cost", "source"], 1):
            B.put(wst, i, j, s[k])
    rsel = 4 + len(M.TABLE["steels"]) + 1
    B.put(wst, rsel, 1, "Selection per gear (first-ranked candidate by the SPEC §5.4 rules)")
    header(wst, rsel + 1, ["Part", "m_n", "aerospace", "section > limit", "first-ranked", "card steel"])
    for i, p in enumerate(gears, start=rsel + 2):
        n = p["name"]
        sel = R["steels"][n]
        B.f(wst, i, 1, "=" + PI(n, "A"), n)
        B.f(wst, i, 2, "=" + PI(n, "C"), p["m_n"])
        B.f(wst, i, 3, "=" + PI(n, "P"), 1 if p.get("steel") == "SAE 9310" else 0)
        B.f(wst, i, 4, f'=IF(B{i}>{B.ref["secmn"]},"yes","no")', "yes" if sel["big_section"] else "no")
        B.f(wst, i, 5, f'=IF(C{i}=1,"SAE 9310",IF(D{i}="yes","18CrNiMo7-6","20MnCr5"))', sel["ranked"][0][0])
        B.f(wst, i, 6, "=" + PI(n, "F"), p["steel"])

    # ---------------------------------------------------------------- Finishing
    wf = B.wb.create_sheet("Finishing")
    B.put(wf, 1, 1, "Step 6: process → ISO 1328 grade and R_a (SPEC §5.6; CAL_S24_capability; " + M.TABLE["finishing_source"] + ")")
    header(wf, 3, ["Process", "Q min", "Q max", "R_a min [µm]", "R_a max [µm]", "Note"], (28, 8, 8, 12, 12, 70))
    for i, row in enumerate(M.TABLE["finishing"], start=4):
        B.put(wf, i, 1, row["process"])
        for j, v in enumerate([row["Q"][0], row["Q"][1], row["Ra"][0], row["Ra"][1]], 2):
            B.put(wf, i, j, v if v is not None else "—", "c" if v is not None else None)
        B.put(wf, i, 6, row["note"])
    nfin = len(M.TABLE["finishing"])
    FN = lambda col: f"Finishing!${col}$4:${col}${3 + nfin}"  # noqa: E731
    B.put(wf, 5 + nfin, 1, "Friction materials (SPEC §5.9, pointers only)")
    for i, fm in enumerate(M.TABLE["friction_materials"], start=6 + nfin):
        B.put(wf, i, 1, fm["material"])
        B.put(wf, i, 2, fm["sheet"])
        B.put(wf, i, 6, fm["pointer"])

    # ---------------------------------------------------------------- Peening
    wpe = B.wb.create_sheet("Peening")
    B.put(wpe, 1, 1, "Step 7: shot peening (SPEC §5.7); root bending only, fades if ground afterwards (SPEC §9)")
    ps = M.peening_spec("MQ")
    rowsp = [("Almen intensity", "0.2–0.4 mmA", "SPEC §5.7"), ("coverage", "≥ 200 %", "SPEC §5.7"),
             ("residual stress", "−600 … −1,000 MPa at 20–50 µm", "SPEC §5.7"),
             ("bending gain", "+15–30 % (σ_FE × 1.15–1.30), qualified by pulsator tests", "SPEC §5.1, §5.7"),
             ("held: ISO 6336-5:2016 §6.7.2 note, Y_T", "ML 1.0, MQ 1.1, ME 1.05 (ME < MQ: check against the standard)",
              "L07-014 Table 15.21 p. 295"), ("held: AGMA 2004", "+25 %", "L07-014 §24.2.12 p. 578"),
             ("NASA 9310 specification", "Almen 0.18–0.23 mm (A strip), coverage 200 %, cast steel shot", "L07-022 Table I")]
    header(wpe, 3, ["Item", "Value", "Source"], (40, 70, 34))
    for i, (a, b, s) in enumerate(rowsp, start=4):
        B.put(wpe, i, 1, a)
        B.put(wpe, i, 2, b)
        B.put(wpe, i, 3, s)
    rq = 4 + len(rowsp) + 1
    header(wpe, rq, ["Quality", "σ_FE [MPa]", "σ_FE × CAL_S24_peen_factor", "× 1.15", "× 1.30"])
    for i, qn in enumerate(["ML", "MQ", "ME"], start=rq + 1):
        sp = M.peening_spec(qn, M.allowables("Eh", qn)["sigma_FE"])
        B.put(wpe, i, 1, qn)
        B.f(wpe, i, 2, f"=Classes!$D${4 + ['ML', 'MQ', 'ME'].index(qn)}", M.allowables("Eh", qn)["sigma_FE"])
        B.f(wpe, i, 3, f"=B{i}*CAL_S24_peen_factor", sp["sigma_FE_peened"])
        B.f(wpe, i, 4, f"=B{i}*1.15", sp["sigma_FE_band"][0])
        B.f(wpe, i, 5, f"=B{i}*1.3", sp["sigma_FE_band"][1])
    del ps

    # ---------------------------------------------------------------- CostIndex
    wx = B.wb.create_sheet("CostIndex")
    B.put(wx, 1, 1, "Step 8: relative cost per gear (SPEC §5.8; CAL_S24_cost_index), base hobbed + shaved + carburised = 1.0; low/high "
                    "ends of each increment carried. LPC vs gas: '±' in the spec, no number.")
    steps = list(M.COST_STEPS)
    cost_parts = [p for p in gears if p.get("steps") is not None]
    hdrx = ["Step", "low", "high"] + [p["name"][:2] for p in cost_parts] + ["defined route (§8)"]
    header(wx, 3, hdrx, [24, 8, 8] + [8] * (len(cost_parts) + 1))
    defined = ["grinding", "honing", "peening", "superfinishing", "ME_steel"]
    for i, s in enumerate(steps, start=4):
        B.put(wx, i, 1, s)
        B.put(wx, i, 2, M.COST_STEPS[s][0], "c")
        B.put(wx, i, 3, M.COST_STEPS[s][1], "c")
        for j, p in enumerate(cost_parts):
            B.put(wx, i, 4 + j, 1 if (s == "base" or s in p["steps"]) else 0, "i")
        B.put(wx, i, 4 + len(cost_parts), 1 if (s == "base" or s in defined) else 0, "i")
    last = 3 + len(steps)
    rsum = last + 1
    B.put(wx, rsum, 1, "index low")
    B.put(wx, rsum + 1, 1, "index high")
    for j, p in enumerate(cost_parts + [{"name": "defined", "steps": defined}]):
        col = L(4 + j)
        ci = M.cost_index(p["steps"])
        B.f(wx, rsum, 4 + j, f"=SUMPRODUCT($B$4:$B${last},{col}4:{col}{last})", ci["low"])
        B.f(wx, rsum + 1, 4 + j, f"=SUMPRODUCT($C$4:$C${last},{col}4:{col}{last})", ci["high"])
        B.ref[f"cost.{p['name']}"] = (col, rsum)

    # ---------------------------------------------------------------- Cards
    wk = B.wb.create_sheet("Cards")
    B.put(wk, 1, 1, "Material card per part (SPEC §4). σ_FE named so (S04 takes σ_FE; σ_F,lim = σ_FE/Y_ST). RA/IGO, grain size: "
                    "blank (CAL_S24_class_limits).")
    kcols = ["Part", "kind", "steel", "route", "quality", "CHD_min [mm]", "CHD_max [mm]", "CHD target", "CHD status", "surface",
             "core", "σ_H,lim [MPa]", "σ_FE [MPa]", "σ_F,lim (reading)", "Q min", "Q max", "R_a max [µm]", "peening",
             "t_carb [h]", "cost low", "cost high", "RA max", "IGO max", "criterion", "shaft strengths (S06)"]
    header(wk, 3, kcols, [36, 7, 14, 7, 8, 11, 11, 10, 11, 22, 18, 11, 11, 11, 7, 7, 10, 10, 9, 9, 9, 14, 14, 40, 40])
    cards = {cd["name"]: cd for cd in R["cards"]}
    for i, p in enumerate(parts, start=4):
        n = p["name"]
        cd = cards[n]
        B.f(wk, i, 1, "=" + PI(n, "A"), n)
        B.f(wk, i, 2, "=" + PI(n, "B"), p.get("kind", "gear"))
        B.f(wk, i, 3, "=" + PI(n, "F"), p["steel"])
        B.f(wk, i, 4, "=" + PI(n, "G"), p["route"])
        B.put(wk, i, 22, "blank (CAL_S24_class_limits)")
        B.put(wk, i, 23, "blank (CAL_S24_class_limits)")
        B.put(wk, i, 24, cd["criterion"])
        if p.get("kind") == "shaft":
            B.f(wk, i, 6, "=" + B.ref["shlo"], cd["CHD_min"])
            B.f(wk, i, 7, "=" + B.ref["shhi"], cd["CHD_max"])
            B.put(wk, i, 10, "58–62 HRC")
            B.put(wk, i, 11, "25–40 HRC")
            B.put(wk, i, 25, "R_m, R_p0.2, σ_bW, τ_tW, K_V: NOT_RUN (no values in SPEC, no held data sheet; BACKLOG)")
            continue
        d = drow[n]
        B.f(wk, i, 5, "=" + PI(n, "E"), p["quality"])
        B.f(wk, i, 6, f"=CaseDepth!K{d}", cd["CHD_min"])
        B.f(wk, i, 7, f"=CaseDepth!L{d}", cd["CHD_max"])
        B.f(wk, i, 8, f"=CaseDepth!N{d}", p["CHD"])
        B.f(wk, i, 9, f"=CaseDepth!O{d}", cd["CHD_status"])
        B.put(wk, i, 10, "58–62 HRC (680–740 HV)")
        B.put(wk, i, 11, "30–45 HRC (root centre)")
        B.f(wk, i, 12, f"=INDEX({CL('C')},MATCH(E{i},{CL('B')},0))", cd["sigma_Hlim"])
        core = PI(n, "K")
        peen = PI(n, "M")
        B.f(wk, i, 13, f'=IF(E{i}="MQ",IF({core}="",Classes!$D$5,IF({core}>=Classes!$H$5,Classes!$F$5,Classes!$E$5)),'
                       f'INDEX({CL("D")},MATCH(E{i},{CL("B")},0)))*IF({peen}=1,CAL_S24_peen_factor,1)', cd["sigma_FE"])
        B.f(wk, i, 14, f"=M{i}/{B.ref['YST']}", cd["sigma_FE"] / M.Y_ST)
        fin = PI(n, "L")
        B.f(wk, i, 15, f"=INDEX({FN('B')},MATCH({fin},{FN('A')},0))", cd["Q"][0])
        B.f(wk, i, 16, f"=INDEX({FN('C')},MATCH({fin},{FN('A')},0))", cd["Q"][1])
        B.f(wk, i, 17, f"=INDEX({FN('E')},MATCH({fin},{FN('A')},0))", cd["Ra"][1])
        B.f(wk, i, 18, f'=IF({peen}=1,"root: 0.2–0.4 mmA, ≥ 200 %","—")', "root: 0.2–0.4 mmA, ≥ 200 %" if p.get("peened") else "—")
        if p.get("T_C") is not None:
            B.f(wk, i, 19, f"=CaseDepth!R{d}", cd["t_carb_h"])
        col, rsum_ = B.ref[f"cost.{n}"]
        B.f(wk, i, 20, f"=CostIndex!{col}{rsum_}", cd["cost"]["low"])
        B.f(wk, i, 21, f"=CostIndex!{col}{rsum_ + 1}", cd["cost"]["high"])

    # ---------------------------------------------------------------- Benchmark
    wb_ = B.wb.create_sheet("Benchmark")
    B.put(wb_, 1, 1, "Benchmark rows: k(T) and §7(b) band rows are live links; the rest is the run record (results/S24.json)")
    header(wb_, 3, ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"], (60, 12, 12, 12, 10, 10, 90))
    recs = {ch["name"]: ch for e in entries for ch in e["checks"]}
    r = 4
    for name, key, pub, note in BC.LIVE:
        rec = recs[name]
        B.put(wb_, r, 1, name)
        B.f(wb_, r, 2, "=" + B.ref[key], rec["ours"])
        B.put(wb_, r, 3, pub)
        B.f(wb_, r, 4, f"=B{r}/C{r}-1", rec["ours"] / pub - 1)
        B.put(wb_, r, 5, BC.TOL)
        B.f(wb_, r, 6, f'=IF(ABS(D{r})<=E{r},"PASS","FAIL")', rec["status"])
        B.put(wb_, r, 7, note)
        r += 1
    names = {x[0] for x in BC.LIVE}
    r += 1
    B.put(wb_, r, 1, "Run record (other rows)")
    r += 1
    for e in entries:
        B.put(wb_, r, 1, f"{e['benchmark']} · {e['application']} — {e['status']}")
        r += 1
        for ch in e["checks"]:
            if ch["name"] in names:
                continue
            for j, k in enumerate(["name", "ours", "public", "deviation", "tolerance", "status", "note"], 1):
                v = ch[k]
                wb_.cell(row=r, column=j, value=json.dumps(v) if isinstance(v, (dict, list, bool)) else v)
            r += 1

    # ---------------------------------------------------------------- Calibrations
    wcal = B.wb.create_sheet("Calibrations")
    write_calibrations(wcal, M.CALS)
    for i, k in enumerate(M.CALS, start=2):
        if k in NUM_CALS:
            define_name(B.wb, k, "Calibrations", f"$B${i}")

    order = ["Cover", "Inputs", "Classes", "Cards", "CaseDepth", "Profiles", "Steels", "Finishing", "Peening", "CostIndex",
             "Benchmark", "Calibrations"]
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
