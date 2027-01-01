"""Writes schema.json (JSON Schema 2020-12) for S13. Symbols per RULINGS §99a: T_pump, n_pump."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
o = lambda d, sym, src="S13 §5", conf="High": {"type": ["number", "null", "boolean"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}
i = lambda d, sym: {"type": ["number", "null"], "description": d, "x-symbol": sym}
inp = {"characteristic": {"type": "array", "description": "[SR, TR, K_T Nm/(rad/s)^2] (user or CAL_S13_family_curve)", "x-symbol": "TR(SR), K_T(SR)"},
       "engine_curve": {"type": "array", "description": "full-load [(rpm, Nm)] (S01)", "x-symbol": "T_e(n)"}, "D": i("torus outer diameter [mm]", "D"),
       "rho": i("fluid density [kg/m3] (S20)", "ρ"), "n_idle": i("idle speed [rpm]", "n_idle"), "i_1": i("1st ratio (S01)", "i_1"),
       "i_fd": i("final drive (S01)", "i_fd"), "vehicle": {"type": "object", "description": "m, r_dyn, eta, A_rl, B_rl, C_rl (S01)"},
       "lockup": {"type": "object", "description": "faces, mu, piston area, apply pressure, facing radii, chamber radii (S12 form)"},
       "damper": {"type": "object", "description": "T(theta) operating point, J1, J2, lowest lock-up speed, cylinders"}}
out = {"n_stall": o("stall speed [rpm]", "n_stall", "S13.2"), "T_pump_stall": o("pump torque at stall [Nm]", "T_pump,stall", "S13.2"),
       "T_turbine_stall": o("turbine torque at stall [Nm] (to S01/S14)", "T_t,stall", "S13.2"), "K_stall": o("capacity factor [rpm/sqrt(Nm)]", "K", "S13.1"),
       "KT_stall": o("whole-converter coefficient T_pump/omega_pump^2 [Nm/(rad/s)^2], band 3.3-4.3e-3", "K_T,stall", "S13.1; RULINGS round 6 §140"), "lambda_stall": o("dimensionless pump coefficient", "λ", "S13.1; RULINGS §99b"),
       "SR_coupling": o("coupling point", "SR_c", "step 4"), "eta_peak": o("converter-phase peak efficiency", "η", "step 4"),
       "operating": {"type": "array", "description": "load line: n_turbine, n_pump, SR, TR, eta, T_turbine, P_loss", "x-source": "step 3", "x-confidence": "High"},
       "D_req": o("diameter for a target stall [mm]", "D_req", "S13.3"), "idle": {"type": "object", "description": "T_pump,idle, P_idle, creep force", "x-source": "step 7", "x-confidence": "High"},
       "launch_t": o("0-v_end time [s]", "t", "step 6", "Medium"), "F_bias": o("rotation-bias force on the lock-up piston [N], an upper bound (through-flow brings the piston towards zero thrust); (pi rho/4)(omega_bar^2 - omega_t^2)(r_o^2 - r_i^2)^2, omega_bar = (omega_e + omega_t)/2", "F_bias", "S13.6 (Fable 216(a)); L01-021 p. 9", "Medium-high"),
       "T_lockup": o("lock-up capacity [Nm]", "T_c", "step 8 via S12.1"), "k_eff": o("damper secant stiffness [Nm/rad]", "k_eff", "S13.4"),
       "f_res": o("damper resonance [Hz]", "f_res", "step 8"),
       "lockup_schedule": {"type": "object", "description": "locked (bool) at v and gear from CAL_S13_lockup_schedule", "x-source": "step 4", "x-confidence": "Medium"},
       "efficiency_map": {"type": "array", "description": "SR, TR, K_T, K, eta table", "x-source": "step 4", "x-confidence": "High"},
       "launch_multiplication": {"type": "object", "description": "TR at SR 0.1, 0.2, 0.3 beside the stall value", "x-source": "SPEC §9", "x-confidence": "High"},
       "stall_in_gear": {"type": "object", "description": "F_wheel = T_t,stall i_1 i_fd eta/r_dyn against the traction limit (S01)", "x-source": "step 2", "x-confidence": "High"},
       "slip_energy": {"type": "object", "description": "controlled-slip P, E, q, e to S12", "x-source": "step 4", "x-confidence": "High"}, "R_over_r": o("pendulum path ratio", "R/r", "S13.5")}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S13_torque-converter-matching/schema.json",
          "title": "S13 Torque converter matching — transmission design calculation sheet", "version": "0.1.3", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inp}, "outputs": {"type": "object", "properties": out}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
