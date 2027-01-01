"""Writes schema.json (JSON Schema 2020-12) for S15. x-symbol carries the global name where the spec has a local-use line
(RULINGS_2026-11-07_round9.md §194(c): this sheet writes A (A_or), p (p_ch), p_min (p_floor), ν (ν_oil))."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s15_hydraulics as M  # noqa: E402


def o(d, sym, src="S15 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "V_d": i("pump displacement per revolution [cm³/rev] (chosen; sized by S15.2)", "V_d"),
    "pump_type": {"type": "string", "description": "gear, vane fixed/variable, off-axis, electric auxiliary"},
    "i_pump": i("pump drive ratio to engine [–]", "i_pump"),
    "n_idle": i("hot idle in Drive [rpm] (S01)", "n_idle"), "n_max": i("max engine speed [rpm] (S01)", "n_max"),
    "Q_lube": i("lubrication flow [L/min] (S18/S19)", "Q_lube"), "Q_cool": i("cooling flow [L/min] (S12/S19)", "Q_cool"),
    "Q_TC": i("converter through-flow [L/min] (S13)", "Q_TC"), "Q_CVT": i("CVT clamping flow [L/min] (S16)", "Q_CVT"),
    "elements": {"type": "array", "description": "per element: A_p [m²], s_kiss [m], V_dead [m³], k [N/m], F0, F_seal, F_cf [N], "
                 "k_is [N/m], s_free [m], n_leak, n_f, mu, r_m_mm, A_p_mm2 (S12/S14)"},
    "feed": {"type": "object", "description": "p_supply [bar], d_or [mm] solenoid/orifice, passage d_p, L_p [mm] (K₁), d_ex [mm] exhaust"},
    "gears": {"type": "object", "description": "gear → applied elements with k_T (element torque per Nm input, S14), S_T (S12)"},
    "fluid": {"type": "object", "description": "ν_40, ν_100 [mm²/s], ρ [kg/m³], c_p [J/(kg K)], β_oil [bar] (S20 fluid record)"},
    "x_air": i("entrained air fraction at 1 bar [–] (CAL_S15_x_air)", "x_air"),
    "n_poly": i("polytropic exponent of the entrained air [–]", "n_poly"),
    "K1_lam": i("laminar flow coefficient of a fill passage [L/min per bar], the series term Δp = Q/K₁ (S15.3), from geometry and ν(T)", "K₁"),
    "C_struct": i("structural compliance of the pressure chamber [m3/Pa] (x 1e11 = cm³/bar), in parallel with V/β_eff (S15.3); default thin cylinder π d³ l/(4 E t) from cyl (CAL_S15_C_struct)", "C_struct"),
    "cyl": {"type": "object", "description": "cylinder for CAL_S15_C_struct: d_mm bore, t_mm wall, l_mm stroke length, E_MPa (S12 / S16 / user); a missing value leaves only this term structural (§161(b))"},
    "p_min": {"type": ["number", "object", "null"], "description": "line-pressure floor per consumer [bar] {consumer: floor}; the variator's from S16 (CAL_S15_p_min)", "x-symbol": "p_floor"},
    "Q_cool_pack": i("cooling flow per pack [L/min] (CAL_S15_dT_pack default 3.5)", "Q_cool"),
}
outputs = {
    "Q_demand": o("flow budget at an operating point [L/min]", "Q_demand", "S15.1"),
    "V_d_req": o("required pump displacement at hot idle with a shift in progress [cm³/rev]", "V_d,req", "S15.2"),
    "P_pump": o("pump shaft power = p_line Q_pump/(600 η_vol η_mech) [kW], Q_pump the delivered flow (S18)", "P_pump", "S15.2 (Fable 216(c))"),
    "eta_pump": o("overall pump efficiency η_vol η_mech [–] per operating point; S18 reads it", "η_pump", "S15.2 (round 7 §161(c), Fable 216(c))"),
    "pump_map": {"type": "array", "description": "P_pump(n, p) grid rows n_e, p_line, n_pump, eta_vol, Q_pump, eta_pump, P_kW (S18)", "x-source": "S15.2, pump_power_map()", "x-confidence": "High"},
    "margin_pct": o("pump delivery over demand at hot idle, minus 1 [%]", "V_d,req margin", "S15.2"),
    "E_cycle_fixed_kJ": o("pump energy over the duty cycle, fixed displacement [kJ] (S18)", "E_pump", "S15.2"),
    "E_cycle_var_kJ": o("pump energy, variable displacement [kJ]; saving vs fixed [%] (S18, S26)", "E_pump,var", "S15.2"),
    "p_req": o("required element pressure (S_T on torque only) [bar]", "p_req", "S15.4"),
    "p_line": o("line-pressure schedule vs input torque [bar]", "p_line", "S15 step 4"),
    "beta_eff": o("effective bulk modulus β_eff(p, x_air,0) with the air volume at pressure [bar], p absolute", "β_eff", "S15 §6 (RULINGS round 6 §133/148); L02-057 p. 57 eq. 4.4", "Medium-high"),
    "dT_pack": o("oil temperature rise through a pack ΔT = P_fric/(ρ c_p Q_cool) [K] (to S19/S12)", "ΔT_pack", "RULINGS round 6 §126(b)", "High"),
    "t_fill": o("fill time t_kiss + t_solenoid, hot and cold [s] (S12, calibration)", "t_fill", "S15.3", "Medium"),
    "t_release": o("release time through the exhaust orifice [s]", "t_release", "S15.3", "Medium"),
    "dp_passages": o("passage pressure drops at temperature [bar] (S22)", "Δp", "S15 step 5"),
    "lube_check": {"type": "object", "description": "far-bearing pressure at hot idle against CAL_S15_dp_lube_min [bar]", "x-source": "S15 step 5", "x-confidence": "High"},
    "regulator": {"type": "object", "description": "p_line vs T_in per gear; regulator ideal by default, p_line = p_set; optional droop p_line = p_set - CAL_S15_reg_droop × Q_reg (bar per L/min, default 0), Q_reg the flow the regulator passes (the spec's reading, BACKLOG 253 open); spool forces NOT_RUN", "x-source": "S15 step 4", "x-confidence": "High"},
    "lube_split": {"type": "array", "description": "per consumer Q, Q_min = P_heat/(ρ c_p ΔT_allow) [L/min] (S19)", "x-source": "S15 step 7", "x-confidence": "High"},
    "accumulator": {"type": "object", "description": "pressure-time profile and torque ramp (S12)", "x-source": "S15 step 6", "x-confidence": "High"},
    "epump": {"type": "object", "description": "e-pump flow, power, energy per stop-start event", "x-source": "S15 step 8", "x-confidence": "Medium"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S15_hydraulic-system/schema.json",
          "title": "S15 Hydraulic system — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
