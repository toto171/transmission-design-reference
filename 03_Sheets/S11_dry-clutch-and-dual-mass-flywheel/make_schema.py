"""Writes schema.json (JSON Schema 2020-12) for S11. x-symbol carries the ruled names (RULINGS round 7 §159(b), §166): delta_AL, K_AL, delta_k,
k_dmf, m_pf, T_pl, D_f,o, D_f,i, r_f, T_r, omega_cl, eta_rel, eta_dl (SPEC v0.4.0 local-use line; BACKLOG 201 for the body)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s11_dry_clutch_dmf as M  # noqa: E402


def o(d, sym, src, conf="Medium-high"):
    return {"type": ["number", "boolean", "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": t, "description": d, "x-symbol": sym}


N9 = "S11.1; Naunheimer §9.3 (C06-052, cited), L09-073, L06-051"
inp = {
    "T_e_max": i("engine torque incl. overboost [Nm] (S01)", "T_e,max"), "D_o": i("facing outer diameter [mm]", "D_f,o"), "D_i": i("facing inner diameter [mm]", "D_f,i"),
    "n_f": i("friction faces [-]", "n_f"), "facing": i("organic or sintered", "-", "string"),
    "spring_table": {"type": "array", "description": "clamp-load curve (h [mm], F_n [N]); absent: S11.2 from 'spring'", "x-symbol": "F_n(x)"},
    "spring": {"type": "object", "description": "D_e, D_i_s [mm], h_0, t [mm], E_mod [MPa], nu [-]", "x-symbol": "D_e, D_i, h_0, t, E_mod, ν"},
    "h_op": i("spring deflection, new, installed [mm]", "h"), "x_wear": i("wear travel at the spring [mm]", "x_wear"), "sac": i("self-adjusting clutch switch", "SAC", "boolean"),
    "i_lever": i("diaphragm lever ratio [-]", "i_lever,spring"), "x_release": i("release-bearing travel [mm]", "x"), "n_curve": i("points on the release curve [-]", "-"),
    "i_pedal": i("pedal ratio [-]", "i_pedal"), "i_hyd": i("hydraulic force ratio A_slave/A_master [-]", "i_hyd"), "i_fork": i("fork ratio [-]", "i_fork"), "eta_rel": i("release efficiency [-]", "η_rel"),
    "F_pedal_target": i("pedal force target [N]", "F_pedal,target"), "v_pedal": i("pedal speed at engagement [mm/s]; absent: CAL_S11_pedal_speed 100", "v_pedal"),
    "m_kerb": i("vehicle kerb mass [kg] (S01)", "m"), "m_gvw": i("gross mass plus trailer [kg] (S01)", "m"), "delta_rot": i("rotating-mass factor [-] (S01)", "δ_k"),
    "r_dyn": i("dynamic tyre radius [m] (S01)", "r_dyn"), "i_1": i("first-gear ratio [-] (S01)", "i_1"), "i_fd": i("final-drive ratio [-] (S01)", "i_fd"),
    "eta_dl": i("driveline efficiency [-] (S01)", "η_dl"), "f_r": i("rolling coefficient [-] (S01)", "f_0"), "n_launch": i("engine speed held, level [rpm]", "n_launch"),
    "n_hill": i("engine speed held, hill [rpm]", "n_launch"), "n_max": i("maximum engine speed [rpm] (S01)", "n_max"), "a_level": i("target acceleration, level [m/s2]", "a_target"),
    "a_hill": i("target acceleration, hill [m/s2]", "a_target"), "grade_pct": i("grade [%]", "-"), "n_repeat": i("repeated launches [-]", "-"), "repeat_window": i("repeat window [s]", "-"),
    "m_pf": i("pressure-plate mass [kg]", "m_pf"), "c_p": i("specific heat [J/kgK]", "c_p"), "T_amb": i("ambient and start temperature [degC]; SPEC §3 25 (practice)", "T_amb"),
    "dmu_dv": i("facing friction slope [s/m] (S24)", "dμ/dv"), "m_disc": i("mass of one disc [kg]", "m_disc"),
    "J_1": i("DMF primary inertia [kg m2]", "J_1"), "J_2": i("DMF secondary inertia [kg m2]", "J_2"), "k_1": i("DMF stage 1 [Nm/rad]", "k_1"), "k_2": i("DMF stage 2 [Nm/rad]", "k_2"),
    "theta_1": i("stage 1 travel [deg]", "θ_1"), "theta_2": i("stage 2 travel [deg]", "θ_2"), "n_idle": i("idle speed [rpm] (S01)", "n_idle"), "cylinders": i("cylinders, four-stroke [-]", "-"),
    "limiter": i("peak-torque limiter fitted", "-", "boolean"), "impact_factor": i("CAL_S02_impact_factor [-] (S02)", "-"), "J_driveline": i("driveline inertia referred to J_2 [kg m2]", "J"),
    "t_release": i("AMT release time [s]", "t_release"),
}
out = {
    "r_m": o("mean radius, uniform wear [mm]", "r_m", N9), "A_f": o("facing area [mm2]", "A_f", N9), "p_f": o("facing pressure [MPa] (to gate G3)", "p_f", "S11.1; limit CAL_S11_pf_max"),
    "T_c_new": o("capacity new [Nm]", "T_c,new", N9), "T_c_hot": o("capacity hot [Nm]", "T_c,hot", N9), "T_c_worn": o("capacity worn [Nm]", "T_c,worn", N9),
    "S_T_new": o("safety new [-]; compared with the band 1.5-2.5 as INFO", "S_T", "S11.1; band L06-096 p. 98; round 10 §200(g)"), "S_T_hot": o("safety hot [-]", "S_T", "S11.1"), "S_T_worn": o("safety worn [-]", "S_T", "S11.1; CAL_S11_S_T_worn_min"),
    "F_release": {"type": "array", "description": "F_release(x) [N vs mm]", "x-symbol": "F_release(x)", "x-source": "step 2; S11.2", "x-confidence": "Medium-high"},
    "F_pedal": {"type": "array", "description": "F_pedal(x) [N vs mm]", "x-symbol": "F_pedal(x)", "x-source": "S11.3", "x-confidence": "Medium"},
    "F_pedal_peak": o("peak pedal force [N]", "F_pedal", "S11.3", "Medium"), "F_pedal_hold": o("hold pedal force [N]", "F_pedal", "S11.3", "Medium"),
    "x_pedal_cold": o("pedal travel, cold [mm]", "x_pedal", "step 3; L06-096 pp. 50-51", "Medium"), "x_pedal_warm": o("pedal travel, warm [mm]", "x_pedal", "step 3; L06-096 pp. 50-51; Fable §200(f)", "Medium"),
    "E_launch": o("slip energy per launch type [J]", "E_launch", "S11.4; L06-051 eq. 3.3, L06-013 eqs. 3-5"), "t_slip": o("slip time [s] (S02, S25)", "t_slip", "S11.4"),
    "dT_plate": o("bulk plate temperature rise per launch type, and repeated [K]", "ΔT_plate", "S11.4; CAL_S11_energy_split", "Medium"), "T_peak": o("peak bulk plate temperature [degC]", "T_pl", "S11.4", "Medium"),
    "A_cool": o("convecting area from the facing geometry, one annulus [m2]", "A", "step 4; Fable §200(d)", "Medium"),
    "dT_flash": o("flash rise over the bulk, as S12.4 [K]", "ΔT_flash", "step 4; S12.4; Fable §200(e); CAL_S11_plate_props (L06-013 p. 96)", "Medium"),
    "T_surface": o("surface temperature T_bulk + dT_flash, against CAL_S11_T_limit and CAL_S11_T_fade [degC]", "T_surface", "step 4; Fable §200(e)", "Medium"),
    "J_disc": o("clutch disc inertia [kg m2] (S09)", "J_disc", "step 6; CAL_S11_Jdisc_factor", "Medium"), "T_drag_released": o("residual drag released [Nm] (S09)", "T_drag,released", "CAL_S11_T_drag_rel", "Medium"),
    "judder_status": {"type": "string", "description": "PASS, INFO or FAIL", "x-symbol": "dμ/dv", "x-source": "step 5; L06-096 p. 30", "x-confidence": "Medium"},
    "dT_dx": o("engagement gradient [Nm/mm]", "dT_c/dx", "step 5", "Medium"),
    "f_res": o("DMF resonance [Hz] (S21)", "f_res", "S11.5; Naunheimer §9.4 (cited), L06-008, L06-051, L09-073"), "f_exc": o("idle excitation [Hz]", "f_exc", "step 7"),
    "margin": o("order margin f_exc/f_res [-]", "-", "step 7"), "placement_ok": o("f_res <= f_exc/sqrt 2", "-", "step 7"), "k_1_max": o("stage-1 limit [Nm/rad]", "k_1", "step 7 placement rule"),
    "k_eff": o("stage rate holding T_e,max (k_1 if T_e,max <= k_1 theta_1, else k_2), a lower bound on the rate in drive [Nm/rad]", "k_eff", "step 7; round 10 §200(h); L06-082 p. 15", "Medium"),
    "f_res_eff": o("f_res with k_eff and the in-gear J_2, INFO [Hz]", "f_res", "S11.5; round 10 §200(h)", "Medium"),
    "f_res_2": o("stage-2 resonance, k_2 and the in-gear J_2, INFO [Hz] (S21)", "f_res,2", "S11.5; round 10 §200(h)", "Medium"),
    "n_window_hi": o("upper edge of the amplification window sqrt2 n_res; lower edge 0 rpm [rpm]", "n_res", "step 7; round 10 §200(h); L06-082 p. 11, L06-085 p. 77"),
    "window_below_idle": o("sqrt2 n_res <= n_idle (the placement rule in engine speed)", "-", "step 7; round 10 §200(h)"),
    "to_S21": {"type": "object", "description": "k_1, k_2 [Nm/rad], J_1, J_2 [kg m2], f_res_2 [Hz] handed to S21", "x-symbol": "k_1, k_2, J_1, J_2, f_res,2", "x-source": "step 7; round 10 §200(h)", "x-confidence": "Medium-high"}, "T_end": o("end-stop torque [Nm]", "T_end", "step 7; L06-085 pp. 82-84"), "end_stop_ok": o("T_end meets §178(b)", "T_end", "L06-085 pp. 82-84"),
    "T_r_idle": o("transmissibility at idle [-]", "T_r", "S11.5"), "n_res": o("resonance crossing speed [rpm]", "n_res", "step 7"),
    "F_act": o("AMT actuator force [N]", "F_act", "step 8; RULINGS round 7 §163(f)", "Medium"), "v_act": o("AMT release speed [mm/s]", "v_act", "step 8", "Medium"), "P_act": o("AMT power [W]", "P_act", "step 8", "Medium"),
    "T_c_x": {"type": "array", "description": "clutch characteristic T_c(x) [Nm vs mm]", "x-symbol": "T_c(x)", "x-source": "step 8; L06-096 p. 36 Fig. 13", "x-confidence": "Medium"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S11_dry-clutch-and-dual-mass-flywheel/schema.json",
          "title": "S11 Dry clutch and dual-mass flywheel — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inp}, "outputs": {"type": "object", "properties": out}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
    f.write("\n")
print("ok")
