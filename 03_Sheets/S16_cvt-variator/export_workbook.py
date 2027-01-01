"""Writes S16_cvt-variator.xlsx from the module (SPEC v0.2.2 'Workbook:' line, 13 tabs). Live formulas: belt length (exact and approximate), ratio map
and coverage, deflection, clamping with the safety switch, cylinder pressures with the centrifugal and spring terms, the pressure map, tau and
the thrust ratio, the sigma_Ide interpolation, ratio rate and shift flow, ring/chain terms, orders and polygon criterion, traction peak, c(i),
the F-v log-log line, efficiency, launch-gear envelope and the toroidal step S16.9a-f. The solved pulley radii of the ratio map are module
values (a root of the belt-length equation) with a live residual beside each; the digitised maps are empty cells carrying their BACKLOG number.
The module writes the workbook; nothing is entered by hand."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s16_cvt_variator as M  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S16_cvt-variator.xlsx")
ORDER = ["Cover", "Inputs", "Geometry", "Clamping", "ThrustRatio", "RatioRate", "Stresses", "Orders", "Efficiency", "LaunchGear", "Toroidal",
         "Benchmark", "Calibrations"]
NR = "NOT_RUN"


def pw(x, xs, ys):
    """Nested-IF piecewise-linear formula text through the points (xs ascending, cell refs), constant outside."""
    s = ys[-1]
    for k in range(len(xs) - 2, -1, -1):
        s = f"IF({x}<={xs[k + 1]},{ys[k]}+({ys[k + 1]}-{ys[k]})*({x}-{xs[k]})/({xs[k + 1]}-{xs[k]}),{s})"
    return f"IF({x}<={xs[0]},{ys[0]},{s})"


def pw_log(x, xs, ys):
    """Log-log piecewise interpolation; NOT_RUN outside the points."""
    s = None
    for k in range(len(xs) - 2, -1, -1):
        seg = f"EXP(LN({ys[k]})+(LN({ys[k + 1]})-LN({ys[k]}))*(LN({x})-LN({xs[k]}))/(LN({xs[k + 1]})-LN({xs[k]})))"
        s = seg if s is None else f"IF({x}<={xs[k + 1]},{seg},{s})"
    return f'IF(OR({x}<{xs[0]},{x}>{xs[-1]}),"{NR}",{s})'


def vert(wb, ws, rows, title=None, r_cav=1):
    """rows: (name, label, value-or-formula, unit, kind) with kind i (input), c (CALIBRATE), f (formula)/None. Value in column B, name defined on it."""
    r = r_cav
    if title:
        ws.cell(row=r, column=1, value=title)
        r += 1
    for row in rows:
        nm, lab, v, u = row[:4]
        k = row[4] if len(row) > 4 else None
        ws.cell(row=r, column=1, value=lab)
        cl = ws.cell(row=r, column=2, value=v)
        ws.cell(row=r, column=3, value=u)
        if k == "i":
            mark_input(cl)
        elif k == "c":
            mark_calibrate(cl)
        if nm:
            define_name(wb, nm, ws.title, f"$B${r}")
        r += 1
    ws.column_dimensions["A"].width = 64
    ws.column_dimensions["B"].width = 18
    return r


def build(path=OUT, entries=None):
    c = M.workbook_case()
    R = M.run(c)
    cov, low, rmap = R["coverage"], R["low"], R["ratio_map"]
    p8, tor = c["p811"], c["tor"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"
    write_cover(ws, code="S16", title="CVT variator", version=M.VERSION,
                purpose="Belt/chain geometry and ratios (S16.1), clamping force, capacity and cylinder pressure with the safety switch (S16.2), thrust ratio and Ide ratio rate (S16.3), "
                        "ring/chain terms and orders (S16.4), slip and traction (S16.5), efficiency identity (S16.6), launch-gear envelope, toroidal variator (S16.9a-f).",
                inputs="B7 / CVT8 geometry and the book ch18 clamping example; P811 rig areas and centrifugal terms; L03-011 chain data; Tanaka toroidal cavity (no pack)",
                benchmark="B7 ch18 example 67.2 bar PASS; variator coverage within 2 % PASS; f_1st at 1450 rpm PASS; toroidal Tanaka cavity and eq. 52 point PASS (structural, NO_PACK); "
                          "kappa map, T_loss / efficiency map (BACKLOG 176(b), 191), ring S_min, Hertz a*, b* NOT_RUN",
                open_cals=[k.name for k in M.list_calibrations()], equations=["S16.1", "S16.1a", "S16.1b", "S16.2", "S16.2a", "S16.2b", "S16.2c", "S16.2d", "S16.3", "S16.3a",
                                                                          "S16.4a", "S16.4b", "S16.4c", "S16.4d", "S16.5", "S16.6", "S16.9a", "S16.9b", "S16.9c", "S16.9d", "S16.9e", "S16.9f"],
                module="s16_cvt_variator.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS_2026-11-07_fable.md 192; RULINGS_2026-11-07_round9.md section 194")

    # ------------------------------------------------------------------ Inputs
    wi = wb.create_sheet("Inputs")
    pk = M.cal("CAL_S16_traction_peak")
    rp_ = M.cal("CAL_S16_ratio_points")
    fv = M.cal("CAL_S16_Fv_line")
    mm = M.cal("CAL_S16_mu_max")["Santotrac-50"]
    inp = [
        ("a_c", "pulley centre distance a", c["a"], "mm", "i"), ("Tp", "primary torque T_p", c["T_p"], "Nm", "i"), ("i_low", "Low i_var (CVT8 2.631)", c["i_low"], "-", "i"),
        ("i_od", "OD i_var published (CVT8 0.378)", c["i_od"], "-", "i"), ("rp_min", "CAL_S16_r_p,min: primary running radius at Low", c["r_p_min"], "mm", "c"),
        ("beta", "sheave half-angle beta (global beta_v)", c["beta"], "deg", "i"), ("mu", "CAL_S16_mu_eff pushbelt", c["mu"], "-", "c"),
        ("A_s", "secondary cylinder area, WFC280 (L03-109 Table A.2)", c["A_s"], "mm2", "i"), ("S_cl", "CAL_S16_S_clamp conventional", c["S_clamp"], "-", "c"),
        ("cov_pub", "published variator coverage (CVT8, pack B7)", c["coverage_published"], "-", "i"),
        ("safety", "safety strategy: relative or absolute (S16.2d)", c["safety"], "-", "i"),
        ("alpha_abs", "CAL_S16_alpha_abs (L03-109 eq. 6.13)", M.cal("CAL_S16_alpha_abs"), "-", "c"), ("Tp_max", "T_hat_p,max (unit T_in,max)", c["T_hat_p_max"], "Nm", "i"),
        ("p_min", "CAL_S16_p_min", M.cal("CAL_S16_p_min"), "bar", "c"), ("p_lo", "CAL_S16_p_range low", M.cal("CAL_S16_p_range")[0], "bar", "c"),
        ("p_hi", "CAL_S16_p_range high", M.cal("CAL_S16_p_range")[1], "bar", "c"),
        ("Lb_p811", "P811 belt length (L03-109 Table A.1)", p8["L_b"], "mm", "i"), ("Ap_811", "P811 primary cylinder area", p8["A_p"], "mm2", "i"),
        ("As_811", "P811 secondary cylinder area", p8["A_s"], "mm2", "i"), ("cp_811", "CAL_S16_c_cf c_p (P811)", p8["c_p"], "N s2/rad2", "c"),
        ("cs_811", "CAL_S16_c_cf c_s (P811)", p8["c_s"], "N s2/rad2", "c"), ("n_811", "pulley speed for the centrifugal check", c["n_p_rpm"], "rpm", "i"),
        ("Fsp0", "CAL_S16_F_spring F_sp,s(x_s,max)", M.cal("CAL_S16_F_spring")["F_sp_s_at_xmax"], "N", "c"),
        ("ksp", "CAL_S16_F_spring k_sp", M.cal("CAL_S16_F_spring")["k_sp_N_per_mm"], "N/mm", "c"),
        ("x_s", "secondary sheave position x_s", c["x_s"], "mm", "i"), ("x_smax", "x_s,max", c["x_s_max"], "mm", "i"),
        ("kappa_in", "kappa (synthetic constant; numeric map empty, BACKLOG 176(b))", c["kappa_syn"], "-", "i"),
        ("w_p_rpm", "primary speed for the ratio rate", c["omega_p_rpm"], "rpm", "i"), ("drp_dt", "primary radius rate dr_p/dt", c["dr_p_dt"], "mm/s", "i"),
        ("A_pri", "primary cylinder area for the shift flow (P811)", c["A_pri"], "mm2", "i"),
        ("rge_UD", "CAL_S16_ratio_ends UD (r_omega)", M.cal("CAL_S16_ratio_ends")["UD"], "-", "c"), ("rge_OD", "CAL_S16_ratio_ends OD (r_omega)", M.cal("CAL_S16_ratio_ends")["OD"], "-", "c"),
        ("rgp_LOW", "CAL_S16_ratio_points LOW (r_g)", rp_["LOW"], "-", "c"), ("rgp_TOP", "CAL_S16_ratio_points TOP (r_g)", rp_["TOP"], "-", "c"),
        ("rgp_OD", "CAL_S16_ratio_points OD (r_g)", rp_["OD"], "-", "c"),
        ("rho_b", "ring mass per length rho_b", c["F_s_ring"]["rho_b"], "kg/m", "i"), ("v_b", "ring speed v_b", c["F_s_ring"]["v_b"], "m/s", "i"),
        ("mu1", "ring friction mu_1", c["F_s_ring"]["mu1"], "-", "i"), ("phi_p", "wrap angle on the primary phi_p", c["F_s_ring"]["phi_p"], "rad", "i"),
        ("A_b", "ring cross-section A_b (Table A.1)", p8["A_b"], "m2", "i"), ("S_rmin", "S_ring,min (Algorithm 2.3.1 not built: empty)", None, "N", "i"),
        ("T1_ch", "tight-side tension T_1", c["chain"]["T1"], "N", "i"), ("npar", "links in parallel", c["chain"]["n_par"], "-", "i"),
        ("W0", "wedge force at the start of the wrap W_ch,0", c["chain"]["W0"], "N", "i"), ("mu_ch", "chain friction", c["chain"]["mu"], "-", "i"),
        ("th_wr", "wrap angle theta_wr", c["chain"]["theta_wr"], "rad", "i"),
        ("r_ch", "chain running radius at ratio 1 (L03-011 Table 1)", c["chain"]["r"], "mm", "i"), ("N_ch", "pulley speed", c["chain"]["N"], "rpm", "i"),
        ("p_ch", "chain pitch (L03-010 Table 1)", c["chain"]["p"], "mm", "i"),
        ("r_pol", "pushbelt running radius for the polygon check", c["polygon"]["r"], "mm", "i"), ("b_e", "element thickness", c["polygon"]["b_e"], "mm", "i"),
        ("T_loss", "T_loss (Fig. 4.4: empty until digitised, BACKLOG 191)", None, "Nm", "i"),
        ("nu_pct", "slip nu", c["nu_pct"], "%", "i"), ("v_fv", "slip speed v for the F-v line", c["v_fv"], "m/s", "i"),
        ("Q_pump", "pump flow", c["pump"]["Q"], "L/min", "i"), ("eta_pump", "pump efficiency", c["pump"]["eta"], "-", "i"),
        ("i_fd", "final drive", c["i_fd"], "-", "i"), ("lg_f", "launch-gear factor i_lg / i_var,max (B7 +15 %, Low)", c["i_lg_factor"], "-", "i"),
        ("v_sw", "launch gear used below (K120 per pack)", c["v_switch"], "km/h", "i"),
        ("r_cav", "cavity radius r_0 (ch20 Tanaka)", tor["r0"], "mm", "i"), ("k_off", "offset ratio k_0", tor["k0"], "-", "i"), ("theta_0", "half-toroid angle theta_0", tor["theta0"], "deg", "i"),
        ("T_in_t", "toroidal input torque (illustrative, no pack)", tor["T_in"], "Nm", "i"), ("Xc", "cavities X_c", tor["X_c"], "-", "i"), ("Xr", "rollers per cavity X_r", tor["X_r"], "-", "i"),
        ("R_cam", "cam radius R_cam (illustrative)", tor["R_cam"], "mm", "i"), ("th_cam", "cam angle theta_cam (illustrative)", tor["theta_cam"], "deg", "i"),
        ("mu_des", "design traction coefficient for Q_req (constant available coefficient 0.06, L03-059 p.10)", tor["mu_design"], "-", "i"),
        ("sig0", "Hertz pressure sigma_0 for eq. 52 (RP-1154 p.37 point)", tor["sigma0"], "GPa", "i"), ("U_t", "average rolling velocity U (m/s)", tor["U"], "m/s", "i"),
        ("T_C", "oil temperature", tor["T_C"], "C", "i"), ("k_ell", "ellipticity k", tor["k"], "-", "i"), ("spin_t", "omega_sp sqrt(ab)/U", tor["spin_term"], "-", "i"),
        ("F_tor", "curvature difference F_tor", tor["F_tor"], "-", "i"), ("Q_t", "contact normal load Q (illustrative)", tor["Q"], "N", "i"),
        ("rho_t", "curvature sum rho (illustrative)", tor["rho"], "1/m", "i"), ("R_t", "rolling radius R of the body", tor["R"], "m", "i"),
        ("v_cyc", "stress cycles per revolution v_i", tor["v_cycles"], "-", "i"), ("n_t", "speed of the body n_i", tor["n_rpm"], "rpm", "i"),
        ("K4_cal", "CAL_S16_K4", M.cal("CAL_S16_K4"), "N, m", "c"), ("f_app", "CAL_S16_applied_fraction", M.cal("CAL_S16_applied_fraction"), "-", "c"),
        ("psi_min", "CAL_S16_psi_min", M.cal("CAL_S16_psi_min"), "-", "c")]
    for j, h in enumerate(["Name", "Value", "Unit"], 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 3)
    for r, (nm, lab, v, u, k) in enumerate(inp, start=2):
        wi.cell(row=r, column=1, value=lab)
        cl = wi.cell(row=r, column=2, value=v)
        wi.cell(row=r, column=3, value=u)
        (mark_calibrate if k == "c" else mark_input)(cl)
        define_name(wb, nm, "Inputs", f"$B${r}")
    wi.column_dimensions["A"].width = 64

    # ------------------------------------------------------------------ Geometry (S16.1, S16.1a, S16.1b)
    wg = wb.create_sheet("Geometry")
    LB = "PI()*({p}+{s})+2*a_c*COS(ASIN(({p}-{s})/a_c))+2*ASIN(({p}-{s})/a_c)*({p}-{s})"
    LBA = "PI()*({p}+{s})+2*a_c+({p}-{s})^2/a_c"
    r1 = vert(wb, wg, [
        ("rs_low", "r_s at Low = r_p,min i_low (secondary running radius, mm)", "=rp_min*i_low", "mm"),
        ("Lb", "belt length L_b (S16.1, exact) mm", "=" + LB.format(p="rp_min", s="rs_low"), "mm"),
        ("Lb_apx", "L_b approximate pi(r_p+r_s) + 2a + (r_p-r_s)^2/a", "=" + LBA.format(p="rp_min", s="rs_low"), "mm"),
        ("Lb_dev", "approximation vs exact (SPEC section 8: < 0.3 %)", "=Lb_apx/Lb-1", "-"),
        ("rp_od", "r_p at OD: primary radius when r_s = r_p,min (module root of the L_b equation)", cov["r_p_od"], "mm"),
        ("res_od", "live residual of the OD root: L_b(r_p,od, r_p,min) - L_b", "=" + LB.format(p="rp_od", s="rp_min") + "-Lb", "mm"),
        ("imax", "i_max = r_s,low / r_p,min", "=rs_low/rp_min", "-"), ("imin", "i_min = r_s,od / r_p,od", "=rp_min/rp_od", "-"),
        ("cov", "coverage i_max / i_min", "=imax/imin", "-"), ("cov_dev", "coverage vs published (SPEC section 7(a): within 2 %)", "=cov/cov_pub-1", "-"),
        ("rg_low", "r_g at Low = r_p/r_s = 1/i_var (S16.1a)", "=rp_min/rs_low", "-"),
        ("xp_low", "axial sheave position x_p = 2 r tan(beta) (+ const)", "=2*rp_min*TAN(RADIANS(beta))", "mm"),
        ("nu_ex", "slip nu = 1 - r_omega/r_g for r_omega 0.44 at Low (S16.1a)", "=1-0.44/rg_low", "-")], "S16.1, S16.1a: Low point and OD root")
    r1 += 1
    wg.cell(row=r1, column=1, value="Ratio map (r_s are module roots of the L_b equation; residual column is live)")
    hdr = ["r_p mm", "r_s mm (root)", "residual mm", "r_g = r_p/r_s", "i_var = r_s/r_p", "phi_wr rad", "L_b approx mm", "approx vs exact"]
    for j, h in enumerate(hdr, 1):
        wg.cell(row=r1 + 1, column=j, value=h)
    style_header(wg, r1 + 1, len(hdr))
    m0 = r1 + 2
    for k, st in enumerate(rmap):
        r = m0 + k
        wg.cell(row=r, column=1, value=st["r_p"]); wg.cell(row=r, column=2, value=st["r_s"])
        wg.cell(row=r, column=3, value="=" + LB.format(p=f"A{r}", s=f"B{r}") + "-Lb")
        wg.cell(row=r, column=4, value=f"=A{r}/B{r}"); wg.cell(row=r, column=5, value=f"=B{r}/A{r}")
        wg.cell(row=r, column=6, value=f"=ASIN((A{r}-B{r})/a_c)")
        wg.cell(row=r, column=7, value="=" + LBA.format(p=f"A{r}", s=f"B{r}")); wg.cell(row=r, column=8, value=f"=G{r}/Lb-1")
    mN = m0 + len(rmap) - 1
    define_name(wb, "map_first", "Geometry", f"$A${m0}")
    ch = ScatterChart(); ch.title = "Ratio map: i_var against r_p"; ch.x_axis.title = "r_p mm"; ch.y_axis.title = "i_var"
    ch.series.append(Series(Reference(wg, min_col=5, min_row=m0, max_row=mN), Reference(wg, min_col=1, min_row=m0, max_row=mN), title="i_var"))
    wg.add_chart(ch, "J3")
    d0 = mN + 3
    wg.cell(row=d0 - 1, column=1, value="S16.1b deflection: dr_g/dF_s linear in r_g between the Low and High points (CAL_S16_dr_dF), constant outside")
    for j, h in enumerate(["r_g", "dr_g/dF_s 1/N", "delta r_g at dF_s = 10 kN"], 1):
        wg.cell(row=d0, column=j, value=h)
    style_header(wg, d0, 3)
    for k, rg in enumerate((0.45, 1.0, 1.6, 2.25, 3.0)):
        r = d0 + 1 + k
        wg.cell(row=r, column=1, value=rg)
        wg.cell(row=r, column=2, value=f"=-0.0000007+MIN(1,MAX(0,(A{r}-rgp_LOW)/(rgp_OD-rgp_LOW)))*(-0.000007+0.0000007)")
        wg.cell(row=r, column=3, value=f"=B{r}*10000")
    define_name(wb, "defl_first", "Geometry", f"$A${d0 + 1}")

    # ------------------------------------------------------------------ Clamping (S16.2, S16.2a-d)
    wc = wb.create_sheet("Clamping")
    FAX = "{T}*1000*COS(RADIANS(beta))/(2*mu*{r})"
    r2 = vert(wb, wc, [
        ("Ts_b7", "T_s = T_p i_var (ideal) Nm", "=Tp*i_low", "Nm"),
        ("Fs_req", "F_s,req = T_s cos(beta)/(2 mu r_s) N (S16.2)", "=" + FAX.format(T="Ts_b7", r="rs_low"), "N"),
        ("Fs_clamp", "F_clamp = S_clamp F_s,req N (relative form, S16.2)", "=S_cl*Fs_req", "N"),
        ("p_raw", "p_sec = F/(0.1 A_s) bar (no centrifugal or spring term, SPEC section 7(b))", "=Fs_clamp/(0.1*A_s)", "bar"),
        ("p_sec", "p_sec with the floor p_min,var (S16.2c)", "=MAX(p_raw,p_min)", "bar"),
        ("p_rng", "within CAL_S16_p_range (else INFO)", '=IF(AND(p_sec>=p_lo,p_sec<=p_hi),"PASS","INFO")', "-"),
        ("Fp_req", "F_p,req = T_p cos(beta)/(2 mu r_p,min) N", "=" + FAX.format(T="Tp", r="rp_min"), "N"),
        ("Fp_clamp", "F_p with S_clamp N", "=S_cl*Fp_req", "N"),
        ("m_p", "margin m_p = F_p,applied/F_p,req (S16.2a)", "=Fp_clamp/Fp_req", "-"), ("m_s", "margin m_s", "=Fs_clamp/Fs_req", "-"),
        ("crit", "critical pulley (min margin; equal margins when both carry S_clamp)", '=IF(m_p<m_s,"primary",IF(m_s<m_p,"secondary","equal"))', "-"),
        ("F_rel", "S16.2d relative: F = S_clamp |T_p| cos(beta)/(2 mu r_p) N", "=S_cl*" + FAX.format(T="Tp", r="rp_min"), "N"),
        ("F_abs", "S16.2d absolute: F = (|T_p| + alpha_abs T_p,max) cos(beta)/(2 mu r_p) N", "=" + FAX.format(T="(Tp+alpha_abs*Tp_max)", r="rp_min"), "N"),
        ("F_sel", "force by the safety switch (never combined)", '=IF(safety="absolute",F_abs,F_rel)', "N"),
        ("Fs_abs", "secondary, absolute: T_s = T_p/r_g, T_s,max = T_p,max/r_g (Fable 192(c); BACKLOG 221) N",
         "=" + FAX.format(T="((Tp+alpha_abs*Tp_max)/rg_low)", r="rs_low"), "N"),
        ("cp_bar", "P811 primary centrifugal term c_p omega^2/(0.1 A_p) at the check speed", "=cp_811*(n_811*PI()/30)^2/(0.1*Ap_811)", "bar"),
        ("cs_bar", "P811 secondary centrifugal term c_s omega^2/(0.1 A_s)", "=cs_811*(n_811*PI()/30)^2/(0.1*As_811)", "bar"),
        ("Fsp_s", "F_sp,s(x_s) = F_sp,s(x_s,max) + k_sp (x_s,max - x_s) N (S16.2b)", "=Fsp0+ksp*(x_smax-x_s)", "N"),
        ("F_cyl", "F = 0.1 A p + c omega^2 + F_sp for p = 20 bar on the P811 secondary N", "=0.1*As_811*20+cs_811*(n_811*PI()/30)^2+Fsp_s", "N"),
        ("p_back", "pressure recovered from F (round trip) bar", "=(F_cyl-cs_811*(n_811*PI()/30)^2-Fsp_s)/(0.1*As_811)", "bar")],
        "S16.2: B7 / book ch18 example (Low, T_p 250 Nm, A_s 87.04 cm2) and the P811 terms")
    r2 += 1
    wc.cell(row=r2, column=1, value="Secondary pressure map [bar] over the ratio map (rows of Geometry) and T_p (columns), floor p_min (S16.2c)")
    tps = (100.0, 175.0, 250.0)
    wc.cell(row=r2 + 1, column=1, value="r_p mm / T_p Nm")
    for j, t in enumerate(tps):
        mark_input(wc.cell(row=r2 + 1, column=2 + j, value=t))
    style_header(wc, r2 + 1, 1)
    for k in range(len(rmap)):
        r = r2 + 2 + k
        gr = m0 + k
        wc.cell(row=r, column=1, value=f"=Geometry!A{gr}")
        for j in range(len(tps)):
            col = chr(ord("B") + j)
            wc.cell(row=r, column=2 + j, value=f"=MAX(p_min,(S_cl*({col}${r2 + 1}*Geometry!B{gr}/Geometry!A{gr})*1000*COS(RADIANS(beta))/(2*mu*Geometry!B{gr}))/(0.1*A_s))")
    define_name(wb, "pmap_first", "Clamping", f"$B${r2 + 2}")

    # ------------------------------------------------------------------ ThrustRatio (S16.3)
    wt = wb.create_sheet("ThrustRatio")
    vert(wb, wt, [
        ("tau_s", "tau_s = T_s cos(beta)/(2 mu R_s F_s) at the clamp force (S16.3; = 1/S_clamp)", "=Ts_b7*1000*COS(RADIANS(beta))/(2*mu*rs_low*Fs_clamp)", "-"),
        ("tau_p", "tau_p = T_p cos(beta)/(2 mu R_p F_p)", "=Tp*1000*COS(RADIANS(beta))/(2*mu*rp_min*Fp_clamp)", "-"),
        ("kappa_map", "kappa map (L03-109 Figs 6.3-6.4; numeric map empty until BACKLOG 176(b))", NR, "-"),
        ("kappa", "kappa used (the synthetic constant of Inputs)", "=kappa_in", "-"),
        ("F_p_th", "F_p = kappa F_s N (S16.3)", "=kappa*Fs_clamp", "N"),
        ("kap_rng", "kappa inside the held range 0.57-1.75", '=IF(AND(kappa>=0.57,kappa<=1.75),"PASS","INFO")', "-")], "S16.3: thrust ratio (tests use a synthetic kappa)")

    # ------------------------------------------------------------------ RatioRate (S16.3a)
    wr = wb.create_sheet("RatioRate")
    wr["A1"] = "sigma_Ide bands (L03-096 Table 2.1): upper edge, c_m, c_n (x 1e-7), centre (interior edges 0.67, 0.88, 1.02, 1.39; outermost centres = CAL_S16_ratio_ends UD, OD, band centres not edges), sigma at centre"
    for j, h in enumerate(["band", "lower edge", "upper edge", "c_m", "c_n", "centre", "sigma at centre"], 1):
        wr.cell(row=2, column=j, value=h)
    style_header(wr, 2, 7)
    edges_up = [b[0] for b in M.SIGMA_BANDS[:-1]]
    for k, (up, cm, cn) in enumerate(M.SIGMA_BANDS):
        r = 3 + k
        wr.cell(row=r, column=1, value=k + 1)
        wr.cell(row=r, column=2, value="=rge_UD" if k == 0 else f"=C{r - 1}")
        wr.cell(row=r, column=3, value="=rge_OD" if up is None else up)
        mark_calibrate(wr.cell(row=r, column=4, value=cm)); mark_calibrate(wr.cell(row=r, column=5, value=cn))
        wr.cell(row=r, column=6, value="=rge_UD" if k == 0 else ("=rge_OD" if k == 4 else f"=(B{r}+C{r})/2"))
        wr.cell(row=r, column=7, value=f"=(D{r}*F{r}+E{r})*0.0000001")
    xs = [f"$F${3 + k}" for k in range(5)]
    ys = [f"$G${3 + k}" for k in range(5)]
    wr["A9"] = "sigma_Ide(r_omega): linear between band centres, constant beyond the outermost centres (Fable 192(a))"
    wr["A10"] = "r_omega"; wr["B10"] = "sigma_Ide 1/(N rad)"
    style_header(wr, 10, 2)
    for k, x in enumerate((0.4, 0.56, 0.67, 0.775, 0.88, 1.0, 1.2, 1.5, 2.0, 2.5)):
        r = 11 + k
        mark_input(wr.cell(row=r, column=1, value=x))
        wr.cell(row=r, column=2, value="=" + pw(f"A{r}", xs, ys))
    define_name(wb, "sig_first", "RatioRate", "$A$11")
    vert(wb, wr, [
        ("w_p", "omega_p rad/s", "=w_p_rpm*PI()/30", "rad/s"), ("r_om", "r_omega at the example point", 1.0, "-", "i"),
        ("sig_at", "sigma_Ide at r_omega", "=" + pw("r_om", xs, ys), "1/(N rad)"),
        ("dFp", "F_p - kappa F_s for F_p = 1.05 kappa F_s N", "=1.05*kappa*Fs_clamp-kappa*Fs_clamp", "N"),
        ("drw", "dr_omega/dt = sigma_Ide |omega_p| (F_p - kappa F_s) 1/s (S16.3a)", "=sig_at*ABS(w_p)*dFp", "1/s"),
        ("drw0", "dr_omega/dt at F_p = kappa F_s (must be 0)", "=sig_at*ABS(w_p)*(kappa*Fs_clamp-kappa*Fs_clamp)", "1/s"),
        ("Qsh", "Q_shift = A_pri (2 tan beta) dr_p/dt L/min (S16.3)", "=A_pri*2*TAN(RADIANS(beta))*drp_dt*60/1000000", "L/min"),
        ("cmm", "CMM ratio-rate form", "NOT_RUN: dropped from v1.0 (Fable NS-7); Carbone 2007 cited, not held; BACKLOG 176(a)", "-")], None, r_cav=23)

    # ------------------------------------------------------------------ Stresses (S16.4b, S16.4c, push force)
    wst = wb.create_sheet("Stresses")
    vert(wb, wst, [
        ("T1T2", "T_1 - T_2 = T/r N at the primary (S16.4b)", "=Tp*1000/rp_min", "N"),
        ("Fpush", "F_push = T_p/r_p - (T_1 - T_2) N for T_1 - T_2 = 0.8 T/r (Bosch model)", "=Tp*1000/rp_min-0.8*T1T2", "N"),
        ("S_rmax", "S_ring,max = (S_ring,min - rho_b v_b^2) e^(mu_1 phi_p) + rho_b v_b^2 N (S16.4c)",
         '=IF(ISBLANK(S_rmin),"NOT_RUN: S_ring,min needs Algorithm 2.3.1 (L03-109 pp.59-60), not built",(S_rmin-rho_b*v_b^2)*EXP(mu1*phi_p)+rho_b*v_b^2)', "N"),
        ("sig_ring", "sigma_ring = S_ring,max/A_b Pa", '=IF(ISNUMBER(S_rmax),S_rmax/A_b,"NOT_RUN")', "Pa"),
        ("Tlink", "T_link = T_1/n_links,par N (S16.4b)", "=T1_ch/npar", "N"),
        ("Wch", "W_ch(theta_wr) = W_ch,0 e^(mu theta_wr/sin beta) N (S16.4b, L03-096 eq. 4.10)", "=W0*EXP(mu_ch*th_wr/SIN(RADIANS(beta)))", "N"),
        ("belt_SN", "ring fatigue (CAL_S16_belt_SN)", "NOT_RUN: empty, Bosch does not publish", "-")], "S16.4: ring and chain terms")

    # ------------------------------------------------------------------ Orders (S16.4a, S16.4d)
    wo = wb.create_sheet("Orders")
    vert(wb, wo, [
        ("f1st", "f_1st = 2 pi r N/(60 p) Hz (S16.4a, L03-011 eq. 1)", "=2*PI()*r_ch*N_ch/(60*p_ch)", "Hz"),
        ("f_pub", "L03-011 highest noise peak at 1450 rpm", 1150.0, "Hz", "i"), ("f_dev", "f_1st vs published", "=f1st/f_pub-1", "-"),
        ("f_el", "element-passing frequency, p = b_e (pushbelt)", "=2*PI()*r_pol*N_ch/(60*b_e)", "Hz"),
        ("dv", "polygon delta v = [r - sqrt(r^2 - (p/2)^2)]/r x 100 % (S16.4d, pushbelt only)", "=(r_pol-SQRT(r_pol^2-(b_e/2)^2))/r_pol*100", "%"),
        ("dv_ok", "criterion 0.07 % (L03-007 eq. 3)", '=IF(dv<=0.07,"PASS","FAIL")', "-"),
        ("poly_ch", "chain polygon check", "none in v1.0 (Fable 192(d)): f_1st covers the link-pitch excitation", "-")], "S16.4a, S16.4d: orders")

    # ------------------------------------------------------------------ Efficiency (S16.5, S16.6)
    we = wb.create_sheet("Efficiency")
    pts = [[pk[k][0] for k in range(3)], [pk[k][1] for k in range(3)], [pk[k][2] for k in range(3)]]
    we["A1"] = "CAL_S16_traction_peak (L03-097 Fig. 3.1): r_g, nu_peak %, mu_peak"
    for k in range(3):
        for j in range(3):
            mark_calibrate(we.cell(row=2 + k, column=1 + j, value=pts[j][k]))
    xs_t = [f"$A${2 + k}" for k in range(3)]
    ys_n = [f"$B${2 + k}" for k in range(3)]
    ys_m = [f"$C${2 + k}" for k in range(3)]
    we["A6"] = "c(i_0) points (i ascending): i = 1/r_g at OD, TOP, LOW; c = 0.0176, 0.0134, 0.0174"
    ci = [("=1/rgp_OD", M.C_OF_I["OD"]), ("=1/rgp_TOP", M.C_OF_I["TOP"]), ("=1/rgp_LOW", M.C_OF_I["LOW"])]
    for k, (f, cv) in enumerate(ci):
        we.cell(row=7 + k, column=1, value=f); mark_calibrate(we.cell(row=7 + k, column=2, value=cv))
    we["A11"] = "F-v lines (L03-118): LOW v m/s, F_N N | OD v, F_N"
    for k, (v, f) in enumerate(M.FV_LINE["LOW"]):
        mark_calibrate(we.cell(row=12 + k, column=1, value=v)); mark_calibrate(we.cell(row=12 + k, column=2, value=f))
    for k, (v, f) in enumerate(M.FV_LINE["OD"]):
        mark_calibrate(we.cell(row=12 + k, column=4, value=v)); mark_calibrate(we.cell(row=12 + k, column=5, value=f))
    vert(wb, we, [
        ("nu_pk", "nu_peak(r_g at Low) % (linear in r_g, constant outside)", "=" + pw("rg_low", xs_t, ys_n), "%"),
        ("mu_pk", "mu_peak(r_g at Low)", "=" + pw("rg_low", xs_t, ys_m), "-"),
        ("slip_ok", "nu < nu_peak", '=IF(nu_pct<nu_pk,"PASS","FAIL")', "-"),
        ("c_i0", "c(i_0) at i = 1.5 (linear in i, constant outside; Fable 192(b))", "=" + pw("1.5", ["$A$7", "$A$8", "$A$9"], ["$B$7", "$B$8", "$B$9"]), "-"),
        ("c_Low", "c(i_0) at the Low ratio (r_g 0.405)", "=" + pw("(1/rg_low)", ["$A$7", "$A$8", "$A$9"], ["$B$7", "$B$8", "$B$9"]), "-"),
        ("FN", "F_N = c(i_0) F_ax,s at Low N", "=c_Low*Fs_req", "N"),
        ("FN_lim", "F-v line LOW limit at v (log-log; outside the points NOT_RUN) N", "=" + pw_log("v_fv", ["$A$12", "$A$13", "$A$14"], ["$B$12", "$B$13", "$B$14"]), "N"),
        ("FN_lim_od", "F-v line OD limit at v = 8 m/s N", "=" + pw_log("8", ["$D$12", "$D$13"], ["$E$12", "$E$13"]), "N"),
        ("fv_st", "F_N inside the failure line", '=IF(ISNUMBER(FN_lim),IF(FN<=FN_lim,"PASS","FAIL"),"NOT_RUN")', "-"),
        ("eta", "eta_var = (1 - r_g T_loss/T_p)(1 - nu) (S16.6)", '=IF(ISBLANK(T_loss),"NOT_RUN: T_loss empty until digitised (BACKLOG 191)",(1-rg_low*T_loss/Tp)*(1-nu_pct/100))', "-"),
        ("eta_map", "CAL_S16_eta_map (Fig. 4.1, peaks 0.93-0.94)", "NOT_RUN: empty until digitised (BACKLOG 191)", "-"),
        ("eta_id", "identity: eta at T_loss = 5 Nm, nu 1 %", "=(1-rg_low*5/Tp)*(1-0.01)", "-"),
        ("p_clamp", "p_clamp for S18 step 5 (the secondary clamping pressure) bar", "=p_sec", "bar"),
        ("P_pump", "P_pump = p_clamp Q_pump/eta_pump W (S18.5)", "=p_clamp*100000*(Q_pump/60000)/eta_pump", "W")], None, r_cav=17)

    # ------------------------------------------------------------------ LaunchGear
    wl = wb.create_sheet("LaunchGear")
    vert(wb, wl, [
        ("belt_lo", "belt mode overall ratio, low end i_var,min i_fd", "=imin*i_fd", "-"), ("belt_hi", "belt mode overall ratio, high end i_var,max i_fd", "=imax*i_fd", "-"),
        ("belt_cov", "belt coverage", "=belt_hi/belt_lo", "-"), ("g_launch", "launch gear overall ratio i_lg i_fd (i_lg = factor x i_var,max)", "=lg_f*imax*i_fd", "-"),
        ("ov_lo", "overall envelope low end", "=MIN(belt_lo,g_launch)", "-"), ("ov_hi", "overall envelope high end", "=MAX(belt_hi,g_launch)", "-"),
        ("ov_cov", "overall coverage", "=ov_hi/ov_lo", "-"), ("gain", "coverage gain over the belt (B7 +15 %, Low)", "=ov_cov/belt_cov", "-"),
        ("vsw", "launch gear below (per pack) km/h", "=v_sw", "km/h")], "Step 7: launch-gear envelope (builder reading of the union, BACKLOG)")

    # ------------------------------------------------------------------ Toroidal (S16.9a-f)
    wo2 = wb.create_sheet("Toroidal")
    wo2["A1"] = "S16.9a-b cavity (Tanaka-99, ch20): r_0, k_0, theta_0 from Inputs; no pack"
    for j, h in enumerate(["phi deg", "r_1 mm", "r_3 mm", "i_v", "r_2 mm", "omega_sp/omega_1", "mu_app (S16.9d)", "Q_req N (S16.9c)", "F_cam N", "Q_act N", "psi"], 1):
        wo2.cell(row=2, column=j, value=h)
    style_header(wo2, 2, 11)
    for k, ph in enumerate(tor["phis"]):
        r = 3 + k
        mark_input(wo2.cell(row=r, column=1, value=ph))
        wo2.cell(row=r, column=2, value=f"=r_cav*(1+k_off-COS(RADIANS(A{r})))")
        wo2.cell(row=r, column=3, value=f"=r_cav*(1+k_off-COS(RADIANS(2*theta_0-A{r})))")
        wo2.cell(row=r, column=4, value=f"=C{r}/B{r}")
        wo2.cell(row=r, column=5, value="=r_cav*SIN(RADIANS(theta_0))")
        wo2.cell(row=r, column=6, value=f"=SIN(RADIANS(A{r}))-(B{r}/E{r})*COS(RADIANS(theta_0))")
        wo2.cell(row=r, column=7, value=f"=TAN(RADIANS(th_cam))*SIN(RADIANS(A{r}))*R_cam/B{r}")
        wo2.cell(row=r, column=8, value=f"=T_in_t*1000/(Xc*Xr*mu_des*B{r})")
        wo2.cell(row=r, column=9, value="=T_in_t*1000/(R_cam*TAN(RADIANS(th_cam)))")
        wo2.cell(row=r, column=10, value=f"=I{r}/(SIN(RADIANS(A{r}))*Xc*Xr)")
        wo2.cell(row=r, column=11, value=f"=J{r}/H{r}")
    define_name(wb, "tor_first", "Toroidal", "$A$3")
    vert(wb, wo2, [
        ("a_star", "alpha* = theta_0 - acos(r_0/r_t), r_t = r_0 (1 + k_0) deg (S16.9c, L03-059 eq. 31)", "=theta_0-DEGREES(ACOS(1/(1+k_off)))", "deg"),
        ("psi_ok", "psi at phi = theta_0 - alpha* vs CAL_S16_psi_min (constant design mu)",
         "=(T_in_t*1000/(R_cam*TAN(RADIANS(th_cam)))/(SIN(RADIANS(theta_0-a_star))*Xc*Xr))/(T_in_t*1000/(Xc*Xr*mu_des*r_cav*(1+k_off-COS(RADIANS(theta_0-a_star)))))", "-"),
        ("psi_chk", "psi check: psi >= CAL_S16_psi_min (FAILS on the illustrative cavity at mu 0.06, ERRATA 2026-11-07 [A] S16)", '=IF(psi_ok>=psi_min,"PASS","FAIL")', "-"),
        ("mu_eq52", "mu_max (eq. 52, Santotrac-50) at sigma_0, U, T, k, spin",
         f"={mm[0]}+{mm[1]}*sig0+({mm[2]})*sig0^2+({mm[3]})*U_t+{mm[4]}*U_t^2+({mm[5]})*T_C+({mm[6]})*k_ell+({mm[7]})*spin_t", "-"),
        ("mu_lim", "f mu_max, f = CAL_S16_applied_fraction", "=f_app*mu_eq52", "-"),
        ("hertz", "Hertz p_H (a*, b* by k: L03-059 Table I held, not yet transcribed, BACKLOG 248)", "NOT_RUN: a*, b* (L03-059 Table I) not yet transcribed, BACKLOG 248; film S20.2 not imported", "GPa"),
        ("brinell", "brinell flag at 4 GPa (3.45-4.14 beside it): flag for p_H = 4.5 GPa", '=IF(4.5>4,"FLAG","ok")', "-"),
        ("K2_f", "K_2 = 4.80e6 (1 - F)^-1.37 (1 + F)^-5.63 for 1 < k < 20 (S16.9f)", '=IF(AND(k_ell>1,k_ell<20),4800000*(1-F_tor)^(-1.37)*(1+F_tor)^(-5.63),"NOT_RUN")', "-"),
        ("L10_M", "L_10 = K_4 K_2^0.9 Q^-3 rho^-6.3 |R|^-0.9 (Mcycles)", "=K4_cal*K2_f^0.9*Q_t^(-3)*rho_t^(-6.3)*ABS(R_t)^(-0.9)", "Mcycles"),
        ("H_h", "H = L 10^6/(v n 60) h", "=L10_M*1000000/(v_cyc*n_t*60)", "h"),
        ("H_sys", "system life (H^-e + H^-e)^(-1/e), e = 10/9, two identical bodies", "=(2*H_h^(-10/9))^(-0.9)", "h")], None, r_cav=8)

    # ------------------------------------------------------------------ Benchmark
    wbm = wb.create_sheet("Benchmark")
    wbm["A1"] = "Benchmark runs (04_Benchmarks/benchmarks.json, sheet S16)"
    if entries:
        # run record (module values) with the deviation and status as live formulas (Fable-2 236(e)); I, J: numeric tolerance or range ends
        h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note", "Tol (rel) / lo", "hi"]
        for j, x in enumerate(h, 1):
            wbm.cell(row=3, column=j, value=x)
        style_header(wbm, 3, len(h))
        r = 4
        for e in entries:
            for ck in e["checks"]:
                tol = ck["tolerance"]
                ours, pub = ck["ours"], ck["public"]
                vals = [e["application"], ck["name"], ours, pub, None, tol, None, ck["note"]]
                for j, v in enumerate(vals, 1):
                    wbm.cell(row=r, column=j, value=str(v) if isinstance(v, (dict, list, tuple)) else v)
                if ours is None:
                    wbm.cell(row=r, column=7, value="NOT_RUN")
                elif isinstance(tol, str) and tol.startswith("±"):
                    wbm.cell(row=r, column=9, value=float(tol[1:].replace("%", "").strip()) / 100.0)
                    wbm.cell(row=r, column=5, value=f"=C{r}/D{r}-1")
                    wbm.cell(row=r, column=7, value=f'=IF(ABS(E{r})<=I{r},"PASS","FAIL")')
                elif isinstance(tol, str) and tol.startswith("["):
                    lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
                    wbm.cell(row=r, column=9, value=lo); wbm.cell(row=r, column=10, value=hi)
                    wbm.cell(row=r, column=7, value=f'=IF(AND(OR(I{r}="",C{r}>=I{r}),OR(J{r}="",C{r}<=J{r})),"PASS","FAIL")')
                elif isinstance(ours, bool):
                    wbm.cell(row=r, column=7, value=f'=IF(C{r},"PASS","FAIL")')
                else:
                    wbm.cell(row=r, column=7, value=ck["status"])
                r += 1
        wbm.column_dimensions["B"].width = 60
        wbm.column_dimensions["H"].width = 80
    write_calibrations(wb.create_sheet("Calibrations"), M.CALIBRATIONS)
    wb._sheets.sort(key=lambda w: ORDER.index(w.title))
    wb.layout = {"map_first": m0, "map_n": len(rmap), "pmap_first": r2 + 2, "pmap_cols": len(tps)}
    wb.save(path)
    return wb, R


def save(path=OUT, entries=None):
    wb, R = build(path, entries)
    return path, R


if __name__ == "__main__":
    print(save()[0])
