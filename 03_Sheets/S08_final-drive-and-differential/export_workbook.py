"""Writes S08_final-drive-and-differential.xlsx from the module (SPEC v0.1.3 tab list incl. Imports). Live formulas: S08.1b presize
(at the converged iterate of the module's loop), the pitch-cone tangency
(given the solved β_m2, with the r_1 residual as a live check), S08.2 forces drive/coast, the virtual cylindrical pair of the Rating
tab, S08.3 differential with the washer annulus, S08.4 LSD with preload, Settings. The S04-engine results on the virtual pair and
the differential tooth checks are imported results (RULINGS round 8, 'Imported results'): plain numbers on the Imports tab with source
sheet, version, run id and date; the Rating and Differential cells link to them. No S04 engine is re-implemented here."""
import datetime as dt
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s08_final_drive_differential as M  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402

OUT = os.path.join(HERE, "S08_final-drive-and-differential.xlsx")


def build(entries=None):
    c = M.illustrative_case()
    R = M.run(c)
    g, PS = R["geometry"], R["presize"]
    wb = Workbook()
    ws = wb.active; ws.title = "Cover"
    write_cover(ws, code="S08", title="Final drive and differential", version=M.VERSION,
                purpose="Tooth counts, preliminary ring-gear size (S08.1), hypoid pitch-cone geometry, mesh forces drive/coast (S08.2), "
                        "rating on the ISO 10300 virtual cylindrical pair with S04's engine, open differential (S08.3), ramp LSD bias ratio (S08.4), settings.",
                inputs="Illustrative B1-type rear axle: 617 Nm × 2.66 × 3.73 from pack B1; offset, angles, differential and LSD data illustrative",
                benchmark="see Benchmark tab (run_benchmark.py): G31.75 hypoid geometry, L09-034 ramp-LSD bias ratio and backlash default vs L07-097 PASS; B1/B6, LSD pack and published stress example NOT_RUN. LSD tab reports T_lock and TBR for both preload arrangements (between_gears sum, grounded maximum; Fable 188(d)).",
                open_cals=[k.name for k in M.list_calibrations()], equations=["S08.1", "S08.1a", "S08.1b", "S08.2", "S08.3", "S08.4"],
                module="s08_final_drive_differential.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 7 par. 162, round 8 par. 187/188, Fable 188(d), round 9 par. 196/198; BACKLOG 162/187/188/206")
    wi = wb.create_sheet("Inputs")
    L, d = c["lsd"], c["diff"]
    rows = [("z_1", R["z1"], "–", "step 1 choice", "i"), ("z_2", R["z2"], "–", "", "i"), ("T_1", R["T1"], "Nm", "617 × 2.66 × 0.95 (pack B1)", "i"),
            ("a_hyp", c["a_hyp"], "mm", "hypoid offset (illustrative)", "i"), ("beta_m1", c["beta_m1"], "°", "pinion mean spiral angle", "i"),
            ("delta_2", c["delta2"], "°", "wheel pitch angle (design input, BACKLOG 162(a))", "i"), ("b_2", c["b2"], "mm", "wheel face width", "i"),
            ("alpha_nD", c["alpha_nD"], "°", "drive-flank pressure angle (20°, L09-016 p. 56)", "i"), ("alpha_nC", c["alpha_nC"], "°", "coast-flank pressure angle (20°, L09-016 p. 56)", "i"),
            ("sig_HP", c["sigma_HP"], "MPa", "presize allowable (S04 default × CAL_S08_hypoid_derate)", "i"), ("psi_b", c["psi"], "–", "b/d_e2", "i"),
            ("Z_E", 189.8, "√MPa", "steel/steel", "i"), ("K_pre", M.cal("CAL_S08_K_presize"), "–", "CAL_S08_K_presize", "c"),
            ("Z_I", M.cal("CAL_S08_ZI_fit"), "–", "CAL_S08_ZI_fit", "c"),
            ("m_mn", g["m_mn"], "mm", "mean normal module (module fixed point on d_e2)", "i"), ("beta_m2", g["beta_m2"], "°", "solved by the module", "i"),
            ("n_pin", d["n_pin"], "–", "differential pinion gears", "i"), ("r_pin", d["r_pin"], "mm", "pin force radius", "i"),
            ("d_pin", d["d_pin"], "mm", "pin diameter", "i"), ("pin_span", d["pin_span"], "mm", "free pin span between the case bores (input); lever = half (RULINGS round 7 par. 162(d))", "i"),
            ("alpha_d", d["alpha"], "°", "differential gear pressure angle", "i"), ("z_side", d["z_side"], "–", "", "i"), ("z_pin", d["z_pin"], "–", "", "i"),
            ("D_o", d["D_o"], "mm", "side-gear thrust washer outer diameter (input)", "i"), ("D_i", d["D_i"], "mm", "side-gear thrust washer inner diameter (input)", "i"),
            ("A_wp", d["A_washer_pin"], "mm²", "pinion-gear washer", "i"),
            ("th_dr", L["theta_drive"], "°", "θ_drive", "i"), ("th_co", L["theta_coast"], "°", "θ_coast", "i"), ("n_f", L["n_f"], "–", "clutch face pairs per pack", "i"),
            ("R_oc", L["R_o"], "mm", "clutch annulus outer radius R_o (input)", "i"), ("r_ic", L["r_i"], "mm", "clutch annulus inner radius r_i (input)", "i"),
            ("arr", L["preload_arrangement"], "–", "preload_arrangement: between_gears (default, sum) or grounded (maximum); SPEC §3", "i"), ("r_ramp", L["r_ramp"], "mm", "ramp radius", "i"),
            ("T_pre", L["T_pre"], "Nm", "LSD preload, total across the differential", "i"), ("mu_LSD", M.cal("CAL_S08_mu_LSD"), "–", "CAL_S08_mu_LSD", "c"),
            ("coast_frac", c["coast_frac"], "–", "CAL_S08_coast_frac: coast torque as share of drive (illustrative, builder mark)", "c"),
            ("rate_frac", c["rate_frac"], "–", "CAL_S08_rate_frac: rating torque as share of T_1 (illustrative, builder mark)", "c"),
            ("corner_frac", c["corner_frac"], "–", "CAL_S08_corner_frac: cornering torque share of T_2 for the differential fatigue check (used by the module; the S_F fatigue values are imports)", "c"),
            ("life_h", c["life_h"], "h", "CAL_S08_life_h: life for the differential fatigue cycle count (used by the module; import)", "c"), ("n_rate", c["n1_rating"], "rpm", "pinion speed for the rating", "i"),
            ("N_cyc", c["N1"], "cycles", "pinion load cycles for the rating", "i"),
            ("sHlim_base", R["rating"]["sigma_Hlim_used"] / R["rating"]["derate"], "MPa", "S04 default sigma_H,lim before the hypoid derate", "i"),
            ("derate", M.cal("CAL_S08_hypoid_derate"), "–", "CAL_S08_hypoid_derate (carries Z_Hyp)", "c"),
            ("mu_low", c["mu_low"], "–", "low-mu side friction (illustrative)", "i"), ("W_low", c["W_low"], "N", "low-mu side wheel load (illustrative)", "i"),
            ("bl_cal", M.cal("CAL_S08_backlash"), "mm", "CAL_S08_backlash", "c"),
            ("uv_pre", PS["u_v"], "–", "u_v = d_v2/d_v1 at the converged iterate of the S08.1b loop (module solver output)", "i"),
            ("beta_m2_pre", PS["beta_m2"], "°", "β_m2 at the converged iterate of the S08.1b loop (module solver output)", "i"),
            ("eps_a_pre", PS["factors"]["eps_alpha"], "–", "CAL_S03_eps_prelim ε_α (CAL_S08_presize_factors)", "c"),
            ("eps_b_pre", PS["factors"]["eps_beta"], "–", "CAL_S03_eps_prelim ε_β (CAL_S08_presize_factors)", "c"),
            ("t_B1", c.get("t_B1"), "mm", "pinion mounting distance (optional user input, L09-032 Table 1.2.3; illustrative value)", "i"),
            ("t_B2", c.get("t_B2"), "mm", "ring-gear mounting distance (optional user input; illustrative value)", "i")]
    for j, h in enumerate(["Name", "Value", "Unit", "Note"], 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 4)
    for r, (nm, v, u, n, k) in enumerate(rows, start=2):
        wi.cell(row=r, column=1, value=nm); cl = wi.cell(row=r, column=2, value=v); wi.cell(row=r, column=3, value=u); wi.cell(row=r, column=4, value=n)
        (mark_calibrate if k == "c" else mark_input)(cl)
        define_name(wb, nm, "Inputs", f"$B${r}")
    wi.column_dimensions["D"].width = 52

    wg = wb.create_sheet("Geometry")
    F = [("T_2 = T_1 z_2/z_1 Nm", "=T_1*z_2/z_1", "T_2g"),
         ("d_e2 presize (S08.1b, at the converged u_v, β_m2 of the loop) mm",
          "=(2000*T_2g*K_pre*(uv_pre+1)*Zprod_pre^2*COS(RADIANS(delta_2))*COS(RADIANS(beta_m1))/COS(RADIANS(beta_m2_pre))"
          "/(psi_b*(1-psi_b*SIN(RADIANS(delta_2)))^2*sig_HP^2))^(1/3)", "de2_pre"),
         ("r_m2 = m_mn z_2/(2 cos β_m2)", "=m_mn*z_2/(2*COS(RADIANS(beta_m2)))", "rm2_mean"),
         ("r_m1 target = m_mn z_1/(2 cos β_m1)", "=m_mn*z_1/(2*COS(RADIANS(beta_m1)))", "rm1_mean"),
         ("ζ_mp = β_m1 − β_m2 °", "=beta_m1-beta_m2", "zeta_mp"),
         ("φ: tan φ = tan ζ sin δ_2 °", "=DEGREES(ATAN(TAN(RADIANS(zeta_mp))*SIN(RADIANS(delta_2))))", "phi_ax"),
         ("δ_1: sin δ_1 = cos φ cos δ_2 °", "=DEGREES(ASIN(COS(RADIANS(phi_ax))*COS(RADIANS(delta_2))))", "delta_1"),
         ("r_1 from tangency mm", "=ABS(a_hyp-rm2_mean*SIN(RADIANS(phi_ax)))*SQRT(1+TAN(RADIANS(delta_2))^2/SIN(RADIANS(phi_ax))^2)", "r1_tan"),
         ("residual r_1 − r_m1 (live check ≈ 0) mm", "=r1_tan-rm1_mean", "res_r1"),
         ("R_m1 = r_m1/sin δ_1 mm", "=rm1_mean/SIN(RADIANS(delta_1))", "Rcone_m1"),
         ("R_m2 = r_m2/sin δ_2 mm", "=rm2_mean/SIN(RADIANS(delta_2))", "Rcone_m2"),
         ("d_e2 = 2 (R_m2 + b_2/2) sin δ_2 mm", "=2*(Rcone_m2+b_2/2)*SIN(RADIANS(delta_2))", "d_e2"),
         ("d_m1 mm", "=2*rm1_mean", "d_m1"), ("d_m2 mm", "=2*rm2_mean", "d_m2"),
         ("presize β_v = (β_m1 + β_m2)/2 ° (CAL_S08_beta_v)", "=(beta_m1+beta_m2_pre)/2", "bv_pre"),
         ("presize α_t = atan(tan α_n/cos β_v) °", "=DEGREES(ATAN(TAN(RADIANS(alpha_nD))/COS(RADIANS(bv_pre))))", "at_pre"),
         ("presize β_b = asin(sin β_v cos α_n) °", "=DEGREES(ASIN(SIN(RADIANS(bv_pre))*COS(RADIANS(alpha_nD))))", "bb_pre"),
         ("presize Z_H = sqrt(2 cos β_b cos α_t/(cos² α_t sin α_t))", "=SQRT(2*COS(RADIANS(bb_pre))*COS(RADIANS(at_pre))/(COS(RADIANS(at_pre))^2*SIN(RADIANS(at_pre))))", "ZH_pre"),
         ("presize Z_ε (ε_β ≥ 1: sqrt(1/ε_α))", "=IF(eps_b_pre<1,SQRT((4-eps_a_pre)/3*(1-eps_b_pre)+eps_b_pre/eps_a_pre),SQRT(1/eps_a_pre))", "Zeps_pre"),
         ("presize Z_β = 1/sqrt(cos β_v)", "=1/SQRT(COS(RADIANS(bv_pre)))", "Zbeta_pre"),
         ("presize Z_E Z_H Z_ε Z_β", "=Z_E*ZH_pre*Zeps_pre*Zbeta_pre", "Zprod_pre")]
    for r, (lab, f, nm) in enumerate(F, start=1):
        wg.cell(row=r, column=1, value=lab); wg.cell(row=r, column=2, value=f)
        define_name(wb, nm, "Geometry", f"$B${r}")
    F2 = [("E/d_e2 (offset ratio, INFO beside L09-016 p. 56: optimum 10–15 %, 'low efficiency' above 20 %)", "=a_hyp/d_e2", "E_ratio"),
          ("hypoid-oil flag (E > 0.05 d_e2: additives required, L09-016 p. 56; 0 < E ≤ 0.05 d_e2: INFO, L09-013 p. 71)",
           '=IF(a_hyp<=0,"spiral bevel (E = 0): no hypoid-oil flag",IF(a_hyp>0.05*d_e2,"hypoid oil with additives required (E > 0.05 d_e2, L09-016 p. 56); class from S20 step 5","INFO: correct high-pressure hypoid oil is mandatory (L09-013 p. 71; no threshold held)"))', "oil_flag")]
    for k, (lab, f, nm) in enumerate(F2, start=len(F) + 1):
        wg.cell(row=k, column=1, value=lab); wg.cell(row=k, column=2, value=f)
        define_name(wb, nm, "Geometry", f"$B${k}")
    wg.cell(row=len(F) + len(F2) + 2, column=1, value="S08.1-AGMA d_e2 (Z_I = CAL_S08_ZI_fit): NOT_RUN, no held I chart (alternative route; presize_de2_agma in the module)")
    wg.column_dimensions["A"].width = 44

    wf = wb.create_sheet("Forces")
    wf["A1"] = "S08.2 forces N (+F_a away from the pitch apex = out of mesh; +F_r separating). Wheel takes the opposite flank."
    hdr = ["Case", "T_1 Nm", "α_n °", "sign s", "F_t1", "F_a1", "F_r1", "F_t2", "F_a2", "F_r2", "T_2/T_1", "pinion out of mesh"]
    for j, h in enumerate(hdr, 1):
        wf.cell(row=3, column=j, value=h)
    style_header(wf, 3, len(hdr))
    for r, (case, T, a, s) in enumerate((("drive (concave)", "=T_1", "=alpha_nD", 1), ("coast (convex)", "=T_1*coast_frac", "=alpha_nC", -1)), start=4):
        wf.cell(row=r, column=1, value=case); wf.cell(row=r, column=2, value=T); wf.cell(row=r, column=3, value=a); wf.cell(row=r, column=4, value=s)
        wf.cell(row=r, column=5, value=f"=2000*B{r}/d_m1")
        Fn = f"(E{r}/(COS(RADIANS(C{r}))*COS(RADIANS(beta_m1))))"
        wf.cell(row=r, column=6, value=f"=(E{r}/COS(RADIANS(beta_m1)))*(TAN(RADIANS(C{r}))*SIN(RADIANS(delta_1))+D{r}*SIN(RADIANS(beta_m1))*COS(RADIANS(delta_1)))")
        wf.cell(row=r, column=7, value=f"=(E{r}/COS(RADIANS(beta_m1)))*(TAN(RADIANS(C{r}))*COS(RADIANS(delta_1))-D{r}*SIN(RADIANS(beta_m1))*SIN(RADIANS(delta_1)))")
        wf.cell(row=r, column=8, value=f"={Fn}*COS(RADIANS(C{r}))*COS(RADIANS(beta_m2))")
        wf.cell(row=r, column=9, value=f"=(H{r}/COS(RADIANS(beta_m2)))*(TAN(RADIANS(C{r}))*SIN(RADIANS(delta_2))-D{r}*SIN(RADIANS(beta_m2))*COS(RADIANS(delta_2)))")
        wf.cell(row=r, column=10, value=f"=(H{r}/COS(RADIANS(beta_m2)))*(TAN(RADIANS(C{r}))*COS(RADIANS(delta_2))+D{r}*SIN(RADIANS(beta_m2))*SIN(RADIANS(delta_2)))")
        wf.cell(row=r, column=11, value=f"=H{r}*d_m2/2000/B{r}")
        wf.cell(row=r, column=12, value=f'=IF(F{r}>0,"yes","no")')

    wr = wb.create_sheet("Rating")
    rt = R["rating"]
    wr["A1"] = "Step 5: virtual cylindrical pair (ISO 10300-1 form; live) and the S04 (ISO 6336) results on it (imported, see Imports)"
    V = [("T_rate = T_1 × rate_frac Nm", "=T_1*rate_frac", "T_rate"),
         ("d_v1 = d_m1/cos δ_1 mm (L09-032 p. 9)", "=d_m1/COS(RADIANS(delta_1))", "d_v1"),
         ("d_v2 = d_m2/cos δ_2 mm", "=d_m2/COS(RADIANS(delta_2))", "d_v2"),
         ("β_v = (β_m1 + β_m2)/2 ° (CAL_S08_beta_v, unverified)", "=(beta_m1+beta_m2)/2", "beta_v"),
         ("z_v1 = d_v1 cos β_v/m_mn", "=d_v1*COS(RADIANS(beta_v))/m_mn", "z_v1"),
         ("z_v2 = d_v2 cos β_v/m_mn", "=d_v2*COS(RADIANS(beta_v))/m_mn", "z_v2"),
         ("b_v = b_2 mm", "=b_2", "b_v"),
         ("T factor = d_v1/d_m1", "=d_v1/d_m1", "T_factor"),
         ("n factor = d_m1/d_v1", "=d_m1/d_v1", "n_factor"),
         ("T_v1 = T_rate × T factor Nm", "=T_rate*T_factor", "T_v1"),
         ("n_v1 = n_rate × n factor rpm", "=n_rate*n_factor", "n_v1"),
         ("derate applied (a_hyp > 0)", "=IF(a_hyp>0,derate,1)", "derate_used"),
         ("σ_H,lim used = base × derate MPa", "=sHlim_base*derate_used", "sHlim_used")]
    for r, (lab, f, nm) in enumerate(V, start=3):
        wr.cell(row=r, column=1, value=lab); wr.cell(row=r, column=2, value=f)
        define_name(wb, nm, "Rating", f"$B${r}")
    r0 = 3 + len(V) + 1
    wr.cell(row=r0, column=1, value="S04 engine on the virtual pair (links to the Imports tab; AGMA I/J route NOT_RUN)")
    for r, k in enumerate(("S_H1", "S_H2", "S_F1", "S_F2", "sigma_H1", "sigma_F1", "sigma_F2", "K_v"), start=r0 + 1):
        wr.cell(row=r, column=1, value=k); wr.cell(row=r, column=2, value=f"=imp_{k}")
    wr.cell(row=r0 + 9, column=1, value="agma"); wr.cell(row=r0 + 9, column=2, value=rt["agma"])
    wr.column_dimensions["A"].width = 56

    wd = wb.create_sheet("Differential")
    D = [("T_case = T_2 Nm", "=T_2g", "T_case"), ("T_side = T_case/2 Nm", "=T_case/2", None),
         ("F_pin = T_case/(n_pin r_pin) N (S08.3)", "=T_case*1000/(n_pin*r_pin)", "F_pin"),
         ("τ_pin = 2F_pin/(π d²) MPa", "=2*F_pin/(PI()*d_pin^2)", "tau_pin"),
         ("lever l = pin_span/2 mm", "=pin_span/2", "l_pin"),
         ("σ_b,pin = 32 F_pin l/(π d³) MPa", "=32*F_pin*l_pin/(PI()*d_pin^3)", "sigb_pin"),
         ("δ_pin = atan(z_pin/z_side) °", "=DEGREES(ATAN(z_pin/z_side))", "delta_p"),
         ("F_t per mesh = F_pin/2 N", "=F_pin/2", "Ft_mesh"),
         ("side-gear thrust n_pin F_t tan α cos δ_pin N", "=n_pin*Ft_mesh*TAN(RADIANS(alpha_d))*COS(RADIANS(delta_p))", "Fa_side"),
         ("pinion-gear thrust 2 F_t tan α sin δ_pin N", "=2*Ft_mesh*TAN(RADIANS(alpha_d))*SIN(RADIANS(delta_p))", "Fa_pg"),
         ("side washer annulus A = π (D_o² − D_i²)/4 mm²", "=PI()*(D_o^2-D_i^2)/4", "A_ws"),
         ("side washer pressure MPa", "=Fa_side/A_ws", "p_ws"), ("pinion washer pressure MPa", "=Fa_pg/A_wp", "p_wp")]
    for r, (lab, f, nm) in enumerate(D, start=1):
        wd.cell(row=r, column=1, value=lab); wd.cell(row=r, column=2, value=f)
        if nm:
            define_name(wb, nm, "Differential", f"$B${r}")
    dg = R["diff_gears"]
    wd["A16"] = "tooth checks (S04 on the virtual straight-bevel pair; links to the Imports tab)"
    wd["A17"] = "S_F,static pinion gear / side gear"; wd["B17"] = "=imp_SFs_pin"; wd["C17"] = "=imp_SFs_side"
    wd["D17"] = '=IF(MIN(B17,C17)>=SF_static,"PASS","FAIL")'; wd["A18"] = "CAL_S08_SF_static"; wd["B18"] = M.cal("CAL_S08_SF_static")
    mark_calibrate(wd["B18"]); define_name(wb, "SF_static", "Differential", "$B$18")
    if dg["fatigue"]:
        wd["A19"] = "S_F fatigue (diff-action spectrum)"; wd["B19"] = "=imp_SFf_pin"; wd["C19"] = "=imp_SFf_side"
    wd.column_dimensions["A"].width = 46

    wl = wb.create_sheet("LSD")
    hdr = ["Mode", "T_case Nm", "θ °", "T_c per pack Nm (S08.4)", "T_ramp = 2 T_c Nm", "x = T_ramp/T_case", "TBR, no preload",
           "T_lock between_gears = T_pre + 2 T_c Nm", "TBR between_gears", "T_lock grounded = max(T_pre, 2 T_c) Nm", "TBR grounded",
           "T_lock selected (preload_arrangement)", "TBR(T_case) selected = (T_case + T_lock)/(T_case − T_lock)"]
    for j, h in enumerate(hdr, 1):
        wl.cell(row=1, column=j, value=h)
    style_header(wl, 1, len(hdr))
    wl["A5"] = "r_m = (2/3)(R_o³ − r_i³)/(R_o² − r_i²) mm (S08.4, L09-034 eq. 28)"; wl["B5"] = "=(2/3)*(R_oc^3-r_ic^3)/(R_oc^2-r_ic^2)"
    define_name(wb, "r_mc", "LSD", "$B$5")
    for r, (mode, T, th) in enumerate((("drive", "=T_2g", "=th_dr"), ("coast", "=T_2g*coast_frac", "=th_co")), start=2):
        wl.cell(row=r, column=1, value=mode); wl.cell(row=r, column=2, value=T); wl.cell(row=r, column=3, value=th)
        wl.cell(row=r, column=4, value=f"=n_f*mu_LSD*r_mc*B{r}/(2*r_ramp*TAN(RADIANS(C{r})))")
        wl.cell(row=r, column=5, value=f"=2*D{r}")
        wl.cell(row=r, column=6, value=f"=E{r}/B{r}")
        wl.cell(row=r, column=7, value=f'=IF(E{r}<B{r},(B{r}+E{r})/(B{r}-E{r}),"spool")')
        wl.cell(row=r, column=8, value=f"=T_pre+E{r}")
        wl.cell(row=r, column=9, value=f'=IF(H{r}<B{r},(B{r}+H{r})/(B{r}-H{r}),"spool")')
        wl.cell(row=r, column=10, value=f"=MAX(T_pre,E{r})")
        wl.cell(row=r, column=11, value=f'=IF(J{r}<B{r},(B{r}+J{r})/(B{r}-J{r}),"spool")')
        wl.cell(row=r, column=12, value=f'=IF(arr="grounded",J{r},H{r})')
        wl.cell(row=r, column=13, value=f'=IF(arr="grounded",K{r},I{r})')
    for nm, col, row in (("Tc_drive", "D", 2), ("Tramp_drive", "E", 2), ("TBR_drive", "G", 2), ("Tlock_drive", "L", 2), ("TBRpre_drive", "M", 2),
                         ("TlockBG_drive", "H", 2), ("TBRBG_drive", "I", 2), ("TlockGR_drive", "J", 2), ("TBRGR_drive", "K", 2),
                         ("Tc_coast", "D", 3), ("Tramp_coast", "E", 3), ("TBR_coast", "G", 3), ("Tlock_coast", "L", 3), ("TBRpre_coast", "M", 3),
                         ("TlockBG_coast", "H", 3), ("TBRBG_coast", "I", 3), ("TlockGR_coast", "J", 3), ("TBRGR_coast", "K", 3)):
        define_name(wb, nm, "LSD", f"${col}${row}")
    wl["A6"] = "split-μ traction F = μ_low W (1 + TBR, no preload) N"; wl["B6"] = '=IF(ISNUMBER(TBR_drive),mu_low*W_low*(1+TBR_drive),"spool")'
    define_name(wb, "F_splitmu", "LSD", "$B$6")
    wl["A8"] = ("T_c is per clutch pack (n_f face pairs of that pack); T_pre is the total across the differential. Both preload arrangements are reported "
                "(Fable 188(d)): between_gears (spring between the side gears, default) T_lock = T_pre + Sum T_c, which rests on the spec owner's free-body "
                "argument, no held source printing it (Eq. 28 of L09-034 covers Sum T_c only); grounded (spring grounded to the case or the cross with a preload "
                "stop) T_lock = max(T_pre, Sum T_c), L09-034 Fig. 14c and L09-095 Fig. 3.17b. 'spool' = T_lock >= T_case (TBR -> infinity).")
    wl.column_dimensions["A"].width = 40
    ws2 = wb.create_sheet("Settings")
    ST = [("backlash target mm (CAL_S08_backlash)", "=bl_cal", "set_backlash"),
          ("held backlash range, low mm (0.003 in; L07-097 item 3)", "=0.003*25.4", "set_bl_lo"),
          ("held backlash range, high mm (0.005 in)", "=0.005*25.4", "set_bl_hi"),
          ("backlash target inside the held range", "=AND(set_backlash>=set_bl_lo,set_backlash<=set_bl_hi)", "set_bl_ok"),
          ("pinion-bearing preload new, low Nm (15 in·lbf; L07-097 item 10)", "=15*0.113", "set_pre_lo"),
          ("pinion-bearing preload new, high Nm (30 in·lbf)", "=30*0.113", "set_pre_hi"),
          ("carrier preload added at the pinion, low Nm (5 in·lbf; item 11)", "=5*0.113", "set_car_lo"),
          ("carrier preload added at the pinion, high Nm (10 in·lbf)", "=10*0.113", "set_car_hi"),
          ("wheel pitch apex above P mm (= r_m2/tan δ_2)", "=rm2_mean/TAN(RADIANS(delta_2))", "set_apex_w"),
          ("pinion pitch apex from the foot of P mm (= r_m1/tan δ_1)", "=rm1_mean/TAN(RADIANS(delta_1))", "set_apex_p")]
    NR = "NOT_RUN: mounting distance is a user input (L09-032 Table 1.2.3 gives no formula); not entered"
    ST += [("pinion mounting distance t_B1 mm (user input; NOT_RUN when blank)", f'=IF(ISBLANK(t_B1),"{NR}",t_B1)', "set_tB1"),
           ("ring-gear mounting distance t_B2 mm (user input; NOT_RUN when blank)", f'=IF(ISBLANK(t_B2),"{NR}",t_B2)', "set_tB2")]
    for r, (lab, f, nm) in enumerate(ST, start=1):
        ws2.cell(row=r, column=1, value=lab); ws2.cell(row=r, column=2, value=f)
        define_name(wb, nm, "Settings", f"$B${r}")
    ws2.cell(row=len(ST) + 2, column=1, value="shim note: " + R["settings"]["shim_note"])
    ws2.column_dimensions["A"].width = 62
    wim = wb.create_sheet("Imports")
    today = dt.date.today().isoformat()
    hdr = ["Value name", "Value", "Unit", "Source sheet", "Source version", "Run id", "Date", "Called by"]
    for j, h in enumerate(hdr, 1):
        wim.cell(row=1, column=j, value=h)
    style_header(wim, 1, len(hdr))
    rc, dc = R["rating"]["s04_call"], R["diff_gears"]["s04_call"]
    units = {"S_H1": "–", "S_H2": "–", "S_F1": "–", "S_F2": "–", "sigma_H1": "MPa", "sigma_F1": "MPa", "sigma_F2": "MPa", "K_v": "–"}
    items = [(f"imp_{k}", f"{k} (Rating)", rc, k, units[k]) for k in units]
    items += [("imp_SFs_pin", "S_F static, pinion gear (Differential)", dc, "S_F_static_pinion_gear", "–"),
              ("imp_SFs_side", "S_F static, side gear (Differential)", dc, "S_F_static_side_gear", "–")]
    if "S_F_fatigue_pinion_gear" in dc["outputs"]:
        items += [("imp_SFf_pin", "S_F fatigue, pinion gear (Differential)", dc, "S_F_fatigue_pinion_gear", "–"),
                  ("imp_SFf_side", "S_F fatigue, side gear (Differential)", dc, "S_F_fatigue_side_gear", "–")]
    for r, (nm, lab, rec, key, u) in enumerate(items, start=2):
        for j, v in enumerate([lab, rec["outputs"][key], u, rec["sheet"], rec["sheet_version"], M.run_id(rec), today, rec["called_by"]], 1):
            wim.cell(row=r, column=j, value=v)
        define_name(wb, nm, "Imports", f"$B${r}")
    r = len(items) + 3
    wim.cell(row=r, column=1, value="Run id = <source sheet>-<h8>, h8 the first 8 hex digits of the SHA-256 of json.dumps(record, sort_keys=True, ensure_ascii=False, "
                                    "separators=(',', ':')) in UTF-8 without run_date (RULINGS round 8, 'Imported results' (c)). Records hashed:")
    for k, (lab, rec) in enumerate((("Rating", rc), ("Differential", dc)), start=1):
        wim.cell(row=r + k, column=1, value=f"{lab}: {M.run_id(rec)}")
        wim.cell(row=r + k, column=2, value=json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":")))
    wim.column_dimensions["A"].width = 46; wim.column_dimensions["F"].width = 16
    wbm = wb.create_sheet("Benchmark")
    wbm["A1"] = "Benchmark runs (04_Benchmarks/benchmarks.json, sheet S08)"
    if entries:
        h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note"]
        for j, x in enumerate(h, 1):
            wbm.cell(row=3, column=j, value=x)
        style_header(wbm, 3, len(h))
        r = 4
        for e in entries:
            for ck in e["checks"]:
                for j, v in enumerate([e["application"], ck["name"], ck["ours"], ck["public"], ck["deviation"], ck["tolerance"], ck["status"], ck["note"]], 1):
                    wbm.cell(row=r, column=j, value=str(v) if isinstance(v, (bool, dict, list, tuple)) else v)
                r += 1
        wbm.column_dimensions["B"].width = 60; wbm.column_dimensions["H"].width = 80
    write_calibrations(wb.create_sheet("Calibrations"), M.CALIBRATIONS)
    return wb, R


def save(path=OUT, entries=None):
    wb, R = build(entries)
    wb.save(path)
    return path, R


if __name__ == "__main__":
    print(save()[0])
