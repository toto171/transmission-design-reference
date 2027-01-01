"""Run the S10 benchmark (SPEC v0.3.0 §7) and record it through sheetkit (results/S10.json, then the merge)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s10_dog_clutches as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def b13():
    r, ro = M.run(B.CASE), M.run(B.CASE_OUT)
    w, wo = r["window"], ro["window"]
    c = [check("required v_ax <= 500 mm/s on the ruled form, dogs at input speed (the design check, Fable 209(a))", w["v_ax_req_mm_s"], kind="range", hi=M.V_AX_REQ_MAX,
               note=f"dw {r['dw_dog']:.1f} rad/s, Phi {w['Phi_rad']:.4f} rad; SPEC §7 prints 357 mm/s"),
         check("required v_ax <= 500 mm/s, dogs on the output side of the 3-4 pair", wo["v_ax_req_mm_s"], kind="range", hi=M.V_AX_REQ_MAX, note=f"dw {ro['dw_dog']:.1f} rad/s on the dog's shaft"),
         check("t_window on the dog's shaft, dogs at input speed (reported, no band)", w["t_window_ms"], 2.80, tol=0.005, kind="rel", status="INFO", note="SPEC §7 and Fable 209(a) print 2.80 ms"),
         check("t_window on the dog's shaft, output side of the 3-4 pair (reported, no band)", wo["t_window_ms"], 4.00, tol=0.005, kind="rel", status="INFO", note="SPEC §7 and Fable 209(a) print 4.00 ms"),
         check("pneumatic 8 bar, 25 mm bore meets the capture condition at the end of a 10 mm stroke", w["ok"], kind="bool",
               note=f"v_end {r['actuator']['v_end_mm_s']:.0f} mm/s, travel {r['actuator']['t_travel_ms']:.1f} ms (moving mass 0.8 kg, 150 N resistance: stand-ins)"),
         check("same at 32 mm bore", M.pneumatic_actuator(8.0, 32.0, 0.8, 10.0, 150.0)["v_end_mm_s"] >= w["v_ax_req_mm_s"], kind="bool"),
         check("bore for F_f,req at 8 bar inside the 25-32 mm the spec names", r["bore"]["bore_req_mm"], kind="range", hi=32.0,
               note=f"F_f,req {r['bore']['F_f_req_N']:.0f} N: acceleration {r['bore']['F_acc_N']:.1f}, friction {r['bore']['F_friction_N']:.1f}, resistance 150 (stand-in)"),
         check("T_peak below 2 x T_rating (610 Nm, B13-S01), dogs at input speed", r["impact"]["T_peak_Nm"], kind="range", hi=2 * B.B13["T_rating"],
               note=f"k {r['k_dog']:.0f} Nm/rad on the dog's shaft (7.5 kNm/rad at the wheel / (1.429 x 3.1)^2), J 0.15 kg m^2"),
         check("T_peak on the output-side dog shaft against 2 x T_rating i_4 (INFO)", ro["impact"]["T_peak_Nm"], status="INFO", note=f"limit {2 * B.B13['T_rating'] * 1.429:.0f} Nm; the same event, torque up by i_4"),
         check("P_strike with equal dogs (par. 164(b)) (INFO)", r["probability"]["P_strike"], status="INFO",
               note=f"expected attempts {r['probability']['attempts_expected']:.2f}, 95th percentile delay {r['probability']['delay_p95_ms']:.1f} ms"),
         check("face stress vs CAL_S10_sigma_impact (INFO)", r["impact"]["sigma_face_MPa"], status="INFO", note="face 6 x 5 mm stand-in, z_eff 1.5"),
         check("retention at 600 Nm, 7 deg back angle, mu 0.10, incline form (INFO)", r["retention"]["F_ret_N"], status="INFO",
               note="with mu 0.10 retention is negative below 5.7 deg (BACKLOG 235(a))"),
         check("barrel torque at the full cylinder force (INFO)", r.get("barrel_T_Nm"), status="INFO", note="r_b 30 mm, track 30 deg, eta_cam 0.9: stand-ins"),
         check("T_peak reproduced against a published measurement", None, note="NOT_RUN: no held measurement (RULINGS round 7 §165; L08-003 Fig. 2 is sliding-dog displacement)")]
    return {"benchmark": "B13", "application": "Hewland LLS-200 3-4 upshift (SPEC §7; dog set, actuator and driveline are stand-ins)",
            "inputs": {"T_rating": {"value": 610, "unit": "Nm", "source": "B13-S01", "confidence": "High"},
                       "ratios": {"value": [B.B13["i3"], B.B13["i4"], B.B13["i_fd"]], "unit": "-", "source": "B13-S01 option lists", "confidence": "High"},
                       "stand_ins": {"value": {k: v for k, v in B.CASE.items() if k not in ("phi",)}, "source": "SPEC §7 and builder (benchmark_cases.py)"}},
            "outputs": {"t_window_ms": w["t_window_ms"], "t_window_output_side_ms": wo["t_window_ms"], "v_ax_req_mm_s": w["v_ax_req_mm_s"], "v_ax_req_output_side_mm_s": wo["v_ax_req_mm_s"],
                        "P_strike": r["probability"]["P_strike"], "F_ret_N": r["retention"]["F_ret_N"], "T_peak_Nm": r["impact"]["T_peak_Nm"], "t_shift_ms": r["t_shift_ms"]},
            "checks": c, "status": roll_status(c)}


def xtrac_barrel():
    r = M.run(B.CASE)
    i = r["barrel_index"]
    c = [check("Xtrac 40 deg barrel per shift: the ramp for the 10 mm stroke fits the index angle", i["fits"], kind="bool",
               note=f"ramp {i['theta_ramp_deg']:.1f} deg, dwell {i['dwell_deg']:.1f} deg; r_b 30 mm and track 30 deg are stand-ins, 40 deg is B13-S09")]
    return {"benchmark": "B13", "application": "Xtrac 40 deg barrel per shift (RULINGS round 7 §165)", "inputs": {"index_deg": {"value": 40.0, "unit": "deg", "source": "B13-S09", "confidence": "High"}},
            "outputs": i, "checks": c, "status": roll_status(c)}


def l08060():
    d = B.L08060
    t_meas = (d["t_cut_off_s"] - d["t_cmd_s"]) * 1000
    cut = M.cut_timing(0.0, t_meas, M.run(B.CASE)["window"]["t_window_ms"])
    c = [check("L08-060 QA upshift: cut-off spans the barrel move, as step 6 orders it; minimum cut = travel + window (INFO)", cut["cut_min_ms"], t_meas, tol=None, kind="rel", status="INFO",
               note=f"measured cut {t_meas:.0f} ms from 'about' 11.4 and 11.52 s, read as the barrel time since the paper says the shift lasts the barrel move; a motorcycle, no actuator data, B13's window added: a check of sequence, not of the actuator model. §7 gives no tolerance (BACKLOG row of 2026-11-07)")]
    return {"benchmark": "worked example", "application": "L08-060 measured shift phases against step 6 (RULINGS round 7 §165)",
            "inputs": {"t_cmd_s": {"value": d["t_cmd_s"], "unit": "s", "source": "L08-060 pdf p. 3, Fig. 3", "confidence": "Medium"}, "t_cut_off_s": {"value": d["t_cut_off_s"], "unit": "s", "source": "L08-060 pdf p. 3, Fig. 3", "confidence": "Medium"}},
            "outputs": cut, "checks": c, "status": roll_status(c),
            "notes": "The row ran; it is INFO because §7 and §165 give it no expected value or tolerance, so it rolls up as NOT_RUN."}


def b12():
    return {"benchmark": "B12", "application": "Lenco air-shift planetary engagement energy (SPEC §7)", "inputs": {},
            "checks": [check("E = 1/2 J dw^2 for the Lenco section", None, note="pack B12 holds no section inertias or shift speeds; formula unit-tested")],
            "status": "NOT_RUN"}


def motor_sync():
    r = M.run(B.CASE_MS)["motor_sync"]
    ts = r["t_sync"]
    dw = 1000.0 * M.W
    ph = r["phases"]
    c = [check("step 9 t_sync bounds both reported, the larger governs (Fable 193; Fable-2 §220)", ts["t_sync_min_ms"] == max(ts["t_sync_torque_ms"], ts["t_sync_power_ms"]), kind="bool",
               note=f"torque {ts['t_sync_torque_ms']:.2f} ms, power {ts['t_sync_power_ms']:.2f} ms; illustrative inputs (0.02 kg m^2, 250 Nm, 100 kW, Delta omega_sync 1,000 rpm, eta_m 0.9), no held case"),
         check("power bound with eta_m: 1/2 J Delta omega_sync^2/(eta_m P_batt,max) (Fable-2 §220), hand", ts["t_sync_power_ms"], 0.5 * 0.02 * dw ** 2 / (0.9 * 100e3) * 1000, tol=1e-9,
               note="1.218 ms at eta_m 0.9 (1.097 ms without eta_m)"),
         check("five-phase t_shift NOT_RUN naming the missing terms when x_end and CAL_S10_ramp_EV are not given (round 10 §202(f))",
               isinstance(ph["t_shift_ms"], str) and ph["t_shift_ms"].startswith("NOT_RUN") and "x_end" in ph["t_shift_ms"] and "CAL_S10_ramp_EV" in ph["t_shift_ms"], kind="bool",
               note=f"phases present: t_neutral {ph['t_neutral_ms']:.1f} ms (step 5 actuator over {ph['x_neutral_mm']:.0f} mm, builder reading), t_sync {ph['t_sync_ms']:.2f} ms"),
         check("phi_res alignment test against phi_res* (L05-005 eq. 17)", None, note="NOT_RUN: y*_sg is in SAE 2019-01-1303 (Piracha et al.), cited, not held (round 10 §202); phi_res echoed with its definition"),
         check("capture condition at the residual speed (design limit, par. 164(b))", r["window"]["ok"], kind="bool", note=f"t_window {r['window']['t_window_ms']:.1f} ms at -10 rpm, illustrative"),
         check("Piracha -20 to +5 rpm beside dn_res (INFO, pre-impact rig reading, not a check; Fable 209(b))", r["dn_res_rpm"], status="INFO", note="L02-010 Fig. 32, pp. 23-24"),
         check("t_shift of the five-phase sequence", None, note="NOT_RUN: " + str(ph["t_shift_ms"])[9:])]
    return {"benchmark": "worked example", "application": "Motor-synchronised case: t_sync bounds, five phases and engagement at the residual speed (SPEC v0.3.0 step 9, §7)",
            "inputs": {"window_rpm": {"value": list(M.PIRACHA_WINDOW_RPM), "unit": "rpm", "source": "L02-010 Fig. 32, pp. 23-24", "confidence": "Medium"}},
            "outputs": {"t_window_ms": r["window"]["t_window_ms"], "T_peak_Nm": r["impact"]["T_peak_Nm"], "t_sync": ts, "phases": ph}, "checks": c, "status": roll_status(c)}


def seamless():
    """Step 7 with the engine torque kept on (Fable-2 §237): SPEC §7 prints the B13 peak 1,544 Nm; lane B's Book RevB ch 31 gives E 2,649 J."""
    sw = M.run(B.CASE)["seamless"]
    sb = B.SEAMLESS_B
    c = [check("step 7 peak T_dog = T_e + T_peak, engine torque on, vs SPEC §7", sw["T_dog_peak_Nm"], sb["T_dog_peak_Nm"], tol=0.005, note=f"T_e 600 Nm + T_peak {sw['T_peak_Nm']:.0f} Nm (944 torque-off)"),
         check("step 7 E = 1/2 J dw^2 + T_e dw/omega_n vs Book RevB ch 31 (lane B, IX-31.06-10)", sw["E_closed_J"], sb["E_J"], tol=0.005, note=f"omega_n {sw['omega_n_rad_s']:.2f} rad/s, torque-off {sw['E_torque_off_J']:.0f} J"),
         check("step 7 E on trapezoids agrees with the closed form", sw["E_J"], sw["E_closed_J"], tol=0.005, note="21 samples to pi/(2 omega_n)"),
         check("step 7 peak against 2 x T_rating (INFO)", sw["T_dog_peak_Nm"], status="INFO", note=f"limit {2 * B.B13['T_rating']:.0f} Nm: a no-cut shift exceeds it, the torque-off T_peak check passes (BACKLOG 237)")]
    return {"benchmark": "B13", "application": "Seamless 3-4 upshift with the engine torque kept on (SPEC v0.3.0 step 7, Fable-2 §237; lane B's single-mass reading)",
            "inputs": {"T_e": {"value": 600.0, "unit": "Nm", "source": "SPEC §7 stand-in", "confidence": "Medium"}},
            "outputs": {k: v for k, v in sw.items() if k != "trace"}, "checks": c, "status": roll_status(c)}


def main():
    es = [b13(), xtrac_barrel(), l08060(), b12(), motor_sync(), seamless()]
    return es, record_benchmark(es, "S10", M.VERSION)


if __name__ == "__main__":
    es, _ = main()
    for e in es:
        print(e["application"][:80], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:80], "|", round(o, 3) if isinstance(o, float) else o, "|", (c["note"] or "")[:120])
