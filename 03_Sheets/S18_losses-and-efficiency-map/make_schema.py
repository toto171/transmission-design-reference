"""Writes schema.json (JSON Schema 2020-12) for S18."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s18_losses as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "pairs": {"type": "object", "description": "per gear: z1, z2, m_n [mm], β [deg], b [mm], R_a [µm]; geometry (d, d_b, d_a, α_t, α_wt, β_b, m_t, ε_α) from S03's engine (Imports)"},
    "T_in": i("input torque [N m] (S02 / map grid)", "T_in"), "n_in": i("input speed [rpm] (S02 / map grid)", "n_in"),
    "gear": {"type": "string", "description": "gear (S02)"},
    "oil": {"type": "object", "description": "ν at T_oil [mm²/s], ρ [kg/m³], T_oil [°C] (S20, S19)"},
    "wheels": {"type": "array", "description": "dipping wheels: R_p, b, m, H_dent [m], Z, α, β [deg], immersion h [m], oil volume V_0 [m³] (user, S03)"},
    "bearings": {"type": "array", "description": "per bearing: shaft, G_rr, G_sl, μ_sl (SKF constants not held: user), M_seal, M_drag [N mm] (S07)"},
    "seals": {"type": "array", "description": "per seal: shaft, d [mm], type elastomer/PTFE (user)"},
    "drag": {"type": "array", "description": "open-element drag (T_drag [N m], Δn [rpm]) per gear (S12)"},
    "pump": {"type": "object", "description": "pump power at the point [kW] (S15); η_pump = η_vol η_mech from S15's engine"},
    "converter": i("converter efficiency η_TC when unlocked [–] (S13)", "η_TC"),
    "variator": {"type": "object", "description": "η_var [–]; p_clamp [bar], Q_CVT [L/min] (S16)"},
    "X_L": i("lubricant factor [–] (CAL_S18_XL)", "X_L"),
    "electrical": {"type": "array", "description": "(P_el [kW], η_el [–]) per machine, two for a DHT (S17)"},
    "bins": {"type": "array", "description": "cycle bins gear, T [N m], n [rpm], t [s] (S02)"},
}
outputs = {
    "P_loss": o("loss map P_loss,total(T, n, gear) and breakdown by source [kW]", "P_loss", "S18 step 6 (S18.1-S18.5)"),
    "eta": o("efficiency map η = (P_in − P_loss)/P_in [–] (S01 η_dl, S17)", "η", "S18 step 6"),
    "P_VZP": o("mesh load loss [kW]", "P_VZP", "S18.1/S18.2; L05-098 eq. 9"),
    "T_ch": o("churning torque per wheel [N m]", "T_ch", "S18.3; L09-105 eqs. 34-43", "Medium-high"),
    "M_bearing": o("bearing friction torque [N mm]", "M_bearing", "S18.4; L04-030 eq. 14"),
    "P_seal": o("seal loss [W]", "P_seal", "S18.5; L04-030 eq. 10 (d² per SPEC)", "Medium-high"),
    "P_pump_var": o("variator pump power p_clamp Q_CVT/(600 η_pump) [kW]", "P_pump,var", "S18.6 (Fable §216(c))"),
    "P_loss_el": o("electrical-branch loss P_el (1 − η_el) [kW]", "P_loss,el", "S18 step 5 (round 8 §183)"),
    "T_0": o("no-load torque at the input [N m] with breakdown (S19, S25)", "T_0", "S18 step 6"),
    "E_cycle": o("cycle loss energy [kJ] and share by source", "E_cycle", "S18 step 7"),
    "dFC": o("fuel impact [% or unit of FC_base] (ICE rule CAL_S18_fuel_sens) or Wh/km (EV)", "ΔFC", "S18 step 7", "Medium"),
    "levers": {"type": "array", "description": "one-at-a-time ΔE_cycle [%] per lever", "x-source": "S18 step 8", "x-confidence": "High"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S18_losses-and-efficiency-map/schema.json",
          "title": "S18 Losses and efficiency map — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
