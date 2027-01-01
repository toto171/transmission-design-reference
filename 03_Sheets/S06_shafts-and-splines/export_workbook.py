"""S06 workbook export: the module writes the workbook, so the two cannot disagree (HANDOFF §1).

Live formulas: DIN743 (every factor from S06.3's chain, one row per notch and load case plus the C07-028 benchmark row),
PressFits (S06.4), Splines (S06.5), Rayleigh critical speed from the tabulated masses and static deflections, and the
preliminary diameter (S06.1). Values from the module: the FE beam solution (deflections, slopes, moment diagrams,
reactions) and the FE eigenvalue - a stiffness-matrix solve in cells would need MINVERSE over ~200 x 200 arrays
(CHANGES.md). Calibration defaults are named cells on the Calibrations sheet.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s06_shafts_splines as M  # noqa: E402
import din743_fits as F  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import (write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name)  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.utils import get_column_letter as CL  # noqa: E402

XLSX = os.path.join(HERE, "S06_shafts-and-splines.xlsx")
K1_PAR = F.K1_GROUPS


def _cal_cells(wb, ws):
    """Calibrations sheet + one named scalar cell per calibration component."""
    write_calibrations(ws, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    names = {}
    for c in M.CALIBRATIONS.values():
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm)
            ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2))
            define_name(wb, nm, ws.title, f"$B${r}")
            names[nm] = v
            r += 1
    return names


DIN_COLS = ["Section", "kind", "d [mm]", "D [mm]", "r [mm]", "d_i [mm]", "Rz [um]", "K1 [-]", "sigma_B(dB) [MPa]",
            "sigma_S(dB) [MPa]", "K_V [-]", "M_b [N mm]", "T_a [N mm]", "T_m [N mm]", "sigma_bm [MPa]", "beta_b given",
            "beta_t given", "W_b [mm3]", "W_t [mm3]", "sigma_ba [MPa]", "tau_ta [MPa]", "tau_tm [MPa]", "sigma_B(d)",
            "sigma_S(d)", "K2(d)", "K_Fsigma", "K_Ftau", "alpha_b", "alpha_t", "G'_b [1/mm]", "G'_t [1/mm]", "n_b", "n_t",
            "beta_b", "beta_t", "K_sigma", "K_tau", "sigma_bWK", "tau_tWK", "psi_b", "psi_t", "sigma_mv", "tau_mv",
            "sigma_bADK", "tau_tADK", "S_D (S06.3)", "S_D module", "sigma_bFK", "tau_tFK", "S_st", "S_st module", "N [N]", "A [mm2]",
            "sigma_zdm [MPa]", "sigma_zdFK"]


def din_row(ws, r, v):
    """One DIN 743 row; v: dict of the input columns A-Q. Formulas reproduce din743_fits / din743_section."""
    for j, key in enumerate(["name", "kind", "d", "D", "r", "d_i", "Rz", "K1", "sB", "sS", "KV", "Mb", "Ta", "Tm", "sbm", "bb", "bt"], 1):
        val = v.get(key)
        c = ws.cell(row=r, column=j, value=val)
        if j > 2:
            mark_input(c)
    f = {}
    R = str(r)
    f["R"] = f"=PI()/32*(C{R}^4-F{R}^4)/C{R}"
    f["S"] = f"=2*R{R}"
    f["T"] = f"=L{R}/R{R}"
    f["U"] = f"=M{R}/S{R}"
    f["V"] = f"=N{R}/S{R}"
    f["W"] = f"=H{R}*I{R}"
    f["X"] = f"=H{R}*J{R}"
    f["Y"] = f"=IF(C{R}<=7.5,1,MAX(0.8,1-0.2*LOG10(C{R}/7.5)/LOG10(20)))"
    f["Z"] = f"=1-0.22*LOG10(MAX(G{R},1))*(LOG10(W{R}/20)-1)"
    f["AA"] = f"=0.575*Z{R}+0.425"
    t = f"((D{R}-C{R})/2)"
    f["AB"] = f'=IF(B{R}="shoulder",1+1/SQRT(0.62*E{R}/{t}+11.6*E{R}/C{R}*(1+2*E{R}/C{R})^2+0.2*(E{R}/{t})^3*C{R}/D{R}),"")'
    f["AC"] = f'=IF(B{R}="shoulder",1+1/SQRT(3.4*E{R}/{t}+38*E{R}/C{R}*(1+2*E{R}/C{R})^2+(E{R}/{t})^2*C{R}/D{R}),"")'
    f["AD"] = f'=IF(B{R}="shoulder",2.3/E{R}*(1+1/(4*SQRT({t}/E{R})+2)),"")'
    f["AE"] = f'=IF(B{R}="shoulder",1.15/E{R},"")'
    f["AF"] = f'=IF(B{R}="shoulder",1+SQRT(AD{R})*10^(-(0.33+X{R}/712)),"")'
    f["AG"] = f'=IF(B{R}="shoulder",1+SQRT(AE{R})*10^(-(0.33+X{R}/712)),"")'
    f["AH"] = (f'=IF(P{R}<>"",P{R},IF(B{R}="shoulder",AB{R}/AF{R},IF(B{R}="press_fit",CAL_S06_beta_pressfit_bending,'
               f'IF(B{R}="spline_runout",CAL_S06_beta_spline_runout,1))))')
    f["AI"] = (f'=IF(Q{R}<>"",Q{R},IF(B{R}="shoulder",AC{R}/AG{R},IF(B{R}="press_fit",CAL_S06_beta_pressfit_torsion,'
               f'IF(B{R}="spline_runout",CAL_S06_beta_spline_runout,1))))')
    f["AJ"] = f"=(AH{R}/Y{R}+1/Z{R}-1)/K{R}"
    f["AK"] = f"=(AI{R}/Y{R}+1/AA{R}-1)/K{R}"
    f["AL"] = f"=0.5*I{R}*H{R}/AJ{R}"
    f["AM"] = f"=0.3*I{R}*H{R}/AK{R}"
    f["AN"] = f"=AL{R}/(2*H{R}*I{R}-AL{R})"
    f["AO"] = f"=AM{R}/(2*H{R}*I{R}-AM{R})"
    f["BA"] = f"=PI()/4*(C{R}^2-F{R}^2)"
    f["BB"] = f"=AZ{R}/BA{R}"
    f["BC"] = f"=H{R}*CAL_S06_static_K2F_gammaF_K2F_zd*CAL_S06_static_K2F_gammaF_gamma_F*J{R}"
    f["AP"] = f"=SQRT((BB{R}+O{R})^2+3*V{R}^2)"
    f["AQ"] = f"=AP{R}/SQRT(3)"
    f["AR"] = f"=AL{R}-AN{R}*AP{R}"
    f["AS"] = f"=AM{R}-AO{R}*AQ{R}"
    f["AT"] = f"=1/SQRT((T{R}/AR{R})^2+(U{R}/AS{R})^2)"
    f["AV"] = f"=H{R}*CAL_S06_static_K2F_gammaF_K2F_b*CAL_S06_static_K2F_gammaF_gamma_F*J{R}"
    f["AW"] = f"=H{R}*CAL_S06_static_K2F_gammaF_K2F_t*CAL_S06_static_K2F_gammaF_gamma_F*J{R}/SQRT(3)"
    f["AX"] = f"=1/SQRT((ABS(BB{R})/BC{R}+T{R}/AV{R})^2+((M{R}+N{R})/S{R}/AW{R})^2)"
    for col, formula in f.items():
        ws[f"{col}{R}"] = formula
    ws[f"AU{R}"] = v.get("SD_module")
    ws[f"AY{R}"] = v.get("Sst_module")
    c = ws.cell(row=r, column=52, value=v.get("N", 0.0))
    mark_input(c)


def k1_value(mat, d_default):
    return F.K1(mat.d_eff or d_default, mat.group)


def build(path=XLSX):
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"
    model, cases, mesh_x, info = B.demo_countershaft()
    res = M.run_all_gears(model, cases, mesh_x)
    cs = M.critical_speed(model, [l for l in list(cases.values())[0]])
    wsC = wb.create_sheet("Calibrations")
    _cal_cells(wb, wsC)

    # Inputs ------------------------------------------------------------------
    wi = wb.create_sheet("Inputs", 1)
    wi.append(["S06 inputs - illustrative countershaft (stand-in: shaft geometry, bearing positions and stiffness assumed; mesh forces from S03)"])
    wi.append(["Material", model.material.name, "sigma_B(dB)", model.material.sigma_B_dB, "sigma_S(dB)", model.material.sigma_S_dB,
               "K1 group", model.material.group, "d_eff", model.material.d_eff])
    wi.append([])
    wi.append(["Segment", "L [mm]", "d_o [mm]", "d_i [mm]"])
    style_header(wi, 4, 4)
    for k, s in enumerate(model.segments, 1):
        wi.append([k, s.L, s.d_o, s.d_i])
    wi.append([])
    r0 = wi.max_row + 1
    wi.append(["Support", "x [mm]", "k_r [N/mm]", "locating", "d_m [mm]", "kind"])
    style_header(wi, r0, 6)
    for s in model.supports:
        wi.append([s.name, s.x, s.k_r, "yes" if s.locating else "", s.d_m, s.kind])
    wi.append([])
    r0 = wi.max_row + 1
    wi.append(["Mesh load", "x [mm]", "F_y [N]", "F_z [N]", "F_a [N]", "m_y [N mm]", "m_z [N mm]", "T [N mm]", "mass [kg]", "source"])
    style_header(wi, r0, 10)
    for cname, loads in cases.items():
        for l in loads:
            wi.append([f"{cname}: {l.name}", l.x, l.Fy, l.Fz, l.Fa, l.my, l.mz, l.T, l.mass_kg, info["source"]])
    wi.append([])
    wi.append(["S03 pairs", f"constant mesh z {info['z']['cm']}, 1st z {info['z']['1st']}, m_n 2.5, beta 25 deg, a 85 mm; "
               f"T_in {info['T_in_Nm']} Nm, i_cm {info['i_cm']:.2f}, T_cs {info['T_cs_Nm']:.0f} Nm"])
    for c in "ABCDEFGHIJ":
        wi.column_dimensions[c].width = 16

    # Shaft results (values) -------------------------------------------------------
    for cname, loads in cases.items():
        wsS = wb.create_sheet("Shaft_countershaft")
        sol = M.beam_solve(model, loads)
        dg = M.diagrams(model, sol)
        df = M.deflections(sol, [r["x"] for r in dg])
        wsS.append([f"{cname} - FE beam solution (values from the module; CHANGES.md). Timoshenko term: {sol['timoshenko']}"])
        hdr = ["x [mm]", "M_y [N mm]", "M_z [N mm]", "M_b [N mm]", "T [N mm]", "N [N]", "defl_y [um]", "defl_z [um]", "slope_y [urad]", "slope_z [urad]"]
        wsS.append(hdr)
        style_header(wsS, 2, len(hdr))
        seen = set()
        for a, b in zip(dg, df):
            key = round(a["x"], 6)
            if key in seen:
                continue
            seen.add(key)
            wsS.append([a["x"], a["M_y"], a["M_z"], a["M_b"], a["T"], a["N"], b["defl_y_um"], b["defl_z_um"], b["slope_y_urad"], b["slope_z_urad"]])
        from openpyxl.chart import ScatterChart, Reference, Series
        ch = ScatterChart()
        ch.title, ch.x_axis.title, ch.y_axis.title = "Resultant bending moment", "x [mm]", "M_b [N mm]"
        n = wsS.max_row
        ch.series.append(Series(Reference(wsS, min_col=4, min_row=3, max_row=n), Reference(wsS, min_col=1, min_row=3, max_row=n), title="M_b"))
        wsS.add_chart(ch, "L3")
        ch2 = ScatterChart()
        ch2.title, ch2.x_axis.title, ch2.y_axis.title = "Deflection", "x [mm]", "um"
        ch2.series.append(Series(Reference(wsS, min_col=7, min_row=3, max_row=n), Reference(wsS, min_col=1, min_row=3, max_row=n), title="y"))
        ch2.series.append(Series(Reference(wsS, min_col=8, min_row=3, max_row=n), Reference(wsS, min_col=1, min_row=3, max_row=n), title="z"))
        wsS.add_chart(ch2, "L20")

    # Reactions (S07 export) and mesh slopes (S05 export) --------------------------------
    wr = wb.create_sheet("Reactions")
    wr.append(["Load case", "Bearing", "x [mm]", "F_ry [N]", "F_rz [N]", "F_r [N]", "F_a [N]", "n·d_m [mm/min] at n_max", "limit", "source", "ok"])
    style_header(wr, 1, 11)
    nd = {q["bearing"]: q for q in res["n_dm"]}
    for cname, c in res["cases"].items():
        for b in c["bearings"]:
            q = nd.get(b["bearing"], {})
            wr.append([cname, b["bearing"], b["x"], b["F_ry"], b["F_rz"], b["F_r"], b["F_a"], q.get("n_dm"), q.get("limit"), q.get("source"), q.get("ok")])
    wr.append([])
    wr.append(["Load case", "Mesh x [mm]", "defl_y [um]", "defl_z [um]", "slope_y [urad]", "slope_z [urad]", "slope [urad]", "rule 500 urad (INFO)"])
    style_header(wr, wr.max_row, 8)
    for cname, c in res["cases"].items():
        for q in c["mesh"]:
            wr.append([cname, q["x"], q["defl_y_um"], q["defl_z_um"], q["slope_y_urad"], q["slope_z_urad"], q["slope_urad"], q["slope_within_rule"]])

    # DIN743 -------------------------------------------------------------------------------
    wd = wb.create_sheet("DIN743")
    wd.append(DIN_COLS)
    style_header(wd, 1, len(DIN_COLS))
    r = 2
    for cname, loads in cases.items():
        sol = M.beam_solve(model, loads)
        for nt, row in zip(model.notches, res["cases"][cname]["notches"]):
            lr = M.diagrams(model, sol, [nt.x - 1e-6, nt.x + 1e-6])
            Mb = max(q["M_b"] for q in lr)
            T = abs(max((q["T"] for q in lr), key=abs))
            Nax = max((q["N"] for q in lr), key=abs)
            K1 = nt.K1 if nt.K1 is not None else k1_value(model.material, nt.D or nt.d)
            din_row(wd, r, {"name": f"{cname}: {nt.name}", "kind": nt.kind, "d": nt.d, "D": nt.D, "r": nt.r, "d_i": nt.d_i,
                            "Rz": nt.Rz, "K1": K1, "sB": model.material.sigma_B_dB, "sS": model.material.sigma_S_dB,
                            "KV": "=CAL_S06_KV", "Mb": Mb, "Ta": T / 2, "Tm": T / 2, "sbm": 0.0, "bb": nt.beta_b, "bt": nt.beta_t,
                            "SD_module": row["S_D"], "Sst_module": row["S_st"], "N": Nax})
            r += 1
    bench_row = r + 1
    nb, mb = B.c07028_notch()
    i = B.C07028["inputs"]
    st = M.nominal_stresses(i["d"], 0, i["M_b_Nm"] * 1e3, i["T_Nm"] * 1e3, 0)
    rb = M.din743_section(nb, mb, {"b": st["b"], "t": 0.0, "zd": 0.0}, {"b": st["b"], "t": st["t"], "zd": 0.0})
    wd.cell(row=bench_row - 1, column=1, value="Benchmark (a): C07-028 worked example (constant torque: T_a = 0, T_m = T; the paper puts sigma_bm = sigma_ba)")
    din_row(wd, bench_row, {"name": "C07-028 shoulder d32/D38/r3", "kind": "shoulder", "d": i["d"], "D": i["D"], "r": i["r"], "d_i": 0.0,
                            "Rz": i["Rz"], "K1": i["K1"], "sB": i["sigma_B"], "sS": i["sigma_S"], "KV": i["KV"],
                            "Mb": i["M_b_Nm"] * 1e3, "Ta": 0.0, "Tm": i["T_Nm"] * 1e3, "sbm": st["b"], "SD_module": rb["S_D"]})
    define_name(wb, "S06_bench_SD", "DIN743", f"$AT${bench_row}")
    for j in range(1, len(DIN_COLS) + 1):
        wd.column_dimensions[CL(j)].width = 12
    wd.column_dimensions["A"].width = 40
    wd.freeze_panes = "C2"

    # PressFits ---------------------------------------------------------------------------
    wp = wb.create_sheet("PressFits")
    hdr = ["Joint", "d [mm]", "L [mm]", "Delta [um]", "D_hub [mm]", "d_bore [mm]", "Rz_shaft", "Rz_hub", "E_hub", "nu_hub", "E_shaft",
           "nu_shaft", "mu", "T_max [Nm]", "n [rpm]", "rho [t/mm3]", "R_p0.2 hub", "Q_A", "Q_I", "c [mm2/N]", "Delta_eff [um]",
           "u_hub [mm]", "u_shaft [mm]", "loss [um]", "p static [MPa]", "p [MPa]", "T_fit [Nm]", "S_fit", "sigma_t hub [MPa]", "S_hub",
           "F_press [N]", "p module", "T_fit module"]
    wp.append(hdr)
    style_header(wp, 1, len(hdr))
    pf_in = dict(d=48.0, L=20.0, interference_um=45.0, D_hub=80.0, d_bore=0.0, Rz_shaft=4.0, Rz_hub=6.3, T_max_Nm=info["T_cs_Nm"],
                 n_rpm=model.n_max_rpm, Rp02_hub=850.0)
    pf = M.press_fit(**pf_in)
    vals = ["constant-mesh wheel on countershaft (illustrative)", pf_in["d"], pf_in["L"], pf_in["interference_um"], pf_in["D_hub"],
            pf_in["d_bore"], pf_in["Rz_shaft"], pf_in["Rz_hub"], M.E_STEEL, M.NU_STEEL, M.E_STEEL, M.NU_STEEL, "=CAL_S06_mu_pressfit",
            pf_in["T_max_Nm"], pf_in["n_rpm"], M.RHO_STEEL, pf_in["Rp02_hub"]]
    for j, v in enumerate(vals, 1):
        c = wp.cell(row=2, column=j, value=v)
        if j > 1:
            mark_input(c)
    R = "2"
    form = {
        "R": "=B2/E2", "S": "=F2/B2",
        "T": "=B2*((1/I2)*((1+R2^2)/(1-R2^2)+J2)+(1/K2)*((1+S2^2)/(1-S2^2)-L2))",
        "U": "=D2-CAL_S06_pressfit_smoothing*(G2+H2)",
        "V": "=P2*(2*PI()*O2/60)^2*(B2/2)/(4*I2)*((3+J2)*(E2/2)^2+(1-J2)*(B2/2)^2)",
        "W": "=P2*(2*PI()*O2/60)^2*(B2/2)/(4*K2)*((3+L2)*(F2/2)^2+(1-L2)*(B2/2)^2)",
        "X": "=2*(V2-W2)*1000", "Y": "=U2/1000/T2", "Z": "=(U2-X2)/1000/T2",
        "AA": "=0.5*Z2*PI()*B2^2*C2*M2/1000", "AB": "=AA2/N2", "AC": "=Y2*(1+R2^2)/(1-R2^2)", "AD": "=Q2/AC2",
        "AE": "=PI()*B2*C2*Y2*M2"}
    for col, fm in form.items():
        wp[f"{col}{R}"] = fm
    wp["AF2"], wp["AG2"] = pf["p"], pf["T_fit_Nm"]
    define_name(wb, "S06_pf_p", "PressFits", "$Z$2")
    define_name(wb, "S06_pf_Tfit", "PressFits", "$AA$2")

    # Splines -----------------------------------------------------------------------------
    wsp = wb.create_sheet("Splines")
    hdr = ["Joint", "T [Nm]", "d_m [mm]", "m [mm]", "z", "L [mm]", "joint", "k_phi", "h_w [mm]", "p_spline [MPa]", "p_allow [MPa]",
           "S_spline", "L/d_m", "L/d in 0.6-1.2", "p module"]
    wsp.append(hdr)
    style_header(wsp, 1, len(hdr))
    sp_in = dict(T_Nm=info["T_cs_Nm"], d_m=45.0, m=1.25, z=34, L=30.0, joint="fixed")
    sp = M.spline(**sp_in)
    for j, v in enumerate(["output-side spline (illustrative)", sp_in["T_Nm"], sp_in["d_m"], sp_in["m"], sp_in["z"], sp_in["L"],
                           sp_in["joint"], "=CAL_S06_spline_phi"], 1):
        c = wsp.cell(row=2, column=j, value=v)
        if j > 1:
            mark_input(c)
    wsp["I2"] = "=CAL_S06_spline_hw*D2"
    wsp["J2"] = "=2*B2*1000/(C2*I2*F2*H2*E2)"
    wsp["K2"] = '=IF(G2="sliding",CAL_S06_p_spline_sliding,CAL_S06_p_spline_fixed)'
    wsp["L2"] = "=K2/J2"
    wsp["M2"] = "=F2/C2"
    wsp["N2"] = "=AND(M2>=0.6,M2<=1.2)"
    wsp["O2"] = sp["p_spline"]
    define_name(wb, "S06_sp_p", "Splines", "$J$2")

    # Critical speed ------------------------------------------------------------------------
    wc = wb.create_sheet("CriticalSpeed")
    x = M._mesh(model, list(cases.values())[0])
    K, _, _ = M._assemble(model, x)
    import numpy as np
    lump = np.zeros(len(x))
    for l in list(cases.values())[0]:
        lump[int(np.argmin(abs(x - l.x)))] += l.mass_kg * 1e-3
    for e in range(len(x) - 1):
        d_o, d_i = M._elem_props(model, x[e], x[e + 1])
        me = model.material.rho * M.section_props(d_o, d_i)["A"] * (x[e + 1] - x[e])
        lump[e] += me / 2
        lump[e + 1] += me / 2
    fvec = np.zeros(2 * len(x))
    fvec[0::2] = lump * M.G_ACC
    y = np.linalg.solve(K, fvec)[0::2]
    wc.append(["Rayleigh (live): n_c = 60/(2 pi) sqrt(g sum m y / sum m y^2); y = static deflection under the weights (module FE)"])
    wc.append(["x [mm]", "m [t]", "y [mm]", "m y", "m y^2"])
    style_header(wc, 2, 5)
    for k, (xv, mv, yv) in enumerate(zip(x, lump, y), start=3):
        wc.append([float(xv), float(mv), float(yv), f"=B{k}*C{k}", f"=B{k}*C{k}^2"])
    last = wc.max_row
    wc["G2"], wc["H2"] = "n_c1 Rayleigh [rpm]", f"=60/(2*PI())*SQRT({M.G_ACC}*SUM(D3:D{last})/SUM(E3:E{last}))"
    wc["G3"], wc["H3"] = "n_c1 FE eigenvalue [rpm] (module)", cs["n_c1_FE_rpm"]
    wc["G4"], wc["H4"] = "n_sh,max [rpm]", model.n_max_rpm
    wc["G5"], wc["H5"] = "margin CAL_S06_ncrit_margin", "=CAL_S06_ncrit_margin"
    wc["G6"], wc["H6"] = "n_sh,max <= margin n_c1", "=H4<=H5*H3"
    wc["G7"], wc["H7"] = "Rayleigh module [rpm]", cs["n_c1_Rayleigh_rpm"]
    define_name(wb, "S06_nc_R", "CriticalSpeed", "$H$2")
    wc.column_dimensions["G"].width = 34

    # Prelim diameter -------------------------------------------------------------------------
    wq = wb.create_sheet("Prelim")
    wq.append(["S06.1 preliminary diameter (sizing rule)", "T_max [Nm]", "tau_allow [MPa]", "d_i/d_o", "d_min [mm]", "module"])
    style_header(wq, 1, 6)
    wq.append(["countershaft", info["T_cs_Nm"], "=CAL_S06_tau_allow", 0.0, "=(16*B2*1000/(PI()*C2*(1-D2^4)))^(1/3)",
               M.d_min_torsion(info["T_cs_Nm"])])
    define_name(wb, "S06_dmin", "Prelim", "$E$2")

    # Benchmark ---------------------------------------------------------------------------------
    wb_ = wb.create_sheet("Benchmark")
    wb_.append(["S06 benchmark (SPEC §7) - full rows in 04_Benchmarks/benchmarks.json"])
    wb_.append(["(a) C07-028 DIN 743 example: S_D (live, DIN743 sheet)", "=S06_bench_SD", "printed", 4.74])
    wb_.append(["(b) B1/B2 shaft plausibility", "NOT_RUN: packs hold no shaft diameters"])
    wb_.append(["(c) DIN 7190 open example", "NOT_RUN: none held; Lame special case tested"])
    wb_.column_dimensions["A"].width = 60

    write_cover(ws, code="S06", title="Shafts and splines", version=M.VERSION,
                purpose="Shaft sizing and checks per engaged gear: beam model with bearing springs (deflection and slope at the meshes for S05, "
                        "bearing reactions for S07), DIN 743 fatigue/static safety, critical speed, press fits, splines.",
                inputs="Shaft geometry, supports and stiffness (user / S07), mesh forces (S03), material (S24), torque spectrum (S02). "
                       "The workbook case is an illustrative countershaft at the TR-6060's 85 mm (S03 pairs; shaft assumed).",
                benchmark="(a) C07-028 DIN 743 example: factors within 2 % (see benchmarks.json); (b), (c) NOT_RUN",
                open_cals=[c.name for c in M.CALIBRATIONS.values()],
                equations=["S06.1", "S06.2", "S06.3", "S06.4", "S06.5"], module="s06_shafts_splines.py, din743_fits.py",
                spec="SPEC.md v0.4 (2026-11-02)")
    wb.move_sheet("Calibrations", offset=len(wb.sheetnames))
    wb.save(path)
    return path, res


if __name__ == "__main__":
    print(build()[0])
