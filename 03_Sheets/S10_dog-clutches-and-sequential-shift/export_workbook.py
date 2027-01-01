"""S10 workbook export (the module writes the workbook). Tabs, compared as a set with the SPEC 'Workbook:' line: Cover, Inputs, Engagement,
Impact, Barrel_Actuator, CutTiming (timeline chart), Benchmark, Calibrations. Live formulas on Engagement, Impact, Barrel_Actuator (except
the actuator travel time, a time integration: module value), CutTiming and Benchmark; the output-side block and the motor-synchronised
case (step 9) are blocks on Engagement and Impact, the overlap energy (step 7) a block on CutTiming. Inputs are values (named in_*)."""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s10_dog_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import BarChart, Reference  # noqa: E402

XLSX = os.path.join(HERE, "S10_dog-clutches-and-sequential-shift.xlsx")
W = "(2*PI()/60)"
ORDER = ["Cover", "Inputs", "Engagement", "Impact", "Barrel_Actuator", "CutTiming", "Benchmark", "Calibrations"]


def _cals(wb, ws):
    write_calibrations(ws, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for c in M.CALIBRATIONS.values():
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            if v is None:
                continue
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm); ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2)); define_name(wb, nm, ws.title, f"$B${r}")
            r += 1


def vertical(ws, rows, ext=None, start=2):
    ref = dict(ext or {})
    for i, (k, *_r) in enumerate(rows):
        ref[k] = f"B{start + i}"
    for j, h in enumerate(("Quantity", "Value", "Unit", "Module value"), 1):
        ws.cell(row=start - 1, column=j, value=h)
    style_header(ws, start - 1, 4)
    for i, row in enumerate(rows):
        key, label, val, unit = row[:4]
        r = start + i
        ws.cell(row=r, column=1, value=label)
        if isinstance(val, str) and val.startswith("="):
            ws.cell(row=r, column=2, value=re.sub(r"\{(\w+)\}", lambda m: ref[m.group(1)], val))
        else:
            ws.cell(row=r, column=2, value=val); mark_input(ws.cell(row=r, column=2))
        ws.cell(row=r, column=3, value=unit)
        if len(row) > 4:
            ws.cell(row=r, column=4, value=row[4])
    ws.column_dimensions["A"].width = 62; ws.column_dimensions["B"].width = 16; ws.column_dimensions["D"].width = 16
    return ref


def build(path=XLSX):
    wb = Workbook(); ws = wb.active; ws.title = "Cover"
    _cals(wb, wb.create_sheet("Calibrations"))
    c = B.CASE
    cm = B.CASE_MS
    r = M.run(cm)
    ro = M.run(B.CASE_OUT)
    ms = r["motor_sync"]
    ph = ms["phases"]
    a = c["actuator"]
    sm = c["seamless"]
    wn = wb.create_sheet("Inputs")
    wn.append(["Name", "Value", "Unit", "Note"])
    style_header(wn, 1, 4)
    INP = [("in_n", c["n_in_rpm"], "rpm", "input speed (stand-in, SPEC §7)"), ("in_i3", B.B13["i3"], "-", "i_3 (B13 option 18:31)"),
           ("in_i4", B.B13["i4"], "-", "i_4 (B13 option 21:30)"), ("in_ifd", B.B13["i_fd"], "-", "i_fd (LLS-221-10:31)"),
           ("in_Trat", B.B13["T_rating"], "Nm", "T_rating (B13-S01)"),
           ("in_idog", c["i_in_to_dog"], "-", "input -> dog shaft (1: dogs at input speed; SPEC §7)"),
           ("in_z", c["z_d"], "-", "z_d dogs"), ("in_rd", c["r_d"], "mm", "r_d engagement radius"), ("in_wg", c["w_over_g"], "-", "w/g"), ("in_hl", c["h_lead"], "mm", "h_lead"),
           ("in_J", c["J_free_dog"], "kg m2", "J_free on the dog's shaft (stand-in)"), ("in_A", c["A_face"], "mm2", "A_face (stand-in 6 x 5 mm)"),
           ("in_Tin", c["T_in"], "Nm", "input torque for retention"), ("in_gb", c["gamma_b"], "deg", "back angle (stand-in)"),
           ("in_p", a["p_bar"], "bar", "air pressure"), ("in_bore", a["bore_mm"], "mm", "cylinder bore"),
           ("in_m", a["m_moving_kg"], "kg", "moving mass at the cylinder (stand-in)"), ("in_stroke", a["stroke_mm"], "mm", "stroke (stand-in)"), ("in_Fres", a["F_resist"], "N", "constant resistance (stand-in)"),
           ("in_rb", c["barrel"]["r_b"], "mm", "barrel radius (stand-in)"), ("in_psi", c["barrel"]["psi"], "deg", "track angle (stand-in)"),
           ("in_barrel_ang", B.B13["barrel_deg_per_shift"], "deg", "barrel index per shift (Xtrac IVA, B13-S09)"),
           ("in_Nshift", c["N_shift"], "-", "N_shift per life (stand-in inside §3's range)"),
           ("in_te", sm["t_engage_next_ms"], "ms", "step 7: next ring engages (illustrative)"), ("in_tu", sm["t_unload_prev_ms"], "ms", "step 7: previous ring unloads (illustrative)"),
           ("in_dnres", cm["motor_sync"]["dn_res_rpm"], "rpm", "step 9: residual speed difference (illustrative input, no source)"),
           ("in_phires", cm["motor_sync"]["phi_res"], "rad", "step 9: phi_res, dog alignment at the end of synchronisation (illustrative input; echoed with its definition, alignment test NOT_RUN)"),
           ("in_Jrot", cm["motor_sync"]["J_rot"], "kg m2", "step 9: rotor inertia on the dog's shaft, J_free of the motor-synchronised case (illustrative)"),
           ("in_Tm", cm["motor_sync"]["T_m_max"], "Nm", "step 9: T_m,max on the dog's shaft (illustrative)"),
           ("in_Pbat", cm["motor_sync"]["P_bat_kW"], "kW", "step 9: P_bat (illustrative)"),
           ("in_dnsync", cm["motor_sync"]["dn_sync_rpm"], "rpm", "step 9: Delta omega_sync, motor-driven shaft vs target on the dog's shaft (Fable-2 §220; illustrative)"),
           ("in_etam", cm["motor_sync"]["eta_m"], "-", "step 9: eta_m, motor-drive efficiency; S17 exports it (default 0.9, Fable-2 §220); S10 input until S17 lands"),
           ("in_trd", cm["motor_sync"].get("t_rd_ms"), "ms", "step 9: t_rd, torque ramp down: CAL_S10_ramp_EV, no default (blank = not given)"),
           ("in_tru", cm["motor_sync"].get("t_ru_ms"), "ms", "step 9: t_ru, torque ramp up: CAL_S10_ramp_EV, no default (blank = not given)"),
           ("in_xend", cm["motor_sync"].get("x_end_mm"), "mm", "step 9: x_end, ring travel into the oncoming dogs where the ramp up starts (L05-005 p. 576): no default (blank = not given)"),
           ("in_xneu", ms["phases"]["x_neutral_mm"], "mm", "step 9: ring travel to neutral, half the step-5 stroke (builder reading, BACKLOG row)"),
           ("in_xface", ms["phases"]["x_face_mm"], "mm", "step 9: neutral to the oncoming dog faces, half the step-5 stroke (builder reading, BACKLOG row)")]
    for k, (nm, v, u, n) in enumerate(INP, start=2):
        wn.cell(row=k, column=1, value=nm); mark_input(wn.cell(row=k, column=2, value=v)); wn.cell(row=k, column=3, value=u); wn.cell(row=k, column=4, value=n)
        define_name(wb, nm, "Inputs", f"$B${k}")
    wn.column_dimensions["A"].width = 16; wn.column_dimensions["D"].width = 80
    we = wb.create_sheet("Engagement")
    rows = [("n", "input speed (stand-in, SPEC §7)", "=in_n", "rpm"), ("i3", "i_3 (B13 option 18:31)", "=in_i3", "-"),
            ("i4", "i_4 (B13 option 21:30)", "=in_i4", "-"), ("phi", "phi = i_3/i_4", "={i3}/{i4}", "-"),
            ("dwin", "dw = omega_in (1 - 1/phi) (step 2, as S09.2)", f"={{n}}*{W}*(1-1/{{phi}})", "rad/s", r["dw_in"]),
            ("idog", "i input -> dog shaft (1: dogs at input speed)", "=in_idog", "-"),
            ("dw", "dw on the dog's shaft", "={dwin}/{idog}", "rad/s", r["dw_dog"]),
            ("z", "z_d dogs", "=in_z", "-"), ("rd", "r_d engagement radius", "=in_rd", "mm"), ("wg", "w/g", "=in_wg", "-"),
            ("p", "pitch 2 pi r_d/z_d", "=2*PI()*{rd}/{z}", "mm", r["geometry"]["pitch"]),
            ("w", "dog width w", "={p}*{wg}/(1+{wg})", "mm", r["geometry"]["w_d"]), ("g", "gap g = pitch - w", "={p}-{w}", "mm", r["geometry"]["g_d"]),
            ("wm", "w_mating (equal dogs on both halves)", "={w}", "mm", r["w_mating"]), ("hl", "h_lead", "=in_hl", "mm"),
            ("Phi", "Phi = (g_d - w_mating)/r_d (S10.1; L08-001 eq. 2)", "=({g}-{wm})/{rd}", "rad", r["window"]["Phi_rad"]),
            ("tw", "t_window = Phi/dw_dog (S10.1; reported, no band)", "={Phi}/{dw}*1000", "ms", r["window"]["t_window_ms"]),
            ("vr", "v_ax,req = h_lead/t_window", "={hl}/({tw}/1000)", "mm/s", r["window"]["v_ax_req_mm_s"]),
            ("vok", "design check v_ax,req <= 500 mm/s (Fable 209(a))", "={vr}<=500", "-", r["window"]["design_ok"]),
            ("pnc", "P_no-contact = z Phi/2pi (L08-001 eq. 2)", "={z}*{Phi}/(2*PI())", "-", r["probability"]["P_no_contact"]),
            ("ps", "P_strike = 2 w/(w + g) (equal dogs, par. 164(b))", "=2*{w}/({w}+{g})", "-", r["probability"]["P_strike"]),
            ("att", "expected attempts 1/(1 - P_strike)", "=1/(1-{ps})", "-", r["probability"]["attempts_expected"]),
            ("tp", "t_pitch = 2 pi/(z dw)", "=2*PI()/({z}*{dw})*1000", "ms", r["probability"]["t_pitch_ms"]),
            ("k95", "k95, 95 % quantile of the attempt count", "=ROUNDUP(LN(0.05)/LN({ps}),0)", "-", r["probability"]["k95"]),
            ("d95", "95th-percentile engagement delay (k95 - 1) t_pitch", "=({k95}-1)*{tp}", "ms", r["probability"]["delay_p95_ms"])]
    re_ = vertical(we, rows)
    ro_rows = [("dwo", "output side of the 3-4 pair: dw on the dog's shaft = dw/i_4 (SPEC §7)", "={dwin}/{i4}", "rad/s", ro["dw_dog"]),
               ("two", "t_window on that shaft (reported, no band)", "={Phi}/{dwo}*1000", "ms", ro["window"]["t_window_ms"]),
               ("vro", "v_ax,req on that shaft", "={hl}/({two}/1000)", "mm/s", ro["window"]["v_ax_req_mm_s"]),
               ("voko", "design check v_ax,req <= 500 mm/s", "={vro}<=500", "-", ro["window"]["design_ok"])]
    rb0 = 2 + len(rows) + 2
    vertical(we, ro_rows, ext=re_, start=rb0)
    reo = {x[0]: f"B{rb0 + i}" for i, x in enumerate(ro_rows)}
    rows2 = [("dnr", "step 9: residual speed difference dn_res (input)", "=in_dnres", "rpm", ms["dn_res_rpm"]),
             ("dwr", "dw_res = dn_res 2 pi/60", f"={{dnr}}*{W}", "rad/s", ms["dn_res_rpm"] * M.W),
             ("twr", "t_window at dw_res (S10.1 with dw = dw_res)", "={Phi}/ABS({dwr})*1000", "ms", ms["window"]["t_window_ms"]),
             ("vrr", "v_ax,req at dw_res (the engagement condition is the design limit)", "={hl}/({twr}/1000)", "mm/s", ms["window"]["v_ax_req_mm_s"]),
             ("phr", "phi_res, dog alignment at the end of synchronisation, on the dog's shaft (L05-005 eqs. 3-4; echoed)", "=in_phires", "rad", ms["phi_res"]),
             ("Jd", "J_dog = J_free on the dog's shaft = J_rot", "=in_Jrot", "kg m2", ms["J_free"]),
             ("dws", "Delta omega_sync, motor-driven shaft vs target on the dog's shaft (Fable-2 §220)", f"=in_dnsync*{W}", "rad/s", cm["motor_sync"]["dn_sync_rpm"] * M.W),
             ("eta", "eta_m (S17 export, default 0.9)", "=in_etam", "-", ms["t_sync"]["eta_m"]),
             ("tsT", "t_sync >= J_dog Delta omega_sync/T_m,max (torque, Fable 193)", "={Jd}*ABS({dws})/in_Tm*1000", "ms", ms["t_sync"]["t_sync_torque_ms"]),
             ("tsP", "t_sync >= 1/2 J_dog Delta omega_sync^2/(eta_m P_batt,max) (power, Fable-2 §220)", "=0.5*{Jd}*{dws}^2/({eta}*in_Pbat*1000)*1000", "ms", ms["t_sync"]["t_sync_power_ms"]),
             ("tsM", "t_sync lower bound, the larger governs", "=MAX({tsT},{tsP})", "ms", ms["t_sync"]["t_sync_min_ms"]),
             ("p1", "phase 1, t_rd: ramp down to zero motor torque before the ring moves (CAL_S10_ramp_EV)", '=IF(ISNUMBER(in_trd),in_trd,"NOT_RUN: CAL_S10_ramp_EV, no default")', "ms", ph["t_rd_ms"]),
             ("p2", "phase 2, t_neutral: ring to neutral (step 5 actuator over x_neutral; module time integration)", ph["t_neutral_ms"], "ms"),
             ("p3", "phase 3, t_sync = the governing bound", "={tsM}", "ms", ph["t_sync_ms"]),
             ("p4", "phase 4, t_engage: neutral to x_end into the oncoming dogs (step 5 actuator; module)", ph["t_engage_ms"] if ph["t_engage_ms"] is not None else "NOT_RUN: x_end, no default", "ms"),
             ("p5", "phase 5, t_ru: ramp up from x_end (CAL_S10_ramp_EV)", '=IF(ISNUMBER(in_tru),in_tru,"NOT_RUN: CAL_S10_ramp_EV, no default")', "ms", ph["t_ru_ms"]),
             ("tsh", "t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru, only when every phase is present (round 10 §202(f))",
              '=IF(AND(ISNUMBER({p1}),ISNUMBER({p2}),ISNUMBER({p3}),ISNUMBER({p4}),ISNUMBER({p5})),{p1}+{p2}+{p3}+{p4}+{p5},"NOT_RUN: a phase is missing")', "ms",
              ms["t_shift_ms"] if isinstance(ms["t_shift_ms"], (int, float)) else None)]
    rb = rb0 + len(ro_rows) + 2
    vertical(we, rows2, ext=dict(re_, **reo), start=rb)
    we.cell(row=rb + len(rows2), column=1, value="phi_res alignment test against phi_res* (" + ms["engagement_rule"] + ")"); we.cell(row=rb + len(rows2), column=2, value=ms["phi_res_alignment"])
    we.cell(row=rb + len(rows2) + 1, column=1, value="Piracha -20 to +5 rpm (L02-010 Fig. 32): INFO, a pre-impact rig reading, not a check (Fable 209(b))")
    we.cell(row=rb + len(rows2) + 1, column=2, value="INFO")
    re2 = {k: v for k, v in zip([x[0] for x in rows2], [f"B{rb + i}" for i in range(len(rows2))])}
    wi = wb.create_sheet("Impact")
    rows = [("dw", "dw on the dog's shaft (Engagement)", f"=Engagement!{re_['dw']}", "rad/s"), ("J", "J_free on the dog's shaft (stand-in)", "=in_J", "kg m2"),
            ("kw", "k at the wheel = CAL_S10_k_path", "=CAL_S10_k_path", "Nm/rad"), ("i4", "i_4", "=in_i4", "-"), ("fd", "i_fd", "=in_ifd", "-"),
            ("k", "k on the dog's shaft = k_wheel/(i_4 i_fd)^2", "={kw}/({i4}*{fd})^2", "Nm/rad", r["k_dog"]),
            ("E", "E_imp = 1/2 J dw^2 (J_road -> infinity)", "=0.5*{J}*{dw}^2", "J", r["impact"]["E_imp_J"]),
            ("T", "T_peak = dw sqrt(k J) (S10.2; L08-001 eq. 1)", "={dw}*SQRT({k}*{J})", "Nm", r["impact"]["T_peak_Nm"]),
            ("A", "A_face (stand-in 6 x 5 mm)", "=in_A", "mm2"), ("rd", "r_d", "=in_rd", "mm"),
            ("s", "sigma_face = T/(z_eff r_d A_face)", "={T}*1000/(CAL_S10_zd_eff*{rd}*{A})", "MPa", r["impact"]["sigma_face_MPa"]),
            ("sok", "sigma <= CAL_S10_sigma_impact", "={s}<=CAL_S10_sigma_impact", "-"),
            ("Ta", "T_allow, T_peak at CAL_S10_sigma_impact (step 6)", "=CAL_S10_sigma_impact*CAL_S10_zd_eff*{rd}*{A}/1000", "Nm", r["impact"]["T_allow_Nm"]),
            ("dwa", "dw that keeps T_allow, T_allow/sqrt(k J) (step 6)", "={Ta}/SQRT({k}*{J})", "rad/s", r["ramp"]["dw_allow"]),
            ("Tr", "2 x T_rating (B13-S01 610 Nm)", "=2*in_Trat", "Nm"), ("Tok", "T_peak < 2 T_rating", "={T}<{Tr}", "-"),
            ("Tin", "torque on the dog's shaft for retention", "=in_Tin*in_idog", "Nm"), ("gb", "back angle gamma_b (stand-in)", "=in_gb", "deg"),
            ("Fr", "F_ret = (T/r_d)(tan gamma - mu)/(1 + mu tan gamma) (S10.3, par. 164(e))",
             "={Tin}*1000/{rd}*(TAN(RADIANS({gb}))-CAL_S10_mu_dog)/(1+CAL_S10_mu_dog*TAN(RADIANS({gb})))", "N", r["retention"]["F_ret_N"]),
            ("El", "cumulative impact energy over N_shift (step 8; wear NOT_RUN)", "={E}*in_Nshift/1000", "kJ", r["durability"]["E_life_kJ"])]
    ri_ = vertical(wi, rows)
    rows3 = [("Jr", "step 9: J_free = rotor inertia J_rot", "=in_Jrot", "kg m2", ms["J_free"]),
             ("dwr", "dw_res (Engagement)", f"=Engagement!{re2['dwr']}", "rad/s", ms["dn_res_rpm"] * M.W),
             ("Er", "E_imp = 1/2 J_rot dw_res^2 (S10.2)", "=0.5*{Jr}*{dwr}^2", "J", ms["impact"]["E_imp_J"]),
             ("Tr9", "T_peak = |dw_res| sqrt(k J_rot) (S10.2)", "=ABS({dwr})*SQRT({k}*{Jr})", "Nm", ms["impact"]["T_peak_Nm"]),
             ("sr9", "sigma_face = T/(z_eff r_d A_face)", "={Tr9}*1000/(CAL_S10_zd_eff*{rd}*{A})", "MPa", ms["impact"]["sigma_face_MPa"]),
             ("sok9", "sigma <= CAL_S10_sigma_impact", "={sr9}<=CAL_S10_sigma_impact", "-", ms["impact"]["sigma_ok"])]
    vertical(wi, rows3, ext=ri_, start=2 + len(rows) + 2)
    wa = wb.create_sheet("Barrel_Actuator")
    rows = [("p", "air pressure", "=in_p", "bar"), ("D", "cylinder bore", "=in_bore", "mm"),
            ("F", "F = p A", "={p}*1E5*PI()/4*({D}/1000)^2", "N", r["actuator"]["F_max_N"]),
            ("rb", "barrel radius r_b (stand-in)", "=in_rb", "mm"), ("psi", "track angle psi (stand-in)", "=in_psi", "deg"),
            ("Tb", "T_b = F r_b tan psi/eta_cam (S10.4)", "={F}*{rb}/1000*TAN(RADIANS({psi}))/CAL_S10_eta_cam", "Nm", r["barrel_T_Nm"]),
            ("ang", "barrel index per shift (Xtrac IVA, B13-S09)", "=in_barrel_ang", "deg"),
            ("thr", "ramp for the stroke, stroke/(r_b tan psi)", "=DEGREES(in_stroke/({rb}*TAN(RADIANS({psi}))))", "deg", r["barrel_index"]["theta_ramp_deg"]),
            ("dwl", "dwell left in the index angle", "={ang}-{thr}", "deg", r["barrel_index"]["dwell_deg"]),
            ("fit", "ramp fits the index angle", "={thr}<={ang}", "-", r["barrel_index"]["fits"]),
            ("tt", "actuator travel time, 10 mm, 0.8 kg, 150 N (module: time integration)", r["actuator"]["t_travel_ms"], "ms"),
            ("ve", "velocity at the end of travel (module)", r["actuator"]["v_end_mm_s"], "mm/s"),
            ("cap", "capture condition t_window >= h_lead/v_ax at that velocity", f"=Engagement!{re_['tw']}/1000>=Engagement!{re_['hl']}/{{ve}}", "-", r["window"]["ok"]),
            ("Fa", "F_acc = m v_ax,req^2/(2 stroke)", f"=in_m*(Engagement!{re_['vr']}/1000)^2/(2*in_stroke/1000)", "N", r["bore"]["F_acc_N"]),
            ("Fd", "F_friction = mu_d T_res/r_d, T_res = CAL_S10_cut_profile T_cut_frac x T", "=CAL_S10_mu_dog*CAL_S10_cut_profile_T_cut_frac*in_Tin*in_idog*1000/in_rd", "N", r["bore"]["F_friction_N"]),
            ("Fq", "F_f,req = F_acc + F_friction + resistance", "={Fa}+{Fd}+in_Fres", "N", r["bore"]["F_f_req_N"]),
            ("bq", "bore for F_f,req at the air pressure", "=SQRT(4*{Fq}/(PI()*{p}*1E5))*1000", "mm", r["bore"]["bore_req_mm"])]
    ra = vertical(wa, rows)
    wc = wb.create_sheet("CutTiming")
    cut = r["cut"]
    rows = [("tr", "pressure rise = CAL_S10_t_p_rise", "=CAL_S10_t_p_rise", "ms", cut["cut_advance_ms"]),
            ("tt", "ring travel (Barrel_Actuator)", f"=Barrel_Actuator!{ra['tt']}", "ms"),
            ("tw", "engagement window (Engagement)", f"=Engagement!{re_['tw']}", "ms"),
            ("cm", "minimum cut = travel + window", "={tt}+{tw}", "ms", cut["cut_min_ms"]),
            ("rp", "re-application ramp = CAL_S10_cut_profile_t_ramp_ms", "=CAL_S10_cut_profile_t_ramp_ms", "ms", cut["ramp_ms"]),
            ("ti", "torque interruption = cut + ramp = t_shift", "={cm}+{rp}", "ms", r["t_shift_ms"])]
    rc = vertical(wc, rows)
    ch_ = BarChart()
    ch_.type, ch_.title, ch_.y_axis.title = "bar", "Torque-cut timeline [ms]", "ms"
    ch_.add_data(Reference(wc, min_col=2, min_row=1, max_row=1 + len(rows)), titles_from_data=True)
    ch_.set_categories(Reference(wc, min_col=1, min_row=2, max_row=1 + len(rows)))
    wc.add_chart(ch_, "F2")
    sr = 2 + len(rows) + 16
    wc.cell(row=sr, column=1, value="Step 7, advanced option, engine torque kept on (Fable-2 §237): lane B's undamped single-mass reading, T_dog = T_e + T_peak sin(omega_n t), "
                                    "dw = dw_0 cos(omega_n t) to the end of the speed change; E = integral of T_dog dw dt on trapezoids, closed form 1/2 J dw^2 + T_e dw/omega_n")
    sw = r["seamless"]
    rows4 = [("ov", "overlap = previous ring unloads - next ring engages (must be >= 0)", "=in_tu-in_te", "ms", sw["overlap_ms"]),
             ("T0", "T_e on the dog's shaft (engine share, kept on)", "=in_Tin*in_idog", "Nm", sw["T_e_dog_Nm"]), ("d0", "dw at first contact", f"=Engagement!{re_['dw']}", "rad/s"),
             ("kk", "k on the dog's shaft (Impact)", f"=Impact!{ri_['k']}", "Nm/rad"), ("JJ", "J_eq (Impact)", f"=Impact!{ri_['J']}", "kg m2"),
             ("wn", "omega_n = sqrt(k/J)", "=SQRT({kk}/{JJ})", "rad/s", sw["omega_n_rad_s"]),
             ("Tp", "T_peak = dw sqrt(k J) (S10.2)", "={d0}*SQRT({kk}*{JJ})", "Nm", sw["T_peak_Nm"]),
             ("tq", "end of the speed change pi/(2 omega_n)", "=PI()/2/{wn}*1000", "ms", sw["t_quarter_ms"]),
             ("pk", "peak T_dog = T_e + T_peak (the step-7 bound)", "={T0}+{Tp}", "Nm", sw["T_dog_peak_Nm"]),
             ("Ec", "E closed form 1/2 J dw^2 + T_e dw/omega_n", "=0.5*{JJ}*{d0}^2+{T0}*{d0}/{wn}", "J", sw["E_closed_J"]),
             ("Eo", "E with the torque off, 1/2 J dw^2 (S10.2, for comparison)", "=0.5*{JJ}*{d0}^2", "J", sw["E_torque_off_J"])]
    rs = vertical(wc, rows4, start=sr + 2)
    n = sm.get("n", 21)
    t0 = sr + 2 + len(rows4) + 1
    for j, h in enumerate(("t [ms]", "T_dog [Nm]", "dw [rad/s]", "T_dog dw [W]", "trapezoid [J]"), 1):
        wc.cell(row=t0, column=j, value=h)
    style_header(wc, t0, 5)
    for k in range(n):
        q = t0 + 1 + k
        wc.cell(row=q, column=1, value=f"={rs['tq']}*{k}/{n - 1}")
        wc.cell(row=q, column=2, value=f"={rs['T0']}+{rs['Tp']}*SIN({rs['wn']}*A{q}/1000)"); wc.cell(row=q, column=3, value=f"={rs['d0']}*COS({rs['wn']}*A{q}/1000)")
        wc.cell(row=q, column=4, value=f"=B{q}*C{q}")
        if k:
            wc.cell(row=q, column=5, value=f"=0.5*(D{q - 1}+D{q})*(A{q}-A{q - 1})/1000")
    q = t0 + n + 1
    wc.cell(row=q, column=1, value="E over the speed change, engine share included"); wc.cell(row=q, column=2, value=f"=SUM(E{t0 + 2}:E{q - 1})"); wc.cell(row=q, column=3, value="J"); wc.cell(row=q, column=4, value=sw["E_J"])
    wc.cell(row=q + 1, column=1, value="peak T_dog below 2 T_rating (INFO: the torque-off T_peak check does not cover a no-cut shift)"); wc.cell(row=q + 1, column=2, value=f"={rs['pk']}<2*in_Trat")
    wbm = wb.create_sheet("Benchmark")
    wbm.append(["S10 §7 B13 (stand-ins listed in benchmark_cases.py and CHANGES.md); every row in 04_Benchmarks/results/S10.json. No t_window band (Fable 209(a))"])
    wbm.append(["check", "ours", "limit or printed value", "status"])
    style_header(wbm, 2, 4)
    bm = [("v_ax,req <= 500 mm/s, dogs at input speed", f"=Engagement!{re_['vr']}", 500, '=IF(B{r}<=C{r},"PASS","FAIL")'),
          ("v_ax,req <= 500 mm/s, output side of the 3-4 pair", f"=Engagement!{reo['vro']}", 500, '=IF(B{r}<=C{r},"PASS","FAIL")'),
          ("t_window on the dog's shaft, dogs at input speed [ms]", f"=Engagement!{re_['tw']}", 2.80, "INFO"),
          ("t_window on the dog's shaft, output side of the 3-4 pair [ms]", f"=Engagement!{reo['two']}", 4.00, "INFO"),
          ("T_peak < 2 T_rating [Nm]", f"=Impact!{ri_['T']}", f"=Impact!{ri_['Tr']}", '=IF(B{r}<C{r},"PASS","FAIL")'),
          ("bore for F_f,req [mm], against the 32 mm the spec names", f"=Barrel_Actuator!{ra['bq']}", 32, '=IF(B{r}<=C{r},"PASS","FAIL")'),
          ("Xtrac 40 deg index: ramp [deg]", f"=Barrel_Actuator!{ra['thr']}", f"=Barrel_Actuator!{ra['ang']}", '=IF(B{r}<=C{r},"PASS","FAIL")'),
          ("step 9: t_sync lower bound [ms], illustrative inputs", f"=Engagement!{re2['tsM']}", None, "INFO"),
          ("step 7: peak T_dog = T_e + T_peak, engine torque on [Nm] vs SPEC §7 1,544", f"=CutTiming!{rs['pk']}", B.SEAMLESS_B["T_dog_peak_Nm"], '=IF(ABS(B{r}/C{r}-1)<=0.005,"PASS","FAIL")'),
          ("step 7: E with the engine share [J] vs Book RevB ch 31 2,649 (lane B)", f"=CutTiming!{rs['Ec']}", B.SEAMLESS_B["E_J"], '=IF(ABS(B{r}/C{r}-1)<=0.005,"PASS","FAIL")'),
          ("step 7: peak T_dog against 2 T_rating [Nm]", f"=CutTiming!{rs['pk']}", "=2*in_Trat", "INFO")]
    for k, (nm, ours, lim, st) in enumerate(bm, start=3):
        wbm.cell(row=k, column=1, value=nm); wbm.cell(row=k, column=2, value=ours); wbm.cell(row=k, column=3, value=lim); wbm.cell(row=k, column=4, value=st.replace("{r}", str(k)))
    wbm.column_dimensions["A"].width = 60
    write_cover(ws, code="S10", title="Dog clutches and sequential shift", version=M.VERSION,
                purpose="Dog engagement of sequential and EV two-speed boxes: engagement window and strike probability, impact energy, "
                        "peak torque and face stress, back-angle retention, barrel cam and actuator, bore selection, torque-cut timing, seamless check, motor-synchronised case.",
                inputs="Ratios and shift speeds (S01/B13), inertias (S03/S09), driveline stiffness (S06/CAL), dog set, barrel and actuator (user). "
                       "Workbook case: Hewland LLS-200 3-4 upshift with the spec's and the builder's stand-ins.",
                benchmark=f"B13: v_ax,req {r['window']['v_ax_req_mm_s']:.0f} and {ro['window']['v_ax_req_mm_s']:.0f} mm/s <= 500 PASS; t_window {r['window']['t_window_ms']:.2f} and {ro['window']['t_window_ms']:.2f} ms reported, no band; "
                          f"T_peak {r['impact']['T_peak_Nm']:.0f} < 1,220 Nm PASS; Xtrac 40 deg barrel PASS; L08-060 INFO; measured-impact and B12 NOT_RUN; step 7 peak with the engine torque on {r['seamless']['T_dog_peak_Nm']:.0f} Nm (SPEC 1,544) PASS; step 9 five phases, t_shift NOT_RUN without x_end and CAL_S10_ramp_EV",
                open_cals=[c_.name for c_ in M.CALIBRATIONS.values()], equations=["S10.1", "S10.2", "S10.3", "S10.4"],
                module="s10_dog_clutches.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 7 par. 164, 165; Fable par. 193(c), 209(a)(b); Fable-2 par. 220, 237; round 10 par. 202")
    wb._sheets.sort(key=lambda w: ORDER.index(w.title))
    build.layout = {"engagement_ms": re2, "engagement_rows": re_, "output_rows": reo, "ms_block_row": rb, "seamless_row": q, "seamless_table": (t0, q - 1)}
    wb.save(path)
    return path


if __name__ == "__main__":
    print(build())
