"""Writes schema.json (JSON Schema 2020-12) for S10."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from s10_dog_clutches import VERSION as M_VERSION
o = lambda d, sym, src="S10 §5", conf="Medium": {"type": ["number", "null", "boolean"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}
i = lambda d, sym: {"type": ["number", "null"], "description": d, "x-symbol": sym}
inp = {"z_d": i("dogs per ring", "z_d"), "r_d": i("engagement radius [mm]", "r_d"), "w_d": i("dog width [mm]", "w_d"), "g_d": i("gap [mm]", "g_d"),
       "h_lead": i("axial lead-in [mm]", "h_lead"), "gamma_b": i("back angle [deg]", "γ_b"), "dw": i("speed difference at the dog [rad/s]", "Δω"),
       "J_free": i("free-side inertia at the dog [kg m2]", "J_free"), "k_t": i("torsional stiffness at the dog [Nm/rad]", "k_t"),
       "actuator": {"type": "object", "description": "p [bar], bore [mm], moving mass [kg], stroke [mm], resistance [N]"},
       "barrel": {"type": "object", "description": "r_b [mm], track angle psi [deg], detent [Nm]"}, "N_shift": i("shifts per rebuild", "N_shift"),
       "w_mating": i("circumferential width of the mating dog [mm]", "w_mating"),
       "dn_res": i("step 9: residual speed difference after motor synchronisation [rpm, signed]", "Δn_res"), "phi_res": i("step 9: relative alignment of the ring's and the gear's dog teeth at the end of synchronisation, on the dog's shaft [rad] (L05-005 eqs. 3-4); echoed, alignment test vs φ_res* NOT_RUN (round 10 §202)", "φ_res"),
       "dn_sync": i("step 9: speed difference between the motor-driven shaft and the target on the dog's shaft [rpm] (Fable-2 §220; replaces Δω_m)", "Δω_sync"),
       "eta_m": {"type": ["number", "null"], "default": 0.9, "description": "step 9: motor-drive efficiency for the power bound, from S17 (CAL_S17_eta_m, default 0.9; Fable-2 §220)", "x-symbol": "η_m"},
       "t_rd": i("step 9: torque ramp-down duration [ms]; CAL_S10_ramp_EV, no default", "t_rd"), "t_ru": i("step 9: torque ramp-up duration [ms]; CAL_S10_ramp_EV, no default", "t_ru"),
       "x_end": i("step 9: ring travel into the oncoming dogs where the ramp up starts [mm] (L05-005 p. 576); no default", "x_end"),
       "x_neutral": i("step 9: ring travel to neutral [mm]; default half the step-5 stroke (builder reading)", "–"),
       "x_face": i("step 9: ring travel from neutral to the oncoming dog faces [mm]; default half the step-5 stroke (builder reading)", "–"),
       "J_rot": i("step 9: rotor inertia = J_free of the motor-synchronised case, on the dog's shaft [kg m2]", "J_rot"),
       "T_m_max": i("step 9: motor torque available, on the dog's shaft [Nm] (S17)", "T_m,max"), "P_bat": i("step 9: battery power available [kW] (S17)", "P_bat")}
out = {"t_window": o("engagement window on the dog's shaft [ms]; reported, no band", "t_window", "S10.1; L08-001 eq. 2; Fable 209(a)"),
       "v_ax_req": o("required axial speed [mm/s]; design check <= 500", "v_ax,req", "S10.1; Fable 209(a)"),
       "P_engage": o("first-pass probability 1 - P_strike, P_strike = 2 w_d/(w_d + g_d) with equal dogs", "P_engage", "step 1; L08-001 eq. 2; round 7 §164(b)", "Medium"),
       "delay_p95": o("95th-percentile engagement delay [ms]", "–", "step 1"),
       "E_imp": o("impact energy [J]", "E_imp", "S10.2"), "T_peak": o("peak dog torque on the dog's shaft [Nm]", "T_peak", "S10.2; L08-001 eq. 1", "Medium-high"),
       "sigma_imp": o("face contact stress [MPa]", "σ_imp", "S10.2"), "F_ret": o("retention force, incline with friction [N]", "F_ret", "S10.3; round 7 §164(e)", "Medium-high"),
       "T_b": o("barrel torque [Nm]", "T_b", "S10.4"), "t_shift": o("travel + window + ramp [ms]", "t_shift", "step 6"),
       "bore": {"type": "object", "description": "F_f,req [N] from v_ax,req and dog friction under residual torque, bore at the air pressure [mm]", "x-source": "step 5", "x-confidence": "Medium"},
       "cut_timing": {"type": "object", "description": "cut advance, minimum cut, ramp, interruption [ms]", "x-source": "step 6", "x-confidence": "Medium"},
       "seamless": {"type": "object", "description": "step 7: overlap check; engine torque kept on, T_dog = T_e + T_peak sin ω_n t on lane B's undamped single-mass reading; peak T_e + T_peak [N m] (the bound), E = ∫ T_dog Δω dt [J] on trapezoids and closed form ½ J Δω² + T_e Δω/ω_n", "x-source": "step 7; round 7 §165; Fable-2 §237", "x-confidence": "Medium"},
       "durability": {"type": "object", "description": "step 8: cumulative impact energy [kJ]; wear NOT_RUN (no law)", "x-source": "step 8", "x-confidence": "Medium"},
       "motor_sync": {"type": "object", "description": "step 9: window and impact at dn_res with J_rot; t_sync bounds J_dog Δω_sync/T_m,max and ½ J_dog Δω_sync²/(η_m P_batt,max) [ms], the larger governs; five phases t_rd, t_neutral, t_sync, t_engage, t_ru and t_shift only when all are present (else NOT_RUN naming the missing); φ_res with its definition, alignment test NOT_RUN; Piracha window INFO",
                      "x-source": "step 9; Fable 193, 209(b); Fable-2 §220; round 10 §202; L02-010 pp. 7-8, Fig. 32; L05-005 pp. 573-576", "x-confidence": "Medium"}}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S10_dog-clutches-and-sequential-shift/schema.json",
          "title": "S10 Dog clutches and sequential shift — transmission design calculation sheet", "version": M_VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inp}, "outputs": {"type": "object", "properties": out}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
