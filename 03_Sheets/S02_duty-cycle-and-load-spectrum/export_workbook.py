"""S02 workbook writer: S02_duty-cycle-and-load-spectrum.xlsx from the module, with live formulas.

Sheets: Cover, Inputs, UsageMix, Sim, LDD_gear<k> (time, cycles and test-compression grids, chart),
Summary, Shifts, Overloads, Thermal, TestSpectrum, Benchmark, Calibrations.
The per-second gear in Sim is the module's shift-logic result (blue input column, CHANGES.md);
acceleration, input torque (S02.1), input speed, bins, the load-duration grids, T_eq (S02.2),
shift counts and the compressed test spectrum are formulas.
"""
from __future__ import annotations

import json
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as L

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s02_duty_cycle_load_spectrum as M  # noqa: E402
from sheetkit import define_name, mark_input, mark_calibrate, style_header, write_cover  # noqa: E402

S01 = M.S01
OUT = os.path.join(HERE, "S02_duty-cycle-and-load-spectrum.xlsx")
USAGES = ["urban", "rural", "motorway", "mountain", "towing"]


def export(veh=None, eng=None, rs=None, life_km=240000.0, life_h=None, arch="manual", nT=64, nn=32,
           path=OUT, case_label="", sources=None, benchmark_rows=None, benchmark_summary="not run", preset="customer"):
    if veh is None:
        from benchmark_cases import workbook_case
        veh, eng, rs, life_km, arch, case_label, sources = workbook_case()
        benchmark_rows, benchmark_summary = _benchmark_record()
    sources = sources or {}
    out = M.run(veh, eng, rs, life_km, life_h, mix=preset, arch=arch, nT=nT, nn=nn)
    presets = M.CALIBRATIONS["CAL_S02_usage_mix"].default
    mix = presets["regulatory"]
    wot_d = M.CALIBRATIONS["CAL_S02_wot_share"].default
    ng = len(rs.ratios)
    r_mm = S01.vehicle_r_dyn_mm(veh)
    wb = Workbook()
    cov = wb.active
    cov.title = "Cover"

    # ---------------------------------------------------------------- Calibrations
    wc = wb.create_sheet("Calibrations")
    hdr = ["Placeholder", "Default", "Unit", "Basis", "Test that fills it", "Added by builder"]
    for j, h in enumerate(hdr, 1):
        wc.cell(row=1, column=j, value=h)
    style_header(wc, 1, 6)
    cal_cells = [("CAL_S02_w_" + u, "CAL_S02_usage_mix", mix[u], "regulatory " + u) for u in USAGES] + [
        ("CAL_S02_wc_" + u, "CAL_S02_usage_mix", presets["customer"][u], "customer " + u) for u in USAGES] + [
        ("CAL_S02_wot_launch", "CAL_S02_wot_share", wot_d["launch"], "launches"),
        ("CAL_S02_wot_accel", "CAL_S02_wot_share", wot_d["accel"], "accelerations"),
        ("CAL_S02_payload", "CAL_S02_payload", M.CALIBRATIONS["CAL_S02_payload"].default, ""),
        ("CAL_S02_imp_manual", "CAL_S02_impact_factor", 1.8, "manual"),
        ("CAL_S02_imp_AT", "CAL_S02_impact_factor", 1.0, "AT (x stall ratio)"),
        ("CAL_S02_imp_DCT", "CAL_S02_impact_factor", 1.8, "DCT"),
        ("CAL_S02_imp_EV", "CAL_S02_impact_factor", 1.2, "EV"),
        ("CAL_S02_k_F", "CAL_S02_exponents", 8.738, "bending"),
        ("CAL_S02_k_H", "CAL_S02_exponents", 6.610, "pitting"),
        ("CAL_S02_k_B_ball", "CAL_S02_exponents", 3.0, "ball bearings"),
        ("CAL_S02_k_B_roller", "CAL_S02_exponents", 10 / 3, "roller bearings"),
        ("CAL_S02_overrun", "CAL_S02_overrun_torque", M.CALIBRATIONS["CAL_S02_overrun_torque"].default, "x T_max"),
        ("CAL_S02_mountain_grade", "CAL_S02_mountain_grade", M.CALIBRATIONS["CAL_S02_mountain_grade"].default, "%"),
        ("CAL_S02_p_misuse", "CAL_S02_p_misuse", M.CALIBRATIONS["CAL_S02_p_misuse"].default, "share of life, reported"),
        ("CAL_S02_presel_cancel", "CAL_S02_presel_cancel", M.CALIBRATIONS["CAL_S02_presel_cancel"].default, "DCT, x preselection count"),
    ]
    for i, (nm, ph, val, sub) in enumerate(cal_cells, start=2):
        c = M.CALIBRATIONS[ph]
        wc.cell(row=i, column=1, value=f"{ph} ({sub})" if sub else ph)
        mark_calibrate(wc.cell(row=i, column=2, value=val))
        wc.cell(row=i, column=3, value=c.unit)
        wc.cell(row=i, column=4, value=c.basis)
        wc.cell(row=i, column=5, value=c.fills_with)
        wc.cell(row=i, column=6, value="yes" if c.added_by_builder else "")
        define_name(wb, nm, "Calibrations", f"$B${i}")
    for col, w in zip("ABCDEF", (34, 10, 8, 70, 50, 8)):
        wc.column_dimensions[col].width = w

    # ---------------------------------------------------------------- Inputs
    wi = wb.create_sheet("Inputs", 1)
    for j, h in enumerate(["Name", "Value", "Unit", "Meaning", "Source / confidence"], 1):
        wi.cell(row=1, column=j, value=h)
    style_header(wi, 1, 5)
    rows = [("case", case_label, "-", "case loaded"), ("arch", arch, "-", "manual / DCT / AT / EV"),
            ("preset", out["preset"], "-", "usage-mix preset: regulatory / customer (SPEC v0.2 §6)"),
            ("wot_on", 1 if out["wot"] else 0, "0/1", "1 = full-throttle events (CAL_S02_wot_share) applied"),
            ("life_km", life_km, "km", "design life (distance)"), ("life_h", life_h, "h", "design life (hours), blank = none"),
            ("m_kerb", veh.m_kerb, "kg", "kerb mass"), ("m_gvw", veh.m_gvw, "kg", "gross mass (mountain, towing)"),
            ("m_tow", veh.m_tow, "kg", "trailer"), ("r_dyn_mm", r_mm, "mm", "dynamic radius (S01.1)"),
            ("f0_", veh.f0, "-", "rolling resistance"), ("f1_", veh.f1, "s/m", "rolling resistance, speed term"),
            ("CdA", veh.CdA, "m2", "drag area"), ("J_wheels", veh.J_wheels, "kg m2", "wheel inertia"),
            ("J_e", eng.J_e, "kg m2", "engine inertia"),
            ("eta_dl", S01.ETA_DEFAULT.get(arch, 0.95), "-", "driveline efficiency (CAL_S01_eta_dl)"),
            ("T_max", eng.T_max, "Nm", "peak input torque"), ("n_top", (eng.n_max or 7000), "rpm", "speed-bin top (n_max)"),
            ("nT", nT, "-", "torque bins"), ("nn", nn, "-", "speed bins"), ("dt_s", 1.0, "s", "time step")]
    for i, (nm, val, unit, mean) in enumerate(rows, start=2):
        wi.cell(row=i, column=1, value=nm)
        c = wi.cell(row=i, column=2, value=val)
        mark_calibrate(c) if nm == "eta_dl" else mark_input(c)
        wi.cell(row=i, column=3, value=unit); wi.cell(row=i, column=4, value=mean)
        wi.cell(row=i, column=5, value=sources.get(nm, ""))
        define_name(wb, nm, "Inputs", f"$B${i}")
    r0 = len(rows) + 3
    der = [("g_", M.G, "m/s2"), ("rho_", S01.RHO_AIR, "kg/m3"), ("r_m", "=r_dyn_mm/1000", "m"),
           ("T_lo", "=CAL_S02_overrun*T_max*1.0001", "Nm"), ("T_hi", "=T_max*1.0001", "Nm"),
           ("dTq", "=(T_hi-T_lo)/nT", "Nm"), ("dnq", "=n_top*1.0001/nn", "rpm"),
           ("T_ov", "=CAL_S02_overrun*T_max", "Nm")]
    for i, (nm, f, unit) in enumerate(der, start=r0):
        wi.cell(row=i, column=1, value=nm); wi.cell(row=i, column=2, value=f); wi.cell(row=i, column=3, value=unit)
        define_name(wb, nm, "Inputs", f"$B${i}")
    p0 = r0 + len(der) + 2
    for j, h in enumerate(["gear", "i_k", "i_fd", "overall"], 1):
        wi.cell(row=p0, column=j, value=h)
    style_header(wi, p0, 4)
    for k in range(ng):
        rr = p0 + 1 + k
        wi.cell(row=rr, column=1, value=k + 1)
        mark_input(wi.cell(row=rr, column=2, value=rs.ratios[k]))
        mark_input(wi.cell(row=rr, column=3, value=rs.fd(k)))
        wi.cell(row=rr, column=4, value=f"=B{rr}*C{rr}")
    define_name(wb, "ov", "Inputs", f"$D${p0+1}:$D${p0+ng}")
    for col, w in zip("ABCDE", (14, 16, 8, 40, 70)):
        wi.column_dimensions[col].width = w

    # ---------------------------------------------------------------- UsageMix
    wu = wb.create_sheet("UsageMix", 2)
    uh = ["usage", "weight w_j", "cycle / phases", "mass (kg)", "grade (%)", "distance d_j (km)", "reps = L w/d",
          "life time (h)", "mean input power (kW)"]
    for j, h in enumerate(uh, 1):
        wu.cell(row=1, column=j, value=h)
    style_header(wu, 1, len(uh))
    sims = out["sims"]
    usages = [u for u in USAGES if mix.get(u, 0) > 0]
    for i, u in enumerate(USAGES, start=2):
        cyc, t0, t1 = M.WLTC_PHASES[u]
        wu.cell(row=i, column=1, value=u)
        wu.cell(row=i, column=2, value=f'=IF(preset="customer",CAL_S02_wc_{u},CAL_S02_w_{u})')
        wu.cell(row=i, column=3, value=f"{cyc} t={t0}-{t1} s")
        mexpr = {"mountain": "=m_gvw", "towing": "=m_gvw+m_tow"}.get(u, "=m_kerb+CAL_S02_payload")
        wu.cell(row=i, column=4, value=mexpr)
        wu.cell(row=i, column=5, value="=CAL_S02_mountain_grade" if u == "mountain" else 0)
        wu.cell(row=i, column=6, value=f'=SUMIFS(Sim!$P:$P,Sim!$A:$A,A{i})')
        wu.cell(row=i, column=7, value=f'=IF(AND(B{i}>0,F{i}>0),life_km*B{i}/F{i},0)')
        wu.cell(row=i, column=8, value=f'=G{i}*COUNTIFS(Sim!$A:$A,A{i})*dt_s/3600')
        wu.cell(row=i, column=9, value=f'=IF(COUNTIFS(Sim!$A:$A,A{i})=0,"",SUMIFS(Sim!$Q:$Q,Sim!$A:$A,A{i})/COUNTIFS(Sim!$A:$A,A{i}))')
    define_name(wb, "u_names", "UsageMix", "$A$2:$A$6")
    define_name(wb, "u_mass", "UsageMix", "$D$2:$D$6")
    define_name(wb, "u_grade", "UsageMix", "$E$2:$E$6")
    define_name(wb, "u_reps0", "UsageMix", "$G$2:$G$6")
    wu["A8"] = "hours from km"; wu["B8"] = "=SUM(H2:H6)"; define_name(wb, "hours_km", "UsageMix", "$B$8")
    wu["A9"] = "hours scale (SPEC v0.2 step 2: life target is a floor)"; wu["B9"] = '=IF(AND(ISNUMBER(life_h),hours_km<life_h),life_h/hours_km,1)'
    define_name(wb, "h_scale", "UsageMix", "$B$9")
    wu["A10"] = "sum of weights"; wu["B10"] = "=SUM(B2:B6)"
    wu.column_dimensions["A"].width = 26; wu.column_dimensions["C"].width = 26

    # ---------------------------------------------------------------- Sim
    ws = wb.create_sheet("Sim", 3)
    sh = ["usage", "t (s)", "v (km/h)", "seg start", "seg end", "a (m/s2)", "gear (module shift logic)", "overall i",
          "delta_k", "F_road (N)", "T_in (Nm) S02.1", "n_in (rpm)", "reps", "time_w (s)", "cycles_w",
          "dist (km)", "P_in (kW)", "T bin", "n bin", "shift", "launch", "row weight", "dt (s)",
          "a input (WOT rows)", "parent usage", "phase (0 none, 1 launch, 2 accel)"]
    for j, h in enumerate(sh, 1):
        ws.cell(row=1, column=j, value=h)
    style_header(ws, 1, len(sh))
    r = 2
    blocks = [(u, u, sims[u], False) for u in usages]
    blocks += [(u + "_wot", u, out["wot_sims"][u], True) for u in usages
               if out["wot_sims"].get(u) is not None and out["wot_sims"][u].t]
    for lbl, parent, sim, is_wot in blocks:
        u = lbl
        N = len(sim.t)
        ph = getattr(sim, "phase", None) or [0] * N
        for j in range(N):
            ws.cell(row=r, column=1, value=u)
            ws.cell(row=r, column=2, value=sim.t[j])
            mark_input(ws.cell(row=r, column=3, value=sim.v[j]))
            ws.cell(row=r, column=4, value=1 if j == 0 else 0)
            ws.cell(row=r, column=5, value=1 if j == N - 1 else 0)
            ws.cell(row=r, column=6, value=(f"=IF(ISNUMBER(X{r}),X{r},IF(D{r}=1,(C{r+1}-C{r})/3.6,IF(E{r}=1,(C{r}-C{r-1})/3.6,"
                                            f"(C{r+1}-C{r-1})/3.6/2)))") if N > 1 else 0)
            ws.cell(row=r, column=22, value=(f"=IF(Z{r}=1,wot_on*CAL_S02_wot_launch,wot_on*CAL_S02_wot_accel)" if is_wot else
                                             f"=IF(Z{r}=1,1-wot_on*CAL_S02_wot_launch,IF(Z{r}=2,1-wot_on*CAL_S02_wot_accel,1))"))
            ws.cell(row=r, column=23, value=sim.dt)
            if is_wot:
                mark_input(ws.cell(row=r, column=24, value=sim.a[j]))
            ws.cell(row=r, column=25, value=parent)
            mark_input(ws.cell(row=r, column=26, value=ph[j]))
            mark_input(ws.cell(row=r, column=7, value=sim.gear[j]))
            ws.cell(row=r, column=8, value=f'=IF(G{r}=0,"",INDEX(ov,G{r}))')
            mi = f"INDEX(u_mass,MATCH(Y{r},u_names,0))"
            ws.cell(row=r, column=9, value=f'=IF(G{r}=0,"",1+J_wheels/({mi}*r_m^2)+J_e*H{r}^2*eta_dl/({mi}*r_m^2))')
            th = f"ATAN(INDEX(u_grade,MATCH(Y{r},u_names,0))/100)"
            vs = f"(C{r}/3.6)"
            ws.cell(row=r, column=10, value=f"={mi}*g_*(f0_+f1_*{vs})*COS({th})+{mi}*g_*SIN({th})+0.5*rho_*N(CdA)*{vs}^2")
            Ft = f"(J{r}+{mi}*I{r}*F{r})"
            ws.cell(row=r, column=11, value=f'=IF(G{r}=0,0,MAX(IF({Ft}>=0,{Ft}*r_m/(H{r}*eta_dl),{Ft}*r_m*eta_dl/H{r}),T_ov))')
            ws.cell(row=r, column=12, value=f'=IF(G{r}=0,0,60*{vs}*H{r}/(2*PI()*r_m))')
            ws.cell(row=r, column=13, value=f"=INDEX(u_reps0,MATCH(Y{r},u_names,0))*h_scale")
            ws.cell(row=r, column=14, value=f"=IF(G{r}=0,0,M{r}*W{r}*V{r})")
            ws.cell(row=r, column=15, value=f"=N{r}*L{r}/60")
            ws.cell(row=r, column=16, value=f"=IF(E{r}=1,0,(C{r}+C{r+1})/2/3.6*W{r}/1000)")
            ws.cell(row=r, column=17, value=f"=IF(AND(G{r}>0,K{r}>0),K{r}*L{r}*2*PI()/60/1000,0)")
            ws.cell(row=r, column=18, value=f"=MIN(MAX(INT((K{r}-T_lo)/dTq),0),nT-1)+1")
            ws.cell(row=r, column=19, value=f"=MIN(MAX(INT(L{r}/dnq),0),nn-1)+1")
            prev = "0" if j == 0 else f"G{r-1}"
            if is_wot:      # full-throttle event rows add load, not shifts or launches (CHANGES.md)
                ws.cell(row=r, column=20, value="")
                ws.cell(row=r, column=21, value=0)
            else:
                ws.cell(row=r, column=20, value=f'=IF(AND({prev}>0,G{r}>0,G{r}<>{prev}),{prev}&"-"&G{r},"")')
                ws.cell(row=r, column=21, value=f'=IF(AND({prev}=0,G{r}>0),1,0)')
            r += 1
    last = r - 1
    rng = lambda c: f"Sim!${c}$2:${c}${last}"

    # ---------------------------------------------------------------- LDD per gear
    p_b = "CAL_S02_k_F"
    summ_rows = []
    for k in range(1, ng + 1):
        wl = wb.create_sheet(f"LDD_gear{k}")
        wl["A1"] = (f"Gear {k}: time (s, life-scaled), cycles (input revolutions) and test-compression flags per "
                    f"(T_in, n_in) bin; S02 step 3")
        c0 = 3                   # first grid column
        g_t, g_c, g_k = 4, 4 + nT + 3, 4 + 2 * (nT + 3)      # first data row of each grid
        for grid, title in ((g_t, "time_s"), (g_c, "cycles"), (g_k, "keep for test (bending, step 9)")):
            wl.cell(row=grid - 2, column=1, value=title)
            wl.cell(row=grid - 1, column=1, value="T bin"); wl.cell(row=grid - 1, column=2, value="T centre (Nm)")
            for jn in range(1, nn + 1):
                wl.cell(row=grid - 1, column=c0 + jn - 1, value=f"=({jn}-0.5)*dnq")
            for iT in range(1, nT + 1):
                rr = grid + iT - 1
                wl.cell(row=rr, column=1, value=iT)
                wl.cell(row=rr, column=2, value=f"=T_lo+({iT}-0.5)*dTq")
        for iT in range(1, nT + 1):
            for jn in range(1, nn + 1):
                col = L(c0 + jn - 1)
                rt, rc, rk = g_t + iT - 1, g_c + iT - 1, g_k + iT - 1
                crit = f"{rng('G')},{k},{rng('R')},{iT},{rng('S')},{jn}"
                wl[f"{col}{rt}"] = f"=SUMIFS({rng('N')},{crit})"
                wl[f"{col}{rc}"] = f"=SUMIFS({rng('O')},{crit})"
        tgrid = f"$C${g_t}:${L(c0+nn-1)}${g_t+nT-1}"
        cgrid = f"$C${g_c}:${L(c0+nn-1)}${g_c+nT-1}"
        tcen = f"$B${g_c}:$B${g_c+nT-1}"
        # damage grid D = T^p N for T > 0 (helper, right of the cycles grid)
        d0 = c0 + nn + 1
        wl.cell(row=g_c - 2, column=d0, value="damage D = T^p N (T > 0)")
        for iT in range(1, nT + 1):
            for jn in range(1, nn + 1):
                rc = g_c + iT - 1
                wl.cell(row=rc, column=d0 + jn - 1,
                        value=f"=IF($B{rc}>0,$B{rc}^{p_b}*{L(c0+jn-1)}{rc},0)")
        dgrid = f"${L(d0)}${g_c}:${L(d0+nn-1)}${g_c+nT-1}"
        for iT in range(1, nT + 1):
            for jn in range(1, nn + 1):
                rk, rc = g_k + iT - 1, g_c + iT - 1
                dcell = f"{L(d0+jn-1)}{rc}"
                wl[f"{L(c0+jn-1)}{rk}"] = (f'=IF(OR({dcell}<=0,SUM({dgrid})=0),0,'
                                           f'IF(SUMIF({dgrid},"<="&{dcell})/SUM({dgrid})>=0.01,1,0))')
        kgrid = f"$C${g_k}:${L(c0+nn-1)}${g_k+nT-1}"
        # row totals per torque bin (same shape as the T-centre column, so SUMPRODUCT is valid in Excel)
        x = d0 + nn + 1
        wl.cell(row=g_t - 1, column=x, value="row total time"); wl.cell(row=g_c - 1, column=x, value="row total cycles")
        for iT in range(1, nT + 1):
            rt, rc = g_t + iT - 1, g_c + iT - 1
            wl.cell(row=rt, column=x, value=f"=SUM(C{rt}:{L(c0+nn-1)}{rt})")
            wl.cell(row=rc, column=x, value=f"=SUM(C{rc}:{L(c0+nn-1)}{rc})")
        rowt = f"${L(x)}${g_t}:${L(x)}${g_t+nT-1}"
        rowc = f"${L(x)}${g_c}:${L(x)}${g_c+nT-1}"
        # gear results
        s = f"LDD_gear{k}"
        pos = f"({tcen}>0)"
        def teq(p):
            return (f"=IF(SUMPRODUCT({pos}*{rowc})=0,\"\",(SUMPRODUCT({pos}*ABS({tcen})^{p}*{rowc})"
                    f"/SUMPRODUCT({pos}*{rowc}))^(1/{p}))")
        res = [("time_s", f"=SUM({tgrid})"), ("N_revs", f"=SUM({cgrid})"),
               ("T_eq_bending", teq("CAL_S02_k_F")), ("T_eq_pitting", teq("CAL_S02_k_H")),
               ("T_eq_ball", teq("CAL_S02_k_B_ball")), ("T_eq_roller", teq("CAL_S02_k_B_roller")),
               ("test_time_s", f"=SUMPRODUCT({kgrid},{tgrid})"),
               ("test_time_full_s", f"=SUMPRODUCT({pos}*{rowt})")]
        wl["AL1"] = "result"; wl["AM1"] = "value"
        for i, (nm, f) in enumerate(res, start=2):
            wl[f"AL{i}"] = nm; wl[f"AM{i}"] = f
            define_name(wb, f"g{k}_{nm}", s, f"$AM${i}")
        # chart: time per torque bin (sum over speed)
        wl["AO1"] = "T centre"; wl["AP1"] = "time per T bin (s)"
        for iT in range(1, nT + 1):
            wl[f"AO{iT+1}"] = f"=B{g_t+iT-1}"
            wl[f"AP{iT+1}"] = f"=SUM(C{g_t+iT-1}:{L(c0+nn-1)}{g_t+iT-1})"
        ch = BarChart(); ch.title = f"Gear {k}: life time per input-torque bin"; ch.y_axis.title = "s"
        ch.add_data(Reference(wl, min_col=42, min_row=1, max_row=nT + 1), titles_from_data=True)
        ch.set_categories(Reference(wl, min_col=41, min_row=2, max_row=nT + 1))
        ch.height, ch.width = 9, 22
        wl.add_chart(ch, "AL12")

    # ---------------------------------------------------------------- Summary
    wsum = wb.create_sheet("Summary", 4)
    sh_ = ["gear", "time (s)", "time share", "N input revs", "T_eq bending", "T_eq pitting", "T_eq ball", "T_eq roller",
           "T_eq,b / T_max"]
    for j, h in enumerate(sh_, 1):
        wsum.cell(row=1, column=j, value=h)
    style_header(wsum, 1, len(sh_))
    for k in range(1, ng + 1):
        rr = k + 1
        wsum.cell(row=rr, column=1, value=k)
        wsum.cell(row=rr, column=2, value=f"=g{k}_time_s")
        wsum.cell(row=rr, column=3, value=f"=B{rr}/SUM($B$2:$B${ng+1})")
        wsum.cell(row=rr, column=4, value=f"=g{k}_N_revs")
        for q, nm in enumerate(("bending", "pitting", "ball", "roller")):
            wsum.cell(row=rr, column=5 + q, value=f"=g{k}_T_eq_{nm}")
        wsum.cell(row=rr, column=9, value=f'=IF(ISNUMBER(E{rr}),E{rr}/T_max,"")')
    tr = ng + 3
    for i, (nm, f) in enumerate([("N_total", f"=SUM(D2:D{ng+1})"), ("hours_total", f"=SUM(B2:B{ng+1})/3600"),
                                 ("top2_share", f"=C{ng}+C{ng+1}"), ("launches", f"=SUMPRODUCT({rng('U')},{rng('M')})"),
                                 ("shifts_total", f"=SUMPRODUCT(({rng('T')}<>\"\")*{rng('M')})")], start=tr):
        wsum.cell(row=i, column=1, value=nm); wsum.cell(row=i, column=2, value=f)
        define_name(wb, nm, "Summary", f"$B${i}")

    # ---------------------------------------------------------------- Shifts
    wsh = wb.create_sheet("Shifts", 5)
    wsh["A1"] = "shift"; wsh["B1"] = "count over life"; wsh["C1"] = "target gear"; style_header(wsh, 1, 3)
    keys = sorted({kk for d in out["per_usage"].values() for kk in d["shifts"]["counts"]},
                  key=lambda s: (int(s.split("-")[0]), int(s.split("-")[1])))
    for i, kk in enumerate(keys, start=2):
        wsh.cell(row=i, column=1, value=kk)
        wsh.cell(row=i, column=2, value=f"=SUMIFS({rng('M')},{rng('T')},A{i})")
        wsh.cell(row=i, column=3, value=f'=VALUE(MID(A{i},FIND("-",A{i})+1,9))')
    wsh.cell(row=len(keys) + 3, column=1, value="launches"); wsh.cell(row=len(keys) + 3, column=2, value="=launches")
    wsh.cell(row=len(keys) + 4, column=1, value="E_sync: needs J_red from S09 (not yet built)")
    # step 6, DCT preselections per gear (SPEC v0.4 §90(d), v0.4.3 §121): shifts into the gear x (1 + CAL_S02_presel_cancel); blank unless DCT
    r0 = len(keys) + 6
    wsh.cell(row=r0, column=1, value="DCT preselections per gear (shifts into the gear x (1 + CAL_S02_presel_cancel)); blank unless arch = DCT")
    last = len(keys) + 1
    for k in range(1, len(rs.ratios) + 1):
        wsh.cell(row=r0 + k, column=1, value=f"preselect gear {k}")
        wsh.cell(row=r0 + k, column=2, value=f'=IF(arch="DCT",SUMIFS($B$2:$B${max(last, 2)},$C$2:$C${max(last, 2)},{k})*(1+CAL_S02_presel_cancel),"")')

    # ---------------------------------------------------------------- Overloads
    wo = wb.create_sheet("Overloads", 6)
    for j, h in enumerate(["event", "T_in (Nm)", "count per life", "note", "share of life distance", "distance (km)"], 1):
        wo.cell(row=1, column=j, value=h)
    style_header(wo, 1, 6)
    wo["A2"] = "clutch dump / hard launch (manual, DCT, EV)"
    wo["B2"] = '=IF(arch="AT","",T_max*IF(arch="EV",CAL_S02_imp_EV,IF(arch="DCT",CAL_S02_imp_DCT,CAL_S02_imp_manual)))'
    wo["A3"] = "converter stall launch (AT)"; wo["D3"] = "T_max x stall ratio (S13) x CAL_S02_imp_AT"
    wo["A4"] = "curb strike"; wo["D4"] = "needs a wheel-torque spike input"
    # abusive-event bins at the CAL_S02_p_misuse share of life distance (SPEC v0.4.6, fable-4 282); the count rule is open (BACKLOG 316)
    for rr in (2, 4):
        wo.cell(row=rr, column=5, value="=CAL_S02_p_misuse")
        wo.cell(row=rr, column=6, value=f"=E{rr}*life_km*h_scale")
    wo["A5"] = "reverse into drive"; wo["D5"] = "input"

    # ---------------------------------------------------------------- Thermal
    wt = wb.create_sheet("Thermal", 7)
    wt["A1"] = "worst usage (highest mean input power)"
    wt["B1"] = "=INDEX(UsageMix!A2:A6,MATCH(MAX(UsageMix!I2:I6),UsageMix!I2:I6,0))"
    wt["A2"] = "mean input power (kW)"; wt["B2"] = "=MAX(UsageMix!I2:I6)"
    define_name(wb, "thermal_usage", "Thermal", "$B$1"); define_name(wb, "thermal_P", "Thermal", "$B$2")
    wt["A3"] = "trace"; wt["B3"] = "thermal_worst.csv beside this workbook (t, v, gear, T_in, n_in, grade) for S19"

    # ---------------------------------------------------------------- TestSpectrum
    wts = wb.create_sheet("TestSpectrum", 8)
    for j, h in enumerate(["gear", "time kept (s)", "time full (s)", "ratio"], 1):
        wts.cell(row=1, column=j, value=h)
    style_header(wts, 1, 4)
    for k in range(1, ng + 1):
        wts.cell(row=k + 1, column=1, value=k)
        wts.cell(row=k + 1, column=2, value=f"=g{k}_test_time_s")
        wts.cell(row=k + 1, column=3, value=f"=g{k}_test_time_full_s")
        wts.cell(row=k + 1, column=4, value=f'=IF(C{k+1}>0,B{k+1}/C{k+1},"")')

    # ---------------------------------------------------------------- Benchmark
    wbm = wb.create_sheet("Benchmark", 9)
    wbm["A1"] = "Benchmark record (04_Benchmarks/benchmarks.json; ours, public and tolerance as recorded, deviation and status live formulas)"
    bh = ["benchmark", "application", "check", "ours", "public", "deviation", "tolerance", "status", "note", "tol (rel) / lo", "hi"]
    for j, h in enumerate(bh, 1):
        wbm.cell(row=3, column=j, value=h)
    style_header(wbm, 3, len(bh))
    # ours, public, tolerance are the recorded values; deviation and status are live formulas on them (Fable-2 236(e), S09/S16 pattern).
    # Rows recorded INFO / NOT_RUN stay typed (no pass/fail was claimed). J: relative tolerance or band lower end, K: band upper end.
    for i, row in enumerate(benchmark_rows or [], start=4):
        tol, st = row.get("tolerance"), row.get("status")
        for j, key in enumerate(bh[:9], 1):
            v = row.get(key)
            wbm.cell(row=i, column=j, value=v if isinstance(v, (int, float, str)) or v is None else json.dumps(v))
        if st not in ("PASS", "FAIL") or row.get("ours") is None:
            continue
        if isinstance(tol, str) and tol.startswith("["):
            lo, hi = (float(x) if x.strip() != "None" else None for x in tol.strip("[]").split(","))
            wbm.cell(row=i, column=10, value=lo); wbm.cell(row=i, column=11, value=hi)
            wbm.cell(row=i, column=8, value=f'=IF(AND(OR(J{i}="",D{i}>=J{i}),OR(K{i}="",D{i}<=K{i})),"PASS","FAIL")')
        elif isinstance(tol, str) and tol.startswith("±") and row.get("public") not in (None, 0):
            wbm.cell(row=i, column=10, value=float(tol[1:].replace("%", "").strip()) / 100.0)
            wbm.cell(row=i, column=6, value=f"=D{i}/E{i}-1")
            wbm.cell(row=i, column=8, value=f'=IF(ABS(F{i})<=J{i},"PASS","FAIL")')
        elif isinstance(row.get("ours"), bool):
            wbm.cell(row=i, column=8, value=f'=IF(D{i},"PASS","FAIL")')

    write_cover(cov, code="S02", title="Duty cycle and load spectrum", version=M.VERSION,
                purpose=("Load collectives for the rating sheets: per gear, life time and input revolutions per "
                         "(input torque, input speed) bin, equivalent torques, shift and launch counts, overload "
                         "events, the thermal worst-case mission and a compressed test spectrum (gate G1)."),
                inputs=f"Inputs and UsageMix sheets; vehicle and ratios from S01. Case loaded: {case_label}",
                benchmark=benchmark_summary, open_cals=[c.name for c in M.list_calibrations()],
                equations=["S02.1", "S02.2"], module="s02_duty_cycle_load_spectrum.py",
                spec="SPEC.md v0.2 (2026-10-31)")
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    return path, out


def _benchmark_record():
    p = os.path.join(HERE, "..", "..", "04_Benchmarks", "benchmarks.json")
    rows, summ = [], "not run"
    if os.path.exists(p):
        runs = [r for r in json.load(open(p, encoding="utf-8")).get("runs", []) if r.get("sheet") == "S02"]
        for r in runs:
            for c in r.get("checks", []):
                rows.append(dict(c, benchmark=r["benchmark"], application=r["application"], check=c["name"]))
        if runs:
            summ = "; ".join(f'{r["benchmark"]} {r["application"][:40]}: {r["status"]}' for r in runs)
    return rows, summ


if __name__ == "__main__":
    print(export()[0])
