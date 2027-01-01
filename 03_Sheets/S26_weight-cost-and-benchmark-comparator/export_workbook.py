"""Writes S26_weight-cost-and-benchmark-comparator.xlsx from the module. Every computed cell is a live formula registered with the
module's value for it (`Book.expect`); the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC §10 'Workbook:' line, compared as a set): Cover, Inputs, Packs (imported), Metrics, Mass, Cost (structure + tornado),
Comparator (table + density-cost chart), Trends, Deviations, Calibrations; plus Imports (S22 engine call for the housing mass and
T_max of S22's case; the other sheets' benchmark rows from benchmarks.json, each with source sheet, version, run id and date;
SPEC_CONVENTIONS 'Built means', Imports tab 2026-11-07). S26's own benchmark deviation and status cells are live formulas on
Deviations (fable-2 §236(e)); the §10 line has no Benchmark tab."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s26_comparator as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402
from openpyxl import Workbook  # noqa: E402

OUT = os.path.join(HERE, "S26_weight-cost-and-benchmark-comparator.xlsx")
ORDER = ["Cover", "Inputs", "Packs", "Metrics", "Mass", "Cost", "Comparator", "Trends", "Deviations", "Calibrations", "Imports"]


class Book:
    def __init__(self):
        self.wb = Workbook()
        self.expect = {}
        self.ref = {}

    def put(self, ws, r, c, v, kind=None):
        if isinstance(v, (list, tuple, dict)):
            v = json.dumps(v, ensure_ascii=False)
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

    def at(self, ws, r, c):
        return f"'{ws.title}'!${L(c)}${r}"


def hdr(ws, r, names, widths=None):
    for j, h in enumerate(names, 1):
        ws.cell(row=r, column=j, value=h)
    style_header(ws, r, len(names))
    for j, w in enumerate(widths or [], 1):
        ws.column_dimensions[L(j)].width = w


def build(path=OUT, entries=None):
    case = BC.workbook_case()
    R = M.run(case)
    rows = R["rows"]
    entries = entries if entries is not None else BC.all_cases()
    s22 = BC.s22_import()
    runs = list(BC.runs_import())
    B = Book()

    # ================================================================ Cover
    ws = B.wb.active
    ws.title = "Cover"
    write_cover(ws, code="S26", title="Weight, cost and benchmark comparator", version=M.VERSION,
                purpose="Torque density, volumetric and power density and cost per N m / per kW of the leaders (S26.1) with the torque "
                        "basis and the mass basis in every row; leaders' bands per class and basis; a bottom-up mass (step 2) and the "
                        "EPA/FEV cost structure (S26.2) on held teardown roll-ups and MAQS rows, regionalised, with a tornado (step 6); "
                        "the deviation table over the other sheets' benchmark rows and the 'six benchmarks run' count (step 4); trend "
                        "lines (step 5). The design row D1 is an illustration on S22's case.",
                inputs="Packs B1-B13 (data.json), L12-019 slide 11, L12-001 unit data (Packs tab); design D1 components (Mass); "
                       "L12-001/L12-002 roll-ups and L12-005 MAQS rows (Cost); CAL_S26_* marks (Calibrations); S22 engine call and "
                       "benchmarks.json rows (Imports).",
                benchmark="; ".join(f"{e['benchmark']}: {e['status']}" for e in entries),
                open_cals=[k.name for k in M.list_calibrations()],
                equations=["S26.1", "S26.2"], module="s26_comparator.py",
                spec=f"03_Sheets/S26_weight-cost-and-benchmark-comparator/SPEC.md v{M.SPEC_VERSION}")

    # ================================================================ Calibrations
    wc = B.wb.create_sheet("Calibrations")
    write_calibrations(wc, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 3
    B.put(wc, r, 1, "Numeric components of the marks (the cells the formulas read)")
    tol = M.cal("CAL_S26_tolerances")
    mk = M.cal("CAL_S26_markups")
    comps = [("misc", "CAL_S26_mass_misc", M.cal("CAL_S26_mass_misc"), "–")]
    comps += [(f"tol.{k}", f"CAL_S26_tolerances.{k}", v, "–") for k, v in tol.items()]
    for cls, rr in mk["classes"].items():
        for k in M.MARKUP_KEYS:
            comps.append((f"cls.{cls}.{k}", f"CAL_S26_markups '{cls}' {k}", rr[k], "–"))
    for reg, ff in M.cal("CAL_S26_region_factors").items():
        for k, v in ff.items():
            comps.append((f"reg.{reg}.{k}", f"CAL_S26_region_factors {reg} {k}", v, "–"))
    comps.append(("infl", "CAL_S26_inflation index", M.cal("CAL_S26_inflation")["index"], "–"))
    for k, (key, label, v, u) in enumerate(comps, start=r + 1):
        B.put(wc, k, 1, label)
        B.put(wc, k, 2, v, "c")
        B.put(wc, k, 3, u)
        B.name("cal." + key, wc, k)
    k += 2
    B.put(wc, k, 1, "Default mark-up class (CAL_S26_markups.default_class)")
    B.put(wc, k, 2, mk["default_class"], "c")
    k += 1
    dcls = mk["default_class"]
    B.put(wc, k, 1, "Default class total mark-up rate (scrap + SG&A + profit + ED&T)")
    B.f(wc, k, 2, "=" + "+".join(B.ref[f"cal.cls.{dcls}.{x}"] for x in M.MARKUP_KEYS), sum(mk["classes"][dcls][x] for x in M.MARKUP_KEYS))
    B.name("cal.R_default", wc, k)
    wc.column_dimensions["A"].width = 70

    # ================================================================ Imports
    wm = B.wb.create_sheet("Imports")
    B.put(wm, 1, 1, "Imported values (SPEC_CONVENTIONS 'Built means'; run id per RULINGS round 8 'Imported results' (c)): S22 engine "
                    "call; the other sheets' benchmark checks read from benchmarks.json (S26 rows excluded; sheetkit.run_id of each run)")
    cols = ["Key", "Value (ours)", "Public", "Lo", "Hi", "Tolerance", "Source sheet", "Version", "Run id", "Date", "Item"]
    hdr(wm, 2, cols, (14, 16, 14, 10, 10, 10, 8, 9, 14, 11, 110))
    r = 3
    for im in s22["imports"]:
        B.put(wm, r, 1, im["key"])
        B.put(wm, r, 2, im["value"])
        B.put(wm, r, 3, None)
        B.put(wm, r, 6, "")
        for j, kk in zip(range(7, 12), ["source_sheet", "version", "run_id", "date", "item"]):
            B.put(wm, r, j, im[kk])
        B.name("imp." + im["key"], wm, r)
        r += 1
    rid_of = {(x["sheet"], x["benchmark"], x["application"]): x["run_id"] for x in runs}
    sc = R["sheet_checks"]
    imp_rows = []
    for i, x in enumerate(sc, start=1):
        rid = rid_of[(x["sheet"], x["benchmark"], x["application"])]
        B.put(wm, r, 1, f"chk{i}")
        B.put(wm, r, 2, x["ours"])
        B.put(wm, r, 3, x.get("public"))
        B.put(wm, r, 4, x.get("lo"))
        B.put(wm, r, 5, x.get("hi"))
        B.put(wm, r, 6, x.get("tol"))
        for j, v in zip(range(7, 12), [x["sheet"], x["version"], rid, x["run_date"],
                                         f"{x['benchmark']} · {x['name']} (recorded {x['recorded']})"]):
            B.put(wm, r, j, v)
        imp_rows.append(r)
        r += 1
    r += 1
    B.put(wm, r, 1, "Runs of the other sheets (benchmark code and status, for the 'six benchmarks run' count)")
    r += 1
    hdr(wm, r, ["Run", "Benchmark", "Status", "", "", "", "Source sheet", "Version", "Run id", "Date", "Application"])
    r += 1
    run_r0 = r
    for i, x in enumerate(runs, start=1):
        B.put(wm, r, 1, f"run{i}")
        B.put(wm, r, 2, x["benchmark"])
        B.put(wm, r, 3, x["status"])
        for j, v in zip(range(7, 12), [x["sheet"], x["sheet_version"], x["run_id"], x.get("run_date", ""), x["application"]]):
            B.put(wm, r, j, v)
        r += 1
    run_r1 = r - 1
    bench_rng = f"'Imports'!$B${run_r0}:$B${run_r1}"
    stat_rng = f"'Imports'!$C${run_r0}:$C${run_r1}"

    # ================================================================ Inputs
    wi = B.wb.create_sheet("Inputs")
    hdr(wi, 2, ["Quantity", "Value", "Unit", "Source / note"], (52, 22, 10, 100))
    B.put(wi, 1, 1, "Inputs: the design row, the comparison rules and the run settings")
    d = R["design"]
    rr = 3
    for label, v, u, note, key in [
            ("Design id", d["id"], "-", d["label"], "in.id"),
            ("Class", d["class"], "-", "grouping key (SPEC §9: compare within a class)", "in.class"),
            ("Torque basis", d["T_basis"], "-", "input, axle or motor (SPEC v0.2 header)", "in.Tb"),
            ("Mass basis code", d["m_code"], "-", d["m_basis"], "in.mc")]:
        B.put(wi, rr, 1, label)
        B.put(wi, rr, 2, v, "i")
        B.put(wi, rr, 3, u)
        B.put(wi, rr, 4, note)
        B.name(key, wi, rr)
        rr += 1
    B.put(wi, rr, 1, "T_max of the design")
    B.f(wi, rr, 2, "=" + B.ref["imp.S22.T_max"], d["T"])
    B.put(wi, rr, 3, "N m")
    B.put(wi, rr, 4, "S22 illustrative case fea.T_max (Imports)")
    B.name("in.T", wi, rr)
    rr += 1
    for label, key, v in [("Mass tolerance", "tol.mass", tol["mass"]), ("Cost tolerance", "tol.cost", tol["cost"]),
                          ("Ratio tolerance (no tooth counts)", "tol.ratio", tol["ratio"]),
                          ("Efficiency tolerance [points]", "tol.efficiency_pt", tol["efficiency_pt"]),
                          ("Other metrics tolerance", "tol.default", tol["default"])]:
        B.put(wi, rr, 1, label)
        B.f(wi, rr, 2, "=" + B.ref["cal." + key], v)
        B.put(wi, rr, 4, "CAL_S26_tolerances (SPEC step 4, §6)")
        B.name("in." + key, wi, rr)
        rr += 1
    B.put(wi, rr, 1, "SPEC §7 cost-structure tolerance")
    B.put(wi, rr, 2, BC.TOL_COST, "i")
    B.put(wi, rr, 4, "SPEC §7 and §8: within 10 %")
    B.name("in.tol7", wi, rr)
    rr += 1
    B.put(wi, rr, 1, "Sensitivity step")
    B.put(wi, rr, 2, R["sensitivity"]["delta"], "i")
    B.put(wi, rr, 4, "SPEC step 6: one at a time ±20 %")
    B.name("in.delta", wi, rr)
    rr += 1
    B.put(wi, rr, 1, "Band membership: minimum confidence")
    B.put(wi, rr, 2, M.MIN_BAND_CONF, "i")
    B.put(wi, rr, 4, "SPEC_CONVENTIONS: nothing below Medium enters a sheet without a CALIBRATE mark (builder reading for the band)")
    rr += 1
    B.put(wi, rr, 1, "Pack agreement tolerance (half a unit in the 2nd decimal)")
    B.put(wi, rr, 2, BC.HALF_UNIT, "i")
    B.put(wi, rr, 3, "N m/kg")
    B.name("in.half", wi, rr)
    rr += 1
    B.put(wi, rr, 1, "L12-019 print tolerance (half a unit in the 1st decimal)")
    B.put(wi, rr, 2, BC.HALF_UNIT_1, "i")
    B.put(wi, rr, 3, "kW/L")
    B.name("in.half1", wi, rr)

    # ================================================================ Packs (imported)
    wp = B.wb.create_sheet("Packs")
    B.put(wp, 1, 1, "Comparator rows as imported: benchmark packs (04_Benchmarks/B*/data.json, value rows with source ids), L12-019 slide 11 "
                    "and L12-001 unit data. Torque basis and mass basis per row (SPEC §9; RULINGS round 8 §183)")
    pc = ["Id", "Label", "Source", "Class", "T", "T basis", "T source", "m", "Mass code", "Mass basis", "Mass source", "V EDU", "V motor-inv.",
          "P", "Cost/kW", "Pack derived rho_T", "Printed kW/L", "Confidence", "Book row"]
    hdr(wp, 3, pc, (16, 40, 9, 8, 8, 14, 50, 8, 10, 60, 40, 8, 10, 7, 8, 10, 9, 11, 9))
    pr = {}
    r = 4
    for row in rows:
        vals = [row["id"], row["label"], row["source"], row["class"], row["T"], row["T_basis"], row["T_src"], row["m"], row["m_code"],
                row["m_basis"], row["m_src"], row.get("V"), row.get("V_power"), row.get("P"), row.get("cost_per_kW"), row.get("derived"),
                row.get("printed_pV"), row["conf"], row.get("book")]
        for j, v in enumerate(vals, 1):
            B.put(wp, r, j, v)
        pr[row["id"]] = r
        r += 1
    r += 1
    B.put(wp, r, 1, "Conversions and cost rows the book prints (ch35 X-35.14-17, 21, 22, 24, 25)")
    r += 1
    hdr(wp, r, ["Row", "Quantity", "Input", "", "Value", "Unit", "Source"])
    r += 1
    b3 = M.load_pack("B3_zf-8hp")["values"]
    conv = [("X-35.14", "516 lb ft in N m (FEV/ICCT 8HP70 rating)", 516, f"=C{{r}}*{M.LBF_FT}", 516 * M.LBF_FT, "N m", "B3-S01; L12-026"),
            ("X-35.15", "196 lb in kg (FEV/ICCT 8HP70 with ATF)", 196, f"=C{{r}}*{M.LB}", 196 * M.LB, "kg", "B3-S01"),
            ("X-35.24", "650 lb ft in N m (TR-6060 top rating)", 650, f"=C{{r}}*{M.LBF_FT}", 650 * M.LBF_FT, "N m", "B1-S01"),
            ("X-35.25", "430 lb ft in N m (TR-6060 lowest rating)", 430, f"=C{{r}}*{M.LBF_FT}", 430 * M.LBF_FT, "N m", "B1-S01"),
            ("—", "207 lb in kg (L12-002 DQ250 incl. DMF)", 207, f"=C{{r}}*{M.LB}", 207 * M.LB, "kg", "L12-002 p. 2-15")]
    for rid, q, inp, fml, v, u, src in conv:
        B.put(wp, r, 1, rid)
        B.put(wp, r, 2, q)
        B.put(wp, r, 3, inp, "i")
        B.f(wp, r, 5, fml.format(r=r), v)
        B.put(wp, r, 6, u)
        B.put(wp, r, 7, src)
        B.name("conv." + rid, wp, r, 5)
        r += 1
    B.put(wp, r, 1, "X-35.16")
    B.put(wp, r, 2, "ICCT mass (196 lb) against the ZF 87 kg [%]")
    B.f(wp, r, 5, f"=100*({B.ref['conv.X-35.15']}/'Packs'!H{pr['B3.8HP70']}-1)",
        100 * (196 * M.LB / 87.0 - 1))
    B.put(wp, r, 6, "%")
    r += 1
    B.put(wp, r, 1, "X-35.17")
    B.put(wp, r, 2, "Model 3: axle-basis over motor-basis density (= 3669/416, same mass)")
    B.f(wp, r, 5, f"=E{pr['L12-019.M3']}/E{pr['B9.M3-motor']}", 3669.0 / 416.0)
    r += 1
    sub = b3["teardown_cost_subsystems"]["value"]
    B.put(wp, r, 1, "FEV/ICCT 8HP70 vs 6HP28, incremental direct manufacturing cost by subsystem (L12-026 Table E-12 p. 92; pack B3 "
                    "teardown_cost_subsystems), EUR 2010/11")
    r += 1
    s0 = r
    for kk, v in sub.items():
        B.put(wp, r, 2, kk)
        B.put(wp, r, 3, v, "i")
        r += 1
    B.put(wp, r, 1, "X-35.21")
    B.put(wp, r, 2, "Sum of the subsystem increments [EUR]")
    B.f(wp, r, 5, f"=SUM(C{s0}:C{r - 1})", float(sum(sub.values())))
    B.name("icct.sum", wp, r, 5)
    B.put(wp, r, 6, "EUR")
    r += 1
    B.put(wp, r, 2, "Printed net incremental direct manufacturing cost (Table E-12; pack teardown_cost_direct_vs_6HP28)")
    B.put(wp, r, 3, b3["teardown_cost_direct_vs_6HP28"]["value"], "i")
    B.name("icct.printed", wp, r, 3)
    r += 1
    tot = b3["teardown_cost_total_with_indirect"]["value"]
    B.put(wp, r, 2, "Net incremental (direct + indirect, with learning) 2012, 2016, 2020, 2025 [EUR] (Table E-14 p. 93; pack)")
    for j, (yy, v) in enumerate(tot.items()):
        B.put(wp, r, 3 + j, v, "i")
    t_r = r
    r += 1
    B.put(wp, r, 1, "X-35.22")
    B.put(wp, r, 2, "Change 2012 to 2025 [%]")
    B.f(wp, r, 5, f"=100*(F{t_r}/C{t_r}-1)", 100 * (tot["2025"] / tot["2012"] - 1))
    r += 1
    e13 = BC.L12026_E13
    B.put(wp, r, 1, "INFO")
    B.put(wp, r, 2, "2012 with the E-13 short-term ICMs on the rounded 52 EUR: 52 × (1 + warranty 0.045 + other 0.343) "
                    "(printed 73; learning and the ICM split are outside S26.2, BACKLOG)")
    B.put(wp, r, 3, e13["icm_warranty"]["short"], "i")
    B.put(wp, r, 4, e13["icm_other"]["short"], "i")
    B.f(wp, r, 5, f"={B.ref['icct.sum']}*(1+C{r}+D{r})", float(sum(sub.values())) * (1 + e13["icm_warranty"]["short"] + e13["icm_other"]["short"]))
    r += 1

    # ================================================================ Metrics
    wt = B.wb.create_sheet("Metrics")
    B.put(wt, 1, 1, "S26.1 per comparator row: rho_T = T/m, rho_V = T/V, p_V = P/V (motor-inverter volume where the source uses it), "
                    "C = cost/kW × P, c_T = C/T, c_P; pack agreement and the book's printed values")
    mc = ["Id", "Class", "T basis", "Mass code", "Conf.", "T [N m]", "m [kg]", "rho_T [N m/kg]", "rho_V [N m/L]", "p_V [kW/L]",
          "p_V whole [kW/L]", "C_unit", "c_T [/N m]", "c_P [/kW]", "Pack derived", "|Δ|", "Pack check"]
    hdr(wt, 3, mc, (16, 9, 14, 10, 11, 9, 9, 12, 11, 10, 11, 10, 10, 10, 10, 9, 10))
    mr = {}
    r = 4
    bv = BC.BOOK_X35
    for row in rows:
        p = pr[row["id"]]
        mt = R["metrics"][row["id"]]
        B.put(wt, r, 1, row["id"])
        B.put(wt, r, 2, row["class"])
        B.put(wt, r, 3, row["T_basis"])
        B.put(wt, r, 4, row["m_code"])
        B.put(wt, r, 5, row["conf"])
        B.f(wt, r, 6, f"='Packs'!E{p}", row["T"])
        B.f(wt, r, 7, f"='Packs'!H{p}", row["m"])
        B.f(wt, r, 8, f"=F{r}/G{r}", mt["rho_T"])
        if row.get("V"):
            B.f(wt, r, 9, f"=F{r}/'Packs'!L{p}", mt["rho_V"])
            B.f(wt, r, 11, f"='Packs'!N{p}/'Packs'!L{p}", mt["p_V_whole"])
        if row.get("V_power"):
            B.f(wt, r, 10, f"='Packs'!N{p}/'Packs'!M{p}", mt["p_V"])
        if row.get("cost_per_kW") is not None:
            B.f(wt, r, 12, f"='Packs'!O{p}*'Packs'!N{p}", mt["C_unit"])
            B.f(wt, r, 13, f"=L{r}/F{r}", mt["c_T"])
            B.f(wt, r, 14, f"=L{r}/'Packs'!N{p}", mt["c_P"])
        if row.get("derived") is not None:
            B.f(wt, r, 15, f"='Packs'!P{p}", row["derived"])
            B.f(wt, r, 16, f"=ABS(H{r}-O{r})", abs(mt["rho_T"] - row["derived"]))
            ok = abs(mt["rho_T"] - row["derived"]) <= BC.HALF_UNIT
            B.f(wt, r, 17, f'=IF(P{r}<={B.ref["in.half"]},"PASS","FAIL")', "PASS" if ok else "FAIL")
            B.name(f"met.{row['id']}.rho", wt, r, 8)
        mr[row["id"]] = r
        B.name(f"met.{row['id']}.rhoT", wt, r, 8)
        B.name(f"met.{row['id']}.pV", wt, r, 10)
        r += 1
    r += 1
    B.put(wt, r, 1, "Book Part X ch35 rows produced by S26 (01_Book/RevB/tools/partX_checks/ch35_bookrows.py; printed under \\pend{S26})")
    r += 1
    hdr(wt, r, ["Book row", "Comparator row", "Quantity", "S26 value", "Book value", "Digits", "Match"])
    r += 1
    for bid, (rid, q, printed, dig) in bv.items():
        col = {"rho_T": "H", "p_V": "J", "p_V_whole": "K", "C_unit": "L"}[q]
        v = R["metrics"][rid][q]
        B.put(wt, r, 1, bid)
        B.put(wt, r, 2, rid)
        B.put(wt, r, 3, q)
        B.f(wt, r, 4, f"={col}{mr[rid]}", v)
        B.put(wt, r, 5, printed)
        B.put(wt, r, 6, dig)
        B.f(wt, r, 7, f'=IF(ROUND(D{r},F{r})=E{r},"match","differs")', "match" if round(v, dig) == printed else "differs")
        r += 1

    # ================================================================ Mass
    wa = B.wb.create_sheet("Mass")
    B.put(wa, 1, 1, "SPEC step 2: bottom-up mass of the illustrative design D1 (housing from S22's engine; every other mass an illustrative "
                    "user input: no sheet exports a part mass today, BACKLOG)")
    hdr(wa, 3, ["Subsystem", "Item", "Mass [kg]", "Source"], (18, 40, 12, 60))
    r = 4
    for c in d["components"]:
        B.put(wa, r, 1, c["subsystem"])
        B.put(wa, r, 2, c["item"])
        if c["subsystem"] == "housing":
            B.f(wa, r, 3, "=" + B.ref["imp.S22.m_housing"], c["mass_kg"])
        else:
            B.put(wa, r, 3, c["mass_kg"], "i")
        B.put(wa, r, 4, c["source"])
        r += 1
    mb = R["mass"]
    B.put(wa, r, 1, "Σ components")
    B.f(wa, r, 3, f"=SUM(C4:C{r - 1})", mb["sum"])
    s_r = r
    r += 1
    B.put(wa, r, 1, "misc (fasteners, seals) = Σ × CAL_S26_mass_misc")
    B.f(wa, r, 3, f"=C{s_r}*{B.ref['cal.misc']}", mb["misc"])
    r += 1
    B.put(wa, r, 1, "m (bottom-up, basis: " + d["m_basis"] + ")")
    B.f(wa, r, 3, f"=C{s_r}+C{r - 1}", mb["total"])
    B.name("mass.total", wa, r, 3)
    r += 1
    B.put(wa, r, 1, "T_max")
    B.f(wa, r, 3, "=" + B.ref["in.T"], d["T"])
    r += 1
    B.put(wa, r, 1, "rho_T = T_max/m (S26.1)")
    B.f(wa, r, 3, f"=C{r - 1}/{B.ref['mass.total']}", R["comparator"]["rho_T"])
    B.name("mass.rho", wa, r, 3)
    B.put(wa, r, 4, "N m/kg, torque basis input, mass basis wet")

    # ================================================================ Cost
    wo = B.wb.create_sheet("Cost")
    B.put(wo, 1, 1, "S26.2 in the EPA/FEV structure: (A) part rows of a held MAQS; (B) the held system roll-ups; (C) regionalised; "
                    "(D) tornado. Currency USD of the source year (2008-2010 rates)")
    r = 3
    B.put(wo, r, 1, f"(A) {BC.MAQS_SRC}: material = m p (1 + s); labour = r_lab n_op/pph; burden = r_bur n_lines k_par/pph; "
                    f"mark-up = mfg × (scrap + SG&A + profit + ED&T); net = (mfg + mark-up) × qty")
    r += 1
    ac = ["Ref", "Item", "Qty", "m [kg]", "p [$/kg]", "r_lab [$/h]", "n_op", "r_bur [$/h]", "n_lines", "k_par", "pph", "scrap", "SG&A",
          "profit", "ED&T", "Material", "Labour", "Burden", "Mfg", "Mark-up rate", "Mark-up", "Net each", "Net × qty", "Printed net"]
    hdr(wo, r, ac, (10, 44, 5, 8, 8, 8, 6, 8, 7, 6, 6, 7, 7, 7, 7, 9, 9, 9, 9, 9, 9, 9, 9, 9))
    r += 1
    for p, res in zip(BC.MAQS, R["maqs"]):
        op = p["ops"][0]
        rates = p.get("markup") or M.markup_rates(p.get("markup_class"))
        vals = [p["ref"], p["item"], p["qty"], p.get("mass_kg", 0.0), p.get("price_kg", 0.0), op["r_lab"], op["n_op"], op["r_bur"],
                op["n_lines"], op["k_par"], op["pph"], rates["scrap"], rates["sga"], rates["profit"], rates["edt"]]
        for j, v in enumerate(vals, 1):
            B.put(wo, r, j, v, "i" if j >= 3 else None)
        B.f(wo, r, 16, f"=D{r}*E{r}", res["material"])
        B.f(wo, r, 17, f"=F{r}*G{r}/K{r}", res["labour"])
        B.f(wo, r, 18, f"=H{r}*I{r}*J{r}/K{r}", res["burden"])
        B.f(wo, r, 19, f"=P{r}+Q{r}+R{r}", res["mfg"])
        B.f(wo, r, 20, f"=L{r}+M{r}+N{r}+O{r}", res["markup_rate"])
        B.f(wo, r, 21, f"=S{r}*T{r}", res["markup"])
        B.f(wo, r, 22, f"=S{r}+U{r}", res["net_each"])
        B.f(wo, r, 23, f"=V{r}*C{r}", res["net"])
        B.put(wo, r, 24, p["printed"]["net"])
        B.name(f"maqs.{p['ref']}", wo, r, 23)
        r += 1
    r += 1
    B.put(wo, r, 1, "(B) System roll-ups (subsystems that differ between the configurations): mfg = M + L + B; net = mfg + printed mark-up "
                    "+ packaging; default-class net = mfg (1 + R_class) + packaging (OEM-make subsystems R = 0)")
    r += 1
    bc = ["Roll-up", "Subsystem", "M", "L", "B", "Mfg", "Printed mark-up", "Packaging", "Net (printed mark-ups)", "Class R",
          "Net (default class)"]
    hdr(wo, r, bc)
    r += 1
    rolls = case["rollups"]
    tot_ref = {}
    for rname, rc in rolls.items():
        res = R["rollups"][rname]
        r0 = r
        for sname, (Mv, Lv, Bv) in rc["subsystems"].items():
            B.put(wo, r, 1, rname)
            B.put(wo, r, 2, sname)
            B.put(wo, r, 3, Mv, "i")
            B.put(wo, r, 4, Lv, "i")
            B.put(wo, r, 5, Bv, "i")
            B.f(wo, r, 6, f"=C{r}+D{r}+E{r}", res["printed_markups"]["subsystems"][sname]["mfg"])
            B.put(wo, r, 7, rc["markups"][sname], "i")
            B.put(wo, r, 8, (rc.get("packaging") or {}).get(sname, 0.0), "i")
            B.f(wo, r, 9, f"=F{r}+G{r}+H{r}", res["printed_markups"]["subsystems"][sname]["net"])
            dr = (rc.get("default_rates") or {}).get(sname)
            if dr == "OEM make (no supplier mark-up)":
                B.put(wo, r, 10, 0.0, "i")
                B.put(wo, r, 12, "OEM make (Table 2-4 prints no mark-up)")
            else:
                B.f(wo, r, 10, "=" + B.ref["cal.R_default"], sum(M.markup_rates()[x] for x in M.MARKUP_KEYS))
            B.f(wo, r, 11, f"=F{r}*(1+J{r})+H{r}", res["default_class"]["subsystems"][sname]["net"])
            r += 1
        B.put(wo, r, 1, rname)
        B.put(wo, r, 2, "TOTAL")
        tt, td = res["printed_markups"]["total"], res["default_class"]["total"]
        for col, key in ((3, "M"), (4, "L"), (5, "B"), (6, "mfg"), (7, "markup"), (8, "packaging"), (9, "net")):
            B.f(wo, r, col, f"=SUM({L(col)}{r0}:{L(col)}{r - 1})", tt[key])
        B.f(wo, r, 11, f"=SUM(K{r0}:K{r - 1})", td["net"])
        tot_ref[rname] = r
        B.name(f"roll.{rname}.mfg", wo, r, 6)
        B.name(f"roll.{rname}.net", wo, r, 9)
        B.name(f"roll.{rname}.dnet", wo, r, 11)
        r += 2
    nn, bb = "L12-001 8HP70 (new)", "L12-001 6HP28 (base)"
    B.put(wo, r, 1, "L12-001 increment 8HP70 − 6HP28")
    B.put(wo, r, 2, "printed mark-ups / default class")
    inc_p = R["rollups"][nn]["printed_markups"]["total"]["net"] - R["rollups"][bb]["printed_markups"]["total"]["net"]
    inc_d = R["rollups"][nn]["default_class"]["total"]["net"] - R["rollups"][bb]["default_class"]["total"]["net"]
    B.f(wo, r, 9, f"={B.ref[f'roll.{nn}.net']}-{B.ref[f'roll.{bb}.net']}", inc_p)
    B.f(wo, r, 11, f"={B.ref[f'roll.{nn}.dnet']}-{B.ref[f'roll.{bb}.dnet']}", inc_d)
    B.name("roll.inc.net", wo, r, 9)
    B.name("roll.inc.dnet", wo, r, 11)
    r += 2

    # (C) regionalise the 8HP70 roll-up
    B.put(wo, r, 1, "(C) Regionalised 8HP70 (new) roll-up: M f_mat, L f_lab, B f_bur × inflation index; mark-ups at the default class "
                    "(CAL_S26_region_factors, CAL_S26_inflation)")
    r += 1
    hdr(wo, r, ["Region", "M", "L", "B", "Mfg", "Net (default class)"])
    r += 1
    n0 = rolls[nn]["subsystems"]
    t_r = tot_ref[nn]
    for reg, res in R["regions"].items():
        B.put(wo, r, 1, reg)
        for col, key, el in ((2, "M", "material"), (3, "L", "labour"), (4, "B", "burden")):
            src = {"M": "C", "L": "D", "B": "E"}[key]
            B.f(wo, r, col, f"='Cost'!{src}{t_r}*{B.ref[f'cal.reg.{reg}.{el}']}*{B.ref['cal.infl']}", res["total"][key])
        B.f(wo, r, 5, f"=B{r}+C{r}+D{r}", res["total"]["mfg"])
        B.f(wo, r, 6, f"=E{r}*(1+{B.ref['cal.R_default']})", res["total"]["net"])
        r += 1
    r += 1

    # (D) tornado on the 8HP70 (new) roll-up at the default class
    sens = R["sensitivity"]
    B.put(wo, r, 1, "(D) Tornado (SPEC step 6): 8HP70 (new) roll-up at the default class; each input × (1 ± δ); net = Σ mfg (1 + R); "
                    "a subsystem element X moves the net by ± δ X (1 + R), a mark-up rate r_k by ± δ r_k Σ mfg")
    r += 1
    hdr(wo, r, ["Input", "Base", "Net low", "Net high", "Swing", "Rank"])
    r += 1
    B.put(wo, r, 1, "Base net (default class)")
    B.f(wo, r, 2, "=" + B.ref[f"roll.{nn}.dnet"], sens["f0"])
    f0r = r
    r += 1
    MF = B.ref[f"roll.{nn}.mfg"]
    Rd = B.ref["cal.R_default"]
    dl = B.ref["in.delta"]
    sub_rows = {sname: tot_ref[nn] - len(n0) + i for i, sname in enumerate(n0)}
    tr0 = r
    swings = [x["swing"] for x in sens["rows"]]
    for x in sens["rows"]:
        k_in = x["input"]
        B.put(wo, r, 1, k_in)
        if k_in.startswith("markup."):
            kk = k_in.split(".", 1)[1]
            base = f"{B.ref[f'cal.cls.{dcls}.{kk}']}"
            B.f(wo, r, 2, "=" + base, x["base"])
            B.f(wo, r, 3, f"=$B${f0r}-{dl}*B{r}*{MF}", x["low"])
            B.f(wo, r, 4, f"=$B${f0r}+{dl}*B{r}*{MF}", x["high"])
        else:
            sname, el = k_in.rsplit(".", 1)
            col = {"M": "C", "L": "D", "B": "E"}[el]
            B.f(wo, r, 2, f"={col}{sub_rows[sname]}", x["base"])
            B.f(wo, r, 3, f"=$B${f0r}-{dl}*B{r}*(1+{Rd})", x["low"])
            B.f(wo, r, 4, f"=$B${f0r}+{dl}*B{r}*(1+{Rd})", x["high"])
        B.f(wo, r, 5, f"=ABS(D{r}-C{r})", x["swing"])
        r += 1
    for i, x in enumerate(sens["rows"]):
        rank = 1 + sum(1 for s in swings if s > x["swing"])
        B.f(wo, tr0 + i, 6, f"=RANK(E{tr0 + i},$E${tr0}:$E${r - 1})", rank)
    wo.column_dimensions["A"].width = 34
    wo.column_dimensions["B"].width = 40

    # ================================================================ Comparator
    wq = B.wb.create_sheet("Comparator")
    B.put(wq, 1, 1, "Leaders' bands of rho_T per (class, torque basis, mass basis) from rows at or above Medium confidence; the design "
                    "against the band of its own group; groups of different bases are not compared (SPEC §9)")
    hdr(wq, 3, ["Class", "T basis", "Mass code", "Members", "n", "rho_T min", "rho_T max", "Left out (Low)", "Flag"],
        (10, 16, 11, 60, 5, 10, 10, 20, 50))
    r = 4
    gref = {}
    for k, g in R["bands"].items():
        B.put(wq, r, 1, k[0])
        B.put(wq, r, 2, k[1])
        B.put(wq, r, 3, k[2])
        B.put(wq, r, 4, ", ".join(g["members"]))
        cells = ",".join(f"'Metrics'!H{mr[i]}" for i in g["members"])
        if g["members"]:
            B.f(wq, r, 5, f"=COUNT({cells})", g["n"])
            B.f(wq, r, 6, f"=MIN({cells})", g["min"])
            B.f(wq, r, 7, f"=MAX({cells})", g["max"])
        else:
            B.put(wq, r, 5, 0)
        B.put(wq, r, 8, ", ".join(g["excluded"]))
        B.put(wq, r, 9, g["flag"])
        gref[k] = r
        r += 1
    r += 1
    comp = R["comparator"]
    B.put(wq, r, 1, "Design")
    B.put(wq, r, 2, f"{d['id']}: {d['label']}")
    r += 1
    hdr(wq, r, ["Quantity", "Value", "", "", "", "", "", "", "Note"])
    r += 1
    gr = gref[comp["group"]]
    B.put(wq, r, 1, "rho_T design")
    B.f(wq, r, 2, "=" + B.ref["mass.rho"], comp["rho_T"])
    rD = r
    r += 1
    B.put(wq, r, 1, "band min")
    B.f(wq, r, 2, f"=F{gr}", comp["band"][0])
    r += 1
    B.put(wq, r, 1, "band max")
    B.f(wq, r, 2, f"=G{gr}", comp["band"][1])
    r += 1
    B.put(wq, r, 1, "position (rho_D - min)/(max - min)")
    B.f(wq, r, 2, f"=(B{rD}-B{rD + 1})/(B{rD + 2}-B{rD + 1})", comp["position"])
    r += 1
    B.put(wq, r, 1, "where")
    B.f(wq, r, 2, f'=IF(B{rD}<B{rD + 1},"below the band",IF(B{rD}>B{rD + 2},"above the band","inside the band"))', comp["where"])
    B.put(wq, r, 9, comp["note"])
    r += 2
    B.put(wq, r, 1, "Cost-density plane (SPEC §9): rows with a cost; the design D1 has no cost input (c_T NOT_RUN)")
    r += 1
    hdr(wq, r, ["Row", "rho_T", "c_T"])
    r += 1
    p0 = r
    for row in rows:
        mt = R["metrics"][row["id"]]
        if mt["c_T"] is not None:
            B.put(wq, r, 1, row["id"])
            B.f(wq, r, 2, f"='Metrics'!H{mr[row['id']]}", mt["rho_T"])
            B.f(wq, r, 3, f"='Metrics'!M{mr[row['id']]}", mt["c_T"])
            r += 1
    from openpyxl.chart import ScatterChart, Reference, Series
    ch = ScatterChart()
    ch.title = "Cost per N m against torque density"
    ch.x_axis.title = "rho_T [N m/kg]"
    ch.y_axis.title = "c_T [USD/N m]"
    s = Series(Reference(wq, min_col=3, min_row=p0, max_row=max(p0, r - 1)), Reference(wq, min_col=2, min_row=p0, max_row=max(p0, r - 1)),
               title="rows with a cost")
    s.marker.symbol = "circle"
    s.graphicalProperties.line.noFill = True
    ch.series.append(s)
    wq.add_chart(ch, f"K{p0}")

    # ================================================================ Trends
    wr = B.wb.create_sheet("Trends")
    B.put(wr, 1, 1, "SPEC step 5: rho_T against the year of introduction, one line per (class, torque basis, mass basis) with two or more "
                    "dated rows at or above Medium. The packs hold one dated row (B5, Low): no line (NOT_RUN)")
    hdr(wr, 3, ["Row", "Class", "T basis", "Mass code", "Year", "rho_T", "Confidence", "Eligible"], (14, 10, 14, 10, 8, 10, 11, 9))
    r = 4
    for p in case["dated"]:
        B.put(wr, r, 1, p["id"])
        B.put(wr, r, 2, p["class"])
        B.put(wr, r, 3, p["T_basis"])
        B.put(wr, r, 4, p["m_code"])
        B.put(wr, r, 5, p["year"])
        B.f(wr, r, 6, f"='Metrics'!H{mr[p['id']]}", p["rho_T"])
        B.put(wr, r, 7, p["conf"])
        ok = M.CONF_ORDER.get(p["conf"], 0) >= M.CONF_ORDER[M.MIN_BAND_CONF]
        B.f(wr, r, 8, f'=IF(OR(G{r}="Medium",G{r}="Medium-high",G{r}="High"),"yes","no")', "yes" if ok else "no")
        r += 1
    r += 1
    n_ok = sum(1 for p in case["dated"] if M.CONF_ORDER.get(p["conf"], 0) >= M.CONF_ORDER[M.MIN_BAND_CONF])
    B.put(wr, r, 1, "eligible dated rows")
    B.f(wr, r, 2, f'=COUNTIF(H4:H{max(4, r - 2)},"yes")', n_ok)
    r += 1
    B.put(wr, r, 1, "trend status")
    B.f(wr, r, 2, f'=IF(B{r - 1}>=2,"fit","NOT_RUN")', "fit" if R["trends"] else "NOT_RUN")

    # ================================================================ Deviations
    wd = B.wb.create_sheet("Deviations")
    B.put(wd, 1, 1, "SPEC step 4: deviation = (ours − public)/public, status by tolerance. (1) S26's own benchmark rows, live; (2) the §8 "
                    "planted miss; (3) the 'six benchmarks run' count; (4) the other sheets' rows from benchmarks.json, recomputed with "
                    "their own tolerance and compared with the record")
    dc = ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Recorded", "Agreement", "Note / cause"]
    hdr(wd, 3, dc, (90, 14, 12, 11, 11, 9, 9, 10, 70))
    r = 4
    B.put(wd, r, 1, "(1) S26 benchmark rows")
    r += 1
    live = {}
    e_by = {e["benchmark"]: e for e in entries}
    for ch_ in e_by["B3"]["checks"]:
        n_ = ch_["name"]
        if "structure identity: new" in n_:
            live[n_] = B.ref[f"roll.{nn}.net"]
        elif "structure identity: base" in n_:
            live[n_] = B.ref[f"roll.{bb}.net"]
        elif "structure identity: increment" in n_:
            live[n_] = B.ref["roll.inc.net"]
        elif "new (8HP70) manufacturing" in n_:
            live[n_] = B.ref[f"roll.{nn}.mfg"]
        elif "base (6HP28) manufacturing" in n_:
            live[n_] = B.ref[f"roll.{bb}.mfg"]
        elif "default rates: new" in n_:
            live[n_] = B.ref[f"roll.{nn}.dnet"]
        elif "default rates: base" in n_:
            live[n_] = B.ref[f"roll.{bb}.dnet"]
        elif "default rates: increment" in n_:
            live[n_] = B.ref["roll.inc.dnet"]
    dct = e_by["B6"]["checks"]
    live[dct[0]["name"]] = B.ref["roll.L12-001 8-speed DCT concept (increment).net"]
    live[dct[1]["name"]] = B.ref["roll.L12-001 8-speed DCT concept (increment).dnet"]
    live[dct[2]["name"]] = B.ref["roll.L12-002 DQ250 vs U660E (increment).net"]
    for p, ch_ in zip(BC.MAQS, e_by["L12-005"]["checks"]):
        live[ch_["name"]] = B.ref[f"maqs.{p['ref']}"]
    ids_with_derived = [row for row in rows if row.get("derived") is not None]
    for row, ch_ in zip(ids_with_derived, e_by["B1-B13 packs"]["checks"]):
        live[ch_["name"]] = f"'Metrics'!$H${mr[row['id']]}"
    for (rid, *_), ch_ in zip(M.L12_019, e_by["B9"]["checks"][:4]):
        live[ch_["name"]] = f"'Metrics'!$J${mr[rid]}"
    n_live = 0
    for e in entries:
        for ch_ in e["checks"]:
            if ch_["name"] not in live:
                continue
            B.put(wd, r, 1, f"{e['benchmark']} · {ch_['name']}")
            B.f(wd, r, 2, "=" + live[ch_["name"]], ch_["ours"])
            if ch_["deviation"] is not None or (ch_["public"] is not None and "±" in str(ch_["tolerance"])):
                B.put(wd, r, 3, ch_["public"])
                B.f(wd, r, 4, f"=B{r}/C{r}-1", ch_["ours"] / ch_["public"] - 1)
                B.put(wd, r, 5, None)
                B.f(wd, r, 5, "=" + B.ref["in.tol7"], BC.TOL_COST)
                B.f(wd, r, 6, f'=IF(ABS(D{r})<=E{r}+1E-12,"PASS","FAIL")', ch_["status"])
            else:
                lo, hi = json.loads(ch_["tolerance"].replace("None", "null"))
                half = "in.half" if e["benchmark"] == "B1-B13 packs" else "in.half1"
                pub = (lo + hi) / 2
                B.put(wd, r, 3, round(pub, 6))
                B.f(wd, r, 4, f"=B{r}-C{r}", ch_["ours"] - round(pub, 6))
                B.f(wd, r, 5, "=" + B.ref[half], BC.HALF_UNIT if half == "in.half" else BC.HALF_UNIT_1)
                B.f(wd, r, 6, f'=IF(ABS(D{r})<=E{r}+1E-12,"PASS","FAIL")', ch_["status"])
                B.put(wd, r, 9, "absolute deviation against the printed value (print rounding)")
            B.put(wd, r, 7, ch_["status"])
            B.f(wd, r, 8, f'=IF(F{r}=G{r},"agrees","DIFFERS")', "agrees")
            n_live += 1
            r += 1
    r += 1
    B.put(wd, r, 1, "(2) SPEC §8 planted 12 % mass miss at the mass tolerance")
    r += 1
    B.put(wd, r, 1, "planted mass row")
    B.put(wd, r, 2, 112.0, "i")
    B.put(wd, r, 3, 100.0, "i")
    B.f(wd, r, 4, f"=B{r}/C{r}-1", 0.12)
    B.f(wd, r, 5, "=" + B.ref["in.tol.mass"], tol["mass"])
    B.f(wd, r, 6, f'=IF(ABS(D{r})<=E{r}+1E-12,"PASS","FAIL")', "FAIL")
    B.put(wd, r, 9, "cause category: mass basis (planted)")
    r += 2
    B.put(wd, r, 1, "(3) Charter §3 move 4: B codes with at least one run of status other than NOT_RUN (single-code runs; Imports runs table)")
    r += 1
    g = R["gate"]
    c0 = r
    for c_, v in g["per_code"].items():
        B.put(wd, r, 1, c_)
        B.f(wd, r, 2, f'=COUNTIFS({bench_rng},"{c_}",{stat_rng},"<>NOT_RUN")', v["runs"])
        B.put(wd, r, 9, ", ".join(v["sheets"]))
        r += 1
    B.put(wd, r, 1, "codes run")
    B.f(wd, r, 2, f'=COUNTIF(B{c0}:B{r - 1},">0")', g["n_codes"])
    B.name("gate.n", wd, r)
    r += 1
    B.put(wd, r, 1, "gate (>= 6)")
    B.f(wd, r, 6, f'=IF(B{r - 1}>=6,"PASS","FAIL")', g["status"])
    B.put(wd, r, 7, e_by["charter §3 move 4"]["status"])
    B.f(wd, r, 8, f'=IF(F{r}=G{r},"agrees","DIFFERS")', "agrees")
    r += 2
    B.put(wd, r, 1, "(4) Other sheets' benchmark rows (benchmarks.json via Imports): recomputed with the sheet's own tolerance")
    r += 1
    hdr(wd, r, ["Sheet · benchmark · check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Recorded", "Agreement", "Cause of a miss"])
    r += 1
    n_diff = 0
    for x, ir in zip(sc, imp_rows):
        B.put(wd, r, 1, f"{x['sheet']} · {x['benchmark']} · {x['name']}")
        B.f(wd, r, 2, f"='Imports'!B{ir}", x["ours"])
        if x["kind"] == "rel":
            B.f(wd, r, 3, f"='Imports'!C{ir}", x["public"])
            B.f(wd, r, 4, f"=B{r}/C{r}-1", x["deviation"])
            B.f(wd, r, 5, f"='Imports'!F{ir}", x["tol"])
            B.f(wd, r, 6, f'=IF(ABS(D{r})<=E{r}+1E-12,"PASS","FAIL")', x["status"])
        else:
            lo, hi = x["lo"], x["hi"]
            conds = []
            if lo is not None:
                conds.append(f"B{r}>='Imports'!D{ir}")
            if hi is not None:
                conds.append(f"B{r}<='Imports'!E{ir}")
            B.put(wd, r, 5, f"[{lo}, {hi}]")
            B.f(wd, r, 6, f'=IF(AND({",".join(conds)}),"PASS","FAIL")', x["status"])
        B.put(wd, r, 7, x["recorded"])
        agree = "agrees" if x["status"] == x["recorded"] else "DIFFERS"
        n_diff += agree == "DIFFERS"
        B.f(wd, r, 8, f'=IF(F{r}=G{r},"agrees","DIFFERS")', agree)
        if x["status"] == "FAIL" and x["recorded"] == "FAIL":
            B.put(wd, r, 9, "see the owning sheet's ERRATA row (S26 does not classify other sheets' misses)")
        elif agree == "DIFFERS":
            B.put(wd, r, 9, "the record's tolerance string does not carry the tolerance used (e.g. '±0 %'); rerun of the owning sheet")
        r += 1
    B.ref["_n_live"] = n_live
    B.ref["_n_diff"] = n_diff

    B.wb._sheets = [B.wb[t] for t in ORDER]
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
    B, R = build()
    print(OUT)
    print(formula_counts(B))
