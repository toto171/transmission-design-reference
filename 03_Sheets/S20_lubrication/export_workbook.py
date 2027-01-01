"""Writes S20_lubrication.xlsx from the module. Every computed cell is a live formula; each formula cell is registered with the module's
value for it (`Book.expect`), and the agreement test compares the LibreOffice recalculation against that register.
Tabs (SPEC §10 'Workbook:' line, compared as a set): Cover, Inputs, Fluids, Viscosity (chart), Film_<contact> (one per RP-1255 contact),
CycleExposure, Level_Fill, Selection, Benchmark, Calibrations."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s20_lubrication as M  # noqa: E402
import benchmark_cases as BC  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S20_lubrication.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S20.json")
FILM_TABS = ["RollerInner", "RollerOuter", "BallInner", "BallOuter", "Gear251"]


class Book:
    def __init__(self):
        self.wb = Workbook()
        self.expect = {}          # (tab, coordinate) -> module value
        self.ref = {}             # symbolic name -> absolute reference "'Tab'!$B$n"

    def sheet(self, title):
        ws = self.wb.create_sheet(title)
        return ws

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
        from openpyxl.utils import get_column_letter
        self.ref[key] = f"'{ws.title}'!${get_column_letter(c)}${r}"
        return self.ref[key]


def bench_summary(entries=None):
    if entries is None:
        try:
            with open(RESULTS, encoding="utf-8") as fh:
                entries = json.load(fh)["runs"]
        except OSError:
            return "not yet run"
    return "; ".join(f"{e['application'][:60]}: {e['status']}" for e in entries)


def kv(B, ws, r, label, value, unit, note="", key=None, kind="i", formula=None):
    """One labelled row: input (value) or formula (formula + expected value)."""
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
    return f"$B${r}"


# --------------------------------------------------------------------------- Film_<contact>
def film_tab(B, key, c):
    ws = B.sheet(f"Film_{key}")
    R = M.contact_film(c)
    for j, h in enumerate(["Quantity", "Value", "Unit", "Source / equation"], 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, 4)
    r = 2
    a = {}

    def row(label, val, unit, note="", formula=None, sym=None, kind="i"):
        nonlocal r
        a[sym or label] = kv(B, ws, r, label, val, unit, note, kind=kind, formula=formula)
        if sym:
            B.name(f"{key}.{sym}", ws, r)
        r += 1

    E, nu = (2.075e11, 0.3) if key.startswith("Roller") else ((2.0e11, 0.3) if key.startswith("Ball") else (207e9, 0.3))
    row("E (both bodies)", E, "Pa", c["src"], sym="E")
    row("ν Poisson", nu, "–", c["src"], sym="nu")
    row("E' = E/(1 − ν²)", c["Ep"], "Pa", "RP-1255 eq. 19-17 convention", formula=f"={a['E']}/(1-{a['nu']}^2)", sym="Ep")
    if key.startswith("Roller"):
        row("d_e pitch diameter", 0.08, "m", c["src"], sym="de")
        row("d roller diameter", 0.016, "m", c["src"], sym="d")
        row("ω_i inner race", 524.0, "rad/s", c["src"], sym="wi")
        row("u = (d_e² − d²)/(4 d_e) |ω_i − ω_o|", c["u"], "m/s", "RP-1255 eq. 24-29 (printed 10.061)",
            formula=f"=({a['de']}^2-{a['d']}^2)/(4*{a['de']})*{a['wi']}", sym="u")
        row("R_x", c["Rx"], "m", c["src"] + " (printed)", sym="Rx")
    elif key.startswith("Ball"):
        row("u (pure rolling)", c["u"], "m/s", c["src"] + " printed (24-29)", sym="u")
        row("R_x", c["Rx"], "m", c["src"] + " (printed)", sym="Rx")
    else:
        row("r_a pinion pitch radius", 0.050, "m", c["src"], sym="ra")
        row("r_b wheel pitch radius", 0.075, "m", c["src"], sym="rb")
        row("φ pressure angle", 20.0, "°", c["src"], sym="phi")
        row("ω_b wheel", 210.0, "rad/s", c["src"], sym="wb")
        row("R_x = 1/(1/(r_b sin φ) + 1/(r_a sin φ))", c["Rx"], "m", "RP-1255 §25.1 (printed 0.01026)",
            formula=f"=1/(1/({a['rb']}*SIN(RADIANS({a['phi']})))+1/({a['ra']}*SIN(RADIANS({a['phi']}))))", sym="Rx")
        row("u = ω_b r_b sin φ (pitch point)", c["u"], "m/s", "RP-1255 §25.1 (printed 5.387)",
            formula=f"={a['wb']}*{a['rb']}*SIN(RADIANS({a['phi']}))", sym="u")
    row("η_0", c["eta0"], "Pa s", c["src"], sym="eta0")
    row("α_p", c["alpha"], "1/Pa", c["src"], sym="alpha")
    row("F normal load (point form)", c["F"], "N", c["src"], sym="F")
    if "w" in c:
        row("w' load per width (line form)", c["w"], "N/m", c["src"], sym="w")
    row("k ellipticity (blank = ∞)", None if math.isinf(c["k"]) else c["k"], "–", c["src"] + (" (roller/line: k = ∞)" if math.isinf(c["k"]) else " (printed)"), sym="k")
    if "Rq1" in c:
        row("R_q1", c["Rq1"] * 1e6, "µm", c["src"], sym="Rq1")
        row("R_q2", c["Rq2"] * 1e6, "µm", c["src"], sym="Rq2")
    r += 1
    B.put(ws, r, 1, "S20.2 groups and films"); r += 1
    row("U = η_0 u/(E' R_x)  [U_EHL]", R["U"], "–", "S20.2", formula=f"={a['eta0']}*{a['u']}/({a['Ep']}*{a['Rx']})", sym="U")
    row("G = α_p E'", R["G"], "–", "S20.2", formula=f"={a['alpha']}*{a['Ep']}", sym="G")
    row("W = F/(E' R_x²)  [W_EHL, point]", R["W_point"], "–", "S20.2", formula=f"={a['F']}/({a['Ep']}*{a['Rx']}^2)", sym="W_point")
    row("1 − e^(−0.68k)", R["point"]["k_factor"], "–", "S20.2 (22-18)", formula=f"=IF({a['k']}=\"\",1,1-EXP(-0.68*{a['k']}))", sym="k_factor")
    row("H_min point = 3.63 U^0.68 G^0.49 W^−0.073 (1 − e^(−0.68k))", R["point"]["H_min"], "–", "S20.2, RP-1255 eq. 22-18",
        formula=f"=3.63*{a['U']}^0.68*{a['G']}^0.49*{a['W_point']}^-0.073*{a['k_factor']}", sym="H_point")
    row("h_min point = H R_x", R["point"]["h_min"] * 1e6, "µm", "S20.2", formula=f"={a['H_point']}*{a['Rx']}*1E6", sym="h_point_um")
    if "Rq1" in c:
        row("Λ point = h_min/√(R_q1² + R_q2²)", R["Lambda_point"], "–", "S20.2",
            formula=f"={a['h_point_um']}/SQRT({a['Rq1']}^2+{a['Rq2']}^2)", sym="Lambda_point")
    if "w" in c:
        ln, hz = R["line"], R["hertz"]
        row("W' = w'/(E' R_x)  [W_EHL, line]", R["W_line"], "–", "S20.2; RP-1255 eq. 19-38", formula=f"={a['w']}/({a['Ep']}*{a['Rx']})", sym="W_line")
        row("H_min line, Dowson–Higginson 2.65 U^0.7 G^0.54 W^−0.13 (primary)", ln["H_min"], "–", "S20.2",
            formula=f"=2.65*{a['U']}^0.7*{a['G']}^0.54*{a['W_line']}^-0.13", sym="H_DH")
        row("H_min line, Hamrock–Jacobson 1.714 U^0.694 G^0.568 W^−0.128 (reported)", ln["H_min_HJ"], "–", "S20.2; RP-1255 eq. 21-59",
            formula=f"=1.714*{a['U']}^0.694*{a['G']}^0.568*{a['W_line']}^-0.128", sym="H_HJ")
        row("D-H / H-J", ln["ratio_DH_HJ"], "–", "SPEC step 2 '+8 %'", formula=f"={a['H_DH']}/{a['H_HJ']}", sym="ratio")
        row("h_min line (D-H)", ln["h_min"] * 1e6, "µm", "S20.2", formula=f"={a['H_DH']}*{a['Rx']}*1E6", sym="h_DH_um")
        row("h_min line (H-J)", ln["h_min_HJ"] * 1e6, "µm", "S20.2", formula=f"={a['H_HJ']}*{a['Rx']}*1E6", sym="h_HJ_um")
        if "Rq1" in c:
            row("Λ line (D-H, primary)", R["Lambda"], "–", "S20.2", formula=f"={a['h_DH_um']}/SQRT({a['Rq1']}^2+{a['Rq2']}^2)", sym="Lambda")
            row("regime (Λ < 1 boundary, 1–3 mixed, > 3 full film)", R["regime"], "–", "S20.2",
                formula=f"=IF({a['Lambda']}<1,\"boundary\",IF({a['Lambda']}<=3,\"mixed\",\"full film\"))", sym="regime")
        r += 1
        B.put(ws, r, 1, "S20.2a companions (rectangular conjunction)"); r += 1
        row("b = R_x (8W'/π)^½", hz["b"] * 1e3, "mm", "RP-1255 eq. 19-37", formula=f"={a['Rx']}*SQRT(8*{a['W_line']}/PI())*1000", sym="b_mm")
        row("p_H = E' (W'/2π)^½", hz["p_H"] / 1e9, "GPa", "RP-1255 p. 413", formula=f"={a['Ep']}*SQRT({a['W_line']}/(2*PI()))/1E9", sym="pH")
        row("m* = 1 + 3.34 [(2R_x/D_x)² H_min]^0.56, D_x = 2b, H = D-H", R["m_star"], "–", "RP-1255 eq. 22-27",
            formula=f"=1+3.34*((2*{a['Rx']}/(2*{a['b_mm']}/1000))^2*{a['H_DH']})^0.56", sym="m_star")
        row("P_sk/E' = 0.648 W'^0.185 U^0.275 G^0.391", R["spike_over_E"], "–", "RP-1255 eq. 21-57",
            formula=f"=0.648*{a['W_line']}^0.185*{a['U']}^0.275*{a['G']}^0.391", sym="spike")
        row("p_spike", R["spike_over_E"] * c["Ep"] / 1e9, "GPa", "RP-1255 eq. 21-57", formula=f"={a['spike']}*{a['Ep']}/1E9", sym="pspike")
        if key == "Gear251":
            Ls, A_c, m_in = 0.1, 0.0, 1.3
            Ct = M.thermal_factor(hz["p_H"] / c["Ep"], Ls, A_c)
            Hs = M.starved(ln["H_min"], m_in, R["m_star"])
            row("L* (illustrative input; S20 fluid record K_f and ∂η/∂T feed it in use)", Ls, "–", "RP-1255 eq. 23-22", sym="Ls")
            row("A_c slide-roll ratio (illustrative)", A_c, "–", "RP-1255 eq. 23-21", sym="Ac")
            row("C_t = [1 − 13.2 (p_H/E') L*^0.42]/[1 + 0.213(1 + 2.23 A_c^0.83) L*^0.64]", Ct, "–",
                "RP-1255 eq. 23-21; reported, not applied (CAL_S20_thermal_corr 'none')",
                formula=f"=(1-13.2*({a['pH']}*1E9/{a['Ep']})*{a['Ls']}^0.42)/(1+0.213*(1+2.23*ABS({a['Ac']})^0.83)*{a['Ls']}^0.64)", sym="Ct")
            row("h_T = C_t h_iso (D-H)", Ct * ln["h_min"] * 1e6, "µm", "S20.2a", formula=f"={a['Ct']}*{a['h_DH_um']}", sym="hT")
            row("m dimensionless inlet distance (illustrative)", m_in, "–", "RP-1255 §22.6", sym="m")
            row("H_min starved = H_min [(m − 1)/(m* − 1)]^0.25 when m < m*", Hs, "–", "RP-1255 eq. 22-30 p. 490",
                formula=f"=IF({a['m']}>={a['m_star']},{a['H_DH']},{a['H_DH']}*(({a['m']}-1)/({a['m_star']}-1))^0.25)", sym="Hs")
            row("Roelands Z (oil card; no default)", None, "–", "CAL_S20_roelands", sym="Z", kind="c")
            row("Roelands S_0 (oil card; no default)", None, "–", "CAL_S20_roelands", sym="S0", kind="c")
            row("T_0 for η_0", None, "K", "oil card", sym="T0")
            row("η(p_H, T_0) Roelands (blank until Z, S_0, T_0 are given)", None, "Pa s", "S20.2a",
                formula=(f"=IF(OR({a['Z']}=\"\",{a['S0']}=\"\",{a['T0']}=\"\"),\"\",{a['eta0']}*EXP((LN({a['eta0']})+9.67)*(-1+(1+5.1E-9*{a['pH']}*1E9)^{a['Z']}"
                         f"*(({a['T0']}-138)/({a['T0']}-138))^{a['S0']})))"), sym="eta_R")
    ws.column_dimensions["A"].width = 62
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["D"].width = 60
    return ws


# --------------------------------------------------------------------------- build
def build(path=OUT, case=None, entries=None):
    c = case or M.illustrative_case()
    R = M.run(c)
    B = Book()
    ws = B.wb.active
    ws.title = "Cover"
    write_cover(ws, code="S20", title="Lubrication", version=M.VERSION,
                purpose="Viscosity–temperature (S20.1), EHL film and Λ per contact (S20.2, Dowson–Higginson primary, Hamrock–Jacobson reported, "
                        "Hamrock–Dowson point), S20.2a companions (Roelands, C_t, m*, starved film, pressure spike), film over the duty cycle, "
                        "oil level/immersion/tilt for a prism sump, jet rule, fluid selection flags and the fluid record.",
                inputs="RP-1255 (L05-080) worked-example contacts for the Film tabs; an illustrative case (labelled) for CycleExposure, "
                       "Level_Fill and Selection; no benchmark pack holds a fill, a sump, an oil data sheet or B2 gear geometry",
                benchmark=bench_summary(entries), open_cals=[k.name for k in M.list_calibrations()],
                equations=["S20.1", "S20.2", "S20.2a"], module="s20_lubrication.py",
                spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 8 §183; fable §193; round 9 §194")

    # Calibrations first in memory (links need its rows); placed last in the tab order
    wc = B.wb.create_sheet("Calibrations")
    write_calibrations(wc, M.CALS)
    cal_row = {cname: i + 2 for i, cname in enumerate(M.CALS)}
    calref = lambda n: f"'Calibrations'!$B${cal_row[n]}"  # noqa: E731

    # ---------------------------------------------------------------- Inputs
    wi = B.sheet("Inputs")
    fl, ct, sp = c["fluid"], c["contact"], c["sump"]
    B.put(wi, 1, 1, "Illustrative case (no benchmark pack holds these); blue = input, yellow = CALIBRATE, white = formula/link")
    rows = [("nu40", "ν_40", fl["nu40"], "mm²/s", "CAL_S20_fluid_typical (ATF, SPEC §3)", "c"),
            ("nu100", "ν_100", fl["nu100"], "mm²/s", "CAL_S20_fluid_typical (ATF, SPEC §3)", "c"),
            ("rho15", "ρ_15", fl["rho15"], "kg/m³", "illustrative", "i"),
            ("alpha_p", "α_p", fl["alpha_p"], "1/Pa", "illustrative (RP-1255 §25.1 value)", "i"),
            ("T_W", "W-grade temperature for the Brookfield screen", c["cold"]["T_W"], "°C", "SAE J306 (cited, not held): input", "i"),
            ("n_ref", "n at the contact reference point", ct["n_ref"], "rpm", "illustrative", "i"),
            ("T_ref", "torque at the contact reference point", ct["T_ref"], "N m", "illustrative", "i"),
            ("Rq1", "R_q1", ct["Rq1"] * 1e6, "µm", "RP-1255 §25.1", "i"), ("Rq2", "R_q2", ct["Rq2"] * 1e6, "µm", "RP-1255 §25.1", "i"),
            ("L", "sump floor length L", sp["L"], "m", "illustrative prism sump", "i"), ("W", "sump floor width W", sp["W"], "m", "illustrative", "i"),
            ("d_low", "lowest gear diameter", sp["d_low"], "m", "illustrative", "i"), ("z_low", "lowest gear bottom above the floor", sp["z_low"], "m", "illustrative", "i"),
            ("v_pitch", "pitch-line velocity for the jet rule", 152.4, "m/s", "L05-095 pdf p. 12 (500 ft/s)", "i")]
    r = 3
    for key, lab, val, unit, note, kind in rows:
        kv(B, wi, r, lab, val, unit, note, key=key, kind=kind)
        r += 1
    links_row = r
    wi.column_dimensions["A"].width = 44
    wi.column_dimensions["D"].width = 50

    # ---------------------------------------------------------------- Fluids
    wf = B.sheet("Fluids")
    hdr = ["Fluid", "Class", "ν_40 mm²/s", "ν_100 mm²/s", "k thermal W/(m K)", "Sources"]
    for j, h in enumerate(hdr, 1):
        wf.cell(row=1, column=j, value=h)
    style_header(wf, 1, len(hdr))
    for i, f in enumerate(M.load_fluids()["fluids"], 2):
        for j, k in enumerate(["name", "class", "nu_40", "nu_100", "k_thermal"], 1):
            v = f.get(k)
            B.put(wf, i, j, json.dumps(v) if isinstance(v, list) else v, "i" if j > 2 else None)
        B.put(wf, i, 6, "; ".join(f"{k}: {v}" for k, v in f["sources"].items()))
    nf = len(M.load_fluids()["fluids"]) + 3
    B.put(wf, nf, 1, "Fluid record (step 7): fluid.json fields; null where no data sheet fills them; γ_lim from CAL_S20_gamma_lim")
    wf.column_dimensions["A"].width = 30
    wf.column_dimensions["F"].width = 110

    # ---------------------------------------------------------------- film tabs (so the Inputs links can resolve)
    contacts = M.rp1255_contacts()
    for k in FILM_TABS:
        film_tab(B, k, contacts[k])
    # Inputs links to the gear contact (live)
    for key, lab, unit, val, src in (("Rx", "R_x (link)", "m", ct["Rx"], "Gear251.Rx"), ("Ep", "E' (link)", "Pa", ct["Ep"], "Gear251.Ep"),
                                     ("u_ref", "u at the reference point (link)", "m/s", ct["u_ref"], "Gear251.u"),
                                     ("load_ref", "w' at the reference torque (link)", "N/m", ct["load_ref"], "Gear251.w")):
        kv(B, wi, links_row, lab, val, unit, f"link to {src}", key=key, formula="=" + B.ref[src])
        links_row += 1

    # ---------------------------------------------------------------- Viscosity
    wv = B.sheet("Viscosity")
    A, Bw = R["walther"]
    n40, n100 = B.ref["nu40"], B.ref["nu100"]
    kv(B, wv, 1, "B (S20.1)", Bw, "–", "fit through ν_40, ν_100",
       formula=f"=(LOG10(LOG10({n40}+0.7))-LOG10(LOG10({n100}+0.7)))/(LOG10(373.15)-LOG10(313.15))", key="B")
    kv(B, wv, 2, "A (S20.1)", A, "–", "log10 log10(ν + 0.7) = A − B log10 T_K",
       formula=f"=LOG10(LOG10({n40}+0.7))+$B$1*LOG10(313.15)", key="A")
    for j, h in enumerate(["T °C", "ν mm²/s (S20.1)", "ρ kg/m³", "η mPa s"], 1):
        wv.cell(row=4, column=j, value=h)
    style_header(wv, 4, 4)
    for i, (T, nu) in enumerate(R["viscosity"], 5):
        B.put(wv, i, 1, T, "i")
        B.f(wv, i, 2, f"=10^(10^($B$2-$B$1*LOG10(A{i}+273.15)))-0.7", nu)
        rho = M.density(fl["rho15"], T)
        B.f(wv, i, 3, f"={B.ref['rho15']}*(1-{calref('CAL_S20_rho_T')}*(A{i}-15))", rho)
        B.f(wv, i, 4, f"=B{i}*C{i}/1000", nu * rho * 1e-3)
    last = 4 + len(R["viscosity"])
    r = last + 2
    cs = R["cold"]
    kv(B, wv, r, "ν at T_W (S20.1 extrapolated)", cs["nu"], "mm²/s", "step 1 cold check",
       formula=f"=10^(10^($B$2-$B$1*LOG10({B.ref['T_W']}+273.15)))-0.7")
    kv(B, wv, r + 1, "η at T_W", cs["eta_mPas"], "mPa s", "ρ(T_W) step 1",
       formula=f"=B{r}*{B.ref['rho15']}*(1-{calref('CAL_S20_rho_T')}*({B.ref['T_W']}-15))/1000")
    kv(B, wv, r + 2, "SAE J306 Brookfield limit", M.J306_BROOKFIELD_MPAS, "mPa s", "SPEC step 1 (SAE J306 scope)")
    kv(B, wv, r + 3, "cold-start screen", "PASS" if cs["ok"] else "FAIL", "–", "D341 line, not a Brookfield measurement",
       formula=f"=IF(B{r + 1}<=B{r + 2},\"PASS\",\"FAIL\")")
    ch = ScatterChart()
    ch.title = "ν(T), S20.1"
    ch.x_axis.title = "T °C"
    ch.y_axis.title = "ν mm²/s"
    ch.y_axis.scaling.logBase = 10
    s = Series(Reference(wv, min_col=2, min_row=5, max_row=last), Reference(wv, min_col=1, min_row=5, max_row=last), title="ν")
    ch.series.append(s)
    wv.add_chart(ch, "F2")
    wv.column_dimensions["A"].width = 30

    # ---------------------------------------------------------------- CycleExposure
    we = B.sheet("CycleExposure")
    cyc = R["cycle"]
    hdr = ["bin", "T_in N m", "n rpm", "cycles", "T_oil °C", "ν mm²/s", "ρ kg/m³", "η_0 Pa s", "u m/s", "w' N/m", "U", "G", "W", "H_min (D-H)",
           "h_min µm", "Λ", "regime", "Λ < 1", "Λ < target"]
    for j, h in enumerate(hdr, 1):
        we.cell(row=1, column=j, value=h)
    style_header(we, 1, len(hdr))
    rf = B.ref
    tgt_cell = None
    nb = len(cyc["rows"])
    tr = nb + 4
    kv(B, we, tr, "Λ target (CAL_S20_Lambda_target, gear flank)", cyc["Lambda_target"], "–", "CAL_S20_Lambda_target", kind="c")
    tgt_cell = f"$B${tr}"
    for i, row in enumerate(cyc["rows"], 2):
        B.put(we, i, 1, i - 1)
        for j, k in ((2, "T_in"), (3, "n"), (4, "cycles"), (5, "T_oil")):
            B.put(we, i, j, row[k], "i")
        B.f(we, i, 6, f"=10^(10^({rf['A']}-{rf['B']}*LOG10(E{i}+273.15)))-0.7", row["nu"])
        B.f(we, i, 7, f"={rf['rho15']}*(1-{calref('CAL_S20_rho_T')}*(E{i}-15))", M.density(fl["rho15"], row["T_oil"]))
        B.f(we, i, 8, f"=F{i}*1E-6*G{i}", row["eta0"])
        B.f(we, i, 9, f"={rf['u_ref']}*C{i}/{rf['n_ref']}", row["u"])
        B.f(we, i, 10, f"={rf['load_ref']}*B{i}/{rf['T_ref']}", row["load"])
        B.f(we, i, 11, f"=H{i}*I{i}/({rf['Ep']}*{rf['Rx']})", row["U"])
        B.f(we, i, 12, f"={rf['alpha_p']}*{rf['Ep']}", row["G"])
        B.f(we, i, 13, f"=J{i}/({rf['Ep']}*{rf['Rx']})", row["W"])
        B.f(we, i, 14, f"=2.65*K{i}^0.7*L{i}^0.54*M{i}^-0.13", row["h_min"] / ct["Rx"])
        B.f(we, i, 15, f"=N{i}*{rf['Rx']}*1E6", row["h_min"] * 1e6)
        B.f(we, i, 16, f"=O{i}/SQRT({rf['Rq1']}^2+{rf['Rq2']}^2)", row["Lambda"])
        B.f(we, i, 17, f"=IF(P{i}<1,\"boundary\",IF(P{i}<=3,\"mixed\",\"full film\"))", row["regime"])
        B.f(we, i, 18, f"=IF(P{i}<1,1,0)", 1 if row["Lambda"] < 1 else 0)
        B.f(we, i, 19, f"=IF(P{i}<{tgt_cell},1,0)", 1 if row["Lambda"] < cyc["Lambda_target"] else 0)
    e = nb + 1
    kv(B, we, tr + 1, "share of cycles below Λ = 1 (to S04)", cyc["share_below_1"], "–", "step 3",
       formula=f"=SUMPRODUCT(D2:D{e},R2:R{e})/SUM(D2:D{e})")
    kv(B, we, tr + 2, "share of cycles below the Λ target", cyc["share_below_target"], "–", "step 3",
       formula=f"=SUMPRODUCT(D2:D{e},S2:S{e})/SUM(D2:D{e})")
    B.put(we, tr + 3, 1, "Contact: RP-1255 §25.1 gear (links on Inputs); fluid: SPEC §3 typical ATF; spectrum illustrative. Speed scales u, torque scales w'.")
    we.column_dimensions["A"].width = 40

    # ---------------------------------------------------------------- Level_Fill
    wl = B.sheet("Level_Fill")
    fill = R["fill"]
    L_, W_ = rf["L"], rf["W"]
    imm = calref("CAL_S20_immersion")
    kv(B, wl, 1, "immersion ratio h_i/d (link)", M.cal("CAL_S20_immersion"), "–", "CAL_S20_immersion", formula="=" + imm, key="imm")
    kv(B, wl, 2, "level = z_low + ratio × d_low", fill["level"], "m", "step 4 level rule", formula=f"={rf['z_low']}+B1*{rf['d_low']}", key="level")
    kv(B, wl, 3, "V_oil (prism sump)", fill["V_oil"], "L", "step 4", formula=f"=B2*{L_}*{W_}*1000", key="V_oil")
    kv(B, wl, 4, "static level from V_oil", R["level"], "m", "h = V/(L W)", formula=f"=B3/1000/({L_}*{W_})", key="h0")
    kv(B, wl, 5, "h_i = level − z_low", R["immersion"]["h_i"], "m", "step 4", formula=f"=B4-{rf['z_low']}")
    kv(B, wl, 6, "h_i/d", R["immersion"]["ratio"], "–", "band CAL_S20_fill", formula=f"=B5/{rf['d_low']}")
    B.put(wl, 6, 6, "band low (CAL_S20_fill)")
    B.put(wl, 6, 7, M.cal("CAL_S20_fill")["immersion_band"][0], "c")
    B.put(wl, 7, 6, "band high (CAL_S20_fill)")
    B.put(wl, 7, 7, M.cal("CAL_S20_fill")["immersion_band"][1], "c")
    kv(B, wl, 7, "in band", "yes" if R["immersion"]["in_band"] else "no", "–", "step 4",
       formula="=IF(AND(B6>=$G$6,B6<=$G$7),\"yes\",\"no\")")
    kv(B, wl, 8, "fill tolerance (step 4: ±0.1–0.2 L)", "±0.1–0.2", "L", "SPEC step 4", kind=None)
    kv(B, wl, 9, "minimum volume per kW of loss", None, "L/kW", "SPEC step 4 names the rule, gives no number (BACKLOG)", kind=None)
    r0 = 11
    for j, h in enumerate(["attitude", "axis", "angle °", "item", "x m", "y m", "z m", "depth m", "margin m", "fed"], 1):
        wl.cell(row=r0, column=j, value=h)
    style_header(wl, r0, 10)
    items = {it["name"]: it for it in sp["items"]}
    for i, t in enumerate(R["tilt"], r0 + 1):
        nm = t["attitude"]
        ax = next(a for n_, a, _ in M.tilt_angles() if n_ == nm)
        B.put(wl, i, 1, nm)
        B.put(wl, i, 2, ax)
        if nm.startswith("grade"):
            B.f(wl, i, 3, f"={'-' if t['angle'] < 0 else ''}DEGREES(ATAN({M.TILT_GRADE}))", t["angle"])
        else:
            B.put(wl, i, 3, t["angle"], "i")
        it = items[t["name"]]
        B.put(wl, i, 4, t["name"])
        B.put(wl, i, 5, it["x"], "i")
        B.put(wl, i, 6, it["y"], "i")
        B.put(wl, i, 7, it["z"], "i")
        # Lx along the tilt axis, Ly across it, coordinate p along the tilt
        Lx = f"IF(B{i}=\"L\",{L_},{W_})"
        Ly = f"IF(B{i}=\"L\",{W_},{L_})"
        p = f"IF(B{i}=\"L\",E{i},F{i})*SIGN(C{i}+0)"
        s_ = f"ABS(TAN(RADIANS(C{i})))"
        B.f(wl, i, 8, (f"=IF($B$4>=0.5*{Lx}*{s_},MAX($B$4-{p}*{s_},0),"
                       f"MAX(SQRT(2*$B$3/1000*{s_}/{Ly})-({p}+0.5*{Lx})*{s_},0))"), t["depth"])
        B.f(wl, i, 9, f"=H{i}-G{i}", t["margin"])
        B.f(wl, i, 10, f"=IF(H{i}>=G{i},\"fed\",\"NOT FED\")", "fed" if t["fed"] else "NOT FED")
    r = r0 + len(R["tilt"]) + 2
    kv(B, wl, r, "jet ratio V_jet/v_pitch (link)", M.cal("CAL_S20_jet_ratio"), "–", "CAL_S20_jet_ratio (L05-095 pdf pp. 9, 12)",
       formula="=" + calref("CAL_S20_jet_ratio"))
    kv(B, wl, r + 1, "V_jet = ratio × v_pitch", R["jet"]["V"], "m/s", "step 4", formula=f"=B{r}*{rf['v_pitch']}")
    kv(B, wl, r + 2, "Δp = V²/22.8", R["jet"]["dp"], "N/cm²", "L05-095 pdf p. 12 eq. (9); V in m/s (RULINGS fable §193)",
       formula=f"=B{r + 1}^2/22.8", key="jet_dp")
    kv(B, wl, r + 3, "Δp in bar", R["jet"]["dp"] / 10, "bar", "1 N/cm² = 0.1 bar", formula=f"=B{r + 2}/10")
    wl.column_dimensions["A"].width = 40
    wl.column_dimensions["D"].width = 30

    # ---------------------------------------------------------------- Selection
    wsl = B.sheet("Selection")
    sel = c["selection"]
    fl_s, mat, nd = sel["fluid"], sel["materials"], sel["needs"]
    S = R["selection"]
    inputs = [("arch", "architecture", sel["arch"]), ("cls", "fluid class", fl_s.get("class")), ("api", "API category", fl_s.get("api")),
              ("sulphur", "active sulphur (1/0)", int(bool(fl_s.get("active_sulphur")))), ("FZG", "FZG load stage", fl_s.get("FZG")),
              ("GFT", "micropitting class", fl_s.get("GFT")), ("LS", "LS additive (1/0)", int(bool(fl_s.get("LS")))),
              ("muv", "μ-v slope", fl_s.get("mu_v_slope")), ("cu", "ASTM D130 class", fl_s.get("copper_class")),
              ("cond", "conductivity pS/m", fl_s.get("conductivity_pSm")),
              ("brass", "brass synchronisers (1/0)", int(bool(mat.get("brass_synchro")))), ("copper", "copper in contact (1/0)", int(bool(mat.get("copper")))),
              ("LSD", "LSD (1/0)", int(bool(mat.get("LSD")))), ("slip", "slip-controlled clutch (1/0)", int(bool(mat.get("slip_clutch")))),
              ("ground", "ground gears (1/0)", int(bool(mat.get("ground_gears")))), ("Tclass", "torque class N m", nd.get("T_class_Nm", 0))]
    q = {}
    for i, (k, lab, v) in enumerate(inputs, 1):
        B.put(wsl, i, 1, lab)
        B.put(wsl, i, 2, v, "i")
        q[k] = f"$B${i}"
    r = len(inputs) + 2
    B.put(wsl, r, 1, "Decision table (step 5): architecture → base class")
    for j, (k, v) in enumerate(M.ARCH_CLASS.items(), r + 1):
        B.put(wsl, j, 1, k)
        B.put(wsl, j, 2, v)
    tab = f"$A${r + 1}:$B${r + len(M.ARCH_CLASS)}"
    r = r + len(M.ARCH_CLASS) + 2
    kv(B, wsl, r, "base class", S["base_class"], "", "step 5", formula=f"=VLOOKUP({q['arch']},{tab},2,0)")
    fzg_c, gft_c = calref("CAL_S20_FZG_stage"), calref("CAL_S20_GFT")
    ev = f"OR({q['arch']}=\"EV\",{q['copper']}=1)"
    preds = {
        "gl5_brass": f"AND({q['brass']}=1,OR({q['api']}=\"GL-5\",{q['sulphur']}=1))",
        "lsd_ls": f"AND({q['arch']}=\"hypoid_axle\",{q['LSD']}=1,{q['LS']}<>1)",
        "cvt_cvtf": f"AND({q['arch']}=\"CVT\",{q['cls']}<>\"CVTF\")",
        "cu_d130": f"AND({ev},{q['cu']}=\"\")",
        "ev_cond": f"AND({ev},{q['cond']}=\"\")",
        "fzg": f"AND({q['Tclass']}>=250,OR({q['FZG']}=\"\",{q['FZG']}<{fzg_c}))",
        "gft": f"AND({q['ground']}=1,{q['GFT']}<>{gft_c})",
        "muv": f"AND({q['slip']}=1,{q['muv']}<>\"positive\")",
    }
    r += 2
    for j, h in enumerate(["rule", "flag (blank = clear)"], 1):
        wsl.cell(row=r, column=j, value=h)
    style_header(wsl, r, 2)
    for i, (rid, sev, txt) in enumerate(M.SEL_RULES, r + 1):
        B.put(wsl, i, 1, rid)
        B.f(wsl, i, 2, f"=IF({preds[rid]},\"{sev}: {txt}\",\"\")", f"{sev}: {txt}" if S["fired"][rid] else "")
    hr = r + len(M.SEL_RULES) + 1
    kv(B, wsl, hr, "hard flag present", "yes" if S["hard"] else "no", "", "gate G3",
       formula=f"=IF(COUNTIF(B{r + 1}:B{hr - 1},\"HARD*\")>0,\"yes\",\"no\")")
    wsl.column_dimensions["A"].width = 34
    wsl.column_dimensions["B"].width = 90

    # ---------------------------------------------------------------- Benchmark
    wb_ = B.sheet("Benchmark")
    entries = entries if entries is not None else BC.all_cases()
    hdr = ["Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
    B.put(wb_, 1, 1, "Benchmark rows: RP-1255 rows are live links to the Film tabs; the rest are the run record (results/S20.json)")
    for j, h in enumerate(hdr, 1):
        wb_.cell(row=3, column=j, value=h)
    style_header(wb_, 3, len(hdr))
    recs = {ch["name"]: ch for e in entries for ch in e["checks"]}
    r = 4
    for name, ctc, key, pub, tol, note in BC.LIVE:
        rec = recs[name]
        B.put(wb_, r, 1, name)
        B.f(wb_, r, 2, "=" + B.ref[f"{ctc}.{key}"], rec["ours"])
        B.put(wb_, r, 3, pub)
        B.f(wb_, r, 4, f"=B{r}/C{r}-1", rec["ours"] / pub - 1)
        B.put(wb_, r, 5, tol)
        B.f(wb_, r, 6, f"=IF(ABS(D{r})<=E{r},\"PASS\",\"FAIL\")", rec["status"])
        B.put(wb_, r, 7, note)
        r += 1
    live = {n for n, *_ in BC.LIVE}
    r += 1
    B.put(wb_, r, 1, "Run record (other rows)")
    r += 1
    for e in entries:
        B.put(wb_, r, 1, f"{e['benchmark']} · {e['application']} — {e['status']}")
        r += 1
        for ch in e["checks"]:
            if ch["name"] in live:
                continue
            for j, k in enumerate(["name", "ours", "public", "deviation", "tolerance", "status", "note"], 1):
                v = ch[k]
                wb_.cell(row=r, column=j, value=json.dumps(v) if isinstance(v, (dict, list)) else v)
            r += 1
    wb_.column_dimensions["A"].width = 80
    wb_.column_dimensions["G"].width = 90

    # tab order: Cover, Inputs, Fluids, Viscosity, Film_*, CycleExposure, Level_Fill, Selection, Benchmark, Calibrations
    order = ["Cover", "Inputs", "Fluids", "Viscosity"] + [f"Film_{k}" for k in FILM_TABS] + ["CycleExposure", "Level_Fill", "Selection", "Benchmark", "Calibrations"]
    B.wb._sheets = [B.wb[t] for t in order]
    if path:
        B.wb.save(path)
    return B, R


def formula_counts(B):
    out = {}
    for ws in B.wb.worksheets:
        out[ws.title] = sum(1 for row in ws.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("="))
    return out


def save(entries=None, path=OUT):
    B, _ = build(path=path, entries=entries)
    return path


if __name__ == "__main__":
    B, _ = build()
    print(OUT)
    print(formula_counts(B))
