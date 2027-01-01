"""S01 workbook writer: builds S01_vehicle-targets-and-ratios.xlsx from the module with live formulas.

Every output cell is a formula on the Inputs and Calibrations sheets, so the workbook
recalculates when an input changes. Layout (SPEC §10): Cover, Inputs, Targets, Ratios,
TractiveForce (with chart), ShiftMap, Accel, Benchmark, Calibrations.
"""
from __future__ import annotations

import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import ScatterChart, Reference, Series
from openpyxl.utils import get_column_letter as L

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s01_vehicle_targets_ratios as M  # noqa: E402
from sheetkit import (define_name, mark_input, mark_calibrate, style_header, write_cover)  # noqa: E402

NG = 10                       # gear columns provided
GRID = M.speed_grid()
NROW = len(GRID)
TF0 = 3                       # first data row on TractiveForce
OUT = os.path.join(HERE, "S01_vehicle-targets-and-ratios.xlsx")

CAL_CELLS = [  # (defined name, placeholder, value, unit, basis)
    ("CAL_S01_kdyn", "CAL_S01_kdyn", 0.97, "-"),
    ("CAL_S01_f0", "CAL_S01_f0_f1 (f_0)", 0.010, "-"),
    ("CAL_S01_f1", "CAL_S01_f0_f1 (f_1)", 0.0, "s/m"),
    ("CAL_S01_mu_max", "CAL_S01_mu_max", 0.9, "-"),
    ("CAL_S01_eta_manual", "CAL_S01_eta_dl (manual)", 0.95, "-"),
    ("CAL_S01_eta_DCT", "CAL_S01_eta_dl (DCT)", 0.95, "-"),
    ("CAL_S01_eta_AT", "CAL_S01_eta_dl (AT)", 0.90, "-"),
    ("CAL_S01_eta_EV", "CAL_S01_eta_dl (EV)", 0.96, "-"),
    ("CAL_S01_shift_hyst", "CAL_S01_shift_hyst", 6.0, "km/h"),
    ("CAL_S01_n_launch", "CAL_S01_n_launch", 1500.0, "rpm"),
    ("CAL_S01_xi", "CAL_S01_xi", 0.5, "-"),
    ("CAL_S01_n_eco_up", "CAL_S01_n_eco_up", 2000.0, "rpm"),
    ("CAL_S01_overrun", "CAL_S01_overrun", 0.05, "-"),
    ("CAL_S01_h_cg", "CAL_S01_h_cg", 0.5, "m"),
    ("CAL_S01_lf_L", "CAL_S01_lf_L", 0.5, "-"),
    ("CAL_S01_v1_sports", "CAL_S01_v1_target (hot-hatch/sports)", 65.0, "km/h"),
    ("CAL_S01_v1_muscle", "CAL_S01_v1_target (muscle/GT)", 95.0, "km/h"),
    ("CAL_S01_v1_supercar", "CAL_S01_v1_target (supercar)", 105.0, "km/h"),
    ("CAL_S01_tshift_manual", "CAL_S01_t_shift (manual)", 0.4, "s"),
    ("CAL_S01_tshift_DCT", "CAL_S01_t_shift (DCT)", 0.0, "s"),
    ("CAL_S01_tshift_AT", "CAL_S01_t_shift (AT)", 0.2, "s"),
    ("CAL_S01_tshift_EV", "CAL_S01_t_shift (EV)", 0.0, "s"),
]


def interp(x: str) -> str:
    """Excel linear interpolation of eng_T over eng_n, held at the ends (mirrors M.interp_torque)."""
    m = f"MATCH({x},eng_n,1)"
    return (f"IF({x}<=INDEX(eng_n,1),INDEX(eng_T,1),IF({x}>=INDEX(eng_n,eng_count),INDEX(eng_T,eng_count),"
            f"INDEX(eng_T,{m})+({x}-INDEX(eng_n,{m}))*(INDEX(eng_T,{m}+1)-INDEX(eng_T,{m}))"
            f"/(INDEX(eng_n,{m}+1)-INDEX(eng_n,{m}))))")


def grade_fn(F: str, m: str, f: str) -> str:
    """Excel twin of M.grade_from_surplus (f already 0 for the coast-down form)."""
    return f"100*TAN(ASIN(MAX(-1,MIN(1,({F})/(({m})*g)/SQRT(1+({f})^2))))-ATAN({f}))"


def export(veh: M.Vehicle = None, eng: M.Engine = None, tg: M.Targets = None, rs: M.RatioSet = None,
           arch: str = "manual", path: str = OUT, case_label: str = "", sources: dict = None,
           benchmark_rows: list = None, benchmark_summary: str = "not run") -> str:
    if veh is None:
        from benchmark_cases import workbook_case
        veh, eng, tg, rs, arch, case_label, sources = workbook_case()
        benchmark_rows, benchmark_summary = _benchmark_record()
    sources = sources or {}
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"

    # ------------------------------------------------------------------ Calibrations
    wc = wb.create_sheet("Calibrations")
    hdr = ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"]
    for j, h in enumerate(hdr, 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, len(hdr))
    for i, (nm, ph, val, unit) in enumerate(CAL_CELLS, start=2):
        base = M.CALIBRATIONS[ph.split(" ")[0]]
        wc.cell(row=i, column=1, value=ph)
        c = wc.cell(row=i, column=2, value=val)
        mark_calibrate(c)
        wc.cell(row=i, column=3, value=unit)
        wc.cell(row=i, column=4, value=base.basis)
        wc.cell(row=i, column=5, value=base.fills_with)
        wc.cell(row=i, column=6, value="yes" if base.added_by_builder else "")
        define_name(wb, nm, "Calibrations", f"$B${i}")
    for col, w in zip("ABCDEF", (28, 12, 8, 70, 60, 10)):
        wc.column_dimensions[col].width = w

    # ------------------------------------------------------------------ Inputs
    wi = wb.create_sheet("Inputs", 1)
    for j, h in enumerate(["Name", "Value", "Unit", "Meaning", "Source / confidence"], 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 5)
    W = AR = D = None
    if veh.tyre:
        W, AR, D = M.parse_tyre(veh.tyre)
    A_, B_, C_ = veh.ABC_rl if veh.ABC_rl else (None, None, None)
    cal = M.CALIBRATIONS

    def calval(v, default, ref):
        return ref if (v is None or v == default) else v

    rows = [
        ("case", case_label, "-", "case loaded in this workbook"),
        ("arch", arch, "-", "manual / DCT / AT / EV (selects eta_dl and t_shift defaults)"),
        ("m_kerb", veh.m_kerb, "kg", "kerb mass"),
        ("m_gvw", veh.m_gvw, "kg", "gross vehicle mass"),
        ("m_tow", veh.m_tow, "kg", "trailer mass"),
        ("m_test", veh.m_test, "kg", "mass for acceleration (blank = kerb)"),
        ("tyre_W", W, "mm", f"tyre section width ({veh.tyre or 'n/a'})"),
        ("tyre_AR", AR, "%", "aspect ratio"),
        ("tyre_D", D, "in", "rim diameter"),
        ("r_dyn_override", veh.r_dyn_mm, "mm", "dynamic radius if known (overrides tyre)"),
        ("rev_per_km", veh.rev_per_km, "1/km", "ETRTO / maker revolutions per km (preferred)"),
        ("k_dyn", calval(veh.k_dyn, cal["CAL_S01_kdyn"].default, "=CAL_S01_kdyn"), "-", "r_dyn / r_0"),
        ("f_0", calval(veh.f0, 0.010, "=CAL_S01_f0"), "-", "rolling resistance, constant term"),
        ("f_1", calval(veh.f1, 0.0, "=CAL_S01_f1"), "s/m", "rolling resistance, speed term"),
        ("CdA", veh.CdA, "m2", "drag area"),
        ("use_ABC", 1 if veh.ABC_rl else 0, "0/1", "1 = coast-down A, B, C replace f_0, f_1, CdA"),
        ("A_rl", A_, "N", "coast-down A"), ("B_rl", B_, "N s/m", "coast-down B"), ("C_rl", C_, "N s2/m2", "coast-down C"),
        ("incl_dl", 1 if veh.road_load_includes_driveline else 0, "0/1",
         "1 = A, B, C already include driveline drag (eta not applied to F_t)"),
        ("xi", calval(veh.xi, 0.5, "=CAL_S01_xi"), "-", "driven-axle static load share"),
        ("mu_max", calval(veh.mu_max, 0.9, "=CAL_S01_mu_max"), "-", "tyre-road adhesion"),
        ("J_wheels", veh.J_wheels, "kg m2", "wheels and axle inertia, total"),
        ("vehicle_class", veh.vehicle_class, "-", "passenger / commercial / performance (S01.5 vs S01.5b)"),
        ("drive", veh.drive_axle(), "-", "driven axle RWD / FWD / AWD (S01.5a)"),
        ("wheelbase_mm", veh.wheelbase_mm, "mm", "wheelbase L (blank = static traction ceiling only)"),
        ("h_cg", calval(veh.h_cg, 0.5, "=CAL_S01_h_cg"), "m", "CG height"),
        ("lf_L", calval(veh.lf_L, 0.5, "=CAL_S01_lf_L"), "-", "l_f/L, front axle to CG over wheelbase"),
        ("perf_subclass", M.performance_subclass(veh, eng), "-",
         "performance sub-class: hot-hatch/sports, muscle/GT (T_max >= 600 Nm, RWD), supercar (SPEC v0.3)"),
        ("m_driver", M.M_DRIVER, "kg", "driver mass for the traction ceiling (GTR 15, L11-023)"),
        ("v1_target", veh.v1_target_kmh if veh.v1_target_kmh else
         '=IF(perf_subclass="supercar",CAL_S01_v1_supercar,IF(perf_subclass="muscle/GT",CAL_S01_v1_muscle,CAL_S01_v1_sports))',
         "km/h", "road speed at n_max in 1st (S01.5b, performance class)"),
        ("n_idle", eng.n_idle, "rpm", "idle speed"),
        ("n_max", eng.n_max, "rpm", "maximum engine/motor speed (blank = not published)"),
        ("n_launch", eng.n_launch, "rpm", "launch engine speed (blank = CAL_S01_n_launch; EV 0)"),
        ("J_e", eng.J_e, "kg m2", "engine + flywheel inertia"),
        ("n_eco_up", calval(eng.n_eco_up, 2000.0, "=CAL_S01_n_eco_up"), "rpm", "part-load upshift speed"),
        ("eta_dl", '=IF(arch="DCT",CAL_S01_eta_DCT,IF(arch="AT",CAL_S01_eta_AT,IF(arch="EV",CAL_S01_eta_EV,CAL_S01_eta_manual)))',
         "-", "driveline efficiency"),
        ("t_shift", '=IF(arch="DCT",CAL_S01_tshift_DCT,IF(arch="AT",CAL_S01_tshift_AT,IF(arch="EV",CAL_S01_tshift_EV,CAL_S01_tshift_manual)))',
         "s", "traction interruption per upshift"),
        ("n_gears", tg.n_gears, "-", "forward gears (max 10 in this workbook)"),
        ("v_cruise", tg.v_cruise_kmh, "km/h", "cruise speed for the top-gear target"),
        ("n_cruise_target", tg.n_cruise_rpm, "rpm", "engine speed at v_cruise in top gear (S01.4)"),
        ("grade_target", tg.grade_pct, "%", "gradeability target at GVW (S01.5)"),
        ("grade_tow", tg.grade_tow_pct, "%", "startability target at GVW + trailer"),
        ("v_crawl", tg.v_crawl_kmh, "km/h", "startability speed"),
        ("phi_2", tg.phi2, "-", "progression factor (1 = geometric)"),
        ("i_fd_target", tg.i_fd, "-", "final drive for synthesis (blank = 1, overall ratios)"),
        ("v_max_target", tg.v_max_kmh, "km/h", "top-speed target (power-matched convention)"),
    ]
    for i, (nm, val, unit, mean) in enumerate(rows, start=2):
        wi.cell(row=i, column=1, value=nm)
        c = wi.cell(row=i, column=2, value=val)
        if isinstance(val, str) and val.startswith("=CAL"):
            mark_calibrate(c)
        elif not (isinstance(val, str) and val.startswith("=")):
            mark_input(c)
        wi.cell(row=i, column=3, value=unit)
        wi.cell(row=i, column=4, value=mean)
        wi.cell(row=i, column=5, value=sources.get(nm, ""))
        define_name(wb, nm, "Inputs", f"$B${i}")
    # constants
    r0 = len(rows) + 3
    wi.cell(row=r0, column=1, value="g"); wi.cell(row=r0, column=2, value=M.G); define_name(wb, "g", "Inputs", f"$B${r0}")
    wi.cell(row=r0 + 1, column=1, value="rho"); wi.cell(row=r0 + 1, column=2, value=M.RHO_AIR)
    define_name(wb, "rho", "Inputs", f"$B${r0+1}")
    # engine table
    e0 = r0 + 4
    for j, h in enumerate(["n (rpm)", "T (Nm)", "P (kW)"], 1):
        wi.cell(row=e0, column=j, value=h)
    style_header(wi, e0, 3)
    ne = len(eng.n_rpm)
    for j, (n, T) in enumerate(zip(eng.n_rpm, eng.T_Nm), start=e0 + 1):
        mark_input(wi.cell(row=j, column=1, value=n))
        mark_input(wi.cell(row=j, column=2, value=T))
        wi.cell(row=j, column=3, value=f"=A{j}*B{j}*2*PI()/60/1000")
    define_name(wb, "eng_n", "Inputs", f"$A${e0+1}:$A${e0+ne}")
    define_name(wb, "eng_T", "Inputs", f"$B${e0+1}:$B${e0+ne}")
    define_name(wb, "eng_P", "Inputs", f"$C${e0+1}:$C${e0+ne}")
    wi.cell(row=e0 + ne + 1, column=1, value="eng_count")
    wi.cell(row=e0 + ne + 1, column=2, value="=COUNT(eng_n)")
    define_name(wb, "eng_count", "Inputs", f"$B${e0+ne+1}")
    # production ratio table
    p0 = e0 + ne + 3
    for j, h in enumerate(["gear", "i_k (production)", "i_fd for this gear", "source"], 1):
        wi.cell(row=p0, column=j, value=h)
    style_header(wi, p0, 4)
    for k in range(NG):
        rr = p0 + 1 + k
        wi.cell(row=rr, column=1, value=k + 1)
        if rs is not None and k < len(rs.ratios):
            mark_input(wi.cell(row=rr, column=2, value=rs.ratios[k]))
            mark_input(wi.cell(row=rr, column=3, value=rs.fd(k)))
            wi.cell(row=rr, column=4, value=sources.get("ratios", ""))
    define_name(wb, "prod_i", "Inputs", f"$B${p0+1}:$B${p0+NG}")
    define_name(wb, "prod_fd", "Inputs", f"$C${p0+1}:$C${p0+NG}")
    rR = p0 + NG + 1
    wi.cell(row=rR, column=1, value="i_R")
    mark_input(wi.cell(row=rR, column=2, value=rs.i_R if rs else None))
    define_name(wb, "i_R", "Inputs", f"$B${rR}")
    for col, w in zip("ABCDE", (18, 16, 9, 60, 60)):
        wi.column_dimensions[col].width = w

    # ------------------------------------------------------------------ Targets (synthesis, steps 1, 4-7, 10)
    wt = wb.create_sheet("Targets", 2)
    tr = [
        ("r_dyn_mm", '=IF(ISNUMBER(r_dyn_override),r_dyn_override,IF(ISNUMBER(rev_per_km),1000000/(2*PI()*rev_per_km),k_dyn*(12.7*tyre_D+0.01*tyre_W*tyre_AR)))', "mm", "S01.1"),
        ("r_m", "=r_dyn_mm/1000", "m", "r_dyn used everywhere (not r_static)"),
        ("eta_F", "=IF(AND(use_ABC=1,incl_dl=1),1,eta_dl)", "-", "efficiency applied to F_t"),
        ("n_launch_eff", '=IF(ISNUMBER(n_launch),n_launch,IF(arch="EV",0,CAL_S01_n_launch))', "rpm", "launch engine speed"),
        ("T_launch", "=" + interp("n_launch_eff"), "Nm", "torque at the launch speed (SPEC §9)"),
        ("n_Pmax", "=INDEX(eng_n,MATCH(MAX(eng_P),eng_P,0))", "rpm", "speed at peak power"),
        ("top_ov", '=IF(ISNUMBER(n_cruise_target),2*PI()*r_m*n_cruise_target/(60*v_cruise/3.6),"n/a")', "-", "S01.4 i_n i_fd (overdrive convention)"),
        ("pm_ov", '=IF(ISNUMBER(v_max_target),2*PI()*r_m*n_Pmax/(60*v_max_target/3.6),"n/a")', "-", "i_n i_fd, power-matched convention"),
        ("theta_g", "=ATAN(grade_target/100)", "rad", "road gradient angle theta_g of the target grade"),
        ("c_grade", "=r_m*m_gvw*g*(SIN(theta_g)+f_0*COS(theta_g))/(T_launch*eta_dl)", "-", "S01.5 gradeability candidate (overall)"),
        ("c_start", '=IF(ISNUMBER(grade_tow),r_m*(IF(use_ABC=1,A_rl+B_rl*v_crawl/3.6+C_rl*(v_crawl/3.6)^2+(m_gvw+m_tow)*g*SIN(ATAN(grade_tow/100)),(m_gvw+m_tow)*g*(f_0+f_1*v_crawl/3.6)*COS(ATAN(grade_tow/100))+(m_gvw+m_tow)*g*SIN(ATAN(grade_tow/100))+0.5*rho*N(CdA)*(v_crawl/3.6)^2))/(T_launch*eta_dl),"")', "-", "startability candidate at GVW + trailer"),
        ("c_traction", "=r_m*mu_max*xi*m_gvw*g/(T_launch*eta_dl)", "-", "traction ceiling"),
        ("m_tr", "=m_kerb+m_driver", "kg", "mass for the traction ceiling: kerb + driver, every class (SPEC v0.3)"),
        ("Fz_drive", '=IF(drive="AWD",m_tr*g,IF(ISNUMBER(wheelbase_mm),IF(drive="FWD",m_tr*g*(1-lf_L)/(1+mu_max*h_cg/(wheelbase_mm/1000)),m_tr*g*lf_L/(1-mu_max*h_cg/(wheelbase_mm/1000))),""))', "N", "S01.5a dynamic drive-axle load"),
        ("c_trac_dyn", '=IF(ISNUMBER(Fz_drive),r_m*mu_max*Fz_drive/(T_launch*eta_dl),"")', "-", "S01.5a dynamic traction ceiling (overall)"),
        ("ceiling", "=IF(ISNUMBER(c_trac_dyn),c_trac_dyn,r_m*mu_max*xi*m_tr*g/(T_launch*eta_dl))", "-", "ceiling (dynamic, else static at m_tr): cap for passenger/commercial, reported flag for performance"),
        ("c_v1", '=IF(AND(vehicle_class="performance",ISNUMBER(n_max)),2*PI()*r_m*n_max/(60*v1_target/3.6),"")', "-", "S01.5b first-gear road-speed candidate (overall)"),
        ("i1_ov", '=IF(vehicle_class="performance",IF(ISNUMBER(c_v1),c_v1,"n/a"),MIN(MAX(c_grade,c_start),ceiling))', "-", "chosen i_1 i_fd by vehicle class"),
        ("traction_limited", '=IF(vehicle_class="performance",IF(ISNUMBER(c_v1),c_v1>ceiling,FALSE),MAX(c_grade,c_start)>ceiling)', "-", "TRUE: the governing candidate exceeds the traction ceiling"),
        ("ifd_s", "=IF(ISNUMBER(i_fd_target),i_fd_target,1)", "-", "final drive for synthesis"),
        ("phi_1", '=IF(AND(ISNUMBER(top_ov),ISNUMBER(i1_ov)),IF(n_gears=1,1,(i1_ov/top_ov/phi_2^((n_gears-1)*(n_gears-2)/2))^(1/(n_gears-1))),"n/a")', "-", "S01.6 base step"),
        ("T_in_max", "=MAX(eng_T)", "Nm", "input torque rating (step 10)"),
        ("n_in_max", '=IF(ISNUMBER(n_max),n_max*(1+CAL_S01_overrun),"n/a")', "rpm", "input speed rating (step 10)"),
    ]
    for j, h in enumerate(["Name", "Value", "Unit", "Equation / note"], 1):
        wt.cell(row=1, column=j, value=h)
    style_header(wt, 1, 4)
    for i, (nm, f, unit, note) in enumerate(tr, start=2):
        wt.cell(row=i, column=1, value=nm)
        wt.cell(row=i, column=2, value=f)
        wt.cell(row=i, column=3, value=unit)
        wt.cell(row=i, column=4, value=note)
        define_name(wb, nm, "Targets", f"$B${i}")
    s0 = len(tr) + 3
    for j, h in enumerate(["gear", "synthesised i_k (S01.6)", "step"], 1):
        wt.cell(row=s0, column=j, value=h)
    style_header(wt, s0, 3)
    for k in range(1, NG + 1):
        rr = s0 + k
        wt.cell(row=rr, column=1, value=k)
        wt.cell(row=rr, column=2, value=f'=IF(OR({k}>n_gears,NOT(ISNUMBER(phi_1))),"",top_ov/ifd_s*phi_1^(n_gears-{k})*phi_2^(0.5*(n_gears-{k})*(n_gears-{k}-1)))')
        wt.cell(row=rr, column=3, value=f'=IF({k}<n_gears,IF(ISNUMBER(B{rr+1}),B{rr}/B{rr+1},""),"")')
    define_name(wb, "synth_i", "Targets", f"$B${s0+1}:$B${s0+NG}")
    wt.cell(row=s0 + NG + 1, column=1, value="synth_spread")
    wt.cell(row=s0 + NG + 1, column=2, value='=IF(ISNUMBER(phi_1),INDEX(synth_i,1)/INDEX(synth_i,n_gears),"n/a")')
    define_name(wb, "synth_spread", "Targets", f"$B${s0+NG+1}")
    wt.column_dimensions["A"].width = 18; wt.column_dimensions["B"].width = 18; wt.column_dimensions["D"].width = 50

    # ------------------------------------------------------------------ Ratios (evaluated set)
    wr = wb.create_sheet("Ratios", 3)
    rh = ["gear", "i_k", "i_fd", "overall", "step phi_k", "flag", "v at n_max (km/h)", "delta_k (S01.7)",
          "max grade GVW (%)", "max grade GVW+tow (%)", "step kind (SPEC v0.2 §7)"]
    for j, h in enumerate(rh, 1):
        wr.cell(row=1, column=j, value=h)
    style_header(wr, 1, len(rh))
    for k in range(1, NG + 1):
        rr = k + 1
        wr.cell(row=rr, column=1, value=k)
        wr.cell(row=rr, column=2, value=f'=IF({k}>n_gears,"",IF(ISNUMBER(INDEX(prod_i,{k})),INDEX(prod_i,{k}),INDEX(synth_i,{k})))')
        wr.cell(row=rr, column=3, value=f'=IF({k}>n_gears,"",IF(ISNUMBER(INDEX(prod_fd,{k})),INDEX(prod_fd,{k}),ifd_s))')
        wr.cell(row=rr, column=4, value=f'=IF({k}>n_gears,"",B{rr}*C{rr})')
        wr.cell(row=rr, column=5, value=f'=IF({k}<n_gears,D{rr}/D{rr+1},"")')
        cond2 = "FALSE" if k == 1 else f"E{rr}>E{rr-1}+1E-12"
        wr.cell(row=rr, column=6, value=(f'=IF(E{rr}="","",IF(AND(E{rr}>1.6,{cond2}),">1.6; larger than step below",'
                                         f'IF(E{rr}>1.6,">1.6",IF({cond2},"larger than step below",""))))'))
        wr.cell(row=rr, column=7, value=f'=IF({k}>n_gears,"",IF(ISNUMBER(n_max),2*PI()*r_m*n_max/(60*D{rr})*3.6,"n/a"))')
        wr.cell(row=rr, column=8, value=f'=IF({k}>n_gears,"",1+J_wheels/(m_acc*r_m^2)+J_e*D{rr}^2*eta_dl/(m_acc*r_m^2))')
        wr.cell(row=rr, column=11, value=(f'=IF({k}>=n_gears,"",IF(OR(B{rr+1}<1,AND(arch="AT",n_gears>=8,{k}+1>=n_gears-1)),'
                                          f'"overdrive","progression"))'))
    define_name(wb, "ov", "Ratios", f"$D$2:$D${NG+1}")
    define_name(wb, "delta", "Ratios", f"$H$2:$H${NG+1}")
    define_name(wb, "v_nmax", "Ratios", f"$G$2:$G${NG+1}")
    # scalar results below
    res0 = NG + 4
    # TractiveForce column map
    cV, cVs, cFr = 1, 2, 3
    def cN(k): return 4 + 3 * (k - 1)
    def cT(k): return 5 + 3 * (k - 1)
    def cF(k): return 6 + 3 * (k - 1)
    cOK = 4 + 3 * NG
    cGear = cOK + 1
    def cG1(k): return cGear + k            # grade GVW
    def cG2(k): return cGear + NG + k       # grade tow
    def cX(k): return cGear + 2 * NG + k    # crossing k -> k+1
    last = TF0 + NROW - 1
    def colref(c): return f"TractiveForce!${L(c)}${TF0}:${L(c)}${last}"
    for k in range(1, NG + 1):
        rr = k + 1
        wr.cell(row=rr, column=9, value=f'=IF({k}>n_gears,"",IF(COUNT({colref(cG1(k))})=0,"n/a",MAX({colref(cG1(k))})))')
        wr.cell(row=rr, column=10, value=f'=IF({k}>n_gears,"",IF(COUNT({colref(cG2(k))})=0,"n/a",MAX({colref(cG2(k))})))')
    F1 = "(T_launch*INDEX(ov,1)*eta_F/r_m)"
    A0 = "IF(use_ABC=1,A_rl,0)"
    fL = "IF(use_ABC=1,0,f_0)"
    sr = [
        ("m_acc", "=IF(ISNUMBER(m_test),m_test,m_kerb)", "kg", "mass for acceleration"),
        ("spread", "=INDEX(ov,1)/INDEX(ov,n_gears)", "-", "i_1/i_n"),
        ("n_at_v_cruise", "=60*(v_cruise/3.6)*INDEX(ov,n_gears)/(2*PI()*r_m)", "rpm", "top gear at v_cruise"),
        ("grade_launch_GVW", "=" + grade_fn(f"{F1}-{A0}", "m_gvw", fL), "%", "1st gear at n_launch, engine-limited"),
        ("grade_launch_GVW_trac", "=" + grade_fn(f"MIN({F1},mu_max*xi*m_gvw*g)-{A0}", "m_gvw", fL), "%", "traction-limited"),
        ("grade_launch_tow", "=" + grade_fn(f"{F1}-{A0}", "m_gvw+m_tow", fL), "%", "GVW + trailer, engine-limited"),
        ("grade_launch_tow_trac", "=" + grade_fn(f"MIN({F1},mu_max*xi*(m_gvw+m_tow)*g)-{A0}", "m_gvw+m_tow", fL), "%", "traction-limited"),
        ("v_max", f'=IF(COUNT({colref(cOK)})=0,"n/a",MAX({colref(cOK)}))', "km/h", "top speed (kerb mass, 0.5 km/h grid)"),
        ("gear_vmax", f'=IF(ISNUMBER(v_max),INDEX({colref(cGear)},MATCH(v_max,{colref(cV)},0)),"n/a")', "-", "gear carrying v_max"),
        ("n_vmax", '=IF(ISNUMBER(v_max),60*(v_max/3.6)*INDEX(ov,gear_vmax)/(2*PI()*r_m),"n/a")', "rpm", "engine speed at v_max"),
        ("vmax_in_range", '=IF(ISNUMBER(v_max),AND(n_vmax<=n_max,INDEX(v_nmax,gear_vmax)>v_max),FALSE)', "-", "v_max reached inside the engine speed range"),
        ("t_0_100", "=Accel!$B$2", "s", "ideal shifts, S01.7 rotating masses"),
        ("t_80_120", "=Accel!$B$3", "s", "ideal shifts"),
    ]
    wr.cell(row=res0, column=1, value="Result"); wr.cell(row=res0, column=2, value="Value")
    style_header(wr, res0, 4)
    for i, (nm, f, unit, note) in enumerate(sr, start=res0 + 1):
        wr.cell(row=i, column=1, value=nm); wr.cell(row=i, column=2, value=f)
        wr.cell(row=i, column=3, value=unit); wr.cell(row=i, column=4, value=note)
        define_name(wb, nm, "Ratios", f"$B${i}")
    for col, w in zip("ABCDEFGHIJ", (22, 12, 10, 12, 12, 26, 16, 14, 16, 18)):
        wr.column_dimensions[col].width = w

    # ------------------------------------------------------------------ TractiveForce grid
    wf = wb.create_sheet("TractiveForce", 4)
    heads = {cV: "v (km/h)", cVs: "v (m/s)", cFr: "F_road kerb (N)", cOK: "v if any gear >= F_road", cGear: "highest such gear"}
    for k in range(1, NG + 1):
        heads[cN(k)] = f"n_{k} (rpm)"; heads[cT(k)] = f"T_{k} (Nm)"; heads[cF(k)] = f"F_t{k} (N)"
        heads[cG1(k)] = f"grade_{k} GVW (%)"; heads[cG2(k)] = f"grade_{k} tow (%)"
        if k < NG:
            heads[cX(k)] = f"cross {k}-{k+1}"
    for c, h in heads.items():
        wf.cell(row=TF0 - 1, column=c, value=h)
    wf.cell(row=1, column=1, value="Speed grid, S01.2-S01.3 per gear; blanks = gear cannot run at this speed")
    rl = lambda vs, m: (f"IF(use_ABC=1,A_rl+B_rl*{vs}+C_rl*{vs}^2,({m})*g*(f_0+f_1*{vs})+0.5*rho*N(CdA)*{vs}^2)")
    for j, v in enumerate(GRID):
        r = TF0 + j
        V, VS = f"$A{r}", f"$B{r}"
        wf.cell(row=r, column=cV, value=v)
        wf.cell(row=r, column=cVs, value=f"=A{r}/3.6")
        wf.cell(row=r, column=cFr, value="=" + rl(VS, "m_kerb"))
        okparts, gearexpr = [], '""'
        for k in range(1, NG + 1):
            n_, T_, F_ = L(cN(k)), L(cT(k)), L(cF(k))
            base = f"60*{VS}*INDEX(ov,{k})/(2*PI()*r_m)"
            nexpr = f"MAX({base},n_launch_eff)" if k == 1 else base
            wf.cell(row=r, column=cN(k), value=f'=IF({k}>n_gears,"",{nexpr})')
            low = "" if k == 1 else f",{base}<N(n_idle)"
            wf.cell(row=r, column=cT(k), value=f'=IF(OR({k}>n_gears,NOT(ISNUMBER(n_max))),"",IF(OR({n_}{r}>n_max+1E-9{low}),"",{interp(f"{n_}{r}")}))')
            wf.cell(row=r, column=cF(k), value=f'=IF({T_}{r}="","",{T_}{r}*INDEX(ov,{k})*eta_F/r_m)')
            okparts.append(f"AND(ISNUMBER({F_}{r}),N({F_}{r})>=$C{r})")
            gearexpr = f'IF(AND(ISNUMBER({F_}{r}),N({F_}{r})>=$C{r}),{k},{gearexpr})'
            for cg, m in ((cG1(k), "m_gvw"), (cG2(k), "(m_gvw+m_tow)")):
                Fa = f"MIN({F_}{r},mu_max*xi*{m}*g)"
                avail = f"{Fa}-IF(use_ABC=1,A_rl+B_rl*{VS}+C_rl*{VS}^2,0.5*rho*N(CdA)*{VS}^2)"
                fexpr = f"IF(use_ABC=1,0,f_0+f_1*{VS})"
                wf.cell(row=r, column=cg, value=f'=IF({F_}{r}="","",{grade_fn(avail, m, fexpr)})')
            if k < NG:
                Fn = L(cF(k + 1))
                wf.cell(row=r, column=cX(k), value=f'=IF(AND(ISNUMBER({F_}{r}),ISNUMBER({Fn}{r})),IF(N({Fn}{r})>=N({F_}{r}),{V},""),"")')
        wf.cell(row=r, column=cOK, value=f'=IF(OR({",".join(okparts)}),{V},"")')
        wf.cell(row=r, column=cGear, value="=" + gearexpr)
    # chart
    ch = ScatterChart()
    ch.title = "Tractive force and road load"
    ch.x_axis.title = "v (km/h)"; ch.y_axis.title = "N"
    xref = Reference(wf, min_col=cV, min_row=TF0, max_row=last)
    for c, t in [(cF(k), f"gear {k}") for k in range(1, min(NG, tg.n_gears) + 1)] + [(cFr, "road load")]:
        s = Series(Reference(wf, min_col=c, min_row=TF0, max_row=last), xref, title=t)
        s.marker.symbol = "none"
        ch.series.append(s)
    ch.height, ch.width = 12, 24
    wr.add_chart(ch, "L2")

    # ------------------------------------------------------------------ ShiftMap
    ws = wb.create_sheet("ShiftMap", 5)
    sh = ["shift", "v at n_max (km/h)", "cross (km/h)", "v_up full", "v_up eco"] + \
         [f"up {p}%" for p in (0, 25, 50, 75, 100)] + [f"down {p}%" for p in (0, 25, 50, 75, 100)]
    for j, h in enumerate(sh, 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, len(sh))
    for k in range(1, NG):
        r = k + 1
        ws.cell(row=r, column=1, value=f"{k}-{k+1}")
        g_ = f"OR({k}>=n_gears,NOT(ISNUMBER(n_max)))"
        ws.cell(row=r, column=2, value=f'=IF({g_},"n/a",2*PI()*r_m*n_max/(60*INDEX(ov,{k}))*3.6)')
        ws.cell(row=r, column=3, value=f'=IF({g_},"n/a",IF(COUNT({colref(cX(k))})=0,"",MIN({colref(cX(k))})))')
        ws.cell(row=r, column=4, value=f'=IF({g_},"n/a",IF(C{r}="",B{r},MIN(C{r},B{r})))')
        ws.cell(row=r, column=5, value=f'=IF({g_},"n/a",2*PI()*r_m*n_eco_up/(60*INDEX(ov,{k}))*3.6)')
        for q, p in enumerate((0, 25, 50, 75, 100)):
            ws.cell(row=r, column=6 + q, value=f'=IF({g_},"n/a",E{r}+{p}/100*(D{r}-E{r}))')
            ws.cell(row=r, column=11 + q, value=f'=IF({g_},"n/a",MAX({L(6+q)}{r}-CAL_S01_shift_hyst,0))')

    # ------------------------------------------------------------------ Accel
    wa = wb.create_sheet("Accel", 6)
    wa["A1"] = "Acceleration with ideal shifts: dt = dv/2 (1/a_j + 1/a_j+1), a = (min(F_best, mu xi m g) - F_road)/(m delta)"
    wa["A2"] = "t_0_100 (s)"; wa["A3"] = "t_80_120 (s)"
    A0r, nacc = 6, int(round(200 / M.V_GRID_STEP)) + 1
    ah = ["v (km/h)", "F_best (N)", "gear", "F_road m_acc (N)", "a (m/s2)", "dt to next (s)", "shift to next"]
    for j, h in enumerate(ah, 1):
        wa.cell(row=A0r - 1, column=j, value=h)
    style_header(wa, A0r - 1, len(ah))
    Frange = lambda r: ",".join(f"TractiveForce!{L(cF(k))}{r}" for k in range(1, NG + 1))
    for j in range(nacc):
        r, rt = A0r + j, TF0 + j
        wa.cell(row=r, column=1, value=f"=TractiveForce!A{rt}")
        wa.cell(row=r, column=2, value=f'=IF(COUNT({Frange(rt)})=0,"",MAX({Frange(rt)}))')
        wa.cell(row=r, column=3, value=f'=IF(B{r}="","",(MATCH(B{r},TractiveForce!{L(cF(1))}{rt}:{L(cF(NG))}{rt},0)+2)/3)')
        wa.cell(row=r, column=4, value="=" + rl(f"(A{r}/3.6)", "m_acc"))
        wa.cell(row=r, column=5, value=f'=IF(B{r}="","",IF((MIN(B{r},mu_max*xi*m_acc*g)-D{r})/(m_acc*INDEX(delta,C{r}))>0,(MIN(B{r},mu_max*xi*m_acc*g)-D{r})/(m_acc*INDEX(delta,C{r})),""))')
        if j < nacc - 1:
            wa.cell(row=r, column=6, value=f'=IF(OR(E{r}="",E{r+1}=""),"x",({M.V_GRID_STEP}/3.6)*0.5*(1/E{r}+1/E{r+1}))')
            wa.cell(row=r, column=7, value=f'=IF(OR(C{r}="",C{r+1}=""),0,IF(C{r+1}<>C{r},1,0))')
    def tsum(v0, v1):
        a, b = A0r + int(round(v0 / M.V_GRID_STEP)), A0r + int(round(v1 / M.V_GRID_STEP)) - 1
        return f'=IF(COUNTIF(F{a}:F{b},"x")>0,"n/a",SUM(F{a}:F{b})+SUM(G{a}:G{b})*t_shift)'
    wa["B2"] = tsum(0, 100); wa["B3"] = tsum(80, 120)

    # ------------------------------------------------------------------ Benchmark record
    wbm = wb.create_sheet("Benchmark", 7)
    wbm["A1"] = "Benchmark record (values copied from 04_Benchmarks/benchmarks.json; the live case is on Inputs)"
    bh = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note"]
    for j, h in enumerate(bh, 1):
        wbm.cell(row=3, column=j, value=h)
    style_header(wbm, 3, len(bh))
    for i, row in enumerate(benchmark_rows or [], start=4):
        for j, key in enumerate(bh, 1):
            val = row.get(key)
            wbm.cell(row=i, column=j, value=val if isinstance(val, (int, float, str)) or val is None else json.dumps(val))
    for col, w in zip("ABCDEFGHI", (10, 40, 40, 12, 12, 10, 12, 10, 70)):
        wbm.column_dimensions[col].width = w

    # ------------------------------------------------------------------ Cover
    open_cals = [c.name for c in M.list_calibrations()]
    write_cover(cov, code="S01", title="Vehicle targets and ratios", version=M.VERSION,
                purpose=("Top-level transmission targets from a vehicle and engine: road load, tractive force, "
                         "gradeability, top speed, acceleration, end ratios, progression, steps and a first shift map "
                         "(gates G1 and G2)."),
                inputs=f"Inputs sheet. Case loaded: {case_label}",
                benchmark=benchmark_summary, open_cals=open_cals,
                equations=["S01.1", "S01.2", "S01.3", "S01.4", "S01.5", "S01.6", "S01.7"],
                module="s01_vehicle_targets_ratios.py", spec="SPEC.md v0.3 (2026-11-01)")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        data = json.load(open(p, encoding="utf-8"))
        runs = [r for r in data.get("runs", []) if r.get("sheet") == "S01"]
        for r in runs:
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"]))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:30]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export())
