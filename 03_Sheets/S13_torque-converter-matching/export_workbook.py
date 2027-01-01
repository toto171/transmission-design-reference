"""S13 workbook export (the module writes the workbook). Tab list = SPEC v0.3.4 'Workbook:' line: Cover, Inputs, Characteristic,
Stall, Operating, Launch, Lockup, Damper, Benchmark, Calibrations. Live formulas: characteristic conversions (K, lambda, eta), stall
scan on the engine curve and sizing (S13.3), idle/creep and the launch-trace recomputation (Launch), lock-up capacity with F_bias and
the shudder screen (Lockup), damper and pendulum (Damper), benchmark. Operating points on the load line and the launch trace are
module values (root finding; simulation trace, allowed as a value table by SPEC_CONVENTIONS 'Built means')."""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s13_torque_converter as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

XLSX = os.path.join(HERE, "S13_torque-converter-matching.xlsx")
W = "(2*PI()/60)"
ORDER = ["Cover", "Inputs", "Characteristic", "Stall", "Operating", "Launch", "Lockup", "Damper", "Benchmark", "Calibrations"]


def _cals(wb, ws):
    write_calibrations(ws, M.CALIBRATIONS)
    r = len(M.CALIBRATIONS) + 4
    ws.cell(row=r - 1, column=1, value="Named components (used by the formulas)")
    for c in M.CALIBRATIONS.values():
        if isinstance(c.default, list):
            continue
        items = c.default.items() if isinstance(c.default, dict) else [(None, c.default)]
        for k, v in items:
            nm = c.name if k is None else f"{c.name}_{k}"
            ws.cell(row=r, column=1, value=nm)
            ws.cell(row=r, column=2, value=v)
            mark_calibrate(ws.cell(row=r, column=2))
            define_name(wb, nm, ws.title, f"$B${r}")
            r += 1


def vertical(ws, rows, start=2):
    ref = {k: f"B{start + i}" for i, (k, *_r) in enumerate(rows)}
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
            ws.cell(row=r, column=2, value=val)
            mark_input(ws.cell(row=r, column=2))
        ws.cell(row=r, column=3, value=unit)
        if len(row) > 4:
            ws.cell(row=r, column=4, value=row[4])
    ws.column_dimensions["A"].width = 60
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["D"].width = 16
    return ref


def build(path=XLSX):
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"
    _cals(wb, wb.create_sheet("Calibrations"))
    build.layout = {}
    ch = M.Characteristic([[a, b, c * 1e-3] for a, b, c in M.L01006])

    # Characteristic
    wc = wb.create_sheet("Characteristic", 1)
    wc.append(["L01-006 Table 2.1 (family curve). D for lambda:", 250.0, "mm (stand-in: L01-006 gives no diameter)", "rho", "=CAL_S13_rho"])
    wc.append(["SR", "TR", "K_T = T_pump/omega_pump^2 [Nm/(rad/s)^2]", "K = 9.549/sqrt(K_T) [rpm/sqrt(Nm)]", "lambda = K_T/(rho D^5)", "eta = TR SR", "K module"])
    style_header(wc, 2, 7)
    for i, (sr, tr, cf) in enumerate(M.L01006):
        r = 3 + i
        wc.append([sr, tr, cf * 1e-3, f"=1/({W}*SQRT(C{r}))", f"=C{r}/($E$1*($B$1/1000)^5)", f"=A{r}*B{r}", ch.K(sr)])
    cht = ScatterChart()
    cht.title, cht.x_axis.title = "Characteristic", "SR"
    for col, t in ((2, "TR"), (6, "eta")):
        cht.series.append(Series(Reference(wc, min_col=col, min_row=3, max_row=15), Reference(wc, min_col=1, min_row=3, max_row=15), title=t))
    wc.add_chart(cht, "I3")

    # Stall (live scan)
    wst = wb.create_sheet("Stall")
    Te = M.engine_torque(B.STANDIN_ENGINE)
    st = M.stall_point(Te, ch)
    wst.append(["Stall scan: T_pump = K_T,stall omega^2 against the engine full-load curve (stand-in curve, CHANGES.md); K_T,stall from Characteristic!C3"])
    wst.append(["n [rpm]", "T_e [Nm] (interpolated input)", "T_pump [Nm]", "T_e - T_pump", "crossing n"])
    style_header(wst, 2, 5)
    grid = list(range(800, 6601, 50))
    for i, n in enumerate(grid):
        r = 3 + i
        wst.append([n, round(Te(n), 6), f"=Characteristic!$C$3*(A{r}*{W})^2", f"=B{r}-C{r}",
                    "" if i == 0 else f'=IF(AND(D{r - 1}>0,D{r}<=0),A{r - 1}+D{r - 1}/(D{r - 1}-D{r})*(A{r}-A{r - 1}),"")'])
    last = 2 + len(grid)
    wst["G2"], wst["H2"] = "n_stall (lowest crossing) [rpm]", f"=MIN(E4:E{last})"
    wst["G3"], wst["H3"] = "module n_stall", st["n_stall"]
    wst["G4"], wst["H4"] = "T_turbine,stall = TR_stall T_e", f"=Characteristic!$B$3*(Characteristic!$C$3*(H2*{W})^2)"
    wst["G5"], wst["H5"] = "module T_turbine,stall", st["T_turbine_stall"]
    wst.column_dimensions["G"].width = 34
    define_name(wb, "S13_n_stall", "Stall", "$H$2")

    # Operating line (values)
    wo = wb.create_sheet("Operating")
    wo.append(["Converter load line on the full-load curve (module values: root finding)"])
    wo.append(["n_turbine [rpm]", "n_pump [rpm]", "SR", "TR", "eta", "T_turbine [Nm]", "P_loss [kW]"])
    style_header(wo, 2, 7)
    for nt in range(0, 3001, 250):
        op = M.operating_point_full_load(Te, nt, ch)
        wo.append([nt, op["n_pump"], op["SR"], op.get("TR"), op.get("eta"), op.get("T_turbine"), op.get("P_loss_kW")])

    # Inputs (values; every name used by the Launch, Lockup and Damper formulas)
    wi = wb.create_sheet("Inputs", 1)
    wi.append(["Name", "Value", "Unit", "Note"])
    style_header(wi, 1, 4)
    A_p = math.pi * (125 ** 2 - 100 ** 2)
    INP = [("n_idle", 601.0, "rpm", "L01-013 Drive idle"), ("i_1", 5.25, "-", "stand-in ratio"), ("i_fd", 2.8, "-", "stand-in"),
           ("r_dyn", 0.33, "m", "stand-in"), ("eta_dl", 0.9, "-", "driveline efficiency (stand-in)"),
           ("n_tgt", 2400.0, "rpm", "target stall speed (sizing, S13.3)"), ("Te_tgt", 200.0, "Nm", "T_e at the target"),
           ("D_lam", 250.0, "mm", "D for lambda (stand-in: L01-006 gives no diameter)"),
           ("m_veh", 1600.0, "kg", "vehicle mass (stand-in)"), ("rot_f", 1.08, "-", "rotating-mass allowance"),
           ("A_rl", 150.0, "N", "road load A"), ("B_rl", 0.0, "N s/m", "road load B"), ("C_rl", 0.4, "N s2/m2", "road load C"),
           ("v_end", 100.0, "km/h", "end of launch"),
           ("n_e_lu", 2000.0, "rpm", "engine speed at lock-up (omega_e; the oil in the piston chamber turns at (omega_e + omega_t)/2)"), ("SR_lu", 0.9, "-", "speed ratio at lock-up (0.9-1.0, RULINGS round 6 par. 125(b))"),
           ("ro_b", 125.0, "mm", "piston radius r_o (datum of the bias form)"), ("ri_b", 60.0, "mm", "piston radius r_i"),
           ("n_f", 1, "-", "lock-up facing pairs"), ("mu_lu", 0.12, "-", "lock-up friction (stand-in)"), ("p_lu", 5.0, "bar", "apply pressure (stand-in)"),
           ("A_p", A_p, "mm2", "pi (125^2 - 100^2)"), ("fo", 125.0, "mm", "facing r_o"), ("fi", 100.0, "mm", "facing r_i"), ("F_spr", 0.0, "N", "return spring"),
           ("mu_s", 0.12, "-", "static friction at lock-up (illustrative)"), ("mu_d_end", 0.125, "-", "dynamic friction at the end of the slip window (illustrative)"),
           ("T_dmp", 300.0, "Nm", "damper torque at the operating point (stand-in)"), ("th_dmp", 15.0, "deg", "damper angle"),
           ("J1", 0.15, "kg m2", "engine-side inertia"), ("J2", 0.08, "kg m2", "gearbox-side inertia"), ("n_lu_min", 1200.0, "rpm", "lowest lock-up speed"),
           ("n_cyl", 4, "-", "cylinders (four-stroke)"), ("n_ord", 2.0, "-", "pendulum tuning order")]
    for r, (nm, v, u, n) in enumerate(INP, start=2):
        wi.cell(row=r, column=1, value=nm); mark_input(wi.cell(row=r, column=2, value=v)); wi.cell(row=r, column=3, value=u); wi.cell(row=r, column=4, value=n)
        define_name(wb, nm, "Inputs", f"$B${r}")
    wi.column_dimensions["D"].width = 60
    wc["B1"] = "=D_lam"

    # Stall tab: sizing block (S13.3)
    sz = M.size_diameter(2400.0, 200.0, M.lam_from_KT(ch.KT(0), 250.0))
    wst["G7"] = "Sizing (S13.3)"
    for k, (lab, f, mv) in enumerate([("K_stall,req = n/sqrt(T_e)", "=n_tgt/SQRT(Te_tgt)", sz["K_stall_req"]),
                                      ("lambda_stall = K_T/(rho D^5)", "=Characteristic!C3/(CAL_S13_rho*(D_lam/1000)^5)", M.lam_from_KT(ch.KT(0), 250.0)),
                                      ("D_req = [1/(lambda rho (2pi/60)^2 K^2)]^(1/5) mm", f"=(1/(H9*CAL_S13_rho*{W}^2*H8^2))^(1/5)*1000", sz["D_req_mm"])], start=8):
        wst[f"G{k}"], wst[f"H{k}"], wst[f"I{k}"] = lab, f, mv
    wst["I7"] = "module"

    # Operating: value table with live consistency checks
    wo["H2"], wo["I2"] = "SR = n_t/n_p (check)", "eta = TR SR (check)"
    style_header(wo, 2, 9)
    for r in range(3, wo.max_row + 1):
        wo[f"H{r}"] = f"=IF(B{r}>0,A{r}/B{r},0)"
        wo[f"I{r}"] = f'=IF(ISNUMBER(D{r}),D{r}*C{r},"")'

    # Launch: idle/creep (step 7), start of launch, trace
    wla = wb.create_sheet("Launch")
    idl = M.idle_creep(601.0, ch, 5.25, 2.8, 0.33, 0.9)
    veh = {"m": 1600.0, "r_dyn": 0.33, "eta": 0.9, "A_rl": 150.0, "B_rl": 0.0, "C_rl": 0.4, "m_rot_factor": 1.08}
    ls = M.launch_sim(Te, ch, veh, 5.25, 2.8, 100.0, trace_every_s=0.5)
    tr = ls["trace"]
    rows = [("KT", "K_T,stall (Characteristic)", "=Characteristic!C3", "Nm/(rad/s)^2"),
            ("Tpi", "T_pump,idle = K_T omega_idle^2 (step 7)", f"={{KT}}*(n_idle*{W})^2", "Nm", idl["T_pump_idle"]),
            ("Tti", "T_turbine,idle = TR_stall T_pump,idle", "=Characteristic!B3*{Tpi}", "Nm", idl["T_turbine_idle"]),
            ("Fc", "creep force at the wheels", "={Tti}*i_1*i_fd*eta_dl/r_dyn", "N", idl["F_creep_N"]),
            ("Pi", "idle power absorbed", f"={{Tpi}}*n_idle*{W}/1000", "kW", idl["P_idle_kW"]),
            ("Tt0", "T_turbine at launch start (full-load load line, module value)", tr[0]["T_turbine"], "Nm"),
            ("F0", "wheel force at v = 0: T_t i_1 i_fd eta/r - A", "={Tt0}*i_1*i_fd*eta_dl/r_dyn-A_rl", "N", tr[0]["F"]),
            ("a0", "initial acceleration F/(m rot_f)", "={F0}/(m_veh*rot_f)", "m/s2", tr[0]["F"] / (1600.0 * 1.08)),
            ("Tts", "stall scan: TR_stall x T_pump at the scan's n_stall (Stall tab, 50 rpm grid)", "=Stall!H4", "Nm", tr[0]["T_turbine"]),
            ("tend", "time to 100 km/h (module simulation, dt 0.01 s)", ls["t_s"], "s")]
    refl = vertical(wla, rows)
    r0 = 2 + len(rows) + 2
    wla.cell(row=r0 - 1, column=1, value="Launch trace (simulation trace, module values; live columns recompute n_t and the wheel force from the traced T_t, v and ratio)")
    th = ["t [s]", "v [m/s]", "ratio i", "n_turbine [rpm] (module)", "SR (module)", "T_turbine [Nm] (module)", "F [N] (module)",
          "n_turbine (live)", "F (live) = T_t i i_fd eta/r - (A + B v + C v^2)", "a (live) = max(F,0)/(m rot_f)"]
    for j, h in enumerate(th, 1):
        wla.cell(row=r0, column=j, value=h)
    style_header(wla, r0, len(th))
    for k, d in enumerate(tr, start=1):
        r = r0 + k
        for j, v in enumerate([d["t"], d["v"], d["i"], d["n_turbine"], d["SR"], d["T_turbine"], d["F"]], 1):
            wla.cell(row=r, column=j, value=v)
        wla[f"H{r}"] = f"=B{r}/r_dyn*C{r}*i_fd/{W}"
        wla[f"I{r}"] = f"=F{r}*C{r}*i_fd*eta_dl/r_dyn-(A_rl+B_rl*B{r}+C_rl*B{r}^2)"
        wla[f"J{r}"] = f"=MAX(I{r},0)/(m_veh*rot_f)"
    wla.column_dimensions["A"].width = 60
    cht2 = ScatterChart()
    cht2.title, cht2.x_axis.title, cht2.y_axis.title = "Tractive force incl. converter", "v [m/s]", "F [N]"
    cht2.series.append(Series(Reference(wla, min_col=7, min_row=r0 + 1, max_row=r0 + len(tr)), Reference(wla, min_col=2, min_row=r0 + 1, max_row=r0 + len(tr)), title="F"))
    wla.add_chart(cht2, "L3")
    build.layout = {"launch_trace_first": r0 + 1, "launch_trace_n": len(tr), "launch_rows": refl}

    # Lockup (S13.6, S12.1 with F_bias, lock-up at SR, shudder screen)
    wlu = wb.create_sheet("Lockup")
    Fb = M.rotation_bias(2000, 1800, 125, 60)
    lu = M.lockup_capacity(1, 0.12, 5.0, A_p, 125, 100, Fb)
    sh = M.shudder_screen(0.12, 0.125)
    rows = [("nts", "omega_turb,side = omega_t = SR n_e (rpm)", "=SR_lu*n_e_lu", "rpm"),
            ("Fb", "F_bias = (pi rho/4)(wbar^2 - w_t^2)(r_o^2 - r_i^2)^2, wbar = (w_e + w_t)/2 (S13.6, UPPER BOUND: through-flow brings the piston towards zero thrust); + towards the cover adds to F_a (par. 125(c))",
             f"=PI()*CAL_S13_rho/4*((((n_e_lu+{{nts}})/2)*{W})^2-({{nts}}*{W})^2)*(((ro_b/1000)^2-(ri_b/1000)^2)^2)", "N", Fb),
            ("Fa", "F_a,eff = p A_p - F_spring + F_bias (S12.1)", "=p_lu*0.1*A_p-F_spr+{Fb}", "N", M.S12.apply_force(5.0, A_p, 0.0, Fb)),
            ("rm", "r_m = 2/3 (r_o^3 - r_i^3)/(r_o^2 - r_i^2) (uniform pressure)", "=2/3*(fo^3-fi^3)/(fo^2-fi^2)", "mm", lu["r_m"]),
            ("Tc", "lock-up capacity n_f mu F_a,eff r_m (step 8)", "=n_f*mu_lu*{Fa}*{rm}/1000", "Nm", lu["T_c"]),
            ("pf", "facing pressure F_a,eff/(pi (r_o^2 - r_i^2))", "={Fa}/(PI()*(fo^2-fi^2))", "MPa", lu["p_f"]),
            ("rat", "shudder end-point ratio mu_d,end/mu_s (S12.6)", "=mu_d_end/mu_s", "-", sh["ratio"]),
            ("shs", "end-point status (PASS >= 1, INFO >= 0.95, else FAIL)", '=IF({rat}>=1,"PASS",IF({rat}>=0.95,"INFO","FAIL"))', "-", sh["end_point_status"])]
    vertical(wlu, rows)
    t0 = 2 + len(rows) + 2
    wlu.cell(row=t0 - 1, column=1, value="Lock-up capacity at speed ratio (lockup_at): omega_cover = omega_e, omega_turb,side = SR omega_e")
    for j, h in enumerate(["SR", "F_bias [N] (upper bound)", "F_a,eff [N]", "T_c [Nm] (upper bound)", "module F_bias", "module T_c"], 1):
        wlu.cell(row=t0, column=j, value=h)
    style_header(wlu, t0, 6)
    for k, sr in enumerate((0.9, 0.95, 1.0), start=1):
        r = t0 + k
        la = M.lockup_at(2000, sr, 1, 0.12, 5.0, A_p, 125, 100, 125, 60)
        wlu.cell(row=r, column=1, value=sr)
        wlu[f"B{r}"] = f"=PI()*CAL_S13_rho/4*((((n_e_lu+A{r}*n_e_lu)/2)*{W})^2-(A{r}*n_e_lu*{W})^2)*(((ro_b/1000)^2-(ri_b/1000)^2)^2)"
        wlu[f"C{r}"] = f"=p_lu*0.1*A_p-F_spr+B{r}"
        wlu[f"D{r}"] = f"=n_f*mu_lu*C{r}*2/3*(fo^3-fi^3)/(fo^2-fi^2)/1000"
        wlu[f"E{r}"], wlu[f"F{r}"] = la["F_bias"], la["T_c"]
    wlu.column_dimensions["A"].width = 60
    build.layout["lockup_table_first"] = t0 + 1

    # Damper (S13.4, resonance, pendulum S13.5)
    wda = wb.create_sheet("Damper")
    dmp = M.damper_resonance(M.k_eff(300, math.radians(15)), 0.15, 0.08, 1200)
    rows = [("ke", "k_eff = T/theta (S13.4)", "=T_dmp/RADIANS(th_dmp)", "Nm/rad", M.k_eff(300, math.radians(15))),
            ("fr", "f_res = sqrt(k (J1+J2)/(J1 J2))/2pi", "=SQRT({ke}*(J1+J2)/(J1*J2))/(2*PI())", "Hz", dmp["f_res_Hz"]),
            ("ff", "firing frequency (cylinders/2) n/60", "=n_cyl/2*n_lu_min/60", "Hz", dmp["f_fire_Hz"]),
            ("ra", "separation ratio f_fire/f_res", "={ff}/{fr}", "-", dmp["ratio"]),
            ("iso", "isolating: f_fire/f_res > sqrt 2", "={ra}>SQRT(2)", "-", dmp["isolating"]),
            ("Rr", "pendulum R/r = n^2 (S13.5)", "=n_ord^2", "-", M.pendulum_order(n_order=2.0)["R_over_r"]),
            ("no", "order from R/r: n = sqrt(R/r)", "=SQRT({Rr})", "-", M.pendulum_order(R_over_r=4.0)["n_order"])]
    vertical(wda, rows)

    # Benchmark (live)
    wbm = wb.create_sheet("Benchmark")
    a = B.L01054
    brows = [("lam", "L01-054 lambda_I0 (eq. 14)", a["lam"], "-"), ("D", "D_a", a["D_mm"], "mm"), ("rho", "rho", a["rho"], "kg/m3"),
             ("T", "T_I at stall", a["T_stall"], "Nm"),
             ("KT", "K_T = lambda rho D^5", "={lam}*{rho}*({D}/1000)^5", "Nm/(rad/s)^2"),
             ("K", "K = (60/2pi)/sqrt(K_T)", f"=1/({W}*SQRT({{KT}}))", "rpm/sqrt(Nm)"),
             ("n", "n_stall = K sqrt(T)", "={K}*SQRT({T})", "rpm", a["n_stall"]),
             ("n1", "L01-013 stall speed (test 1)", 2639.0, "rpm"), ("T1", "input torque", 203.3, "Nm"),
             ("K1", "K = n/sqrt(T)", "={n1}/SQRT({T1})", "rpm/sqrt(Nm)", 185.1),
             ("Ti", "idle load (601/K)^2 vs Drive - Neutral 13.7 Nm", "=(601/{K1})^2", "Nm", 13.7),
             ("bl", "K_T band low (RULINGS round 6 §140)", M.KT_BAND[0], "Nm/(rad/s)^2"), ("bh", "K_T band high", M.KT_BAND[1], "Nm/(rad/s)^2"),
             ("Klo", "K_stall at band high = 9.549/sqrt(K_T)", "=60/(2*PI())/SQRT({bh})", "rpm/sqrt(Nm)", M.K_from_KT(M.KT_BAND[1])),
             ("Khi", "K_stall at band low", "=60/(2*PI())/SQRT({bl})", "rpm/sqrt(Nm)", M.K_from_KT(M.KT_BAND[0])),
             ("kin", "L01-054 K_T within the band", "=AND({KT}>={bl},{KT}<={bh})", "-")]
    vertical(wbm, brows)
    wbm.cell(row=1, column=4, value="Published")

    write_cover(ws, code="S13", title="Torque converter matching", version=M.VERSION,
                purpose="Matches a torque converter to engine and gearbox: characteristic (K, K_T, lambda), stall, load line, efficiency, coupling point, "
                        "sizing, idle/creep, launch, lock-up capacity with rotation bias, shudder screen, damper and pendulum checks.",
                inputs="Converter characteristic (user or the L01-006 family), engine curve (S01; stand-in here), ratios and vehicle (S01), lock-up/damper data. "
                       "Symbols per RULINGS §99: T_pump, n_pump.",
                benchmark="L01-054 stall from lambda PASS (2,597 vs 2,600 rpm); L01-013 K and idle PASS; family efficiency peak and coupling PASS; "
                          "K_T band 3.3-4.3e-3 with lambda per case PASS (RULINGS round 6 §140); launch, step-8 held cases, B3/B4 NOT_RUN",
                open_cals=[c.name for c in M.CALIBRATIONS.values()], equations=["S13.1", "S13.2", "S13.3", "S13.4", "S13.5", "S13.6"],
                module="s13_torque_converter.py (lock-up via s12_wet_clutches.py)", spec="SPEC.md v0.3.4 (RULINGS round 5 §99; round 6 §140, §125, §144(b)(c); Fable 216(a))")
    wb._sheets.sort(key=lambda w: ORDER.index(w.title))
    wb.save(path)
    return path


if __name__ == "__main__":
    print(build())
