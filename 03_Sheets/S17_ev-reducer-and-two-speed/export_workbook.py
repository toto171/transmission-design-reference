"""Writes S17_ev-reducer-and-two-speed.xlsx from the module (SPEC v0.2.3 'Workbook:' line, 13 tabs: Cover, Inputs, Motor, RatioWindow, StageSplit, HighSpeed,
TwoSpeed, Efficiency, Spectrum, ParkLock, DHT, Benchmark, Calibrations). Live formulas for every step; the stage-split enumeration list is a value
table (the Benchmark deviation and status cells are live). No Imports tab: S17 imports no other sheet's result (k_1, k_2, F_z,drive and the ratio inputs are inputs; the Workbook line has no Imports tab, BACKLOG row).
The loss coefficients on Efficiency/TwoSpeed are a SYNTHETIC test fixture (no motor map is held), not CAL_S17_motor_loss_map. The module writes the workbook."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s17_ev_reducer as M  # noqa: E402
from sheetkit import write_cover, write_calibrations, style_header, mark_input, mark_calibrate, define_name  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.chart import ScatterChart, Reference, Series  # noqa: E402

OUT = os.path.join(HERE, "S17_ev-reducer-and-two-speed.xlsx")
ORDER = ["Cover", "Inputs", "Motor", "RatioWindow", "StageSplit", "HighSpeed", "TwoSpeed", "Efficiency", "Spectrum", "ParkLock", "DHT", "Benchmark", "Calibrations"]

# test cases for the tabs (inputs, not module outputs)
CYCLE = [(30.0, 3000.0), (50.0, 4000.0), (60.0, 2500.0), (70.0, 2000.0), (80.0, 1500.0), (65.0, -1500.0), (55.0, -1000.0), (90.0, 1000.0), (120.0, 600.0), (150.0, 500.0)]
EFF_POINTS = [(100.0, 4000.0, 20.0), (50.0, 8000.0, 40.0), (20.0, 8860.0, 60.0), (-80.0, 3000.0, 10.0), (200.0, 2000.0, 5.0)]
SPEC_BINS = [(2000.0, 300.0, 1000.0), (600.0, 900.0, 50000.0), (150.0, 1000.0, 400000.0), (-1200.0, 500.0, 2000.0), (-300.0, 800.0, 30000.0)]
LOSS_COEF = (0.4, 2.0e-4, 1.0e-5)     # SYNTHETIC fixture a0, a1, a2 (kW, kW/rpm, kW/Nm^2)
ETA_GEAR_FIXTURE = 0.97               # SYNTHETIC fixture


class Sheet:
    def __init__(self, wb, ws):
        self.wb, self.ws, self.r = wb, ws, 1
        ws.column_dimensions["A"].width = 64
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 12

    def title(self, text):
        self.ws.cell(row=self.r, column=1, value=text)
        self.r += 1

    def add(self, name, label, v, unit="", kind=None):
        ws = self.ws
        ws.cell(row=self.r, column=1, value=label)
        cl = ws.cell(row=self.r, column=2, value=v)
        ws.cell(row=self.r, column=3, value=unit)
        if kind == "i":
            mark_input(cl)
        elif kind == "c":
            mark_calibrate(cl)
        if name:
            define_name(self.wb, name, ws.title, f"$B${self.r}")
        self.r += 1
        return self.r - 1

    def gap(self):
        self.r += 1


def table(ws, r0, headers, rows, inputs_cols=()):
    for j, h in enumerate(headers, 1):
        ws.cell(row=r0, column=j, value=h)
    style_header(ws, r0, len(headers))
    for k, row in enumerate(rows):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=r0 + 1 + k, column=j, value=v)
            if j in inputs_cols:
                mark_input(c)
    return r0 + 1



def write_benchmark_rows(wbm, entries, label=lambda e: e["application"], first_row=4, header_row=3):
    """Run record with the deviation and status as live formulas (Fable-2 236(e)); I, J hold the numeric tolerance or range ends.
    INFO, NOT_RUN and overridden-status rows keep the recorded status as text. Returns the row index after the last row."""
    h = ["Application", "Check", "Ours", "Public", "Deviation", "Tolerance", "Status", "Note", "Tol (rel) / lo", "hi"]
    for j, x in enumerate(h, 1):
        wbm.cell(row=header_row, column=j, value=x)
    style_header(wbm, header_row, len(h))
    r = first_row
    for e in entries:
        for ck in e["checks"]:
            tol, ours, pub = ck["tolerance"], ck["ours"], ck["public"]
            vals = [label(e), ck["name"], ours, pub, None, tol, None, ck["note"]]
            for j, v in enumerate(vals, 1):
                wbm.cell(row=r, column=j, value=str(v) if isinstance(v, (dict, list, tuple)) else v)
            st = ck["status"]
            num = isinstance(ours, (int, float)) and not isinstance(ours, bool)
            if st not in ("PASS", "FAIL") or ours is None:
                wbm.cell(row=r, column=7, value=st)
            elif num and isinstance(tol, str) and tol.startswith("±") and isinstance(pub, (int, float)) and pub:
                wbm.cell(row=r, column=9, value=float(tol[1:].replace("%", "").strip()) / 100.0)
                wbm.cell(row=r, column=5, value=f"=C{r}/D{r}-1")
                wbm.cell(row=r, column=7, value=f'=IF(ABS(E{r})<=I{r},"PASS","FAIL")')
            elif num and isinstance(tol, str) and tol.startswith("["):
                lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
                wbm.cell(row=r, column=9, value=lo)
                wbm.cell(row=r, column=10, value=hi)
                wbm.cell(row=r, column=7, value=f'=IF(AND(OR(I{r}="",C{r}>=I{r}),OR(J{r}="",C{r}<=J{r})),"PASS","FAIL")')
            elif isinstance(ours, bool):
                wbm.cell(row=r, column=7, value=f'=IF(C{r},"PASS","FAIL")')
            else:
                wbm.cell(row=r, column=7, value=st)
            r += 1
    wbm.column_dimensions["B"].width = 60
    wbm.column_dimensions["H"].width = 80
    return r


def build(path=OUT, entries=None):
    R = M.run()
    b9, b10 = R["b9"], R["b10"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Cover"
    write_cover(ws, code="S17", title="EV reducer and two-speed", version=M.VERSION,
                purpose="Single-speed ratio window and top-speed power check (S17.1, S17.1b), traction flag band, stage split, high-speed checks (S17.2), NVH choices, the two-speed pair, "
                        "base speed, shift line with hysteresis and regen hold-off, efficiency on the DC-link basis (S17.6), rating torque and spectrum, park lock, DHT machine sizing (S17.9).",
                inputs="B9 Model 3 (book ch22 worked example, pack B9 v0.2) and B10 Taycan rear unit (Robinette 2026 L10-017, pack B10); synthetic loss fixture (no motor map held)",
                benchmark="B10 window 4.32 to 8.54 PASS (7.47 at 14 000 rpm), ratios 8.160 / 15.56 / phi 1.907 PASS; B9 window contains 9.04 PASS; stage-split motor-side ratio below the output-side one and inside 2.3 to 2.7 PASS (SPEC v0.2.3); "
                          "B9 cycle energy NOT_RUN (no map held)",
                open_cals=["CAL_S17_motor_loss_map (empty)", "CAL_S17_ratchet_speed (no default, empty cell)"],
                equations=["S17.1", "S17.1b", "S17.2", "S17.6", "S17.9"], module="s17_ev_reducer.py", spec=f"SPEC.md v{M.SPEC_VERSION}; RULINGS round 8 s182; fable s193; fable-2 s220")

    # ---------------------------------------------------------------- Inputs
    S = Sheet(wb, wb.create_sheet("Inputs"))
    S.title("B9 Model 3 (book ch22 worked example; pack B9 v0.2)")
    S.add("b9_C", "rolling circumference 235/45R18 (Continental data)", 2040.0, "mm", "i")
    S.add("b9_m", "GVW 5400 lb (AAM Crecelius 2021 slide 23)", b9["m"], "kg", "i")
    S.add("b9_etwlb", "equivalent test weight SR+ RWD (EPA, B9-S08)", 3875.0, "lb", "i")
    S.add("b9_gr", "programme grade 30 % (tan theta)", b9["grade"], "-", "i")
    S.add("b9_f0", "f_0 (CAL_S01_f0_f1)", b9["f0"], "-", "i")
    S.add("b9_Tax", "drive-unit axle torque (AAM slide 11)", b9["T_pk_axle"], "Nm", "i")
    S.add("b9_i", "ratio 9.04 (EPA MY2019 RWD, High)", b9["i_target"], "-", "i")
    S.add("b9_eta", "eta applied to the axle-referred motor torque (axle torque already net)", 1.0, "-", "i")
    S.add("b9_eta_dl", "eta_dl for the S17.1b check (CAL_S01_eta_dl)", b9["eta"], "-", "i")
    S.add("b9_n", "motor speed limit (B9-S11, S12)", b9["n_max"], "rpm", "i")
    S.add("b9_v", "v_max read the other way, 18 100 rpm through 9.04 (book VII-22.05; variant v_max not held)", b9["v_max"], "km/h", "i")
    S.add("b9_mu", "mu_max (CAL_S01_mu_max)", b9["mu"], "-", "i")
    S.add("b9_xi", "static rear share (CAL_S01_xi); F_z,drive of S01.5a is not held, static form shown", b9["xi"], "-", "i")
    S.add("b9_P", "motor power at 18 100 rpm (B9-S12 Sec. V)", b9["P_at_nmax_kW"], "kW", "i")
    S.add("b9_Froad", "road load at v_max (EPA target coefficients, extrapolated; book VII-22.18)", b9["F_road_vmax"], "N", "i")
    S.add("b9_Tm", "motor peak torque (pack B9, Low)", b9["T_pk_motor"], "Nm", "i")
    S.add("b9_Pk", "motor peak power (pack B9, Low)", 202.0, "kW", "i")
    S.gap()
    S.title("B10 Taycan rear unit (Robinette 2026, L10-017 Fig. 2 p.4 model values; Porsche 2019c p.3)")
    for nm, lab, v, u in (("b10_r", "rolling radius", b10["r_dyn"], "m"), ("b10_m", "mass", b10["m"], "kg"), ("b10_gr", "programme grade 30 %", b10["grade"], "-"),
                          ("b10_F0", "rolling resistance F_0 (Robinette)", b10["F0"], "N"), ("b10_T", "rear motor peak torque", b10["T_pk"], "Nm"),
                          ("b10_P", "rear motor peak power", 370.0, "kW"), ("b10_eta", "eta_dl (CAL_S01_eta_dl)", b10["eta"], "-"),
                          ("b10_n", "motor speed limit (Porsche via Robinette p.17)", b10["n_max"], "rpm"), ("b10_n14", "motor speed limit as measured (Rosenberger p.10)", b10["n_max_alt"], "rpm"),
                          ("b10_v", "top speed (Porsche 2019c p.3)", b10["v_max"], "km/h"), ("b10_za1", "input stage gear (L10-017 Fig. 3 p.5)", 82, "teeth"),
                          ("b10_za2", "input stage pinion", 29, "teeth"), ("b10_zf1", "final drive gear", 101, "teeth"), ("b10_zf2", "final drive pinion", 35, "teeth"),
                          ("b10_zs", "sun (S14.1, L10-017)", 49, "teeth"), ("b10_zr", "ring", 103, "teeth")):
        S.add(nm, lab, v, u, "i")
    S.gap()
    S.title("Calibrations used (values on the Calibrations tab)")
    S.add("cal_eta_m", "CAL_S17_eta_m (exported to S10 step 9)", M.eta_m(), "-", "c")
    S.add("cal_overload", "CAL_S17_overload", M.cal("CAL_S17_overload"), "-", "c")
    S.add("cal_hyst", "CAL_S17_shift_hyst band (75 up, 54 down)", M.cal("CAL_S17_shift_hyst")["band_kmh"], "km/h", "c")
    S.add("cal_vt_splash", "CAL_S17_vt_limit splash", M.cal("CAL_S17_vt_limit")["splash"], "m/s", "c")
    S.add("cal_vt_jet", "CAL_S17_vt_limit jet", M.cal("CAL_S17_vt_limit")["jet"], "m/s", "c")
    S.add("cal_ndm_ev", "CAL_S17_ndm_limit EV steel-ball (S07, L10-084, L10-074)", M.cal("CAL_S17_ndm_limit")["EV_steel_ball"], "mm rpm", "c")
    S.add("cal_ndm_conv", "CAL_S17_ndm_limit conventional (S07)", M.cal("CAL_S17_ndm_limit")["conventional"], "mm rpm", "c")

    # ---------------------------------------------------------------- Motor
    S = Sheet(wb, wb.create_sheet("Motor"))
    S.title("Motor envelope on the motor shaft (B9, pack values, Low): T(n) = MIN(T_pk, P_pk/omega); base speed n_m,b = 60 P/(2 pi T)")
    S.add("b9_nb", "base speed n_m,b = 60 P_m,pk/(2 pi T_m,pk) (B9)", "=60*b9_Pk*1000/(2*PI()*b9_Tm)", "rpm")
    S.add("b10_nb", "base speed n_m,b (B10: 370 kW, 610 Nm)", "=60*b10_P*1000/(2*PI()*b10_T)", "rpm")
    S.gap()
    r0 = S.r
    rows = []
    for k, n in enumerate([0, 1000, 2000, 3000, 4000, 5000, 6000, 8000, 10000, 12000, 14000, 16000, 18100]):
        r = r0 + 1 + k
        rows.append([float(n), f"=IF(A{r}<=b9_nb,b9_Tm,b9_Pk*1000/(A{r}*2*PI()/60))", f"=B{r}*A{r}*2*PI()/60/1000"])
    table(S.ws, r0, ["n rpm", "T_m,pk(n) Nm (B9)", "P kW"], rows, inputs_cols=(1,))
    ch = ScatterChart()
    ch.title = "B9 motor envelope (pack values)"
    ch.x_axis.title, ch.y_axis.title = "rpm", "Nm"
    ser = Series(Reference(S.ws, min_col=2, min_row=r0 + 1, max_row=r0 + len(rows)), Reference(S.ws, min_col=1, min_row=r0 + 1, max_row=r0 + len(rows)), title="T_m,pk")
    ch.series.append(ser)
    S.ws.add_chart(ch, "F3")
    wb.layout = {"motor_first": r0 + 1, "motor_n": len(rows)}

    # ---------------------------------------------------------------- RatioWindow
    S = Sheet(wb, wb.create_sheet("RatioWindow"))
    S.title("S17.1  r_dyn m g (sin th + f_0 cos th)/(T_m,pk eta) <= i <= 2 pi r_dyn n_m,max/(60 v_max);  th = atan(grade)")
    S.add("b9_r", "B9 r_dyn = circumference/(2 pi)", "=b9_C/1000/(2*PI())", "m")
    S.add("b9_TE", "B9 T_m,pk eta referred to the motor = axle torque/i", "=b9_Tax/b9_i*b9_eta", "Nm")
    S.add("b9_imin", "B9 i_min (grade, GVW)", "=b9_r*b9_m*9.81*(SIN(ATAN(b9_gr))+b9_f0*COS(ATAN(b9_gr)))/b9_TE", "-")
    S.add("b9_imax", "B9 i_max (top speed)", "=2*PI()*b9_r*b9_n/(60*b9_v/3.6)", "-")
    S.add("b9_in", "B9 window contains 9.04 (to 0.1 %)", "=AND(b9_i>=b9_imin,b9_i<=b9_imax*1.001)", "")
    S.add("b9_empty", "B9 window empty", "=b9_imin>b9_imax", "")
    S.add("b9_iacc", "acceleration bound (0-100 km/h via S01.7)", "NOT_RUN: S01 engine, not imported (BACKLOG)", "")
    S.title("S17.1b  T_m(n at v_max) i eta/r_dyn >= road load")
    S.add("b9_Tvmax", "B9 T_m at n_max = P/omega", "=b9_P*1000/(b9_n*2*PI()/60)", "Nm")
    S.add("b9_Fw", "B9 wheel force at v_max", "=b9_Tvmax*b9_i*b9_eta_dl/b9_r", "N")
    S.add("b9_pwok", "B9 power check", "=b9_Fw>=b9_Froad", "")
    S.title("Traction as a flag band (S01.5a form; F_z,drive an input, static share shown)")
    S.add("b9_Fz", "B9 F_z,drive = xi m_ETW g", "=b9_xi*b9_etwlb*0.45359237*9.81", "N")
    S.add("b9_itrac", "B9 i_trac = r mu F_z/(T eta)", "=b9_r*b9_mu*b9_Fz/b9_TE", "-")
    S.add("b9_tflag", "B9 candidate 9.04 above the traction limit (flag)", "=b9_i>b9_itrac", "")
    S.add("b9_tover", "B9 motor force over tyre limit", "=b9_TE*b9_i/b9_r/(b9_mu*b9_Fz)", "-")
    S.gap()
    S.add("b10_fr", "B10 f_0 = F_0/(m g)", "=b10_F0/(b10_m*9.81)", "-")
    S.add("b10_imin", "B10 i_min", "=b10_r*b10_m*9.81*(SIN(ATAN(b10_gr))+b10_fr*COS(ATAN(b10_gr)))/(b10_T*b10_eta)", "-")
    S.add("b10_imax", "B10 i_max (16 000 rpm, 260 km/h)", "=2*PI()*b10_r*b10_n/(60*b10_v/3.6)", "-")
    S.add("b10_imax14", "B10 i_max at 14 000 rpm", "=2*PI()*b10_r*b10_n14/(60*b10_v/3.6)", "-")
    S.add("b10_empty", "B10 window empty", "=b10_imin>b10_imax", "")

    # ---------------------------------------------------------------- StageSplit
    S = Sheet(wb, wb.create_sheet("StageSplit"))
    S.title("Step 2: i = (z2/z1)(z4/z3); B9 teeth 81/31 x 83/24 (Low) against the target; the enumeration list below is a value table from the module")
    for nm, v in (("s_z1", 31), ("s_z2", 81), ("s_z3", 24), ("s_z4", 83)):
        S.add(nm, nm, v, "teeth", "i")
    S.add("s_ia", "i_a = z2/z1", "=s_z2/s_z1", "-")
    S.add("s_ib", "i_b = z4/z3", "=s_z4/s_z3", "-")
    S.add("s_i", "i", "=s_ia*s_ib", "-")
    S.add("s_err", "error against 9.04", "=s_i/b9_i-1", "-")
    S.add("s_hunt", "hunting pairs (both gcd = 1)", "=AND(GCD(s_z1,s_z2)=1,GCD(s_z3,s_z4)=1)", "")
    S.gap()
    sp = M.stage_split(b9["i_teeth"], tol=0.002, m_n_mm=1.0, n_motor_rpm=15000.0)[:10]
    rows = []
    r0 = S.r
    for k, s_ in enumerate(sp):
        r = r0 + 1 + k
        z = s_["z"]
        rows.append([z[0], z[1], z[2], z[3], f"=(B{r}/A{r})*(D{r}/C{r})", f"=B{r}/A{r}", f"=E{r}/b9_i-1", f"=PI()*(1*A{r})*15000/60000"])
    table(S.ws, r0, ["z1", "z2", "z3", "z4", "i", "i_a", "error vs 9.04", "v_t1 m/s (m_n 1 mm, 15 000 rpm, illustrative)"], rows, inputs_cols=(1, 2, 3, 4))
    S.ws.cell(row=r0 + 12, column=1, value="Top 10 of the module's ranking (first-stage v_t, then mesh sum); module 1 mm and 15 000 rpm are illustrative, not pack values.")

    # ---------------------------------------------------------------- HighSpeed
    S = Sheet(wb, wb.create_sheet("HighSpeed"))
    S.title("S17.2 v_t = pi d_w n/60000; n d_m against CAL_S17_ndm_limit; planetary n_rel = |n_k - n_c|. Values below are test inputs (no pack gives module or bearing data).")
    S.add("h_d", "pinion pitch diameter (test input)", 50.0, "mm", "i")
    S.add("h_n", "pinion speed (test input)", 15000.0, "rpm", "i")
    S.add("h_vt", "v_t", "=PI()*h_d*h_n/60000", "m/s")
    S.add("h_vt_ok", "v_t within the splash limit", "=h_vt<=cal_vt_splash", "")
    S.add("h_dm", "bearing mean diameter (test input)", 40.0, "mm", "i")
    S.add("h_ndm", "n d_m", "=h_n*h_dm", "mm rpm")
    S.add("h_ndm_ok", "n d_m within the EV steel-ball limit", "=h_ndm<=cal_ndm_ev", "")
    S.add("h_seal", "lip-seal surface speed, 30 mm shaft (limit 35 m/s)", "=PI()*30*h_n/60000", "m/s")
    S.add("h_ns", "planetary: sun speed (Ueberbacher validation run, 16 000 rpm)", 16000.0, "rpm", "i")
    S.add("h_zs", "sun teeth (Ueberbacher 2026 Table 1)", 29, "teeth", "i")
    S.add("h_zr", "ring teeth", 121, "teeth", "i")
    S.add("h_nc", "carrier speed, ring fixed: n_s/(1 + z_r/z_s)", "=h_ns/(1+h_zr/h_zs)", "rpm")
    S.add("h_nrel", "n_rel = |n_s - n_c|", "=ABS(h_ns-h_nc)", "rpm")

    # ---------------------------------------------------------------- TwoSpeed
    S = Sheet(wb, wb.create_sheet("TwoSpeed"))
    S.title("Step 5: Taycan ratios by teeth (L10-017 Fig. 3 p.5), phi, base speed, upshift at phi n_m,b, shift line")
    S.add("t_i2", "i_2 = (82/29)(101/35)", "=(b10_za1/b10_za2)*(b10_zf1/b10_zf2)", "-")
    S.add("t_i0", "i_0 = z_r/z_s (S14.1, double-star)", "=b10_zr/b10_zs", "-")
    S.add("t_i1", "i_1 = i_2 i_0/(i_0 - 1)", "=t_i2*t_i0/(t_i0-1)", "-")
    S.add("t_phi", "phi = i_1/i_2", "=t_i1/t_i2", "-")
    S.add("t_win_in", "i_2 inside the single-speed window", "=AND(t_i2>=b10_imin,t_i2<=b10_imax)", "")
    S.add("t_above", "i_1 above the window", "=t_i1>b10_imax", "")
    S.add("t_gain", "wheel-torque gain in launch i_1/i_2 - 1", "=t_i1/t_i2-1", "-")
    S.add("t_nup", "upshift motor speed phi n_m,b in gear 1", "=t_phi*b10_nb", "rpm")
    S.add("t_vup", "vehicle speed at that upshift", "=t_nup*2*PI()/60/t_i1*b10_r*3.6", "km/h")
    S.add("t_vlim1", "gear 1 runs out at n_max (km/h)", "=b10_n*2*PI()/60/t_i1*b10_r*3.6", "km/h")
    S.add("t_up", "hysteresis: upshift speed (L04-058 p.10)", M.cal("CAL_S17_shift_hyst")["up_kmh"], "km/h", "c")
    S.add("t_dn", "hysteresis: downshift speed", M.cal("CAL_S17_shift_hyst")["down_kmh"], "km/h", "c")
    S.add("t_h", "band h = up - down", "=t_up-t_dn", "km/h")
    S.add("t_ng", "gear efficiency in the SYNTHETIC loss fixture (no held value)", ETA_GEAR_FIXTURE, "-", "i")
    for nm, v in zip(("L_a0", "L_a1", "L_a2"), LOSS_COEF):
        S.add(nm, f"SYNTHETIC loss fixture {nm} (P_loss = a0 + a1 n + a2 T^2, kW)", v, "", "i")
    S.gap()
    r0 = S.r

    def loss(i, tw, v):          # formula text: loss in kW for gear ratio i, wheel torque tw, speed v (km/h)
        tm = f"IF({tw}>=0,{tw}/({i}*t_ng),{tw}*t_ng/{i})"
        n = f"(({v})/3.6/b10_r*60/(2*PI())*{i})"
        return f"(L_a0+L_a1*{n}+L_a2*{tm}^2)"
    hdr = ["v km/h", "T_wheel Nm", "loss g1 @ v-h/2", "loss g2 @ v-h/2", "loss g1 @ v+h/2", "loss g2 @ v+h/2", "gear", "shift"]
    rows = []
    for k, (v, T) in enumerate(CYCLE):
        r = r0 + 1 + k
        prev = "1" if k == 0 else f"G{r - 1}"
        rows.append([v, T, "=" + loss("t_i1", f"B{r}", f"A{r}-t_h/2"), "=" + loss("t_i2", f"B{r}", f"A{r}-t_h/2"),
                     "=" + loss("t_i1", f"B{r}", f"A{r}+t_h/2"), "=" + loss("t_i2", f"B{r}", f"A{r}+t_h/2"),
                     f"=IF(A{r}/3.6/b10_r*60/(2*PI())*t_i1>b10_n,2,IF({prev}=1,IF(D{r}<C{r},2,1),IF(B{r}<0,2,IF(E{r}<F{r},1,2))))", f"=IF(G{r}<>{prev},1,0)"])
    table(S.ws, r0, hdr, rows, inputs_cols=(1, 2))
    S.r = r0 + len(rows) + 2
    S.add("t_shifts", "shift count over the test cycle", f"=SUM(H{r0 + 1}:H{r0 + len(rows)})", "")
    wb.layout.update({"cyc_first": r0 + 1, "cyc_n": len(rows)})

    # ---------------------------------------------------------------- Efficiency
    S = Sheet(wb, wb.create_sheet("Efficiency"))
    S.title("Step 6, S17.6 on the DC-link basis: P_DC = P_shaft + P_loss,mot+inv. The loss coefficients are the SYNTHETIC fixture of TwoSpeed (no held map, CAL_S17_motor_loss_map empty).")
    r0 = S.r
    ns = [2000.0, 4000.0, 8000.0, 12000.0]
    Ts = [50.0, 150.0, 300.0]
    S.ws.cell(row=r0, column=1, value="eta_el(T, n) motoring: rows T Nm, columns n rpm")
    for j, n in enumerate(ns):
        mark_input(S.ws.cell(row=r0, column=2 + j, value=n))
    for k, T in enumerate(Ts):
        r = r0 + 1 + k
        mark_input(S.ws.cell(row=r, column=1, value=T))
        for j in range(len(ns)):
            col = "BCDE"[j]
            S.ws.cell(row=r, column=2 + j, value=f"=($A{r}*{col}${r0}*2*PI()/60/1000)/($A{r}*{col}${r0}*2*PI()/60/1000+L_a0+L_a1*{col}${r0}+L_a2*$A{r}^2)")
    define_name(wb, "eff_11", "Efficiency", f"$B${r0 + 1}")
    define_name(wb, "eff_34", "Efficiency", f"$E${r0 + 3}")
    S.r = r0 + 6
    S.add("e_T", "test point torque", 100.0, "Nm", "i")
    S.add("e_n", "test point speed", 4000.0, "rpm", "i")
    S.add("e_P", "P_shaft", "=e_T*e_n*2*PI()/60/1000", "kW")
    S.add("e_L", "P_loss,mot+inv", "=L_a0+L_a1*e_n+L_a2*e_T^2", "kW")
    S.add("e_Pdc", "P_DC = P_shaft + P_loss", "=e_P+e_L", "kW")
    S.add("e_eta", "eta_el = P_shaft/P_DC", "=e_P/e_Pdc", "-")
    S.add("e_Lg", "P_loss,gear (test input, S18 supplies it)", 1.5, "kW", "i")
    S.add("e_unit", "S17.6 eta_unit = P_out/(P_out + P_loss,mot+inv + P_loss,gear), P_out = P_shaft", "=e_P/(e_P+e_L+e_Lg)", "-")
    S.gap()
    r1 = S.r
    rows = []
    for k, (T, n, t) in enumerate(EFF_POINTS):
        r = r1 + 1 + k
        rows.append([T, n, t, f"=A{r}*B{r}*2*PI()/60/1000", f"=L_a0+L_a1*B{r}+L_a2*A{r}^2", f"=D{r}+E{r}", f"=F{r}*C{r}/3.6"])
    table(S.ws, r1, ["T_m Nm", "n rpm", "t s", "P_shaft kW", "P_loss kW", "P_DC kW", "E_DC Wh"], rows, inputs_cols=(1, 2, 3))
    last = r1 + len(rows)
    S.r = last + 2
    S.add("e_dist", "distance of the test cycle", 0.5, "km", "i")
    S.add("e_E", "E_DC (battery terminals, regeneration through the same map)", f"=SUM(G{r1 + 1}:G{last})", "Wh")
    S.add("e_whkm", "Wh/km", "=e_E/e_dist", "Wh/km")
    S.add("e_closure", "closure: sum P_DC t - (sum P_shaft t + sum P_loss t)",
          f"=SUMPRODUCT(F{r1 + 1}:F{last},C{r1 + 1}:C{last})-(SUMPRODUCT(D{r1 + 1}:D{last},C{r1 + 1}:C{last})+SUMPRODUCT(E{r1 + 1}:E{last},C{r1 + 1}:C{last}))", "kJ")
    S.add("e_B9", "B9 cycle energy", "NOT_RUN: no Model 3 map held", "")
    wb.layout.update({"eff_first": r1 + 1, "eff_n": len(rows)})

    # ---------------------------------------------------------------- Spectrum
    S = Sheet(wb, wb.create_sheet("Spectrum"))
    S.title("Step 7: rating torque and the spectrum in motor coordinates (negative bins kept for the coast flank)")
    S.add("sp_T", "motor peak torque (B9, Low)", "=b9_Tm", "Nm")
    S.add("sp_Tdes", "peak design torque = T_pk x CAL_S17_overload (handed to S05; CAL_S05_T_design 0.6 T_max applies there)", "=sp_T*cal_overload", "Nm")
    S.add("sp_i", "ratio", "=b9_i", "-")
    S.add("sp_eta", "gear efficiency for the torque conversion (CAL_S01_eta_dl)", "=b9_eta_dl", "-")
    S.gap()
    r0 = S.r
    rows = []
    for k, (T, n, c) in enumerate(SPEC_BINS):
        r = r0 + 1 + k
        rows.append([T, n, c, f"=IF(A{r}>=0,A{r}/(sp_i*sp_eta),A{r}*sp_eta/sp_i)", f"=B{r}*sp_i"])
    table(S.ws, r0, ["T_wheel Nm", "wheel rpm", "cycles", "T_motor Nm", "n_motor rpm"], rows, inputs_cols=(1, 2, 3))
    wb.layout.update({"sp_first": r0 + 1, "sp_n": len(rows)})

    # ---------------------------------------------------------------- ParkLock
    S = Sheet(wb, wb.create_sheet("ParkLock"))
    S.title("Step 8: park lock on the programme grade (default 30 %, L12-019 slide 11), FMVSS 114 10 % with roll-back <= 150 mm (L10-080 pp.1, 11)")
    S.add("pk_gr", "programme grade", 0.30, "-", "c")
    S.add("pk_gf", "FMVSS 114 grade", 0.10, "-", "i")
    S.add("pk_ip", "ratio wheel to pawl shaft (test input: pawl on the intermediate shaft, 83/24; location not public)", "=83/24", "-", "i")
    S.add("pk_Tw", "wheel torque held m g sin(atan g) r_dyn (B9 GVW)", "=b9_m*9.81*SIN(ATAN(pk_gr))*b9_r", "Nm")
    S.add("pk_Tp", "torque at the pawl shaft", "=pk_Tw/pk_ip", "Nm")
    S.add("pk_Tf", "FMVSS 114 wheel torque", "=b9_m*9.81*SIN(ATAN(pk_gf))*b9_r", "Nm")
    S.add("pk_roll", "roll-back limit", 150.0, "mm")
    S.add("pk_disc", "disconnect carries T_pk x CAL_S17_overload", "=b9_Tm*cal_overload", "Nm")
    S.add("ratchet_speed", "CAL_S17_ratchet_speed: NO DEFAULT (L10-080 p.11 prints no value)", None, "km/h", "c")
    S.add("pk_rs", "ratchet speed status", '=IF(ISBLANK(ratchet_speed),"EMPTY","SET")', "")
    S.add("pk_stress", "pawl tooth and pin stresses", "NOT_RUN: no equation in the spec", "")
    S.add("pk_win", "disconnect engagement window", "NOT_RUN: S10 engine, not imported", "")

    # ---------------------------------------------------------------- DHT
    S = Sheet(wb, wb.create_sheet("DHT"))
    S.title("Step 9, S17.9 (i): planetary two-mode, L10-018 eqs 39-42, 45 p.13. Test case inputs (k_1, k_2 would come from S14; no pack case).")
    for nm, lab, v, u in (("d_k1", "k_1", 2.0, "-"), ("d_k2", "k_2", 3.0, "-"), ("d_kf", "k_f", 3.0, "-"), ("d_TICE", "T_ICE,max", 150.0, "Nm"),
                          ("d_TW", "T_WHL,max", 3000.0, "Nm"), ("d_PW", "P_WHL,max", 150.0, "kW")):
        S.add(nm, lab, v, u, "i")
    S.add("d_T2", "T_MG2,max = T_WHL/(k_2 k_f) - (k_1+1) T_ICE/(k_1 k_2)", "=d_TW/(d_k2*d_kf)-(d_k1+1)*d_TICE/(d_k1*d_k2)", "Nm")
    S.add("d_P2", "P_MG2,max = k_2 k_f T_MG2 P_WHL/T_WHL", "=d_k2*d_kf*d_T2*d_PW/d_TW", "kW")
    S.add("d_T1", "T_MG1,max = T_ICE/k_1", "=d_TICE/d_k1", "Nm")
    S.add("d_P1", "P_MG1,max ~ (k_1+k_2+1) P_WHL/((k_2+1)(k_1+1))", "=(d_k1+d_k2+1)*d_PW/((d_k2+1)*(d_k1+1))", "kW")
    S.add("d_kG2", "k_G2 = k_1 k_f/(k_2+1)", "=d_k1*d_kf/(d_k2+1)", "-")
    S.title("S17.9 (ii) series-parallel: generator >= engine power")
    S.add("d_Pe", "engine power (test input)", 80.0, "kW", "i")
    S.add("d_Pg", "generator power (test input)", 90.0, "kW", "i")
    S.add("d_gok", "generator >= engine", "=d_Pg>=d_Pe", "")

    # ---------------------------------------------------------------- Benchmark, Calibrations
    wbm = wb.create_sheet("Benchmark")
    wbm["A1"] = "Benchmark runs (04_Benchmarks/benchmarks.json, sheet S17)"
    if entries:
        write_benchmark_rows(wbm, entries)
    write_calibrations(wb.create_sheet("Calibrations"), M.CALIBRATIONS)
    wb._sheets.sort(key=lambda w: ORDER.index(w.title))
    wb.save(path)
    return wb, R


def save(path=OUT, entries=None):
    wb, R = build(path, entries)
    return path, R


if __name__ == "__main__":
    print(save()[0])
