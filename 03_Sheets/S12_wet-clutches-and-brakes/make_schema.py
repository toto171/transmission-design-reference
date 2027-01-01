"""Writes schema.json (JSON Schema 2020-12) for S12. x-symbol carries the global name where the spec has a local-use line (NOTATION; RULINGS
round 7 §166, round 9 §194(c)): E (E_s), A (A_cool), h (h_film), k (k_th), L (L_sp), p (p_ch), q (q_A), v (v_s), eta (eta_dl), phi (phi_sp), omega (omega_cl)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s12_wet_clutches as M  # noqa: E402
o = lambda d, sym, src="S12 §5", conf="High": {"type": ["number", "null", "boolean"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}
i = lambda d, sym: {"type": ["number", "null"], "description": d, "x-symbol": sym}
inp = {"r_o": i("friction outer radius [mm]", "r_o"), "r_i": i("friction inner radius [mm]", "r_i"), "N_p": i("number of friction plates (input; SPEC v0.6.0 §3, Fable-2 §243)", "N_p"),
       "faces_per_plate": i("friction faces per plate, default 2: steel/friction stack with both faces lined (the stack convention); n_f = faces_per_plate N_p is derived and S12.1 uses it", "–"),
       "A_p": i("piston area [mm2]", "A_p"), "F_spring": i("return-spring preload [N]", "F_spring"),
       "r_o_p": i("apply-chamber outer radius [mm]", "r_o,p"), "r_i_p": i("apply-chamber inner radius [mm]", "r_i,p"),
       "r_fill": i("free-surface (fill) radius [mm]", "r_fill"), "balance": {"type": ["array", "null"], "description": "balance chamber (r_o, r_i, r_fill) [mm]"},
       "h_gap": i("clearance per face [mm]", "h_gap"), "T_req": i("element torque [Nm] (S14/S01)", "T_req"), "p_line": i("line pressure [bar] (S15)", "p_line"),
       "omega": i("clutch speed [rad/s] (S14)", "ω_cl"), "Q_fill": i("fill flow [L/min] (S15)", "Q_fill"), "Q_cool": i("cooling flow [L/min] (S15)", "Q_cool"),
       "events": {"type": "array", "description": "events {T_c, d_omega, t_s} (S02)"}, "mu_v": {"type": "array", "description": "measured mu(v) table"},
       "omega_idle": i("idle-shaft speed [rad/s] (S09, imported)", "ω_idle shaft"), "p_park": i("parked pressure of an open clutch [bar]", "p_park"),
       "application": {"type": "string", "description": "automatic or ev_dht: selects CAL_S12_t_shift (step 9)"},
       "role": {"type": "string", "description": "slipping, static, coupling_modulating or coupling_locked: selects CAL_S12_pf_max"},
       "exhaust": {"type": "object", "description": "d_ex_mm exhaust orifice, C_d (S15), step 8"},
       "T_react": i("torque the one-way clutch reacts at the design torque [Nm] (S14.1 statics), step 10", "T_react"),
       "owc_rating": i("supplier rating of the one-way clutch [Nm]; no default, NOT_RUN if empty, step 10", "—"),
       "T_c_req": i("AWD coupling torque demand [Nm] (S01/S08 load-transfer case); no default, step 11, BACKLOG 222", "T_c,req"),
       "G": i("ball-ramp or pilot gain (L09-068 pdf pp. 25-26); no default, step 11, BACKLOG 222", "G"),
       "thresholds": {"type": ["object", "null"], "description": "thermal protection thresholds (L09-080 cols 3-4); no default, step 11, BACKLOG 222"}}
out = {"n_f": o("friction faces, derived: n_f = 2 N_p for a steel/friction stack with both faces lined (the stack convention); S12.1 uses n_f", "n_f", "SPEC v0.6.0 §3; Fable-2 §243", "High"),
       "T_c": o("capacity at p_line, hot minimum mu [Nm]", "T_c", "S12.1"), "S_T": o("safety T_c/T_req", "S_T", "S12.1; CAL_S12_S_T_rule"),
       "p_req": o("pressure for T_req [bar] (to S15)", "p_req", "S12.1"), "n_f_req": o("faces at the facing-pressure limit", "n_f,req", "S12.1"),
       "F_cf": o("net centrifugal piston force [N]", "F_cf", "S12.2 (RULINGS §112c)"),
       "p_kiss": o("kiss pressure [bar]", "p_kiss", "S12.3"), "V_fill": o("fill volume [cm3]", "V_fill", "S12.3"), "t_fill": o("fill time [s]", "t_fill", "S12.3"),
       "parked_ok": o("p_park + p_cf < p_kiss", "p_park", "S12.3 (RULINGS §113c); L02-057 p. 92"),
       "E": o("slip energy per event [J]", "E_s", "step 4 (RULINGS §98c)"), "e": o("specific energy [J/mm2]", "e", "step 4"),
       "q": o("specific power [W/mm2]", "q_A", "step 4"), "dT_bulk": o("bulk steel-plate rise [K]", "ΔT_bulk", "S12.4", "Medium-high"),
       "dT_surf": o("surface flash rise [K]", "ΔT_surf", "S12.4", "Medium-high"),
       "T_drag": o("open-clutch drag [Nm] (to S18)", "T_drag", "S12.5 Yuan form via L02-007", "Medium"),
       "friction_ok": o("end-point test mu_d >= mu_s (governs); slope screen secondary", "dμ/dv", "S12.6 (RULINGS §113b); L02-024"),
       "shift_event": {"type": "object", "description": "t_fill, t_tp (jerk-bounded, S12.7 with i_fd eta_fd), t_ip (= CAL_S12_t_shift by application or from T_c,ip), T_c,ip, T_e,red, E_shift = 1/2 T_c dw_0 (t_tp + t_ip), both jerks (S12.7 is the acceptance quantity) [s, Nm, J, m/s3]",
                       "x-source": "step 9, S12.7-S12.10 (round 8 §183, round 7 §157(a))", "x-confidence": "Medium-high"},
       "p_f": o("facing pressure at p_line [MPa]", "p_f", "S12.1"), "pf_ok": o("p_f within the role's CAL_S12_pf_max", "p_f,max", "S12.1, §6"),
       "F_cf_over_spring": o("F_cf at n_max over F_spring", "F_cf", "step 2"), "s_kiss": o("stroke to the kiss point [mm]", "s_kiss", "S12.3"),
       "E_cum": o("cumulative slip energy over CAL_S12_launches_life [J] (S25)", "E_s", "step 4"),
       "T_peak": o("peak steel-plate temperature [degC]", "T_steel", "S12.4", "Medium-high"),
       "omega_peak": {"type": "object", "description": "drag-peak speeds: Yuan onset and Leister at Q* = CAL_S12_Qstar_crit [rad/s, rpm]", "x-source": "S12.5 (§129, §157(b)); L02-019 eq. 36", "x-confidence": "Medium"},
       "friction_status": {"type": ["string", "null"], "description": "end-point status PASS, INFO or FAIL (mu_d/mu_s >= 1.0, 0.95-1.0, < 0.95)", "x-symbol": "μ_d/μ_s", "x-source": "S12.6 (§124(c))", "x-confidence": "High"},
       "spline_p": o("plate-spline tooth pressure [MPa]", "p_ch", "step 7 (S06.5 form)"), "coning_ok": o("dT_plate <= CAL_S12_buckling", "ΔT_plate", "step 7"),
       "t_release": o("release time from the spring and the exhaust orifice, preload only [s]", "t_release", "step 8, builder reading (BACKLOG)", "Medium"),
       "residual_trap_ok": o("p_cf below the spring pressure with the line exhausted", "p_cf", "step 8, builder reading (BACKLOG)", "Medium"),
       "owc": {"type": "object", "description": "OWC demand against the entered rating; status NOT_RUN without a rating [Nm]", "x-source": "step 10 (round 8 §183)", "x-confidence": "Medium"},
       "awd": {"type": "object", "description": "AWD coupling step: inputs echoed, status NOT_RUN until BACKLOG 222 is answered", "x-source": "step 11 (Fable 203(c))", "x-confidence": "Low"},
       "spring_in_band": o("preload in 150-2,700 N (INFO)", "F_spring", "RULINGS §112e")}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S12_wet-clutches-and-brakes/schema.json",
          "title": "S12 Wet clutches and brakes — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inp}, "outputs": {"type": "object", "properties": out}}}
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("ok")
