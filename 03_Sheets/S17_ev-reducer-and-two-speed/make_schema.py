"""Writes schema.json (JSON Schema 2020-12) for S17. phi is the ratio step i_1/i_2 (local use, RULINGS round 9 s194)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def o(d, sym, src="S17 section 5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "r_dyn": i("dynamic rolling radius [m] (S01)", "r_dyn"), "m": i("vehicle mass, GVW (S01's basis) [kg]", "m"), "grade": i("programme grade theta_t as tan(theta), default 0.30 for the park lock", "theta_t"),
    "f0": i("rolling-resistance coefficient (S01)", "f_0"), "T_pk": i("motor peak torque on the motor shaft [Nm]; axle values derived by i", "T_m,pk"),
    "P_pk": i("motor peak power [kW]", "P_m,pk"), "n_max": i("motor maximum speed [rpm]", "n_m,max"), "v_max": i("top speed [km/h]", "v_max"),
    "eta": i("drive-line efficiency (CAL_S01_eta_dl)", "eta"), "mu": i("tyre friction (CAL_S01_mu_max)", "mu"), "Fz_drive": i("dynamic drive-axle load F_z,drive from S01.5a [N]", "F_z,drive"),
    "loss_map": {"type": ["array", "null"], "description": "motor + inverter loss vs (T, n) in kW, one per machine (CAL_S17_motor_loss_map); empty until a map is held", "x-symbol": "loss map"},
    "teeth": {"type": "array", "description": "z1, z2, z3, z4 of a two-stage reducer, or the Taycan teeth", "x-symbol": "z"},
    "k1_k2_kf": {"type": "array", "description": "DHT planetary ratios k_1, k_2 (S14) and final drive k_f", "x-symbol": "k_1 k_2 k_f"},
    "T_ICE_max": i("engine peak torque [Nm]", "T_ICE,max"), "T_WHL_max": i("wheel peak torque [Nm]", "T_WHL,max"), "P_WHL_max": i("wheel peak power [kW]", "P_WHL,max"),
    "ratchet_speed": i("CAL_S17_ratchet_speed [km/h]; no default, empty", "ratchet speed")}
outputs = {
    "i_min": o("single-speed lower bound (grade, GVW) S17.1", "i_min", "S17.1"), "i_max": o("single-speed upper bound (top speed) S17.1", "i_max", "S17.1"),
    "window_empty": o("window empty flag; the conflict message names the two bounds", "window", "S17.1", t="boolean"),
    "i_min_accel": o("acceleration bound (0-100 km/h via S01.7): NOT_RUN, S01 engine not imported", "i_min,accel", "S17.1", "Medium"),
    "F_wheel_vmax": o("S17.1b wheel force at v_max [N] against the road load", "F_wheel", "S17.1b"),
    "i_trac": o("traction flag band start r mu F_z,drive/(T eta); a flag, not a cap", "i_trac", "S01.5a", "Medium"),
    "stage_split": {"type": ["array", "null"], "description": "ranked integer splits (z1..z4), i_a, i_b, error, first-stage v_t", "x-symbol": "i_a, i_b", "x-source": "step 2", "x-confidence": "High"},
    "v_t": o("pitch-line velocity pi d n/60000 [m/s]", "v_t", "S17.2"), "n_dm": o("bearing n d_m [mm rpm]", "n d_m", "S17.2", "Medium-high"),
    "n_rel": o("planetary relative speed |n_k - n_c| [rpm]", "n_rel", "S17.2; S14.1"),
    "n_m_b": o("base speed 60 P_m,pk/(2 pi T_m,pk) [rpm]", "n_m,b", "step 5"), "phi": o("ratio step i_1/i_2 (local use of phi)", "phi", "step 5; S14.1"),
    "i_1": o("two-speed low gear ratio", "i_1", "step 5"), "i_2": o("two-speed high gear ratio", "i_2", "step 5"),
    "n_upshift": o("upshift motor speed phi n_m,b in the lower gear [rpm]", "n_upshift", "step 5; Fable 193"),
    "shift_schedule": {"type": ["object", "null"], "description": "gear sequence and shift count over the cycle; hysteresis CAL_S17_shift_hyst; no downshift under braking", "x-symbol": "shift line", "x-source": "step 5", "x-confidence": "High"},
    "eta_el": o("motor + inverter efficiency, DC-link basis", "eta_el", "S17.6; S18 s161(c)"), "P_loss_motinv": o("P_DC - P_shaft [kW]", "P_loss,mot+inv", "S17.6; S19"),
    "eta_unit": o("P_out/(P_out + P_loss,mot+inv + P_loss,gear)", "eta_unit", "S17.6"), "Wh_per_km": o("cycle energy at the battery terminals, drive unit only [Wh/km]; NOT_RUN for B9", "Wh/km", "step 6", "Medium"),
    "T_rating": o("gear rating torque T_pk x CAL_S17_overload [Nm]; handed to S05", "T_rating", "step 7"),
    "spectrum": {"type": ["array", "null"], "description": "(T_motor, n_motor, cycles) bins in motor coordinates, negative torques kept", "x-symbol": "spectrum", "x-source": "step 7", "x-confidence": "Medium-high"},
    "T_park_wheel": o("wheel torque held on the programme grade [Nm]", "T_park", "step 8"), "T_park_pawl": o("torque at the pawl shaft [Nm]", "T_pawl", "step 8"),
    "ratchet_speed_out": o("CAL_S17_ratchet_speed as held: null, no default", "ratchet speed", "step 8; L10-080 p.11", "Medium"),
    "eta_m": o("motor-drive efficiency, default 0.9 (CAL_S17_eta_m), exported to S10 step 9", "eta_m", "Fable-2 s220", "Medium"),
    "T_MG2_max": o("DHT planetary MG2 peak torque [Nm]", "T_MG2,max", "S17.9; L10-018 eq. 39-42", "Medium"), "P_MG2_max": o("MG2 peak power [kW]", "P_MG2,max", "S17.9", "Medium"),
    "T_MG1_max": o("MG1 peak torque [Nm]", "T_MG1,max", "S17.9", "Medium"), "P_MG1_max": o("MG1 peak power [kW]", "P_MG1,max", "S17.9", "Medium"),
    "k_G2": o("fixed engine ratio with MG2 stopped k_1 k_f/(k_2 + 1)", "k_G2", "S17.9", "Medium")}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S17_ev-reducer-and-two-speed/schema.json",
          "title": "S17 EV reducer and two-speed - transmission design calculation sheet", "version": "0.1.0", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
