"""S11 workbook export (the module writes the workbook). Live formulas on every calculation tab, the launch traces included;
Inputs and the Fig. 3.26 points are values. Calibration defaults are named cells on the Calibrations sheet.
build() returns (path, pairs): pairs are (tab, cell, module value) rows for the LibreOffice agreement test."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s11_dry_clutch_dmf as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402
from openpyxl.utils import get_column_letter as CL  # noqa: E402

XLSX = os.path.join(HERE, "S11_dry-clutch-and-dual-mass-flywheel.xlsx")
RESULTS = os.path.join(HERE, "..", "..", "04_Benchmarks", "results", "S11.json")
TABS = ["Cover", "Inputs", "Capacity", "Spring_Release", "Pedal", "Launch_Thermal", "DMF", "AMT", "Benchmark", "Calibrations"]
PI2 = "2*PI()/60"
DT = M.DT


def _cals(wb, ws):
    write_calibrations(ws, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for c in M.CALIBRATIONS.values():
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm)
            ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2))
            define_name(wb, nm, ws.title, f"$B${r}")
            r += 1


def _inputs(wb, ws, c):
    for j, h in enumerate(("Quantity", "Value", "Unit", "Source", "Symbol"), 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, 5)
    rows = list(B.REF_ROWS) + [
        ("D_e", "D_e", "spring outer diameter (S11.2)", "mm", "L06-051 Table 3.2"), ("D_i_s", "D_i", "spring inner diameter (S11.2)", "mm", "L06-051 Table 3.2"),
        ("h_0", "h_0", "spring cone height", "mm", "L06-051 Table 3.2"), ("t", "t", "spring thickness", "mm", "L06-051 Table 3.2"),
        ("E_mod", "E_mod", "Young's modulus", "MPa", "L06-051 Table 3.2"), ("nu", "nu", "Poisson's ratio", "-", "L06-051 eq. 3.2"),
        ("facing", "-", "facing (organic or sintered)", "-", "SPEC §3")]
    for i, (k, sym, lab, unit, src) in enumerate(rows, 2):
        v = c["spring"][k] if k in c["spring"] else c[k]
        if isinstance(v, bool):
            v = int(v)
        ws.cell(row=i, column=1, value=lab)
        ws.cell(row=i, column=2, value=v)
        mark_input(ws.cell(row=i, column=2))
        ws.cell(row=i, column=3, value=unit)
        ws.cell(row=i, column=4, value=src)
        ws.cell(row=i, column=5, value=sym)
        define_name(wb, f"in_{k}", ws.title, f"$B${i}")
    ws.cell(row=1, column=7, value="h [mm]")
    ws.cell(row=1, column=8, value="F_n [N]")
    style_header(ws, 1, 2, col0=7)
    for i, (h, F) in enumerate(c["spring_table"], 2):
        ws.cell(row=i, column=7, value=h)
        ws.cell(row=i, column=8, value=F)
        mark_input(ws.cell(row=i, column=7))
        mark_input(ws.cell(row=i, column=8))
    n = len(c["spring_table"])
    ws.cell(row=n + 2, column=7, value="Clamp-load table: L06-051 Fig. 3.26, digitised (+-20 N)")
    define_name(wb, "in_h_tab", ws.title, f"$G$2:$G${n + 1}")
    define_name(wb, "in_F_tab", ws.title, f"$H$2:$H${n + 1}")
    for col, w in zip("ABCDE", (46, 12, 9, 50, 14)):
        ws.column_dimensions[col].width = w
    return n


class Tab:
    """Vertical block: label, formula, unit, module value. {key} refers to a row of this block; pairs feed the agreement test."""
    def __init__(self, wb, ws, pairs):
        self.wb, self.ws, self.pairs, self.ref = wb, ws, pairs, {}

    def block(self, rows, start=2, title=None):
        ws = self.ws
        for j, h in enumerate((title or "Quantity", "Value", "Unit", "Module value"), 1):
            ws.cell(row=start - 1, column=j, value=h)
        style_header(ws, start - 1, 4)
        for i, row in enumerate(rows):
            self.ref[row[0]] = f"B{start + i}"
        for i, row in enumerate(rows):
            key, label, val, unit = row[:4]
            r = start + i
            ws.cell(row=r, column=1, value=label)
            ws.cell(row=r, column=2, value=re.sub(r"\{(\w+)\}", lambda m: self.ref[m.group(1)], val))
            ws.cell(row=r, column=3, value=unit)
            if len(row) > 4 and row[4] is not None:
                mv = int(row[4]) if isinstance(row[4], bool) else row[4]
                ws.cell(row=r, column=4, value=mv)
                self.pairs.append((ws.title, f"B{r}", mv))
            if len(row) > 5:
                define_name(self.wb, row[5], ws.title, f"$B${r}")
        ws.column_dimensions["A"].width = 62
        ws.column_dimensions["B"].width = 16
        ws.column_dimensions["D"].width = 16
        return start + len(rows)


def scatter(ws, title, xt, yt, xcol, ycols, r0, r1, anchor, names=None):
    ch = ScatterChart()
    ch.title, ch.style, ch.height, ch.width = title, 13, 9, 16
    ch.x_axis.title, ch.y_axis.title = xt, yt
    ch.x_axis.delete = ch.y_axis.delete = False
    x = Reference(ws, min_col=xcol, min_row=r0, max_row=r1)
    for j, yc in enumerate(ycols):
        s = Series(Reference(ws, min_col=yc, min_row=r0, max_row=r1), x, title=(names[j] if names else None))
        s.marker.symbol = "none"
        ch.series.append(s)
    ws.add_chart(ch, anchor)


def _capacity(wb, ws, R, pairs, c):
    cp, sp, jd, di, tw = R["capacity"], R["spring"], R["judder"], R["disc"], R["twin"]
    org = 'in_facing="organic"'
    t = Tab(wb, ws, pairs)
    rows = [
        ("rm", "r_m = (D_o + D_i)/4, uniform wear (S11.1)", "=(in_D_o+in_D_i)/4", "mm", cp["r_m"], "out_r_m"),
        ("rp", "r_m, uniform pressure, new facings", "=(in_D_o^3-in_D_i^3)/(3*(in_D_o^2-in_D_i^2))", "mm", cp["r_m_pressure"]),
        ("ov", "overstatement of the uniform-pressure radius", "={rp}/{rm}-1", "-", cp["overstatement"]),
        ("A", "A_f = pi (D_o^2 - D_i^2)/4", "=PI()*(in_D_o^2-in_D_i^2)/4", "mm2", cp["A_f"], "out_A_f"),
        ("mun", "mu_nom", f"=IF({org},CAL_S11_mu_organic_nom,CAL_S11_mu_sintered)", "-", M.cal("CAL_S11_mu")["organic_nom"]),
        ("muh", "mu_hot", f"=IF({org},CAL_S11_mu_organic_hot,CAL_S11_mu_sintered)", "-", M.cal("CAL_S11_mu")["organic_hot"]),
        ("muw", "mu_worn", f"=IF({org},CAL_S11_mu_organic_worn,CAL_S11_mu_sintered)", "-", M.cal("CAL_S11_mu")["organic_worn"]),
        ("Tn", "T_c,new = n_f mu_nom F_n,new r_m (S11.1)", "=in_n_f*{mun}*out_F_new*{rm}/1000", "Nm", cp["T_c_new"], "out_T_c_new"),
        ("Th", "T_c,hot (mu_hot, F_n at operating lift)", "=in_n_f*{muh}*out_F_op*{rm}/1000", "Nm", cp["T_c_hot"]),
        ("Tw", "T_c,worn (mu_worn, F_n,worn)", "=in_n_f*{muw}*out_F_worn*{rm}/1000", "Nm", cp["T_c_worn"], "out_T_c_worn"),
        ("Sn", "S_T,new", "={Tn}/in_T_e_max", "-", cp["S_T_new"]),
        ("Sh", "S_T,hot", "={Th}/in_T_e_max", "-", cp["S_T_hot"]),
        ("Sw", "S_T,worn", "={Tw}/in_T_e_max", "-", cp["S_T_worn"]),
        ("slo", "S_T band, lower (L06-096 p. 98)", f"={M.HELD['S_T_band'][0]}", "-", M.HELD["S_T_band"][0]),
        ("shi", "S_T band, upper (L06-096 p. 98)", f"={M.HELD['S_T_band'][1]}", "-", M.HELD["S_T_band"][1]),
        ("Sb", "S_T,new in band, INFO: gates no state (round 10 §200(g)) (1 = yes)", "=IF(AND({Sn}>={slo},{Sn}<={shi}),1,0)", "-", cp["S_T_new_in_band"]),
        ("Swok", "worn gate S_T,worn >= CAL_S11_S_T_worn_min (1 = yes)", "=IF({Sw}>=CAL_S11_S_T_worn_min,1,0)", "-", cp["S_T_worn_ok"]),
        ("pf", "p_f = F_n/A_f", "=out_F_new/{A}", "MPa", cp["p_f"]),
        ("pfok", "p_f <= CAL_S11_pf_max_hi (1 = yes)", "=IF({pf}<=CAL_S11_pf_max_hi,1,0)", "-", cp["p_f_ok"]),
        ("Nc", "convecting faces: 2 pressure-plate faces + 1 flywheel face (SPEC v0.4.1 254(a))", f"={M.COOLING_FACES}", "-", M.COOLING_FACES),
        ("Ac", "A for the plate model: Nc facing annuli, from the geometry", "={Nc}*{A}*1E-06", "m2", R["launch"]["A_cool"], "out_A_cool"),
    ]
    r = t.block(rows, title="Capacity (step 1)")
    rows = [
        ("prod", "i_pedal i_hyd i_fork", "=in_i_pedal*in_i_hyd*in_i_fork", "-", c["i_pedal"] * c["i_hyd"] * c["i_fork"]),
        ("rule", "design rule dmu/dv >= 0 (1 = met)", "=IF(in_dmu_dv>=0,1,0)", "-", jd["rule_ok"]),
        ("info", "within -0.002 s/m, tolerable with driveline damping, INFO (L06-096 p. 30) (1 = yes)", f"=IF(in_dmu_dv>={M.HELD['dmu_dv_tolerable']},1,0)", "-", jd["dmu_dv"] >= M.HELD["dmu_dv_tolerable"]),
        ("g", "engagement gradient dT_c/dx over the engagement travel", "={Tn}/CAL_S11_engage_travel", "Nm/mm", jd["dT_dx"]),
        ("gt", "dT_c/dx x CAL_S11_pedal_speed/(i_pedal i_hyd i_fork)", "={g}*CAL_S11_pedal_speed/{prod}", "Nm/s", jd["dT_dt"]),
        ("J1", "J_disc per disc = CAL_S11_Jdisc_factor m_disc r_m^2", "=CAL_S11_Jdisc_factor*in_m_disc*({rm}/1000)^2", "kg m2", di["J_disc_one"]),
        ("J", "J_disc, all discs (to S09)", "={J1}*in_n_f/2", "kg m2", di["J_disc"]),
        ("Td", "T_drag,released, all discs (to S09)", "=CAL_S11_T_drag_rel*in_n_f/2", "Nm", di["T_drag_released"]),
    ]
    r = t.block(rows, start=r + 2, title="Judder screen and disc (steps 5, 6)")
    rows = []
    for lab, nf in (("single", 2), ("twin", 4)):
        w = tw[lab]
        rows += [(f"F{lab}", f"{lab}: clamp load for T_c,new at mu_nom", f"={{Tn}}*1000/({nf}*{{mun}}*{{rm}})", "N", w["F_n"]),
                 (f"p{lab}", f"{lab}: facing pressure", f"={{F{lab}}}/{{A}}", "MPa", w["p_f"]),
                 (f"J{lab}", f"{lab}: disc inertia", f"={{J1}}*{nf}/2", "kg m2", w["J_disc"]),
                 (f"D{lab}", f"{lab}: drag released", f"=CAL_S11_T_drag_rel*{nf}/2", "Nm", w["T_drag"])]
    t.block(rows, start=r + 2, title="Single against twin plate, same torque (SPEC §9)")


def _interp(hc, mc):
    return (f"=INDEX(in_F_tab,{mc})+({hc}-INDEX(in_h_tab,{mc}))*(INDEX(in_F_tab,{mc}+1)-INDEX(in_F_tab,{mc}))"
            f"/(INDEX(in_h_tab,{mc}+1)-INDEX(in_h_tab,{mc}))")


def _s112(hc):
    """S11.2 of SPEC v0.4.0 (no leading t)."""
    return f"4*in_E_mod*{hc}/((1-in_nu^2)*out_K_AL*in_D_e^2)*((in_h_0-{hc})*(in_h_0-{hc}/2)*in_t+in_t^3)"


def _spring(wb, ws, R, pairs, c, n):
    sp, rc = R["spring"], R["release"]
    s = c["spring"]
    kk = M.k_al(s["D_e"], s["D_i_s"])
    a = (s["D_e"], s["D_i_s"], s["h_0"], s["t"], s["E_mod"], s["nu"])
    t = Tab(wb, ws, pairs)
    seg = lambda h: f"MIN(MATCH({h},in_h_tab,1),{n - 1})"
    rows = [
        ("d", "delta_AL = D_e/D_i (spec delta)", "=in_D_e/in_D_i_s", "-", kk["delta_AL"]),
        ("K", "K_AL (spec K_1) (S11.2)", "=(1/PI())*(({d}-1)/{d})^2/(({d}+1)/({d}-1)-2/LN({d}))", "-", kk["K_AL"], "out_K_AL"),
        ("ho", "deflection in use, new", "=in_h_op", "mm", sp["h_op"]),
        ("hw", "deflection at the end of the wear travel (SAC holds it)", "=IF(in_sac=1,in_h_op,in_h_op-in_x_wear)", "mm", sp["h_worn"]),
        ("mo", "table segment, new", f"={seg('{ho}')}", "-", None),
        ("mw", "table segment, worn", f"={seg('{hw}')}", "-", None),
        ("Fn", "F_n,new from the table", _interp("{ho}", "{mo}"), "N", sp["F_n_new"], "out_F_new"),
        ("Fo", "F_n at operating lift (hot)", "={Fn}", "N", sp["F_n_op"], "out_F_op"),
        ("Fw", "F_n,worn from the table", _interp("{hw}", "{mw}"), "N", sp["F_n_worn"], "out_F_worn"),
        ("Pa", "S11.2 at h_op on the L06-051 spring (the case gives a table, which governs)", "=" + _s112("{ho}"), "N", M.almen_laszlo(c["h_op"], *a)),
    ]
    r = t.block(rows, title="Diaphragm spring (step 2)")
    r0 = r + 2
    hdr = ["x [mm]", "h [mm]", "segment", "F_n table [N]", "F_release [N]", "F_release + cushion [N]", "F_release - cushion [N]"]
    for j, h in enumerate(hdr, 1):
        ws.cell(row=r0, column=j, value=h)
    style_header(ws, r0, len(hdr))
    for i, q in enumerate(rc):
        rr = r0 + 1 + i
        ws.cell(row=rr, column=1, value=f"=in_x_release*{i}/{len(rc) - 1}")
        ws.cell(row=rr, column=2, value=f"=in_h_op+A{rr}/in_i_lever")
        ws.cell(row=rr, column=3, value="=" + seg(f"B{rr}"))
        ws.cell(row=rr, column=4, value=_interp(f"B{rr}", f"C{rr}"))
        ws.cell(row=rr, column=5, value=f"=D{rr}/in_i_lever")
        ws.cell(row=rr, column=6, value=f"=E{rr}*(1+CAL_S11_cushion)")
        ws.cell(row=rr, column=7, value=f"=E{rr}*(1-CAL_S11_cushion)")
        for col, k in (("A", "x"), ("B", "h"), ("D", "F_n"), ("E", "F_release"), ("F", "F_release_hi"), ("G", "F_release_lo")):
            pairs.append((ws.title, f"{col}{rr}", q[k]))
    rel0, rel1 = r0 + 1, r0 + len(rc)
    scatter(ws, "Release load (S11.2 table, step 2)", "x [mm]", "F_release [N]", 1, [5], rel0, rel1, "I2")
    r1 = rel1 + 3
    ws.cell(row=r1 - 1, column=1, value="L06-051 Fig. 3.26 against S11.2, Table 3.2 spring (SPEC §8)")
    hdr = ["h [mm]", "Fig. 3.26 [N]", "S11.2 [N]", "S11.2/Fig.", "|S11.2/Fig. - 1|"]
    for j, h in enumerate(hdr, 1):
        ws.cell(row=r1, column=j, value=h)
    style_header(ws, r1, len(hdr))
    pts = B.FIG326[1:]
    for i, (h, F) in enumerate(pts):
        rr = r1 + 1 + i
        ws.cell(row=rr, column=1, value=h)
        ws.cell(row=rr, column=2, value=F)
        mark_input(ws.cell(row=rr, column=1))
        mark_input(ws.cell(row=rr, column=2))
        ws.cell(row=rr, column=3, value="=" + _s112(f"A{rr}"))
        ws.cell(row=rr, column=4, value=f"=C{rr}/B{rr}")
        ws.cell(row=rr, column=5, value=f"=ABS(D{rr}-1)")
        pairs.append((ws.title, f"C{rr}", M.almen_laszlo(h, *a)))
        pairs.append((ws.title, f"E{rr}", abs(M.almen_laszlo(h, *a) / F - 1)))
    re_ = r1 + len(pts)
    dev = max(abs(M.almen_laszlo(h, *a) / F - 1) for h, F in pts)
    ws.cell(row=re_ + 1, column=1, value="largest |S11.2/Fig. - 1|")
    ws.cell(row=re_ + 1, column=5, value=f"=MAX(E{r1 + 1}:E{re_})")
    pairs.append((ws.title, f"E{re_ + 1}", dev))
    ws.cell(row=re_ + 2, column=1, value="SPEC §8: within 5 % at every point (1 = yes)")
    ws.cell(row=re_ + 2, column=5, value=f"=IF(E{re_ + 1}<=0.05,1,0)")
    pairs.append((ws.title, f"E{re_ + 2}", int(dev <= 0.05)))
    scatter(ws, "Spring curve: L06-051 Fig. 3.26 and S11.2", "h [mm]", "F [N]", 1, [2, 3], r1 + 1, re_, "I22", ["Fig. 3.26", "S11.2"])
    return rel0, rel1


def _pedal(wb, ws, R, pairs, c, rel0, rel1):
    pd, rc = R["pedal"], R["release"]
    t = Tab(wb, ws, pairs)
    r0 = 14
    n = len(rc)
    rows = [
        ("prod", "i_pedal i_hyd i_fork", "=in_i_pedal*in_i_hyd*in_i_fork", "-", c["i_pedal"] * c["i_hyd"] * c["i_fork"]),
        ("pk", "F_pedal peak (gated at the cold compliance, Fable §200(f))", f"=MAX(C{r0 + 1}:C{r0 + n})", "N", pd["F_pedal_peak"]),
        ("hd", "F_pedal hold, end of travel (warm compliance; no target in §3)", f"=C{r0 + n}", "N", pd["F_pedal_hold"]),
        ("ok", "peak <= F_pedal,target (1 = yes)", "=IF({pk}<=in_F_pedal_target,1,0)", "-", pd["F_pedal_ok"]),
        ("xg", "pedal travel, no compliance", "=in_x_release*{prod}+CAL_S11_free_play", "mm", pd["x_pedal_geom"]),
        ("xc", "pedal travel, cold (30 % loss)", "={xg}/(1-CAL_S11_pedal_compliance_cold)", "mm", pd["x_pedal_cold"]),
        ("xw", "pedal travel, warm (55 % loss)", "={xg}/(1-CAL_S11_pedal_compliance_warm)", "mm", pd["x_pedal_warm"]),
    ]
    t.block(rows, title="Pedal effort (step 3, S11.3)")
    for j, h in enumerate(["x [mm]", "F_release [N]", "F_pedal [N]", "pedal travel, cold [mm]", "pedal travel, warm [mm]"], 1):
        ws.cell(row=r0, column=j, value=h)
    style_header(ws, r0, 5)
    pr = t.ref["prod"]
    for i, q in enumerate(rc):
        rr, sr = r0 + 1 + i, rel0 + i
        ws.cell(row=rr, column=1, value=f"=Spring_Release!A{sr}")
        ws.cell(row=rr, column=2, value=f"=Spring_Release!E{sr}")
        ws.cell(row=rr, column=3, value=f"=B{rr}/({pr}*in_eta_rel)-CAL_S11_F_assist")
        ws.cell(row=rr, column=4, value=f"=(A{rr}*{pr}+CAL_S11_free_play)/(1-CAL_S11_pedal_compliance_cold)")
        ws.cell(row=rr, column=5, value=f"=(A{rr}*{pr}+CAL_S11_free_play)/(1-CAL_S11_pedal_compliance_warm)")
        pairs.append((ws.title, f"C{rr}", pd["F_pedal"][i]))
    scatter(ws, "Pedal force over release travel", "x [mm]", "F_pedal [N]", 1, [3], r0 + 1, r0 + n, "G2")


def _launch(wb, ws, R, pairs, c):
    L = R["launch"]
    cases = [("level", "B", "F", "in_m_kerb", "in_a_level", "0", "in_n_launch"), ("hill", "C", "G", "in_m_gvw", "in_a_hill", "in_grade_pct", "in_n_hill"),
             ("abuse", "D", "H", "in_m_kerb", "in_a_level", "0", "in_n_max")]
    for j, h in enumerate(("Launch case (step 4, S11.4)", "Level", "Hill start", "Abuse (n_max)", "Unit", "Module: level", "Module: hill", "Module: abuse"), 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, 8)
    labels = [("m", "vehicle mass", "kg"), ("a", "target acceleration", "m/s2"), ("g", "grade", "%"), ("n", "engine speed held", "rpm"), ("we", "omega_e", "rad/s"),
              ("Fr", "F_road = m g (sin theta + f cos theta)", "N"), ("TL", "T_load,ref", "Nm"), ("Ta", "m delta a r_dyn/(i_1 i_fd eta_dl)", "Nm"),
              ("Tc", "T_c,launch", "Nm"), ("J", "J_veh,ref = m delta r_dyn^2/((i_1 i_fd)^2 eta_dl)", "kg m2"), ("t0", "t_0: torque passes the load", "s"),
              ("wr", "omega_cl at the end of the ramp", "rad/s"), ("tc", "t_slip, closed form", "s"), ("Ec", "E, closed form (ramp, by integration)", "J"),
              ("En", "E_launch, 0.01 s trace (S11.4)", "J"), ("ts", "t_slip, trace", "s"), ("dTa", "adiabatic plate rise CAL_S11_energy_split E/(m_pf c_p)", "K"),
              ("Tp", "peak bulk plate temperature (trace)", "degC"), ("dT", "dT_plate, bulk peak over start", "K"), ("ok", "T_surface <= CAL_S11_T_limit (1 = yes)", "-"),
              ("fd", "T_surface above CAL_S11_T_fade (1 = yes)", "-"), ("cap", "T_c,launch <= T_c,worn (1 = yes)", "-"), ("cov", "trace covers lock-up (1 = yes)", "-"),
              ("q", "q = E/(n_f A_f t_slip) (S12.4)", "W/m2"), ("dTf", "dT_flash = 2 q sqrt(t_slip/(pi k rho c_p)) (S12.4, Fable §200(e))", "K"),
              ("Ts", "T_surface = T_bulk,peak + dT_flash", "degC")]
    row = {k: i for i, (k, _, _) in enumerate(labels, 2)}
    for k, lab, unit in labels:
        ws.cell(row=row[k], column=1, value=lab)
        ws.cell(row=row[k], column=5, value=unit)
    TR0 = 50     # trace header row
    blocks = {"level": 1, "hill": 13, "abuse": 19}
    T_lim = 'IF(in_facing="organic",CAL_S11_T_limit_organic,CAL_S11_T_limit_sintered)'
    ends = {}
    for name, col, mcol, m, a, g, n in cases:
        q = L[name]
        f = lambda k: f"{col}{row[k]}"
        c0 = blocks[name]
        ct, cT, cw, cP, cQ = (CL(c0 + i) for i in range(5))
        Nrows = len(q["trace"]["t"])
        a0, a1 = TR0 + 1, TR0 + Nrows
        ends[name] = (a0, a1, c0)
        i = "in_i_1*in_i_fd"
        fm = {
            "m": f"={m}", "a": f"={a}", "g": f"={g}", "n": f"={n}", "we": f"={f('n')}*{PI2}",
            "Fr": f"={f('m')}*{M.G}*(SIN(ATAN({f('g')}/100))+in_f_r*COS(ATAN({f('g')}/100)))",
            "TL": f"={f('Fr')}*in_r_dyn/({i}*in_eta_dl)", "Ta": f"={f('m')}*in_delta_rot*{f('a')}*in_r_dyn/({i}*in_eta_dl)", "Tc": f"={f('TL')}+{f('Ta')}",
            "J": f"={f('m')}*in_delta_rot*in_r_dyn^2/(({i})^2*in_eta_dl)", "t0": f"={f('TL')}*CAL_S11_ramp_time/{f('Tc')}",
            "wr": f"=IF(CAL_S11_ramp_time>0,({f('Tc')}/CAL_S11_ramp_time)*(CAL_S11_ramp_time-{f('t0')})^2/(2*{f('J')}),0)",
            "tc": f"=CAL_S11_ramp_time+{f('J')}*({f('we')}-{f('wr')})/({f('Tc')}-{f('TL')})",
            "Ec": (f"=IF(CAL_S11_ramp_time=0,0.5*{f('Tc')}*{f('we')}*{f('tc')},{f('we')}*({f('Tc')}/CAL_S11_ramp_time)*{f('t0')}^2/2+({f('Tc')}/CAL_S11_ramp_time)*({f('we')}*((CAL_S11_ramp_time-{f('t0')})^2/2+{f('t0')}*(CAL_S11_ramp_time-{f('t0')}))"
                   f"-({f('Tc')}/CAL_S11_ramp_time)/(2*{f('J')})*((CAL_S11_ramp_time-{f('t0')})^4/4+{f('t0')}*(CAL_S11_ramp_time-{f('t0')})^3/3))"
                   f"+{f('Tc')}*({f('we')}-{f('wr')})*({f('tc')}-CAL_S11_ramp_time)/2)"),
            "En": f"={DT}*(SUM({cP}{a0}:{cP}{a1})-({cP}{a0}+{cP}{a1})/2)",
            "ts": (f"=(SUMPRODUCT(--({cw}{a0}:{cw}{a1}<{f('we')}))-1)*{DT}+{DT}*({f('we')}-INDEX({cw}{a0}:{cw}{a1},SUMPRODUCT(--({cw}{a0}:{cw}{a1}<{f('we')}))))"
                   f"/(INDEX({cw}{a0}:{cw}{a1},SUMPRODUCT(--({cw}{a0}:{cw}{a1}<{f('we')}))+1)-INDEX({cw}{a0}:{cw}{a1},SUMPRODUCT(--({cw}{a0}:{cw}{a1}<{f('we')}))))"),
            "dTa": f"=CAL_S11_energy_split*{f('En')}/(in_m_pf*in_c_p)", "Tp": f"=MAX({cQ}{a0}:{cQ}{a1})", "dT": f"={f('Tp')}-in_T_amb",
            "ok": f"=IF({f('Ts')}<={T_lim},1,0)", "fd": f"=IF({f('Ts')}>CAL_S11_T_fade,1,0)", "cap": f"=IF({f('Tc')}<=out_T_c_worn,1,0)",
            "cov": f"=IF({cw}{a1}>={f('we')},1,0)", "q": f"={f('En')}/(in_n_f*out_A_f*1E-06*{f('ts')})",
            "dTf": f"=2*{f('q')}*SQRT({f('ts')}/(PI()*CAL_S11_plate_props_k*CAL_S11_plate_props_rho*in_c_p))", "Ts": f"={f('Tp')}+{f('dTf')}"}
        mv = {"m": q["m"], "a": q["a_target"], "g": q["grade_pct"], "n": q["n_launch"], "we": q["omega_e"], "Fr": q["F_road"], "TL": q["T_load"], "Ta": q["T_acc"],
              "Tc": q["T_c_launch"], "J": q["J_ref"], "t0": q["t_0"], "wr": q["omega_r"], "tc": q["t_slip_closed"], "Ec": q["E_closed"], "En": q["E_launch"],
              "ts": q["t_slip"], "dTa": q["dT_adiabatic"], "Tp": q["T_peak"], "dT": q["dT_plate"], "ok": int(q["T_ok"]), "fd": int(q["fade"]), "cap": int(q["capacity_ok"]), "cov": 1,
              "q": q["q_flash"], "dTf": q["dT_flash"], "Ts": q["T_surface"]}
        for k, _, _ in labels:
            ws[f(k)] = fm[k]
            ws[f"{mcol}{row[k]}"] = mv[k]
            pairs.append((ws.title, f(k), mv[k]))
        # trace, live
        for j, h in enumerate((f"{name}: t [s]", "T_c [Nm]", "omega_cl [rad/s]", "P_fric [W]", "T_pl [degC]")):
            ws.cell(row=TR0, column=c0 + j, value=h)
        style_header(ws, TR0, 5, col0=c0)
        tr = q["trace"]
        for k in range(Nrows):
            rr = a0 + k
            ws[f"{ct}{rr}"] = f"={k}*{DT}"
            ws[f"{cT}{rr}"] = f"=${col}${row['Tc']}*IF(CAL_S11_ramp_time>0,MIN(1,{ct}{rr}/CAL_S11_ramp_time),1)"
            if k == 0:
                ws[f"{cw}{rr}"] = "=0"
                ws[f"{cQ}{rr}"] = "=in_T_amb"
            else:
                ws[f"{cw}{rr}"] = f"=MAX(0,{cw}{rr - 1}+{DT}*({cT}{rr - 1}-${col}${row['TL']})/${col}${row['J']})"
                ws[f"{cQ}{rr}"] = (f"={cQ}{rr - 1}+{DT}*(CAL_S11_energy_split*{cP}{rr - 1}-CAL_S11_h_conv*out_A_cool*({cQ}{rr - 1}-in_T_amb))/(in_m_pf*in_c_p)")
            ws[f"{cP}{rr}"] = f"={cT}{rr}*MAX(0,${col}${row['we']}-{cw}{rr})"
            pairs.append((ws.title, f"{cw}{rr}", tr["omega_cl"][k]))
            pairs.append((ws.title, f"{cP}{rr}", tr["P_fric"][k]))
            pairs.append((ws.title, f"{cQ}{rr}", tr["T_pl"][k]))
    # repeated launches: exact superposition of the level trace under the Euler step
    rp = L["repeated"]
    a0, a1, _ = ends["level"]
    Lk = a1 - a0
    r = max(row.values()) + 2
    steps = int(round(c["repeat_window"] / c["n_repeat"] / DT))
    n_rep = c["n_repeat"]
    ws.cell(row=r, column=1, value=f"Repeated launches ({n_rep} in {c['repeat_window']:.0f} s, level pulse)")
    style_header(ws, r, 8)
    ws.cell(row=r + 1, column=1, value="alpha = 1 - dt h A/(m c) per step")
    ws[f"B{r + 1}"] = f"=1-{DT}*CAL_S11_h_conv*out_A_cool/(in_m_pf*in_c_p)"
    ws.cell(row=r + 2, column=1, value="steps per period")
    ws[f"B{r + 2}"] = "=ROUND(in_repeat_window/in_n_repeat/" + str(DT) + ",0)"
    al = f"$B${r + 1}"
    ws.cell(row=r + 3, column=1, value="launch")
    ws.cell(row=r + 4, column=1, value="rise over ambient at the start")
    ws.cell(row=r + 5, column=1, value="peak plate temperature")
    ws.cell(row=r + 6, column=1, value="module value")
    rc0 = 7   # columns G..K hold the per-launch traces
    for j in range(n_rep):
        cc = CL(2 + j)
        pc = CL(rc0 + j)
        ws[f"{cc}{r + 3}"] = j + 1
        if j == 0:
            ws[f"{cc}{r + 4}"] = "=0"
        else:
            p = CL(1 + j)
            ws[f"{cc}{r + 4}"] = f"={al}^$B${r + 2}*{p}{r + 4}+{al}^($B${r + 2}-{Lk})*(E{a1}-in_T_amb)"
        ws[f"{cc}{r + 5}"] = f"=MAX({pc}{a0}:{pc}{a1})"
        ws[f"{cc}{r + 6}"] = rp["peaks"][j]
        pairs.append((ws.title, f"{cc}{r + 5}", rp["peaks"][j]))
        ws.cell(row=TR0, column=rc0 + j, value=f"launch {j + 1}: T_pl [degC]")
        for k in range(Lk + 1):
            ws[f"{pc}{a0 + k}"] = f"=in_T_amb+{al}^{k}*${cc}${r + 4}+(E{a0 + k}-in_T_amb)"
    style_header(ws, TR0, n_rep, col0=rc0)
    ws.cell(row=r + 7, column=1, value="T_peak, repeated")
    ws[f"B{r + 7}"] = f"=MAX(B{r + 5}:{CL(1 + n_rep)}{r + 5})"
    ws[f"F{r + 7}"] = rp["T_peak"]
    pairs.append((ws.title, f"B{r + 7}", rp["T_peak"]))
    ws.cell(row=r + 8, column=1, value="T_surface, repeated = T_peak + level dT_flash")
    ws[f"B{r + 8}"] = f"=B{r + 7}+B{row['dTf']}"
    pairs.append((ws.title, f"B{r + 8}", rp["T_surface"]))
    ws.cell(row=r + 9, column=1, value="T_surface <= CAL_S11_T_limit (1 = yes)")
    ws[f"B{r + 9}"] = f"=IF(B{r + 8}<={T_lim},1,0)"
    pairs.append((ws.title, f"B{r + 9}", int(rp["T_ok"])))
    ws.cell(row=r + 10, column=1, value="T_surface above CAL_S11_T_fade (1 = yes)")
    ws[f"B{r + 10}"] = f"=IF(B{r + 8}>CAL_S11_T_fade,1,0)"
    pairs.append((ws.title, f"B{r + 10}", int(rp["fade"])))
    if r + 11 >= TR0:
        raise ValueError("case table runs into the trace")
    ws.column_dimensions["A"].width = 50
    for col in "BCDFGH":
        ws.column_dimensions[col].width = 14
    ch = ScatterChart()
    ch.title, ch.style, ch.height, ch.width = "Plate temperature (S11.4)", 13, 10, 18
    ch.x_axis.title, ch.y_axis.title = "t [s]", "T_pl [degC]"
    ch.x_axis.delete = ch.y_axis.delete = False
    for name in ("level", "hill", "abuse"):
        b0, b1, c0 = ends[name]
        s = Series(Reference(ws, min_col=c0 + 4, min_row=b0, max_row=b1), Reference(ws, min_col=c0, min_row=b0, max_row=b1), title=name)
        s.marker.symbol = "none"
        ch.series.append(s)
    ws.add_chart(ch, "J2")


def _dmf(wb, ws, R, pairs, c):
    d = R["dmf"]
    t = Tab(wb, ws, pairs)
    z = M.cal("CAL_S11_zeta_DMF")
    rows = [
        ("ord", "engine order (four-stroke, cylinders/2)", "=in_cylinders/2", "-", d["order"]),
        ("fr", "f_res, stage 1 (S11.5)", "=SQRT(in_k_1*(in_J_1+in_J_2)/(in_J_1*in_J_2))/(2*PI())", "Hz", d["f_res"]),
        ("J2g", "J_2 in gear = J_2 + driveline", "=in_J_2+in_J_driveline", "kg m2", d["J_2_in_gear"]),
        ("fr2", "f_res,2: k_2 and the in-gear J_2, INFO (to S21)", "=SQRT(in_k_2*(in_J_1+{J2g})/(in_J_1*{J2g}))/(2*PI())", "Hz", d["f_res_2"]),
        ("frg", "f_res with k_eff and the in-gear J_2, INFO", "=SQRT({ke}*(in_J_1+{J2g})/(in_J_1*{J2g}))/(2*PI())", "Hz", d["f_res_eff"]),
        ("fe", "f_exc = (n_idle/60) x order", "=in_n_idle/60*{ord}", "Hz", d["f_exc"]),
        ("fl", "limit f_exc/sqrt 2", "={fe}/SQRT(2)", "Hz", d["f_limit"]),
        ("mg", "order margin f_exc/f_res", "={fe}/{fr}", "-", d["margin"]),
        ("ok", "placement f_res <= limit (1 = yes)", "=IF({fr}<={fl},1,0)", "-", d["placement_ok"]),
        ("kx", "k_1 limit from the placement rule", "=(2*PI()*{fl})^2*in_J_1*in_J_2/(in_J_1+in_J_2)", "Nm/rad", d["k_1_max"]),
        ("T1", "torque at the end of stage 1", "=in_k_1*RADIANS(in_theta_1)", "Nm", c["k_1"] * M.math.radians(c["theta_1"])),
        ("Te", "T_end = k_1 theta_1 + k_2 theta_2", "={T1}+in_k_2*RADIANS(in_theta_2)", "Nm", d["T_end"]),
        ("Tq", "required: 1.3 T_e,max with limiter, else T_e,max x impact factor (§178(b))", f"=IF(in_limiter=1,{M.HELD['T_end_limiter']},in_impact_factor)*in_T_e_max", "Nm", d["T_end_req"]),
        ("es", "T_end >= required (1 = yes)", "=IF({Te}>={Tq},1,0)", "-", d["end_stop_ok"]),
        ("th2", "stage 2 travel needed", "=DEGREES(({Tq}-{T1})/in_k_2)", "deg", d["theta_2_req"]),
        ("ke", "k_eff: rate of the stage holding T_e,max (k_1 if T_e,max <= k_1 theta_1, else k_2); a lower bound in drive (L06-082 p. 15)",
         "=IF(in_T_e_max<={T1},in_k_1,in_k_2)", "Nm/rad", d["k_eff"]),
        ("nr", "engine speed at the resonance crossing", "=60*{fr}/{ord}", "rpm", d["n_res"]),
        ("nl", "amplification window, lower edge (start and stop run from 0 rpm)", "=0", "rpm", d["n_window_lo"]),
        ("nh", "amplification window, upper edge sqrt2 n_res (T_r = 1 for every zeta)", "={nr}*SQRT(2)", "rpm", d["n_window_hi"]),
        ("wb", "window below idle, sqrt2 n_res <= n_idle (1 = yes)", "=IF({nh}<=in_n_idle,1,0)", "-", d["window_below_idle"]),
        ("Tr", "resonance amplification T_r at r_f = 1", "=SQRT(1+(2*CAL_S11_zeta_DMF)^2)/(2*CAL_S11_zeta_DMF)", "-", d["T_r_res"]),
        ("rf", "r_f at idle", "={fe}/{fr}", "-", d["f_exc"] / d["f_res"]),
        ("Ti", "T_r at idle (S11.5)", "=SQRT((1+(2*CAL_S11_zeta_DMF*{rf})^2)/((1-{rf}^2)^2+(2*CAL_S11_zeta_DMF*{rf})^2))", "-", d["T_r_idle"]),
        ("Tu", "T_r at idle, undamped", "=1/ABS(1-{rf}^2)", "-", d["T_r_idle_undamped"]),
    ]
    r = t.block(rows, title="Dual-mass flywheel (step 7)")
    rows = [("s1", "k_1", "=in_k_1", "Nm/rad", d["to_S21"]["k_1"]), ("s2", "k_2", "=in_k_2", "Nm/rad", d["to_S21"]["k_2"]),
            ("s3", "J_1", "=in_J_1", "kg m2", d["to_S21"]["J_1"]), ("s4", "J_2", "=in_J_2", "kg m2", d["to_S21"]["J_2"]),
            ("s5", "f_res,2", "={fr2}", "Hz", d["to_S21"]["f_res_2"])]
    r = t.block(rows, start=r + 2, title="Hand-off to S21 (round 10 §200(h); S21 screens drive-away surging)")
    for i, note in enumerate(d["notes"]):
        ws.cell(row=r + i, column=1, value=note)
    r += len(d["notes"])
    r0 = r + 2
    for j, h in enumerate(["n [rpm]", "f [Hz]", "r_f", "T_r undamped", "T_r (zeta)"], 1):
        ws.cell(row=r0, column=j, value=h)
    style_header(ws, r0, 5)
    fr = t.ref["fr"]
    ns = list(range(300, 3001, 100)) + list(range(3250, 6001, 250))
    for i, n in enumerate(ns):
        rr = r0 + 1 + i
        ws.cell(row=rr, column=1, value=n)
        mark_input(ws.cell(row=rr, column=1))
        ws.cell(row=rr, column=2, value=f"=A{rr}/60*{t.ref['ord']}")
        ws.cell(row=rr, column=3, value=f"=B{rr}/${fr[0]}${fr[1:]}")
        ws.cell(row=rr, column=4, value=f"=1/ABS(1-C{rr}^2)")
        ws.cell(row=rr, column=5, value=f"=SQRT((1+(2*CAL_S11_zeta_DMF*C{rr})^2)/((1-C{rr}^2)^2+(2*CAL_S11_zeta_DMF*C{rr})^2))")
        f = n / 60.0 * d["order"]
        pairs.append((ws.title, f"D{rr}", M.transmissibility(f, d["f_res"], 0.0)))
        pairs.append((ws.title, f"E{rr}", M.transmissibility(f, d["f_res"], z)))
    scatter(ws, "Transmissibility (S11.5)", "n [rpm]", "T_r", 1, [5], r0 + 1, r0 + len(ns), "G2")


def _amt(wb, ws, R, pairs, c, rel0, rel1):
    a, rc = R["amt"], R["release"]
    t = Tab(wb, ws, pairs)
    n = len(rc)
    r0 = 9
    rows = [
        ("F", "F_act = peak F_release(x), with cushion", f"=MAX(Spring_Release!F{rel0}:F{rel1})", "N", a["F_act"]),
        ("x", "actuator travel", "=in_x_release", "mm", a["x_act"]),
        ("v", "release speed = travel/t_release", "={x}/in_t_release", "mm/s", a["v_act"]),
        ("P", "actuator power F_act x speed", "={F}*{v}/1000", "W", a["P_act"]),
        ("W", "release work", f"=SUMPRODUCT((B{r0 + 1}:B{r0 + n - 1}+B{r0 + 2}:B{r0 + n})/2,A{r0 + 2}:A{r0 + n}-A{r0 + 1}:A{r0 + n - 1})/1000", "J", a["W_act"]),
    ]
    t.block(rows, title="AMT actuator (step 8)")
    for j, h in enumerate(["x [mm]", "F_release [N]", "T_c(x) [Nm]", "power at release speed [W]"], 1):
        ws.cell(row=r0, column=j, value=h)
    style_header(ws, r0, 4)
    for i, q in enumerate(rc):
        rr = r0 + 1 + i
        ws.cell(row=rr, column=1, value=f"=Spring_Release!A{rel0 + i}")
        ws.cell(row=rr, column=2, value=f"=Spring_Release!E{rel0 + i}")
        ws.cell(row=rr, column=3, value=f"=out_T_c_new*MAX(0,1-A{rr}/CAL_S11_engage_travel)")
        ws.cell(row=rr, column=4, value=f"=B{rr}*{t.ref['v']}/1000")
        pairs.append((ws.title, f"C{rr}", a["T_c_x"][i]))
        pairs.append((ws.title, f"D{rr}", q["F_release"] * a["v_act"] / 1000.0))
    scatter(ws, "Clutch characteristic T_c(x)", "x [mm]", "T_c [Nm]", 1, [3], r0 + 1, r0 + n, "F2")


def _benchmark(wb, ws, pairs):
    t = Tab(wb, ws, pairs)
    b, p = B.BOOK_HILL, B.BOOK_HILL["printed"]
    l9, l6, d8 = B.L09073, B.L06012, B.DMF8
    q = M.launch_torques(b["m"], b["delta_rot"], b["a"], b["r_dyn"], b["i_1"], b["i_fd"], b["eta_dl"], b["grade_pct"], b["f_r"])
    n = M.launch_energy(q["T_c_launch"], q["T_load"], q["J_ref"], b["n"], 0.0)
    r9 = M.mean_radius(l9["D_o"], 2 * l9["r_i"])
    rp = M.mean_radius(2 * l6["R_o"], 2 * l6["R_i"], "pressure")
    d = M.dmf(d8["J_1"], d8["J_2"], d8["k"], 1000.0, 10.0, 10.0, d8["n_idle"], 4, 300.0)
    ii = f"({b['i_1']}*{b['i_fd']})"
    vals = [("m", "Book ch10 hill start: m", b["m"], "kg"), ("dl", "delta_rot", b["delta_rot"], "-"), ("a", "a_target", b["a"], "m/s2"), ("gr", "grade", b["grade_pct"], "%"),
            ("n", "n_launch", b["n"], "rpm"), ("r", "r_dyn", b["r_dyn"], "m"), ("eta", "eta_dl", b["eta_dl"], "-"), ("f", "f_r", b["f_r"], "-")]
    rows = [(k, lab, f"={v}", u) for k, lab, v, u in vals] + [
        ("we", "omega_e", f"={{n}}*{PI2}", "rad/s", b["n"] * M.RPM),
        ("TL", "T_load (printed 174.8)", f"={{m}}*{M.G}*(SIN(ATAN({{gr}}/100))+{{f}}*COS(ATAN({{gr}}/100)))*{{r}}/({ii}*{{eta}})", "Nm", q["T_load"]),
        ("Ta", "acceleration torque (printed 47.6)", f"={{m}}*{{dl}}*{{a}}*{{r}}/({ii}*{{eta}})", "Nm", q["T_acc"]),
        ("Tc", "T_c,launch (printed 222.4)", "={TL}+{Ta}", "Nm", q["T_c_launch"]),
        ("J", "J_veh,ref (printed 3.26)", f"={{m}}*{{dl}}*{{r}}^2/({ii}^2*{{eta}})", "kg m2", q["J_ref"]),
        ("ts", "t_slip closed form (printed 14.3)", "={J}*{we}/({Tc}-{TL})", "s", q["J_ref"] * b["n"] * M.RPM / (q["T_c_launch"] - q["T_load"])),
        ("E", "E = 1/2 T_c omega_e t_slip (printed 334 kJ)", "=0.5*{Tc}*{we}*{ts}", "J", 0.5 * q["T_c_launch"] * b["n"] * M.RPM * q["J_ref"] * b["n"] * M.RPM / (q["T_c_launch"] - q["T_load"])),
        ("En", "E, module integration at 0.01 s", f"={n['E']!r}", "J", n["E"]),
        ("dv", "integration against closed form (SPEC §7: within 1 %)", "={En}/{E}-1", "-", None),
        ("pass", "SPEC §7 check passes (1 = yes)", "=IF(ABS({dv})<=0.01,1,0)", "-", 1),
        ("d", "L06-012: delta_AL", f"={l6['delta']}", "-", l6["delta"]),
        ("K", "K_AL (printed 0.3133, §163(e))", "=(1/PI())*(({d}-1)/{d})^2/(({d}+1)/({d}-1)-2/LN({d}))", "-", M.k_al(l6["delta"], 1.0)["K_AL"]),
        ("rp", "L06-012: uniform-pressure r_m (printed 114.7407)", f"=(2*{l6['R_o']}^3-2*{l6['R_i']}^3)*4/(3*(4*{l6['R_o']}^2-4*{l6['R_i']}^2))", "mm", rp),
        ("W", "clamp load for 320 Nm at mu 0.27 (printed 526)", f"={l6['T']}*1000/({l6['n_f']}*{l6['mu']}*{{rp}})/9.81", "kg", l6["T"] * 1000.0 / (l6["n_f"] * l6["mu"] * rp) / 9.81),
        ("r9", "L09-073 ex. 1: r_m, uniform wear at r_i 87.08", f"=({l9['D_o']}+2*{l9['r_i']})/4", "mm", r9),
        ("T9", "T_c at the printed F_a (printed 550)", f"={l9['n_f']}*{l9['mu']}*{l9['F_a']}*{{r9}}/1000", "Nm", M.torque(l9["n_f"], l9["mu"], l9["F_a"], r9)),
        ("fr", "SPEC §8: f_res (printed 19.5)", f"=SQRT({d8['k']}*({d8['J_1']}+{d8['J_2']})/({d8['J_1']}*{d8['J_2']}))/(2*PI())", "Hz", d["f_res"]),
        ("fl", "placement limit (printed 16.5)", f"={d8['n_idle']}/60*2/SQRT(2)", "Hz", d["f_limit"]),
        ("fails", "placement fails, as §8 asserts (1 = yes)", "=IF({fr}>{fl},1,0)", "-", 1),
        ("kx", "k_1 limit (printed 358)", f"=(2*PI()*{{fl}})^2*{d8['J_1']}*{d8['J_2']}/({d8['J_1']}+{d8['J_2']})", "Nm/rad", d["k_1_max"]),
    ]
    r = t.block(rows, title="Runnable checks, live")
    notes = ["NOT_RUN: B1, B2 S_T,new and DMF (no clutch diameter in the packs); B1/B2 hill start (no plate mass or facing area, §97(a)); L06-085 (no worked numbers, §123(d)).",
             "L06-051 Fig. 3.26 against S11.2 (SPEC v0.4.0, no leading t): Spring_Release tab, 15 points, tolerance 5 % (§8)."]
    for i, s in enumerate(notes):
        ws.cell(row=r + 1 + i, column=1, value=s)


def _bench_text():
    try:
        d = json.load(open(RESULTS, encoding="utf8"))
    except OSError:
        return "not yet run"
    return "; ".join(f"{r['application'][:60]}: {r['status']}" for r in d["runs"])


def build(path=XLSX):
    c = B.REF
    R = M.run(c)
    pairs = []
    wb = Workbook()
    wsc = wb.active
    wsc.title = "Cover"
    tabs = {t: wb.create_sheet(t) for t in TABS[1:]}
    _cals(wb, tabs["Calibrations"])
    n = _inputs(wb, tabs["Inputs"], c)
    _capacity(wb, tabs["Capacity"], R, pairs, c)
    rel0, rel1 = _spring(wb, tabs["Spring_Release"], R, pairs, c, n)
    _pedal(wb, tabs["Pedal"], R, pairs, c, rel0, rel1)
    _launch(wb, tabs["Launch_Thermal"], R, pairs, c)
    _dmf(wb, tabs["DMF"], R, pairs, c)
    _amt(wb, tabs["AMT"], R, pairs, c, rel0, rel1)
    _benchmark(wb, tabs["Benchmark"], pairs)
    write_cover(wsc, code="S11", title="Dry clutch and dual-mass flywheel", version=M.VERSION,
                purpose="Sizes the dry friction clutch (capacity with wear and fade margins, facing pressure, diaphragm spring and release load, pedal effort), "
                        "evaluates launch slip energy and plate temperature, and checks dual-mass flywheel placement, end stop and isolation; AMT actuator from the same curve.",
                inputs="Engine and vehicle (S01, pack B1), clutch and spring (user; stand-ins here, see CHANGES.md), launch profile (S01/S02), DMF (SPEC §8 case). "
                       "The reference case is not a design of any vehicle's clutch.",
                benchmark=_bench_text(), open_cals=[x.name for x in M.CALIBRATIONS.values()], equations=["S11.1", "S11.2", "S11.3", "S11.4", "S11.5"],
                module="s11_dry_clutch_dmf.py", spec=f"SPEC.md v{M.SPEC_VERSION} + RULINGS round 7 §163, §178, §159, §166 (BACKLOG 201)")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path, pairs


if __name__ == "__main__":
    print(build()[0])
