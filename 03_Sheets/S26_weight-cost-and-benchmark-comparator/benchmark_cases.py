"""S26 benchmark cases (SPEC v0.2 §7, §8) and the workbook case.

Primary (§7): the EPA/FEV teardown cost structure. The held report is L12-001 (EPA-420-R-13-007, FEV 2013), case 1005 ZF 8HP70 vs
6HP28, not an 8HP45 teardown as §7 says (BACKLOG, ERRATA 2026-11-08). It prints subsystem roll-ups (material, labour, burden, four
mark-ups, net; Table 2-2 p. 2-14), not part masses, so the identity test feeds S26.2 the printed material/labour/burden and reproduces
the printed totals; the default-rate run replaces the printed mark-ups with CAL_S26_markups; the unit mass from BOM masses is NOT_RUN.
The DCT context (B6): L12-001 case 1202 (8-speed wet DCT concept vs DQ250, Table 2-4 p. 2-20) and L12-002 (EPA-420-R-13-008) case 0902
(DQ250 vs Toyota U660E, Figure 2-5 p. 2-18). No CVT teardown is held (B7: NOT_RUN). Part level: the MAQS rows of L12-005 Appendix G.1-04
(pdf p. 177) that self-check, S26.2 from mass, $/lb, rates, pieces per hour and mark-ups.
Secondary (§7, §8): torque density from the packs' values against the packs' own derived rows (two independent computations); the
Model 3 EDU row and the other L12-019 slide 11 rows. Plus the 'six benchmarks run' count (charter §3 move 4) and the §8 checks.
Expected values are the sources' printed numbers (or hand values of the printed numbers), never the module's output."""
from __future__ import annotations

import datetime as _dt
import functools
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s26_comparator as M  # noqa: E402
from sheetkit import check, roll_status, run_id  # noqa: E402

S22_DIR = os.path.join(HERE, "..", "S22_housing-and-joints")
TOL_COST = 0.10          # SPEC §7: 'within 10 %' (and §8 'within 10 % from its inputs')
TOL_MASS = 0.05          # SPEC §7: unit mass within 5 %
HALF_UNIT = 0.005        # packs print derived N m/kg to 2 decimals: agreement within half a unit of the last digit
HALF_UNIT_1 = 0.05       # L12-019 prints kW/L to 1 decimal

# ---------------------------------------------------------------- L12-001 Table 2-2 p. 2-14 (case 1005; USD, 2009/2010 rates)
L12001_AT = {
    "src": "L12-001 Table 2-2 p. 2-14 (pdf p. 21), case study 1005",
    "new": {"label": "8-speed ZF AT (8HP70)",
            "subsystems": {"03 gear train": (49.58, 40.81, 92.84), "04 internal clutches": (75.79, 27.13, 78.47),
                           "08 electrical controls": (9.37, 0.04, 0.31)},
            "markups": {"03 gear train": 28.70, "04 internal clutches": 30.12, "08 electrical controls": 3.25},
            "printed": {"M": 134.74, "L": 67.98, "B": 171.63, "mfg": 374.35, "markup": 62.06, "net": 436.41}},
    "base": {"label": "6-speed ZF AT (6HP28)",
             "subsystems": {"03 gear train": (35.12, 21.57, 62.26), "04 internal clutches": (81.76, 31.27, 80.85)},
             "markups": {"03 gear train": 18.58, "04 internal clutches": 30.19},
             "printed": {"M": 116.88, "L": 52.84, "B": 143.11, "mfg": 312.83, "markup": 48.77, "net": 361.60}},
    "increment_printed": {"M": 17.86, "L": 15.15, "B": 28.51, "mfg": 61.52, "markup": 13.29, "net": 74.81},
    "gear_train_split": {"scrap": 0.92, "sga": 12.08, "profit": 11.11, "edt": 4.59, "mfg": 183.24},
}
# L12-001 Table 2-4 p. 2-20 (case 1202): base column all zero, so the increment is the new column. Case, gear train and misc carry no
# mark-up in the table (OEM-made, glossary p. 3-22).
L12001_DCT = {
    "src": "L12-001 Table 2-4 p. 2-20 (pdf p. 27), case study 1202",
    "subsystems": {"02 case": (5.50, 1.19, 14.17), "03 gear train": (20.23, 5.58, 38.23), "07 mechanical controls": (47.26, 12.23, 36.26),
                   "08 electrical controls": (15.91, 0.10, 0.88), "10 miscellaneous": (1.82, 2.78, 2.50)},
    "markups": {"02 case": 0.0, "03 gear train": 0.0, "07 mechanical controls": 10.40, "08 electrical controls": 2.62,
                "10 miscellaneous": 0.0},
    "make": ("02 case", "03 gear train", "10 miscellaneous"),
    "printed": {"mfg": 204.63, "markup": 13.02, "net": 217.65},
}
# L12-002 (EPA-420-R-13-008) Figure 2-5 p. 2-18 (pdf p. 35), case 0902: increments DQ250 (new) minus U660E (base), with packaging.
L12002_DCT = {
    "src": "L12-002 Figure 2-5 p. 2-18 (pdf p. 35), case study 0902",
    "subsystems": {"02 case": (5.82, -3.19, -32.86), "03 gear train": (9.38, -17.50, -16.25),
                   "04 internal clutches": (-44.06, -22.63, -37.74), "05 launch clutches": (-42.83, 28.06, 60.71),
                   "07 mechanical controls": (8.41, -7.79, 1.21), "08 electrical controls": (30.89, 2.79, 5.88),
                   "09 park mechanism": (-0.20, -0.16, 0.04)},
    "markups": {"02 case": -2.06, "03 gear train": -12.96, "04 internal clutches": -31.49, "05 launch clutches": 17.71,
                "07 mechanical controls": -3.89, "08 electrical controls": 6.43, "09 park mechanism": -0.03},
    "packaging": {"02 case": 0.39, "03 gear train": 1.76, "04 internal clutches": -2.26, "05 launch clutches": 0.72,
                  "07 mechanical controls": 0.37, "08 electrical controls": 0.00, "09 park mechanism": 0.0},
    "printed": {"mfg": -72.03, "markup": -26.29, "packaging": 0.98, "net": -97.34},
}
L12001_UNITS_PRINTED = {"8HP70_kg": 89.0, "6HP28_kg": 92.5, "DQ250_kg": 94.0}

# L12-005 Appendix G.1-04 'Balance Shaft Subassembly 0401' MAQS (FEV, print date 9/1/2009), pdf p. 177. Columns read from the rendered
# page: finished pieces per hour, operators, lines, parallel-processing multiplier, material lb, $/lb, labour $/h, burden $/h, applied
# burden $/h; printed per-part material, labour, burden, total 1 (manufacturing), mark-up rates, total 2 (net), total 3 (× qty).
LB = M.LB
MAQS = [
    {"ref": "1A", "item": "Upper and lower housing assembly, machining (T1 assembly)", "qty": 1,
     "ops": [{"r_lab": 35.51, "n_op": 2, "r_bur": 15.00, "pph": 240, "n_lines": 1, "k_par": 8}], "markup_class": "OEM make (no supplier mark-up)",
     "printed": {"labour": 0.30, "burden": 0.50, "mfg": 0.80, "net": 0.80}},
    {"ref": "2A", "item": "Balance shafts long and short: press gears onto shafts (T1 assembly)", "qty": 2,
     "ops": [{"r_lab": 35.51, "n_op": 1, "r_bur": 15.00, "pph": 240, "n_lines": 2, "k_par": 1}], "markup_class": "OEM make (no supplier mark-up)",
     "printed": {"labour": 0.15, "burden": 0.13, "mfg": 0.27, "net": 0.55}},
    {"ref": "3A", "item": "Final assembly of balance shaft assembly (T1 assembly)", "qty": 1,
     "ops": [{"r_lab": 35.51, "n_op": 4, "r_bur": 15.00, "pph": 240, "n_lines": 1, "k_par": 5}], "markup_class": "OEM make (no supplier mark-up)",
     "printed": {"labour": 0.59, "burden": 0.31, "mfg": 0.90, "net": 0.90}},
    {"ref": "1A cast", "item": "Bottom housing casting (T2/T3 diecast, Aluminum-A380)", "qty": 1, "mass_kg": 2.351 * LB, "price_kg": 1.10 / LB,
     "ops": [{"r_lab": 43.52, "n_op": 1, "r_bur": 100.05, "pph": 112, "n_lines": 1, "k_par": 1}],
     "markup": {"scrap": 0.05, "sga": 0.065, "profit": 0.06, "edt": 0.01},
     "printed": {"material": 2.59, "labour": 0.39, "burden": 0.89, "mfg": 3.87, "net": 4.58}},
    {"ref": "1B", "item": "Bottom housing, machine casting (T2/T3)", "qty": 1,
     "ops": [{"r_lab": 35.70, "n_op": 1, "r_bur": 25.00, "pph": 115, "n_lines": 1.5, "k_par": 1}],
     "markup": {"scrap": 0.05, "sga": 0.065, "profit": 0.06, "edt": 0.01},
     "printed": {"labour": 0.31, "burden": 0.33, "mfg": 0.64, "net": 0.75}},
    {"ref": "2A cast", "item": "Top housing balance shaft casting (T2/T3 diecast, Aluminum-A380)", "qty": 1, "mass_kg": 2.609 * LB,
     "price_kg": 1.10 / LB, "ops": [{"r_lab": 43.52, "n_op": 1, "r_bur": 100.05, "pph": 111, "n_lines": 1, "k_par": 1}],
     "markup": {"scrap": 0.05, "sga": 0.065, "profit": 0.06, "edt": 0.01},
     "printed": {"material": 2.87, "labour": 0.39, "burden": 0.90, "mfg": 4.17, "net": 4.94}},
    {"ref": "2B", "item": "Top housing balance shaft, machine casting (T2/T3)", "qty": 1,
     "ops": [{"r_lab": 35.70, "n_op": 1, "r_bur": 25.00, "pph": 114, "n_lines": 2, "k_par": 1}],
     "markup": {"scrap": 0.05, "sga": 0.065, "profit": 0.06, "edt": 0.01},
     "printed": {"labour": 0.31, "burden": 0.44, "mfg": 0.75, "net": 0.89}},
]
MAQS_SRC = "L12-005 Appendix G.1-04 MAQS, balance shaft subassembly 0401 (pdf p. 177)"

# L12-026 (FEV for ICCT) Table E-13 p. 93: ICM factors and learning, 6-speed AT -> 8-speed AT (case 0803); Table E-14 p. 93 totals.
L12026_E13 = {"icm_warranty": {"short": 0.045, "long": 0.031}, "icm_other": {"short": 0.343, "long": 0.259},
              "learning": {"2012": 1.00, "2016": 0.89, "2020": 0.82, "2025": 0.74}}

# ---------------------------------------------------------------- book Part X ch35 rows produced by S26 (01_Book/RevB/tools/partX_checks)
BOOK_X35 = {   # id: (row id in the comparator or a key, quantity, printed in the book, digits printed)
    "X-35.01": ("B1.ATS-V", "rho_T", 8.79, 2), "X-35.02": ("B1.ZL1-1LE", "rho_T", 13.27, 2), "X-35.03": ("B3.8HP70", "rho_T", 8.05, 2),
    "X-35.04": ("B4.10L90", "rho_T", 8.19, 2), "X-35.05": ("B5.7DT45", "rho_T", 3.91, 2), "X-35.06": ("B7.JF016E", "rho_T", 2.66, 2),
    "X-35.07": ("B13.LLS-Mg", "rho_T", 10.52, 2), "X-35.08": ("B13.LWS-Mg", "rho_T", 14.84, 2), "X-35.09": ("L12-019.M3", "rho_T", 40.3, 1),
    "X-35.10": ("L12-019.I-PACE", "rho_T", 33.7, 1), "X-35.11": ("L12-019.Gen5", "rho_T", 43.8, 1),
    "X-35.12": ("L12-019.DOE", "rho_T", 51.9, 1), "X-35.13": ("B9.M3-motor", "rho_T", 4.6, 1),
    "X-35.18": ("L12-019.M3", "p_V", 11.2, 1), "X-35.19": ("L12-019.M3", "p_V_whole", 5.6, 1),
    "X-35.20": ("L12-019.I-PACE", "p_V", 8.6, 1), "X-35.23": ("L12-019.DOE", "C_unit", 1170.0, 0),
}


# ---------------------------------------------------------------- imports: S22 engine call, benchmarks.json runs
def _load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(folder, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    saved = list(sys.path)
    try:
        sys.path.insert(0, folder)
        spec.loader.exec_module(m)
    finally:
        sys.path[:] = saved
    return m


@functools.lru_cache(maxsize=1)
def s22_import() -> dict:
    """S22.mass_estimate (SPEC step 8, own Mass tab) on S22's illustrative housing case: the design's housing mass. T_max of the same
    case (S22 user value, fea.T_max) is taken as the illustrative design's torque. One engine call; run id per RULINGS round 8
    'Imported results' (c): record = {sheet S22, sheet_version, called_by S26, inputs, outputs}."""
    S22 = _load("s22_housing_joints", S22_DIR)
    c = S22.illustrative_case()
    m = S22.mass_estimate(**c["mass"])
    inputs = {"case": "S22 illustrative_case()", "mass": {k: (list(map(list, v)) if k == "ribs" else v) for k, v in c["mass"].items()},
              "T_max": c["fea"]["T_max"]}
    outputs = {"m_housing": float(f"{m:.10g}")}
    rid = run_id({"sheet": "S22", "sheet_version": S22.VERSION, "called_by": "S26", "inputs": inputs, "outputs": outputs})
    date = _dt.date.today().isoformat()
    rows = [{"key": "S22.m_housing", "value": m, "unit": "kg", "source_sheet": "S22", "version": S22.VERSION, "run_id": rid,
             "date": date, "item": "S22.mass_estimate on S22's illustrative housing (A_wall 450,000 mm², t 4.5 mm, bosses, one rib, "
                                   "ρ 2,700 kg/m³; S22 step 8)"},
            {"key": "S22.T_max", "value": c["fea"]["T_max"], "unit": "N m", "source_sheet": "S22", "version": S22.VERSION, "run_id": rid,
             "date": date, "item": "T_max of S22's illustrative case (S22 user input fea.T_max), the illustrative design's torque"}]
    return {"m_housing": m, "T_max": c["fea"]["T_max"], "run_id": rid, "version": S22.VERSION, "imports": rows}


@functools.lru_cache(maxsize=1)
def runs_import() -> tuple:
    """benchmarks.json runs of the other sheets (read only), each with its run id (sheetkit.run_id over the run record, run_date left
    out) and date."""
    runs = M.read_runs()
    out = []
    for r in runs:
        out.append({**r, "run_id": run_id(r)})
    return tuple(out)


# ---------------------------------------------------------------- the workbook case
def design_d1() -> dict:
    """Illustrative design D1 (labelled as such): a 6-speed manual on S22's illustrative housing case (T_max 350 N m from S22's case).
    Housing mass by S22's engine; every other component mass is an illustrative user input: no sheet exports a gear, shaft, bearing,
    synchroniser or oil mass today (BACKLOG). Mass basis 'wet' (oil included, clutch and flywheel excluded), torque basis input."""
    imp = s22_import()
    comps = [
        {"subsystem": "gears", "item": "gear wheels and pinions", "mass_kg": 18.0, "source": "illustrative user input"},
        {"subsystem": "shafts", "item": "input, main and counter shafts", "mass_kg": 7.0, "source": "illustrative user input"},
        {"subsystem": "bearings", "item": "rolling bearings", "mass_kg": 3.0, "source": "illustrative user input"},
        {"subsystem": "shift system", "item": "synchronisers, forks, rails", "mass_kg": 4.5, "source": "illustrative user input"},
        {"subsystem": "housing", "item": "housing (S22 mass estimate)", "mass_kg": imp["m_housing"],
         "source": f"S22 engine, run {imp['run_id']}"},
        {"subsystem": "oil", "item": "oil fill", "mass_kg": 1.6, "source": "illustrative user input"},
    ]
    return {"id": "D1", "label": "Illustrative design D1, 6-speed manual (S22 case)", "class": "manual", "T": imp["T_max"],
            "T_basis": "input", "m_code": "wet", "m_basis": "wet: oil included; clutch and flywheel excluded", "components": comps}


def comparator_rows() -> list[dict]:
    return M.pack_rows() + M.l12019_rows() + M.l12001_rows()


def dated_points(rows) -> list[dict]:
    """Rows with a year of introduction in their pack (SPEC step 5). Only B5 carries one (7DT first series 2008, B5-S13, Medium), and
    its row is Low (trade-press mass), so no group has two dated points."""
    years = {"B5.7DT45": 2008}
    return [{"class": r["class"], "T_basis": r["T_basis"], "m_code": r["m_code"], "year": years[r["id"]], "rho_T": r["T"] / r["m"],
             "conf": r["conf"], "id": r["id"]} for r in rows if r["id"] in years]


def workbook_case() -> dict:
    rows = comparator_rows()
    return {"rows": rows, "design": design_d1(),
            "rollups": {"L12-001 8HP70 (new)": {"subsystems": L12001_AT["new"]["subsystems"], "markups": L12001_AT["new"]["markups"]},
                        "L12-001 6HP28 (base)": {"subsystems": L12001_AT["base"]["subsystems"], "markups": L12001_AT["base"]["markups"]},
                        "L12-001 8-speed DCT concept (increment)": {
                            "subsystems": L12001_DCT["subsystems"], "markups": L12001_DCT["markups"],
                            "default_rates": {n: ("OEM make (no supplier mark-up)" if n in L12001_DCT["make"] else None)
                                              for n in L12001_DCT["subsystems"]}},
                        "L12-002 DQ250 vs U660E (increment)": {"subsystems": L12002_DCT["subsystems"], "markups": L12002_DCT["markups"],
                                                              "packaging": L12002_DCT["packaging"]}},
            "maqs": MAQS, "sens_rollup": "L12-001 8HP70 (new)", "runs": list(runs_import()), "dated": dated_points(rows)}


@functools.lru_cache(maxsize=1)
def results():
    return M.run(workbook_case())


# ---------------------------------------------------------------- benchmark entries
def _inp(v, unit, src, conf="High", note=""):
    return {"value": v, "unit": unit, "source": src, "confidence": conf, "note": note}


def case_l12001_at(R=None):
    R = R or results()
    new = R["rollups"]["L12-001 8HP70 (new)"]
    base = R["rollups"]["L12-001 6HP28 (base)"]
    P = L12001_AT
    pn, pb, pi = P["new"]["printed"], P["base"]["printed"], P["increment_printed"]
    ck = []
    for lab, a, b in (("new (8HP70) net cost impact, printed mark-ups", new["printed_markups"]["total"]["net"], pn["net"]),
                      ("base (6HP28) net cost impact, printed mark-ups", base["printed_markups"]["total"]["net"], pb["net"]),
                      ("increment 8HP70 - 6HP28, printed mark-ups ($74.81)",
                       new["printed_markups"]["total"]["net"] - base["printed_markups"]["total"]["net"], pi["net"])):
        ck.append(check(f"S26.2 structure identity: {lab} [USD]", a, b, TOL_COST, note=P["src"] + "; SPEC §7 within 10 %"))
    for lab, a, b in (("new (8HP70) manufacturing cost M + L + B", new["printed_markups"]["total"]["mfg"], pn["mfg"]),
                      ("base (6HP28) manufacturing cost M + L + B", base["printed_markups"]["total"]["mfg"], pb["mfg"])):
        ck.append(check(f"S26.2 {lab} [USD]", a, b, TOL_COST, note=P["src"]))
    cls = M.cal("CAL_S26_markups")["default_class"]
    for lab, a, b in (("new (8HP70)", new["default_class"]["total"]["net"], pn["net"]),
                      ("base (6HP28)", base["default_class"]["total"]["net"], pb["net"]),
                      ("increment", new["default_class"]["total"]["net"] - base["default_class"]["total"]["net"], pi["net"])):
        ck.append(check(f"S26.2 default rates: {lab} net with CAL_S26_markups '{cls}' on the printed M, L, B [USD]", a, b, TOL_COST,
                        note="SPEC §7 'with the default rates ... within 10 %'; mark-ups L12-005 Table 7-2"))
    gs = P["gear_train_split"]
    ck.append(check("INFO: printed 8HP70 gear-train mark-up split (scrap+SG&A+profit+ED&T)/mfg against the default class total 15.5 %",
                    (gs["scrap"] + gs["sga"] + gs["profit"] + gs["edt"]) / gs["mfg"], 0.155, status="INFO",
                    note="basis of the default class (builder reading, BACKLOG)"))
    ck.append(check("unit mass from the report's BOM masses within 5 %", None, None, status="NOT_RUN",
                    note="L12-001 prints no part masses (MAQS worksheets not in the held PDF; p. 2-9 points to epa.gov)"))
    pk = M.load_pack("B3_zf-8hp")["values"]
    ck.append(check("INFO: 8HP70 unit mass, L12-001 'as measured, including ATF' (89 kg, p. 2-12) against pack B3 ZF 87 kg with oil",
                    L12001_UNITS_PRINTED["8HP70_kg"], pk["mass_8HP70_with_oil"]["value"], status="INFO", note="two masses, one unit: basis"))
    ck.append(check("INFO: 8HP70 unit mass, L12-001 89 kg against pack B3 FEV/ICCT 88.9 kg with ATF", L12001_UNITS_PRINTED["8HP70_kg"],
                    pk["mass_8HP70_icct_with_ATF"]["value"], status="INFO"))
    return {"benchmark": "B3", "application": "L12-001 (EPA-420-R-13-007) case 1005: ZF 8HP70 vs 6HP28 teardown cost roll-up (SPEC §7 "
                                              "primary; the spec names the 8HP45, the held report is the 8HP70)",
            "inputs": {"roll-up": _inp("Table 2-2 material, labour, burden and mark-up per subsystem", "USD (2009/2010)", "L12-001 p. 2-14"),
                       "mark-up class": _inp(cls, "-", "CAL_S26_markups (L12-005 Table 7-2 p. 7-28)", "Medium")},
            "checks": ck, "status": roll_status(ck),
            "notes": "Identity of the S26.2 structure on the printed subsystem roll-ups; the report costs only the subsystems that differ, "
                     "so 436.41/361.60 are not unit costs. Unit mass from part masses NOT_RUN."}


def case_dct(R=None):
    R = R or results()
    a = R["rollups"]["L12-001 8-speed DCT concept (increment)"]
    b = R["rollups"]["L12-002 DQ250 vs U660E (increment)"]
    ck = [check("S26.2 structure identity: 8-speed wet DCT concept minus DQ250, printed mark-ups [USD]",
                a["printed_markups"]["total"]["net"], L12001_DCT["printed"]["net"], TOL_COST, note=L12001_DCT["src"]),
          check("S26.2 default rates: 8-speed DCT increment, OEM-make subsystems without mark-up, default class on the others [USD]",
                a["default_class"]["total"]["net"], L12001_DCT["printed"]["net"], TOL_COST,
                note="case, gear train and misc carry no mark-up in Table 2-4 (OEM make, glossary p. 3-22)"),
          check("S26.2 structure identity: DQ250 minus U660E, printed mark-ups and packaging [USD]",
                b["printed_markups"]["total"]["net"], L12002_DCT["printed"]["net"], TOL_COST,
                note=L12002_DCT["src"] + "; the page's text quotes other subsystem figures (ERRATA 2026-11-08)"),
          check("unit mass from BOM masses within 5 %", None, None, status="NOT_RUN", note="no part masses printed in L12-001/L12-002"),
          check("INFO: DQ250 unit mass incl. dual-mass flywheel, L12-001 p. 2-16 (approx. 94 kg) against L12-002 p. 2-15 (207 lb)",
                L12001_UNITS_PRINTED["DQ250_kg"], 207 * LB, status="INFO")]
    return {"benchmark": "B6", "application": "FEV DCT teardowns: L12-001 case 1202 (8-speed wet DCT concept vs DQ250) and L12-002 "
                                              "(EPA-420-R-13-008) case 0902 (DQ250 vs Toyota U660E)",
            "inputs": {"roll-ups": _inp("Table 2-4 / Figure 2-5 per subsystem", "USD (2009/2010)", "L12-001 p. 2-20; L12-002 p. 2-18")},
            "checks": ck, "status": roll_status(ck), "notes": "SPEC §7 'the same for the FEV DCT (DQ250-class, B6 context)'."}


def case_cvt():
    ck = [check("CVT teardown cost structure within 10 %", None, None, status="NOT_RUN",
                note="no EPA/FEV CVT teardown is held (collection 12; pack B7 teardown_cost: 'not located')")]
    return {"benchmark": "B7", "application": "FEV CVT teardown (SPEC §7 'if held')", "inputs": {}, "checks": ck, "status": "NOT_RUN",
            "notes": "Not held."}


def case_maqs(R=None):
    R = R or results()
    ck = []
    for p, r in zip(MAQS, R["maqs"]):
        ck.append(check(f"S26.2 part {p['ref']}: {p['item']}: net x qty [USD]", r["net"], p["printed"]["net"], TOL_COST,
                        note=f"{MAQS_SRC}; printed to the cent"))
    return {"benchmark": "L12-005", "application": "MAQS part rows (FEV pilot study, Appendix G.1-04): S26.2 from mass, $/lb, labour and "
                                                   "burden rates, pieces per hour, lines, multiplier and mark-up rates (SPEC §8 'FEV example')",
            "inputs": {"MAQS": _inp("7 rows that self-check", "USD (2008/2009 rates)", MAQS_SRC)}, "checks": ck, "status": roll_status(ck),
            "notes": "Part-level identity of S26.2 with the FEV placements (end-item scrap as a mark-up on manufacturing cost)."}


def case_packs(R=None):
    R = R or results()
    ck = []
    for r in R["rows"]:
        m = R["metrics"][r["id"]]
        if r.get("derived") is not None:
            ck.append(check(f"rho_T {r['label']} ({r['T']:g} N m {r['T_basis']} / {r['m']:g} kg, {r['m_code']}) against the pack's derived "
                            f"value [N m/kg]", m["rho_T"], r["derived"], kind="range", lo=r["derived"] - HALF_UNIT, hi=r["derived"] + HALF_UNIT,
                            note=f"{r['source']}; pack prints 2 decimals; row confidence {r['conf']}" + (" (INFO grade: Low)" if r["conf"] == "Low" else "")))
    return {"benchmark": "B1-B13 packs", "application": "Torque density from the packs' values against the packs' own derived rows (SPEC §7 "
                                                         "secondary, §8 two independent computations)",
            "inputs": {"packs": _inp("data.json values with their source ids", "-", "04_Benchmarks/B*/data.json", "per row")},
            "checks": ck, "status": roll_status(ck),
            "notes": "Rows without a pack-derived value (B4 10L90, B7 JF016E, B3 ICCT mass, B9 motor basis) are computed and shown on the "
                     "Metrics tab; Low rows are kept out of the leaders' band."}


def case_edu(R=None):
    R = R or results()
    ck = []
    for rid, label, integ, P, T, m, V, VMI, pv, cpk, book in M.L12_019:
        mt = R["metrics"][rid]
        nm = ("power density, Model 3 rear EDU, 211 kW on the 18.8 L motor-inverter basis (SPEC §8: 11.2 kW/L)" if rid == "L12-019.M3"
              else f"power density, {label}, {P:g} kW on the {VMI:g} L motor-inverter basis (printed {pv:g} kW/L)")
        ck.append(check(nm, mt["p_V"], pv, kind="range", lo=pv - HALF_UNIT_1, hi=pv + HALF_UNIT_1, note="L12-019 slide 11; printed to 0.1"))
    m3 = next(r for r in M.l12019_rows() if r["id"] == "L12-019.M3")
    ck.append(check("Model 3 row states the axle torque basis (3669 N m, axle)", m3["T_basis"] == "axle" and m3["T"] == 3669.0, kind="bool"))
    ck.append(check("Model 3 row: 3-in-1 mass includes the inverter (91 kg)", m3["m_code"] == "3-in-1" and m3["m"] == 91.0, kind="bool"))
    ck.append(check("INFO: DOE target EDU unit cost at the target, 180 kW × $6.50/kW [USD]", R["metrics"]["L12-019.DOE"]["C_unit"], None,
                    status="INFO", note="a target, not a cost (L12-019 slide 11 'Target')"))
    ck.append(check("Model 3 cost per kW", None, None, status="NOT_RUN", note="blacked out on L12-019 slide 11"))
    return {"benchmark": "B9", "application": "Model 3 rear EDU and the L12-019 slide 11 benchmark table (SPEC v0.2 header; RULINGS round 8 §183)",
            "inputs": {"Model 3": _inp({"P_kW": 211, "T_axle_Nm": 3669, "m_kg": 91, "V_L": 37.8, "V_motor_inverter_L": 18.8}, "-",
                                       "L12-019 slide 11", "Medium", "motor-inverter volume labelled 'Estimate'")},
            "checks": ck, "status": roll_status(ck), "notes": "Power density on the motor-inverter volume, as the slide prints it."}


def case_gate(R=None):
    R = R or results()
    g = R["gate"]
    per = "; ".join(f"{c}: {v['runs']} runs ({', '.join(v['sheets'])})" for c, v in g["per_code"].items() if v["runs"])
    ck = [check("B codes run by at least one sheet (status other than NOT_RUN), single-code runs only", float(g["n_codes"]), None,
                kind="range", lo=6.0, hi=None, note=per)]
    return {"benchmark": "charter §3 move 4", "application": "'Done when at least six gearboxes across the architectures have been run', "
                                                              "counted from benchmarks.json (S26 rows excluded)",
            "inputs": {"benchmarks.json": _inp(f"{len(runs_import())} runs of the other sheets", "-", "04_Benchmarks/benchmarks.json")},
            "checks": ck, "status": roll_status(ck),
            "notes": "A code counts when one sheet ran it; that is not 'the whole chain run' on it (BACKLOG, definition)."}


def case_acceptance(R=None):
    R = R or results()
    planted = M.deviations([{"name": "planted mass", "ours": 112.0, "public": 100.0, "quantity": "mass"}])[0]
    ck = [check("deviation table flags a planted 12 % mass miss at the 10 % mass tolerance", planted["status"] == "FAIL", kind="bool",
                note="SPEC §8"),
          check("sensitivity ranking stable under ±1 % on each input", R["ranking_stable"], kind="bool", note="SPEC §8; L12-001 8HP70 roll-up")]
    return {"benchmark": "acceptance", "application": "SPEC §8 planted miss and sensitivity stability", "inputs": {}, "checks": ck,
            "status": roll_status(ck), "notes": ""}


def all_cases():
    R = results()
    return [case_l12001_at(R), case_dct(R), case_cvt(), case_maqs(R), case_packs(R), case_edu(R), case_gate(R), case_acceptance(R)]


def book_values(R=None) -> dict:
    """ch35 rows S26 now produces: {id: (module value, book value, digits, match)}."""
    R = R or results()
    out = {}
    for bid, (rid, q, printed, dig) in BOOK_X35.items():
        v = R["metrics"][rid][q]
        out[bid] = (v, printed, dig, round(v, dig) == printed)
    return out
