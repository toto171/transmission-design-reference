"""S14 workbook writer: S14_planetary-synthesis.xlsx from the module, live formulas.
Tabs, compared as a set with the SPEC 'Workbook:' line: Cover, Architecture (elements, gear table, step-4 modes of the hybrid
templates), ToothCounts (i_0, eta_0 per set), Gears (per gear: A omega = b and B T = c solved in cells with MINVERSE/MMULT, lossless
and with the standing-ratio relation, ratio and efficiency), Speeds (shaft speeds; step 9 and step 10 blocks), Torques, MeshLoads
(S14.4 per gear and set; the Lenco CS2 hand case), Planets (conditions and bearing loads per planet), Synthesis (8HP search, a
search result), Benchmark (live rows, then the module record), Calibrations. Everything is a live formula except inputs, enumeration
and search results, and the module record on Benchmark. Lever diagrams of the workbook case go to levers/ only when the workbook
is written to its own path, so a test export leaves levers/ alone."""
from __future__ import annotations

import json
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.utils import get_column_letter as CL

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s14_planetary as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import define_name, mark_input, mark_calibrate, run_id, style_header, write_cover  # noqa: E402

OUT = os.path.join(HERE, "S14_planetary-synthesis.xlsx")
ORDER = ["Cover", "Architecture", "ToothCounts", "Gears", "Speeds", "Torques", "MeshLoads", "Planets", "Synthesis", "Benchmark", "Calibrations"]
HA_STAR = 1.0


def sheet_tooth(wb, arch, eta_ext, eta_int, eta_pp=None):
    ws = wb.create_sheet("ToothCounts")
    ws["A1"] = "Sets: tooth counts, signed basic ratio i_0 (S14.1; ruling §100(c)) and basic efficiency eta_0 (S14.5). Stepped: z_a meshes the sun, z_b the ring (round 7 §161(a))"
    hdr = ["set", "kind", "z_s", "z_r", "z_p / z_p1 / z_a", "z_p2 / z_b", "n_p", "i_0 given", "i_0", "eta_0", "sun", "ring", "carrier",
           "m_n [mm]", "beta [deg]", "m_p [kg]", "m_p2 [kg]", "pp_side (+1: planet 2 displaced from the sun-planet-1 line counter-clockwise seen from the input end; -1 mirror; Fable-3 §267)"]
    for j, h in enumerate(hdr, 1):
        ws.cell(row=3, column=j, value=h)
    style_header(ws, 3, len(hdr))
    for j, h in ((23, "alpha_n [deg]"), (24, "alpha_wt sun-planet [deg]"), (25, "alpha_wt planet-planet [deg]"), (26, "alpha_wt planet-ring [deg]")):
        ws.cell(row=3, column=j, value=h)
    style_header(ws, 3, 4, col0=23)
    ws["T3"] = "eta external"; mark_calibrate(ws.cell(row=3, column=21, value=eta_ext)); define_name(wb, "eta_ext", "ToothCounts", "$U$3")
    ws["T4"] = "eta internal"; mark_calibrate(ws.cell(row=4, column=21, value=eta_int)); define_name(wb, "eta_int", "ToothCounts", "$U$4")
    ws["T5"] = "eta planet-planet"; mark_calibrate(ws.cell(row=5, column=21, value=eta_ext if eta_pp is None else eta_pp))
    define_name(wb, "eta_pp", "ToothCounts", "$U$5")
    for i, st in enumerate(arch.sets, start=4):
        z3 = st.z_p if st.kind == "single" else (st.z_p1 if st.kind == "double" else st.z_a)
        z4 = None if st.kind == "single" else (st.z_p2 if st.kind == "double" else st.z_b)
        vals = [st.name, st.kind, st.z_s, st.z_r, z3, z4, st.n_p, st.i0_given]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i, column=j, value=v)
            if j >= 3:
                mark_input(c)
        frm = {"single": f"-D{i}/C{i}", "double": f"D{i}/C{i}", "stepped": f"-(D{i}*E{i})/(C{i}*F{i})"}[st.kind]
        ws.cell(row=i, column=9, value=f"=IF(ISNUMBER(H{i}),H{i},{frm})")
        ws.cell(row=i, column=10, value="=eta_ext*eta_pp*eta_int" if st.kind == "double" else "=eta_ext*eta_int")   # §137(e)
        for j, v in enumerate((st.s, st.r, st.c), 11):
            ws.cell(row=i, column=j, value=v)
        for j, v in enumerate((st.m_n, st.beta, st.m_planet_kg, st.m_planet2_kg if st.m_planet2_kg is not None else st.m_planet_kg, st.pp_side), 14):
            mark_input(ws.cell(row=i, column=j, value=v))
        define_name(wb, f"i0_{st.name}", "ToothCounts", f"$I${i}")
        define_name(wb, f"e0_{st.name}", "ToothCounts", f"$J${i}")
        # alpha_wt per mesh (SPEC v0.5.0 §3, Fable-2 §236(a)): given (S03 or user) or, at standard centres, alpha_t from alpha_n (S03 step 3)
        mark_input(ws.cell(row=i, column=23, value=st.alpha_n))
        for j, m in ((24, "sp"), (25, "pp"), (26, "pr")):
            v = {"sp": st.alpha_wt_sp, "pp": st.alpha_wt_pp, "pr": st.alpha_wt_pr}[m]
            if v is not None:
                mark_input(ws.cell(row=i, column=j, value=v))
            else:
                ws.cell(row=i, column=j, value=f"=DEGREES(ATAN(TAN(RADIANS(W{i}))/COS(RADIANS(O{i}))))")
        for nm, col in (("zs", "C"), ("zr", "D"), ("z3", "E"), ("z4", "F"), ("np", "G"), ("mn", "N"), ("be", "O"), ("mp", "P"), ("mq", "Q"), ("sd", "R"),
                        ("an", "W"), ("asp", "X"), ("app", "Y"), ("apr", "Z")):
            define_name(wb, f"{nm}_{st.name}", "ToothCounts", f"${col}${i}")


def gear_block(wb, ws, arch, g, ap, r0):
    """One gear: A (N x N) omega = b, B (N x N) T = c lossless and with losses; returns next free row."""
    nodes = arch.nodes()
    N = len(nodes)
    ap = M._applied(arch, ap)
    ws.cell(row=r0, column=1, value=f"gear {g}: applied {''.join(ap)}")
    # kinematics rows
    rows = []
    for st in arch.sets:
        coef = {}
        for n, f in ((st.s, "1"), (st.r, f"-i0_{st.name}"), (st.c, f"-(1-i0_{st.name})")):
            coef.setdefault(n, []).append(f)
        rows.append((coef, 0))
    for gnd in arch.grounded:
        rows.append(({gnd: ["1"]}, 0))
    for a in ap:
        e = arch.elements[a]
        rows.append(({e[1]: ["1"]}, 0) if e[0] == "brake" else ({e[1]: ["1"], e[2]: ["-1"]}, 0))
    rows.append(({arch.input: ["1"]}, 1))
    if len(rows) != N:
        raise ValueError(f"gear {g}: {len(rows)} equations for {N} shafts — not a square system")
    a0 = r0 + 2
    for j, n in enumerate(nodes):
        ws.cell(row=a0 - 1, column=2 + j, value=n)
    ws.cell(row=a0 - 1, column=2 + N, value="b")
    for i, (coef, rhs) in enumerate(rows):
        for j, n in enumerate(nodes):
            ws.cell(row=a0 + i, column=2 + j, value=("=" + "+".join(coef[n])) if n in coef else 0)
        ws.cell(row=a0 + i, column=2 + N, value=rhs)
    Arng = f"$B${a0}:${CL(1 + N)}${a0 + N - 1}"
    brng = f"${CL(2 + N)}${a0}:${CL(2 + N)}${a0 + N - 1}"
    w0 = a0 + N + 1
    ws.cell(row=w0 - 1, column=1, value="omega (input = 1)")
    for j, n in enumerate(nodes):
        ws.cell(row=w0 - 1, column=2 + j, value=n)
        ws.cell(row=w0, column=2 + j, value=f"=INDEX(MMULT(MINVERSE({Arng}),{brng}),{j + 1},1)")
        define_name(wb, f"g{g}_w_{n}", ws.title, f"${CL(2 + j)}${w0}")
    W = lambda n: f"g{g}_w_{n}"
    ws.cell(row=w0, column=2 + N + 1, value="ratio")
    ws.cell(row=w0, column=2 + N + 2, value=f"=1/{W(arch.output)}")
    define_name(wb, f"g{g}_ratio", ws.title, f"${CL(2 + N + 2)}${w0}")
    # statics
    react = [("ground", x) for x in arch.grounded] + [("el", a) for a in ap]
    nS = len(arch.sets)
    unk = [f"T_s {s.name}" for s in arch.sets] + [f"R {x}" for _, x in react] + ["T_load"]
    for tag, lossy, start in (("lossless", False, w0 + 2), ("losses", True, w0 + 2 + N + 4)):
        ws.cell(row=start, column=1, value=f"statics {tag}: unknowns " + ", ".join(unk))
        b0 = start + 1
        if lossy:
            for k, st in enumerate(arch.sets):
                d = f"({W(st.s)}-{W(st.c)})"
                ws.cell(row=start, column=2 + N + 4 + k, value=f"=IF(ABS({d})<1E-12,0,SIGN(g{g}_Ts0_{st.name}*{d}))")
                define_name(wb, f"g{g}_w_{st.name}_exp", ws.title, f"${CL(2 + N + 4 + k)}${start}")
        for i, n in enumerate(nodes):
            for k, st in enumerate(arch.sets):
                kr = f"(-i0_{st.name}*e0_{st.name}^g{g}_w_{st.name}_exp)" if lossy else f"(-i0_{st.name})"
                terms = []
                if st.s == n:
                    terms.append("-1")
                if st.r == n:
                    terms.append(f"-{kr}")
                if st.c == n:
                    terms.append(f"+(1+{kr})")
                ws.cell(row=b0 + i, column=2 + k, value=("=" + "".join(terms)) if terms else 0)
            for j, (t, x) in enumerate(react):
                v = 0
                if t == "ground" and x == n:
                    v = 1
                elif t == "el":
                    e = arch.elements[x]
                    if e[1] == n:
                        v = 1
                    elif e[0] == "clutch" and e[2] == n:
                        v = -1
                ws.cell(row=b0 + i, column=2 + nS + j, value=v)
            ws.cell(row=b0 + i, column=2 + nS + len(react), value=1 if n == arch.output else 0)
            ws.cell(row=b0 + i, column=2 + N, value=("=-T_in" if n == arch.input else 0))
        Brng = f"$B${b0}:${CL(1 + N)}${b0 + N - 1}"
        crng = f"${CL(2 + N)}${b0}:${CL(2 + N)}${b0 + N - 1}"
        xr = b0 + N
        for j, u in enumerate(unk):
            ws.cell(row=xr, column=2 + j, value=f"=INDEX(MMULT(MINVERSE({Brng}),{crng}),{j + 1},1)")
            ws.cell(row=xr + 1, column=2 + j, value=u)
        if not lossy:
            for k, st in enumerate(arch.sets):
                define_name(wb, f"g{g}_Ts0_{st.name}", ws.title, f"${CL(2 + k)}${xr}")
            ws.cell(row=xr, column=2 + N + 1, value="T_out")
            ws.cell(row=xr, column=2 + N + 2, value=f"=-{CL(1 + len(unk))}{xr}")
            define_name(wb, f"g{g}_tout", ws.title, f"${CL(2 + N + 2)}${xr}")
        else:
            ws.cell(row=xr, column=2 + N + 1, value="eta")
            ws.cell(row=xr, column=2 + N + 2, value=f"=-{CL(1 + len(unk))}{xr}*{W(arch.output)}/(T_in*{W(arch.input)})")
            define_name(wb, f"g{g}_eta", ws.title, f"${CL(2 + N + 2)}${xr}")
    return w0 + 2 + 2 * (N + 4) + 2


def vertical(wb, ws, r0, title, rows, tab=None):
    """Label / value / unit block; rows: (name, label, value or formula, unit). Formula values may use the names; returns next row."""
    ws.cell(row=r0, column=1, value=title)
    style_header(ws, r0, 3)
    for i, (nm, label, val, unit) in enumerate(rows, start=r0 + 1):
        ws.cell(row=i, column=1, value=label)
        c = ws.cell(row=i, column=2, value=val)
        if not (isinstance(val, str) and val.startswith("=")):
            mark_input(c)
        ws.cell(row=i, column=3, value=unit)
        define_name(wb, nm, tab or ws.title, f"$B${i}")
    return r0 + 1 + len(rows)


def sheet_mesh(wb, arch, gears, res):
    ws = wb.create_sheet("MeshLoads")
    ws["A1"] = ("S14.4 per gear and set, live from Gears and ToothCounts; F_t by set kind (stepped F_pr = F_sp z_a/z_b, double-star F_sp = F_pp = F_pr, §216(b)); "
                "(F_t, n_relative, cycles per output revolution) per mesh for S04. m_n of the case is illustrative where the source gives none")
    hm = ["gear", "set", "kind", "T_s", "T_r", "T_c", "n_sun_rel_carrier", "n_ring_rel_carrier", "n_planet_rel_carrier", "n_planet2_rel_carrier", "n_carrier",
          "d_s", "K_gamma", "F_t_sp", "F_t_pp", "F_t_pr", "sun_mesh_cycles_per_output_rev", "ring_mesh_cycles_per_output_rev",
          "planet_tooth_cycles_per_output_rev", "planet2_tooth_cycles_per_output_rev"]
    for j, h in enumerate(hm, 1):
        ws.cell(row=2, column=j, value=h)
    style_header(ws, 2, len(hm))
    col = {h: CL(j) for j, h in enumerate(hm, 1)}
    r, ref = 3, {}
    for g in gears:
        if res["gears"][g]["status"] != "ok":
            continue
        for st in arch.sets:
            n = st.name
            ts, W = f"g{g}_Ts0_{n}", (lambda x: f"g{g}_w_{x}")
            dsc = f"({W(st.s)}-{W(st.c)})"
            drc = f"({W(st.r)}-{W(st.c)})"
            wo = f"ABS({W(arch.output)})"
            row = {"gear": g, "set": n, "kind": st.kind, "T_s": f"={ts}", "T_r": f"=-i0_{n}*{ts}", "T_c": f"=-({ts}-i0_{n}*{ts})",
                   "n_sun_rel_carrier": f"={dsc}*n_in", "n_ring_rel_carrier": f"={drc}*n_in",
                   "n_planet_rel_carrier": f"=-(zs_{n}/z3_{n})*{dsc}*n_in", "n_carrier": f"={W(st.c)}*n_in",
                   "sun_mesh_cycles_per_output_rev": f"=ABS({dsc})/{wo}*np_{n}", "ring_mesh_cycles_per_output_rev": f"=ABS({drc})/{wo}*np_{n}",
                   "planet_tooth_cycles_per_output_rev": f"=ABS((zs_{n}/z3_{n})*{dsc})/{wo}"}
            if st.kind == "double":
                row["n_planet2_rel_carrier"] = f"=(zs_{n}/z4_{n})*{dsc}*n_in"
                row["planet2_tooth_cycles_per_output_rev"] = f"=ABS((zs_{n}/z4_{n})*{dsc})/{wo}"
            if st.m_n:
                row["d_s"] = f"=zs_{n}*mn_{n}/COS(RADIANS(be_{n}))"
                row["K_gamma"] = f"=CHOOSE(MIN(MAX(np_{n},3),5)-2,CAL_S14_Kgamma_3,CAL_S14_Kgamma_4,CAL_S14_Kgamma_5)"
                F = f"{col['F_t_sp']}{r}"
                row["F_t_sp"] = f"=2000*ABS({col['T_s']}{r})*{col['K_gamma']}{r}/(np_{n}*{col['d_s']}{r})"
                row["F_t_pr"] = f"={F}*z3_{n}/z4_{n}" if st.kind == "stepped" else f"={F}"
                if st.kind == "double":
                    row["F_t_pp"] = f"={F}"
            for h, v in row.items():
                ws[f"{col[h]}{r}"] = v
            ref[(g, n)] = r
            r += 1
    c = B.CS2_HAND
    r = vertical(wb, ws, r + 2, "S14.4 hand case: Lenco CS2 22/[21, 36]/79, ring in, sun held, z_a = 36 on the sun (B12-S03; ERRATA 2026-11-07; module 2 and 1,000 Nm: review D-S14-3)", [
        ("hc_T", "T_r on the ring", c["T_r"], "Nm"), ("hc_zs", "z_s", c["z_s"], "-"), ("hc_za", "z_a (sun side, second listed)", c["z_a"], "-"), ("hc_zb", "z_b (ring side, first listed)", c["z_b"], "-"),
        ("hc_zr", "z_r", c["z_r"], "-"), ("hc_np", "n_p", c["n_p"], "-"), ("hc_m", "module", c["m_n"], "mm"),
        ("hc_i0", "i_0 = -(z_r z_a)/(z_s z_b)", "=-(hc_zr*hc_za)/(hc_zs*hc_zb)", "-"), ("hc_i", "section reduction i = 1 - 1/i_0", "=1-1/hc_i0", "-"),
        ("hc_Ts", "T_s = T_r/(-i_0) (S14.1)", "=hc_T/(-hc_i0)", "Nm"),
        ("hc_K", "K_gamma", "=CHOOSE(MIN(MAX(hc_np,3),5)-2,CAL_S14_Kgamma_3,CAL_S14_Kgamma_4,CAL_S14_Kgamma_5)", "-"),
        ("hc_Fsp", "F_t,sp = 2000 T_s K_gamma/(n_p z_s m)", "=2000*hc_Ts*hc_K/(hc_np*hc_zs*hc_m)", "N"),
        ("hc_Fpr", "F_pr = F_sp z_a/z_b", "=hc_Fsp*hc_za/hc_zb", "N"), ("hc_Ft", "tangential sum F_sp + F_pr (parallel forces)", "=hc_Fsp+hc_Fpr", "N"),
        ("hc_al", "alpha_wt, both meshes (alpha_n 20 deg, spur, standard centres; S03 step 3)", c["alpha"], "deg"),
        ("hc_Fr", "separating sum F_sp tan alpha - F_pr tan alpha (S14.4)", "=(hc_Fsp-hc_Fpr)*TAN(RADIANS(hc_al))", "N"),
        ("hc_Fb", "planet bearing load |F_t + F_r| (no centrifugal load; Fable-2 §236(a))", "=SQRT(hc_Ft^2+hc_Fr^2)", "N"),
        ("hc_chk", "ring torque back from F_pr: n_p F_pr z_r m/2000 (must equal T_r)", "=hc_np*hc_Fpr*hc_zr*hc_m/2000/hc_K", "Nm")])
    ws.column_dimensions["A"].width = 44
    return ref, col


def sheet_planets(wb, arch, gears, res, mesh_ref, mesh_col):
    ws = wb.create_sheet("Planets")
    ws["A1"] = "Conditions per set (S14.3, step 5(c) margin, step 8 phasing), live from ToothCounts; bearing load per planet (S14.4, vector sum in the carrier frame) below"
    ws["A2"] = "h_a*"; mark_input(ws.cell(row=2, column=2, value=HA_STAR)); define_name(wb, "ha_star", "Planets", "$B$2")
    ws["D2"] = "margin, teeth equivalent (step 5(c))"; mark_input(ws.cell(row=2, column=5, value=M.NEIGHBOUR_MARGIN_TEETH)); define_name(wb, "nb_margin", "Planets", "$E$2")
    h = ["set", "kind", "coaxial diff [teeth]", "triangle closes", "assembly remainder", "neighbour clearance [modules]", "margin ok", "sun in phase", "ring in phase", "hunting",
         "a_1", "a_12", "a_2", "theta [rad]", "e_x", "e_y", "r1", "t1", "r2", "t2", "r1s", "t1s", "r2s", "t2s"]
    for j, x in enumerate(h, 1):
        ws.cell(row=3, column=j, value=x)
    style_header(ws, 3, len(h))
    srow = {}
    r = 4
    for st in arch.sets:
        n = st.name
        zs, zr, z3, z4, npn = f"zs_{n}", f"zr_{n}", f"z3_{n}", f"z4_{n}", f"np_{n}"
        ws[f"A{r}"] = n; ws[f"B{r}"] = st.kind
        if st.kind == "single":
            ws[f"C{r}"] = f"={zr}-{zs}-2*{z3}"
            ws[f"E{r}"] = f"=MOD({zs}+{zr},{npn})"
            ws[f"F{r}"] = f"=({zs}+{z3})*SIN(PI()/{npn})-({z3}+2*ha_star)"
            ws[f"J{r}"] = f"=AND(GCD({zs},{z3})=1,GCD({z3},{zr})=1)"
        elif st.kind == "stepped":
            ws[f"C{r}"] = f"=({zr}-{z4})-({zs}+{z3})"
            ws[f"E{r}"] = f"=MOD({zs}*{z4}+{zr}*{z3},{npn}*GCD({z3},{z4}))"
            ws[f"F{r}"] = f"=({zs}+{z3})*SIN(PI()/{npn})-(MAX({z3},{z4})+2*ha_star)"
        else:
            ws[f"K{r}"] = f"=({zs}+{z3})/2"; ws[f"L{r}"] = f"=({z3}+{z4})/2"; ws[f"M{r}"] = f"=({zr}-{z4})/2"
            ws[f"D{r}"] = f"=AND(ABS(K{r}-M{r})<L{r},L{r}<K{r}+M{r})"
            ws[f"E{r}"] = f"=MOD({zr}-{zs},{npn})"
            ws[f"F{r}"] = f"=MIN(({zs}+{z3})*SIN(PI()/{npn})-({z3}+2*ha_star),({zr}-{z4})*SIN(PI()/{npn})-({z4}+2*ha_star))"
            ws[f"N{r}"] = f"=ACOS((K{r}^2+M{r}^2-L{r}^2)/(2*K{r}*M{r}))"
            ws[f"O{r}"] = f"=(M{r}*COS(N{r})-K{r})/L{r}"
            ws[f"P{r}"] = f"=sd_{n}*M{r}*SIN(N{r})/L{r}"
            ws[f"Q{r}"] = f"=-P{r}"
            ws[f"R{r}"] = f"=O{r}+1"
            gx, gy, ux, uy = f"(O{r}+COS(N{r}))", f"(P{r}+sd_{n}*SIN(N{r}))", f"COS(N{r})", f"(sd_{n}*SIN(N{r}))"
            ws[f"S{r}"] = f"={gy}*{ux}-{gx}*{uy}"
            ws[f"T{r}"] = f"=-({gy}*{uy}+{gx}*{ux})"
            tsp, tpp, tpr = (f"TAN(RADIANS({x}_{n}))" for x in ("asp", "app", "apr"))     # separating parts per unit F (Fable-2 §236(a))
            ws[f"U{r}"] = f"={tsp}-{tpp}*O{r}"
            ws[f"V{r}"] = f"=-{tpp}*P{r}"
            ws[f"W{r}"] = f"={tpp}*(O{r}*{ux}+P{r}*{uy})-{tpr}"
            ws[f"X{r}"] = f"={tpp}*(P{r}*{ux}-O{r}*{uy})"
        ws[f"G{r}"] = f"=F{r}>nb_margin"
        ws[f"H{r}"] = f"=MOD({zs},{npn})=0"
        ws[f"I{r}"] = f"=MOD({zr},{npn})=0"
        srow[n] = r
        r += 1
    r += 1
    hb = ["gear", "set", "planet", "T_s", "n_carrier", "r_c [m]", "m_p [kg]", "F_mesh_tangential", "F_mesh_radial", "F_mesh_sum", "F_centrifugal", "F_bearing",
          "provisional (BACKLOG 252)", "ring-mesh F_t, one contact [N] (shared planet, Fable-3 §266)"]
    for j, x in enumerate(hb, 1):
        ws.cell(row=r, column=j, value=x)
    style_header(ws, r, len(hb))
    r += 1
    first = r
    mc = mesh_col
    shared = {m: grp for grp in getattr(arch, "shared_planets", ()) for m in grp}
    kinds = {st.name: st for st in arch.sets}
    for g in gears:
        if res["gears"][g]["status"] != "ok":
            continue
        rows_g, parts = [], {}
        for st in arch.sets:
            if not st.m_n:
                continue
            n, mr, sr = st.name, mesh_ref[(g, st.name)], srow[st.name]
            T, nc = f"MeshLoads!{mc['T_s']}{mr}", f"MeshLoads!{mc['n_carrier']}{mr}"
            Fs, Fp = f"MeshLoads!{mc['F_t_sp']}{mr}", f"MeshLoads!{mc['F_t_pr']}{mr}"
            sg = f"IF({T}>=0,1,-1)"
            k = f"mn_{n}/COS(RADIANS(be_{n}))/1000"
            if st.kind == "double":
                prov = f"=NOT(ISNUMBER(asp_{n}+app_{n}+apr_{n}))"
                items = [("p1", f"=$K${sr}*{k}", f"=mp_{n}", f"={sg}*{Fs}*$R${sr}+{Fs}*$V${sr}", f"={sg}*{Fs}*$Q${sr}+{Fs}*$U${sr}"),
                         ("p2", f"=$M${sr}*{k}", f"=mq_{n}", f"={sg}*{Fs}*$T${sr}+{Fs}*$X${sr}", f"={sg}*{Fs}*$S${sr}+{Fs}*$W${sr}")]
            else:
                prov = "=FALSE()"
                items = [("p", f"=(zs_{n}+z3_{n})/2*{k}", f"=mp_{n}", f"={sg}*({Fs}+{Fp})",
                          f"={Fs}*TAN(RADIANS(asp_{n}))-{Fp}*TAN(RADIANS(apr_{n}))")]
            for nm, rc, mp, ft, fr in items:
                if (n, nm) in shared:
                    # the set's share of a shared planet (Fable-3 §266): not a row of its own; its ring force signed (sigma +1 for a
                    # single-star or stepped planet, -1 for a double-star planet 2) and tan alpha_wt,pr for the one ring contact
                    t_ring = f"{sg}*{Fp}" if st.kind != "double" else f"-{sg}*MeshLoads!{mc['F_t_pr']}{mr}"
                    a_ring = (f"=(zr_{n}-z3_{n})/2*{k}" if st.kind == "single" else f"=(zr_{n}-z4_{n})/2*{k}" if st.kind == "stepped" else f"=$M${sr}*{k}")
                    parts[(n, nm)] = dict(T=T, nc=nc, mp=mp, ft=ft[1:], fr=fr[1:], t=t_ring, F=f"MeshLoads!{mc['F_t_pr']}{mr}",
                                          tan=f"TAN(RADIANS(apr_{n}))", rc=a_ring)
                    if shared[(n, nm)][0] == (n, nm):
                        rows_g.append(("body", shared[(n, nm)]))
                    continue
                rows_g.append(("row", (g, n, nm, f"={T}", f"={nc}", rc, mp, ft, fr, prov)))
        for kind_, x in rows_g:
            if kind_ == "body":
                ps = [parts[m] for m in x]
                ts = "+".join(f"({q['t']})" for q in ps)
                fr = ("=" + "+".join(f"({q['fr']})" for q in ps) + "+" + "+".join(f"{q['F']}*{q['tan']}" for q in ps)
                      + f"-ABS({ts})*{ps[0]['tan']}")
                vals = (g, x[0][0], "+".join(f"{a}.{b}" for a, b in x), f"={ps[0]['T']}", f"={ps[0]['nc']}", ps[0]["rc"], ps[0]["mp"],
                        "=" + "+".join(f"({q['ft']})" for q in ps), fr)
                prov_, extra = "=FALSE()", f"=ABS({ts})"
            else:
                vals, prov_, extra = x[:9], x[9], None
            for j, v in enumerate((*vals, f"=SQRT(H{r}^2+I{r}^2)", f"=G{r}*(E{r}*2*PI()/60)^2*F{r}", f"=SQRT(H{r}^2+(I{r}+K{r})^2)", prov_, extra), 1):
                if v is not None:
                    ws.cell(row=r, column=j, value=v)
            r += 1
    ws.column_dimensions["A"].width = 12
    return first


def block_steps_9_10(wb, ws, r0):
    """Step 9 and step 10 blocks on Speeds: live closed forms of S14.1 for the THS set (B8) and the series-parallel DHT (L10-071 p. 17)."""
    t, a = B.THS_TEETH, B.ACCORD
    r = vertical(wb, ws, r0, "Step 9: THS power split (B8-S01 30/23/78; carrier engine, sun MG1, ring output; lossless)", [
        ("ps_zs", "z_s", t["sun"], "-"), ("ps_zr", "z_r", t["ring"], "-"), ("ps_ne", "engine speed", 2000.0, "rpm"), ("ps_nr", "ring speed", 1500.0, "rpm"), ("ps_Te", "engine torque", 100.0, "Nm"),
        ("ps_i0", "i_0 = -z_r/z_s", "=-ps_zr/ps_zs", "-"), ("ps_ns", "n_MG1 = i_0 n_r + (1 - i_0) n_e (S14.1)", "=ps_i0*ps_nr+(1-ps_i0)*ps_ne", "rpm"),
        ("ps_Ts", "T_s = T_e/(i_0 - 1)", "=ps_Te/(ps_i0-1)", "Nm"), ("ps_Pel", "P_el = -T_s omega_MG1", "=-ps_Ts*ps_ns*2*PI()/60/1000", "kW"),
        ("ps_mech", "mechanical point n_r/n_e where n_MG1 = 0", "=(1-ps_i0)/(-ps_i0)", "-"), ("ps_rec", "recirculation flag (P_el < 0)", "=ps_Pel<0", "-")])
    return vertical(wb, ws, r + 1, "Step 10: mode change on the series-parallel DHT, engine clutch K closing at the same vehicle speed (teeth L10-071 p. 17 and Fig. 2-15; n_axle 13 rpm per mph at 60 mph; 2,000 rpm before is illustrative)", [
        ("mc_zm", "motor gear", a["z_mot"], "-"), ("mc_zd", "drive gear", a["z_drive"], "-"), ("mc_zv", "driven gear (19 in Fig. 2-15; the text's 39 misprints it)", a["z_driven"], "-"), ("mc_zf", "differential gear", a["z_diff"], "-"),
        ("mc_ze", "clutched engine output", a["z_eng_out"], "-"), ("mc_zi", "engine input gear", a["z_eng_in"], "-"), ("mc_zg", "generator gear", a["z_gen"], "-"),
        ("mc_na", "axle speed (same before and after)", 13.0 * 60.0, "rpm"), ("mc_n0", "engine speed before (K open, series)", 2000.0, "rpm"), ("mc_Te", "engine torque after", 200.0, "Nm"),
        ("mc_im", "motor to axle (printed 8.38)", "=(mc_zd/mc_zm)*(mc_zf/mc_zv)", "-"), ("mc_ie", "engine to axle, K closed (printed about 2.75)", "=(mc_zd/mc_ze)*(mc_zf/mc_zv)", "-"), ("mc_ig", "generator speed-up (printed 1.94)", "=mc_zi/mc_zg", "-"),
        ("mc_nm", "motor speed (no swing)", "=mc_im*mc_na", "rpm"), ("mc_n1", "engine speed after (S14.1 through K)", "=mc_ie*mc_na", "rpm"),
        ("mc_se", "engine swing", "=mc_n1-mc_n0", "rpm"), ("mc_sg", "generator swing (generator turns against the engine)", "=-mc_ig*mc_se", "rpm"),
        ("mc_w0", "dw_0 across K before the change, to S12.8", "=ABS(mc_n1-mc_n0)*2*PI()/60", "rad/s"), ("mc_Tc", "T_c of K after the change, to S12.8", "=mc_Te", "Nm")])


_NEG_ZERO = re.compile(r"(?<![\d.])-(0\.0+)(?!\d)")


def _svg_text(svg):
    """Lever .svg text: a printed -0.000 / -0.0 (a rounding-noise negative zero, platform dependent) is written 0.000 / 0.0, so a
    rerun does not rewrite the tracked files. Numbers and their precision are not changed otherwise."""
    return _NEG_ZERO.sub(lambda m: m.group(1), svg)


def sheet_benchmark(wb, gears, is_6hp):
    ws = wb.create_sheet("Benchmark")
    ws["A1"] = "Live rows: ours is a formula on this workbook, deviation and status follow. The module record below covers enumeration, search and table rows the workbook does not recompute"
    bh = ["benchmark", "check", "ours", "public", "deviation", "tolerance (absolute)", "status", "note"]
    for j, h in enumerate(bh, 1):
        ws.cell(row=3, column=j, value=h)
    style_header(ws, 3, len(bh))
    r = 4

    def row(bm, name, ours, public, tol, note=""):
        nonlocal r
        for j, v in enumerate((bm, name, ours, public, f"=C{r}-D{r}", tol, f'=IF(ABS(E{r})<=F{r},"PASS","FAIL")', note), 1):
            ws.cell(row=r, column=j, value=v)
        r += 1
    if is_6hp:
        for g in gears:
            row("L01-037 Table 4", f"gear {g} ratio", f"=g{g}_ratio", B.L01037_TABLE4[g], 0.0005, "printed to 3 decimals")
            row("L01-037 Table 7", f"gear {g} efficiency", f"=g{g}_eta", B.L01037_TABLE7[g], 1e-4, "eta_w 0.97, eta_n 0.99")
    for k, x in enumerate(B.b12()["planetary_set_options_CS2"]["value"]):
        if x["layout"].startswith("single"):
            f = f"=1+{x['sun']}/{x['ring']}"
        else:
            f = f"=1+({x['sun']}*{x['planets'][0]})/({x['planets'][1]}*{x['ring']})"     # bracket [z_b, z_a]: second listed meshes the sun
        row("B12", f"CS2 {x['stated']} {x['sun']}/{x['planets']}/{x['ring']}", f, x["stated"], 0.006, "stated ratio, spec tolerance 0.006")
    h = B.CS2_HAND
    row("S14.4 hand", "CS2 sun mesh F_t,sp", "=hc_Fsp", h["F_sp"], 0.5, "ERRATA 2026-11-07, printed to 1 N")
    row("S14.4 hand", "CS2 ring mesh F_pr", "=hc_Fpr", h["F_pr"], 0.5, "ERRATA 2026-11-07, printed to 1 N")
    row("S14.4 hand", "CS2 tangential sum", "=hc_Ft", h["F_tan"], 0.5, "ERRATA 2026-11-07 bearing load (tangential-only reading), printed to 1 N")
    row("S14.4 hand", "CS2 bearing load with F_r at 20 deg", "=hc_Fb", h["F_b"], 1.0, "hand: hypot(6,681, (4,219 - 2,461) tan 20 deg); ERRATA inputs printed to 1 N")
    row("B8", "mechanical point n_r/n_e", "=ps_mech", 1.385, 0.0005, "D-S14-2 hand value")
    row("L10-071 p. 17", "motor to axle", "=mc_im", 8.38, 0.005, "printed")
    row("L10-071 p. 17", "engine to axle", "=mc_ie", 2.75, 0.005, "printed 'about 2.75'")
    row("L10-071 p. 17", "generator speed-up", "=mc_ig", 1.94, 0.005, "printed")
    live_end = r - 1
    r += 1
    ws.cell(row=r, column=1, value="Module record (values, from 04_Benchmarks/benchmarks.json): an Imports-style record (SPEC v0.5.0, Fable-2 §236(e)), "
                                    "source sheet S14 (run_benchmark.py), with version, run id (RULINGS round 8, 'Imported results' (c)) and date per row; "
                                    "deviation and status are live formulas on its ours/public values")
    r += 1
    rec_h = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note", "source sheet", "version", "run id", "date"]
    for j, x in enumerate(rec_h, 1):
        ws.cell(row=r, column=j, value=x)
    style_header(ws, r, len(rec_h))
    rows, summ = _benchmark_record()
    for i, rw in enumerate(rows, start=r + 1):
        for j, key in enumerate(rec_h, 1):
            vv = rw.get(key)
            ws.cell(row=i, column=j, value=vv if isinstance(vv, (int, float, str)) or vv is None else json.dumps(vv))
        o, pb = rw.get("ours"), rw.get("public")
        if isinstance(o, (int, float)) and not isinstance(o, bool) and isinstance(pb, (int, float)) and not isinstance(pb, bool) and pb != 0:
            ws.cell(row=i, column=6, value=f"=D{i}/E{i}-1")                    # comparison cells live (Fable-2 §236(e))
            tol = rw.get("tolerance")
            mt = re.match(r"±([0-9.eE+-]+) %$", tol) if isinstance(tol, str) else None
            if mt and rw.get("status") in ("PASS", "FAIL"):
                ws.cell(row=i, column=8, value=f'=IF(ABS(F{i})<={float(mt.group(1)) / 100!r},"PASS","FAIL")')
    return summ, live_end


def export(case=None, path=OUT, eta_ext=0.97, eta_int=0.99, synth=True):
    is_6hp = case is None
    arch, gears, T_in, n_in, label = case or B.workbook_case()
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"
    wc = wb.create_sheet("Calibrations")
    for j, h in enumerate(["Placeholder", "Default", "Unit", "Basis", "Test that fills it"], 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, 5)
    for i, c in enumerate(M.list_calibrations(), start=2):
        wc.cell(row=i, column=1, value=c.name)
        mark_calibrate(wc.cell(row=i, column=2, value=json.dumps(c.default) if isinstance(c.default, dict) else c.default))
        wc.cell(row=i, column=3, value=c.unit); wc.cell(row=i, column=4, value=c.basis); wc.cell(row=i, column=5, value=c.fills_with)
    r = len(M.list_calibrations()) + 4
    wc.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for k, v in M.CALIBRATIONS["CAL_S14_Kgamma"].default.items():
        wc.cell(row=r, column=1, value=f"CAL_S14_Kgamma_{k}"); mark_calibrate(wc.cell(row=r, column=2, value=v))
        define_name(wb, f"CAL_S14_Kgamma_{k}", "Calibrations", f"$B${r}")
        r += 1
    wa = wb.create_sheet("Architecture")
    wa["A1"] = f"{arch.name} — input {arch.input}, output {arch.output}, grounded {', '.join(arch.grounded) or '-'}"
    wa.append([]); wa.append(["element", "type", "shaft a", "shaft b"])
    style_header(wa, 3, 4)
    for e, d in arch.elements.items():
        wa.append([e, d[0], d[1], d[2] if len(d) > 2 else "housing"])
    wa.append([]); wa.append(["gear", "applied (published / derived)"])
    for g, ap in gears.items():
        wa.append([g, "".join(ap)])
    wa.append([])
    wa.append(["Step 4 modes of the hybrid templates (an enumeration result, as Synthesis): 1- and 2-DOF combinations are kept and labelled, L04-050 Tables 2-4"])
    wa.append(["template", "applied", "dof", "mode", "flagged", "also electric with the engine off", "status"])
    style_header(wa, wa.max_row, 7)
    for nm, tmpl in (("THS single-mode (B8)", B.ths()), ("Series-parallel DHT (L10-071)", B.accord()), ("MM-DHT two PGS (L04-050 Table 3)", B.mm_dht_two_pgs())):
        for e in M.enumerate_gears(tmpl):
            wa.append([nm, e["applied"] or "(none)", e["dof"], e["mode"] or "-", "yes" if e["flagged"] else "", "yes" if e["electric_possible"] else "", e["status"]])
    sheet_tooth(wb, arch, eta_ext, eta_int)
    wg = wb.create_sheet("Gears")
    wg["A1"] = (f"Per gear: A omega = b (S14.2 kinematics) and B T = c (statics, lossless and with T_r = -i_0 eta_0^w T_s, "
                f"ruling §100), solved in cells with MINVERSE/MMULT. T_in = {T_in} N m")
    r = 3
    for g, ap in gears.items():
        r = gear_block(wb, wg, arch, g, ap, r)
    nodes = arch.nodes()
    wsp = wb.create_sheet("Speeds")
    wsp["A1"] = f"Shaft speeds at n_in = {n_in} rpm"
    wsp.append(["gear", "ratio", "eta"] + nodes)
    style_header(wsp, 2, 3 + len(nodes))
    define_name(wb, "n_in", "Speeds", "$Z$1"); wsp["Y1"] = "n_in"; mark_input(wsp.cell(row=1, column=26, value=n_in))
    define_name(wb, "T_in", "Speeds", "$Z$2"); wsp["Y2"] = "T_in"; mark_input(wsp.cell(row=2, column=26, value=T_in))
    for i, g in enumerate(gears, start=3):
        wsp.cell(row=i, column=1, value=g)
        wsp.cell(row=i, column=2, value=f"=g{g}_ratio"); wsp.cell(row=i, column=3, value=f"=g{g}_eta")
        for j, nn in enumerate(nodes):
            wsp.cell(row=i, column=4 + j, value=f"=g{g}_w_{nn}*n_in")
    block_steps_9_10(wb, wsp, 3 + len(gears) + 2)
    wsp.column_dimensions["A"].width = 44
    wt = wb.create_sheet("Torques")
    wt["A1"] = f"Member torques (lossless, on the member from its shaft; L01-037 convention) at T_in = {T_in} N m"
    hdr = ["gear"] + [f"{s.name}.{m}" for s in arch.sets for m in ("s", "r", "c")] + ["T_out"]
    wt.append(hdr); style_header(wt, 2, len(hdr))
    for i, g in enumerate(gears, start=3):
        wt.cell(row=i, column=1, value=g)
        col = 2
        for st in arch.sets:
            ts = f"g{g}_Ts0_{st.name}"
            for f in (f"={ts}", f"=-i0_{st.name}*{ts}", f"=-({ts}-i0_{st.name}*{ts})"):
                wt.cell(row=i, column=col, value=f); col += 1
        wt.cell(row=i, column=col, value=f"=g{g}_tout")
    res = M.run(arch, gears, T_in, n_in, eta_ext=eta_ext, eta_int=eta_int)
    mesh_ref, mesh_col = sheet_mesh(wb, arch, gears, res)
    pl_first = sheet_planets(wb, arch, gears, res, mesh_ref, mesh_col)
    wsy = wb.create_sheet("Synthesis")
    wsy["A1"] = "Tooth-count search (step 5): ZF 8HP topology (US 7,789,792) to the 8HP70 ratios (pack B3) — a search result"
    if synth:
        v = B.b3()
        tp = {str(k + 1): x for k, x in enumerate(v["ratios_8HP70_icct"]["value"])}
        tp["R"] = -v["reverse_ratio_8HP70_icct"]["value"]
        syn = M.synthesise(B.zf8hp(), B.GEARS_8HP, tp, keep=6, top=5)
        wsy.append(["fitted i_0"] + [f"{k} {x:.4f}" for k, x in syn["fit_i0"].items()])
        wsy.append(["kept", syn["n_kept"], "rejected", json.dumps(syn["n_rejected"]), "ratio tolerance", syn["ratio_tol"], "package", syn["package"]])
        wsy.append(["rank", "max |error| %"] + [f"{s} z_s/z_p/z_r n_p" for s in syn["fit_i0"]] + [f"i_{g}" for g in tp])
        for k, b in enumerate(syn["best"], 1):
            wsy.append([k, round(b["max_abs_error"] * 100, 4)] + [f"{c['z_s']}/{c['z_p']}/{c['z_r']} {c['n_p']}" for c in b["sets"].values()]
                       + [round(b["ratios"][g], 4) for g in tp])
    if os.path.abspath(path) == os.path.abspath(OUT):
        os.makedirs(os.path.join(HERE, "levers"), exist_ok=True)
        for g, ap in gears.items():
            with open(os.path.join(HERE, "levers", f"lever_gear_{g}.svg"), "w", encoding="utf-8", newline="\n") as f:
                f.write(_svg_text(M.lever_svg(arch, ap)))
    summ, live_end = sheet_benchmark(wb, gears, is_6hp)
    write_cover(cov, code="S14", title="Planetary synthesis", version=M.VERSION,
                purpose=("Kinematics, statics and efficiency (standing-ratio method, rolling-power cross-check) of planetary "
                         "architectures, enumeration of shift-element combinations with hybrid modes, assembly conditions, mesh and planet "
                         "loads by set kind, phasing, power split, mode-change check and tooth-count synthesis (gate G2, input to stage 4)."),
                inputs=f"ToothCounts (blue), mesh efficiencies (yellow), the gear table on Architecture. Case: {label}",
                benchmark=summ, open_cals=[c.name for c in M.list_calibrations()],
                equations=["S14.1", "S14.2", "S14.3", "S14.4", "S14.5"], module="s14_planetary.py",
                spec=f"SPEC.md v{M.SPEC_VERSION} (2026-11-07; rulings round 5 §100, round 6 §137e, §143, §153, round 7 §161, round 8 §183, Fable §216(b))")
    wb._sheets.sort(key=lambda w: ORDER.index(w.title))
    export.layout = {"planets_first": pl_first, "mesh_ref": mesh_ref, "mesh_col": mesh_col, "bench_live_end": live_end}
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        runs = [r for r in json.load(open(p, encoding="utf-8")).get("runs", []) if r.get("sheet") == "S14"]
        for r in runs:
            rid = run_id(r)
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"], **{
                    "source sheet": "S14", "version": r.get("sheet_version"), "run id": rid, "date": r.get("run_date")}))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:40]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export())
