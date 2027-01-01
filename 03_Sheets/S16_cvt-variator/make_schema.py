"""Writes schema.json (JSON Schema 2020-12) for S16. Global symbol names per RULINGS_2026-11-07_round9.md section 194 in x-symbol (x-local-symbol
gives the spec's local-use letter): c_cf,p c_cf,s c_cf,k, F_cl,s F_cl,p F_cl,k F_cl,s,req, m_cl,k m_cl,p, n_pul, p_chain, F_tight F_slack, T_pul,p T_pul,s,
x_sh, kappa_F, nu_sl nu_sl,peak, omega_pul,p omega_pul,s, beta_v; step 9: r_0,tor U_tor delta_tor phi_tor K_2,tor K_4,tor; S_ring,min S_ring,max W_ch
W_ch,0 theta_wr phi_wr F_tor."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def o(d, sym, local=None, src="S16 section 5", conf="High", t="number"):
    r = {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}
    if local:
        r["x-local-symbol"] = local
    return r


def i(d, sym, local=None, t="number"):
    r = {"type": [t, "null"], "description": d, "x-symbol": sym}
    if local:
        r["x-local-symbol"] = local
    return r


inputs = {
    "a": i("pulley centre distance [mm]", "a"), "L_b": i("belt/chain length [mm]", "L_b"),
    "beta": i("sheave half-angle [deg]", "beta_v", "beta"), "r_min": i("minimum running radius [mm]", "r_min"), "r_max": i("maximum running radius [mm]", "r_max"),
    "r_p_min": i("CAL_S16_r_p,min, primary running radius at Low [mm]", "r_p,min"),
    "T_p": i("primary-pulley torque [Nm] (S01/S02)", "T_pul,p", "T_p"), "T_hat_p_max": i("unit T_in,max for the absolute safety form [Nm]", "T_hat_p,max"),
    "omega_p": i("primary pulley speed [rad/s]", "omega_pul,p", "omega_p"),
    "mu_eff": i("effective traction coefficient of the belt-fluid pair (CAL_S16_mu_eff)", "mu_eff"),
    "S_clamp": i("relative clamping safety factor (CAL_S16_S_clamp)", "S_clamp"), "alpha_abs": i("absolute safety parameter alpha_abs (CAL_S16_alpha_abs), L03-109 eq. 6.13", "alpha_abs"),
    "safety": i("clamping-safety strategy switch: relative | absolute (S16.2d)", "safety", t="string"),
    "A_pri": i("primary cylinder area [mm2]", "A_pri"), "A_sec": i("secondary cylinder area [mm2]", "A_sec"),
    "c_cf": i("centrifugal-compensation coefficients c_p, c_s [N s2/rad2] (CAL_S16_c_cf)", "c_cf,k", "c_k"),
    "F_sp": i("spring preloads and secondary spring rate (CAL_S16_F_spring) [N, N/mm]", "F_sp,k"),
    "p_min": i("variator pressure floor [bar] (CAL_S16_p_min)", "p_min,var"),
    "p_range": {"type": "array", "description": "allowed pressure range [bar] (CAL_S16_p_range)", "x-symbol": "p_range"},
    "belt_data": {"type": "object", "description": "ring/element/chain data: rho_b, v_b, mu_1, phi_p, A_b, n_links,par, p_chain, b_e", "x-symbol": "belt data"},
    "N": i("pulley speed [rpm]", "n_pul", "N"), "i_fd": i("final drive (S01)", "i_fd"),
    "launch_gear": {"type": "object", "description": "i_lg, range of use [km/h] (S03)", "x-symbol": "i_lg"},
    "toroidal": {"type": "object", "description": "r_0, k_0, theta_0, phi range, r_r, X_c, X_r, R_cam, theta_cam (step 9)", "x-symbol": "r_0,tor k_0 theta_0"},
    "spectrum": {"type": "array", "description": "load spectrum bins (S02)", "x-symbol": "spectrum"}}
outputs = {
    "r_g": o("geometric ratio r_p/r_s", "r_g", src="S16.1a"), "i_var": o("variator ratio r_s/r_p = 1/r_g", "i_var", src="S16.1a"),
    "r_omega": o("speed ratio omega_s/omega_p", "r_omega", src="S16.1a"), "nu": o("slip 1 - r_omega/r_g [%]", "nu_sl", "nu", "S16.1a"),
    "L_b_exact": o("belt length, exact [mm]", "L_b", src="S16.1"), "phi_wr": o("wrap-angle term sin(phi_wr) = (r_p - r_s)/a [rad]", "phi_wr", src="S16.1"),
    "coverage": o("i_max/i_min of the variator", "coverage", src="step 1"),
    "delta_r_g": o("ratio shift by sheave/shaft deflection", "delta_r_g", src="S16.1b", conf="Medium"),
    "F_s_req": o("secondary clamping force for slip-free transmission [N]", "F_cl,s,req", "F_s,req", "S16.2"),
    "F_p_req": o("primary clamping force for slip-free transmission [N]", "F_cl,p,req", "F_p,req", "S16.2"),
    "F_clamp": o("clamping force with the safety applied [N]", "F_cl,s", "F_s", "S16.2, S16.2d"),
    "m_p": o("clamping margin of the primary pulley", "m_cl,p", "m_p", "S16.2a"), "m_s": o("clamping margin of the secondary pulley", "m_cl,s", "m_s", "S16.2a"),
    "critical_pulley": o("pulley with the lower margin", "critical pulley", src="S16.2a", t="string"),
    "p_sec": o("secondary cylinder pressure [bar]", "p_sec", src="S16.2b", conf="Medium"), "p_pri": o("primary cylinder pressure [bar]", "p_pri", src="S16.2b", conf="Medium"),
    "p_clamp": o("clamping pressure the hydraulics must supply [bar] (S18 step 5)", "p_clamp", src="S16.6; RULINGS 153(b)", conf="Medium"),
    "p_min_var": o("variator pressure floor, the variator entry for p_min per consumer (S15) [bar]", "p_min,var", src="S16.2c", conf="Medium"),
    "Q_shift": o("flow for a ratio change [L/min]", "Q_shift", src="S16.3", conf="Medium"),
    "kappa": o("thrust ratio F_p/F_s; numeric map NOT_RUN until BACKLOG 176(b)", "kappa_F", "kappa", "S16.3", "Medium"),
    "dr_omega_dt": o("ratio rate from the Ide model [1/s]", "dr_omega/dt", src="S16.3a", conf="Medium"),
    "sigma_ide": o("Ide gain sigma_Ide(r_omega), interpolated between band centres", "sigma_Ide", src="S16.3a; L03-096 Table 2.1", conf="Medium"),
    "F_push": o("pushbelt element push force [N]", "F_push", src="S16.4", conf="Medium"),
    "S_ring_max": o("maximum ring tension; NOT_RUN without Algorithm 2.3.1 [N]", "S_ring,max", src="S16.4c", conf="Medium"),
    "S_ring_min": o("minimum ring tension from Algorithm 2.3.1 (not built)", "S_ring,min", src="S16.4c; L03-109 pp.59-60", conf="Medium"),
    "T_link": o("chain link tension [N]", "T_link", src="S16.4b", conf="Medium"), "W_ch": o("chain wedge force [N]", "W_ch", src="S16.4b; L03-096 eq. 4.10", conf="Medium"),
    "F_tight": o("tight-side belt/chain tension [N]", "F_tight", "T_1", "S16.4b", "Medium"), "F_slack": o("slack-side tension [N]", "F_slack", "T_2", "S16.4b", "Medium"),
    "theta_wr": o("wrap angle in the chain wedge-force form [rad]", "theta_wr", src="S16.4b", conf="Medium"),
    "f_1st": o("chain pitch-passing frequency [Hz]", "f_1st", src="S16.4a; L03-011 eq. 1"),
    "polygon": o("polygon effect delta v [%], criterion 0.07 %, pushbelt only", "delta_v", src="S16.4d; L03-007 eq. 3", conf="Medium"),
    "nu_peak": o("slip at the traction peak [%]", "nu_sl,peak", "nu_peak", "S16.5", "Medium"), "mu_peak": o("peak traction coefficient", "mu_peak", src="S16.5", conf="Medium"),
    "fv_status": o("adhesive-wear F/v failure-line status", "F/v status", src="S16.5; L03-118", conf="Medium", t="string"),
    "eta_var": o("variator efficiency; NOT_RUN until T_loss is digitised (BACKLOG 191)", "eta_var", src="S16.6", conf="Medium"),
    "launch_envelope": {"type": "object", "description": "overall ratio envelope with the launch gear", "x-symbol": "ratio coverage", "x-source": "step 7", "x-confidence": "Medium"},
    "bearing_loads": {"type": ["null", "string"], "description": "NOT_RUN: step 8 deleted (spec owner 173(d))", "x-symbol": "bearing loads", "x-source": "step 8", "x-confidence": "Medium"},
    "r_1": o("input contact radius r_0 (1 + k_0 - cos phi) [mm]", "r_1", src="S16.9a"), "r_3": o("output contact radius [mm]", "r_3", src="S16.9a"),
    "i_v": o("toroidal ratio r_3/r_1", "i_v", src="S16.9a"), "spin": o("cavity spin omega_sp/omega_1", "omega_sp", src="S16.9b", conf="Medium"),
    "Q_req": o("required contact load T/(n mu_app r_1) [N]", "Q_req", src="S16.9c", conf="Medium"), "Q_act": o("applied contact load [N]", "Q_act", src="S16.9c", conf="Medium"),
    "psi": o("overload ratio Q_act/Q_req", "psi", src="S16.9c", conf="Medium"), "alpha_star": o("roller angle at the minimum of psi [deg]", "alpha*", src="S16.9c", conf="Medium"),
    "F_cam": o("loading-cam force [N]", "F_cam", src="S16.9d", conf="Medium"), "mu_app": o("apparent traction coefficient", "mu_app", src="S16.9d", conf="Medium"),
    "mu_max": o("CAL_S16_mu_max eq. 52", "mu_max", src="S16.9d; RP-1154 eq. 52", conf="Medium"),
    "p_H": o("Hertz pressure [GPa]; NOT_RUN without a*, b*", "p_H", src="S16.9e", conf="Medium"),
    "L_10": o("Lundberg-Palmgren life [millions of stress cycles]", "L_10,i", src="S16.9f", conf="Medium"), "L_sys": o("system life [h]", "L_sys", src="S16.9f", conf="Medium"),
    "K_2": o("stress-state factor", "K_2,tor", "K_2", "S16.9f", "Medium"), "K_4": o("life constant CAL_S16_K4", "K_4,tor", "K_4", "S16.9f", "Medium"),
    "F_tor": o("curvature difference (1/R_x - 1/R_y)/rho", "F_tor", src="S16.9f", conf="Medium"),
    "U": o("average rolling velocity [m/s]", "U_tor", "U", "S16.9b", "Medium"),
    "delta": o("angle with cos(delta) = sin(phi)", "delta_tor", "delta", "S16.9d", "Medium"), "phi": o("roller angle [deg]", "phi_tor", "phi", "S16.9a", "Medium"),
    "r_0": o("cavity radius [mm]", "r_0,tor", "r_0", "S16.9a", "Medium")}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S16_cvt-variator/schema.json",
          "title": "S16 CVT variator - transmission design calculation sheet", "version": "0.1.2", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
