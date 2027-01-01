"""Writes schema.json (JSON Schema 2020-12) for S19."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s19_thermal as M  # noqa: E402


def o(d, sym, src, conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


inputs = {
    "P_loss": {"type": "object", "description": "heat generation by source [kW]: mesh, churning, bearings, seals from S18's engine (Imports); clutch heat per event [kJ] (S12); converter heat (S13)"},
    "P_loss_motinv": i("motor-plus-inverter heat for the motor/inverter node [kW] (S17, round 8 §183); SYNTHETIC (S17 synthetic_loss) until a motor map "
                       "is held (RULINGS round 12 §278(h))", "P_loss,mot+inv"),
    "T_engine_series": {"type": ["array", "null"], "description": "optional T_engine(t) [(s, °C)] for the cold start; absent: CAL_S19_T_engine, and on a "
                        "cold start the ambient, so the warm-up time is an upper bound (RULINGS round 12 §278(e))", "x-symbol": "T_engine(t)"},
    "T_coolant_series": {"type": ["array", "null"], "description": "optional T_coolant(t) [(s, °C)], the cooler sink on a cold start; absent: ambient "
                         "(§278(e))", "x-symbol": "T_coolant(t)"},
    "E_launch": i("clutch energy per launch event [kJ], a labelled input (S12 via Imports is v1.1, §278(g))", "E_event"),
    "housing": {"type": "object", "description": "A_h [m²], ε [–], masses [kg] (S22); bay share of the area (CAL_S19_bay_fraction)"},
    "h_ext": i("external convection h(v_air) [W/(m² K)] (CAL_S19_h_ext)", "h_ext"),
    "T_amb": i("ambient air temperature [°C] (user)", "T_amb"), "T_bay": i("engine-bay air temperature [°C] (CAL_S19_T_bay)", "T_bay"),
    "v_air": i("airflow speed over the housing [m/s] (user)", "v_air"),
    "conduction": i("engine/bell-housing conductance [W/K] (CAL_S19_G_cond) and engine temperature [°C]", "G_cond"),
    "oil": {"type": "object", "description": "m_oil [kg], c_p [J/(kg K)], ρ [kg/m³] (S15/S20); ν(T) from S20's engine"},
    "cooler": {"type": "object", "description": "UA [W/K], oil flow [L/min] (S15), coolant/sink temperature [°C], thermostat temperature [°C] "
               "(CAL_S19_thermostat 80 °C: on/off in the transient, a duty factor in the steady state)"},
    "T_oil_max": i("permissible sustained oil temperature [°C] (CAL_S19_T_oil_max)", "T_oil,max"),
    "missions": {"type": "object", "description": "towing, repeated launches, track, cold start (−7, −30 °C), hot soak (S02)"},
}
outputs = {
    "T_oil_ss": o("steady-state oil temperature map T_oil,ss(T_in, n, gear, T_amb, v) [°C]", "T_oil,ss", "S19.1 steady state; coupling with S18 step 4"),
    "T_transient": o("T_oil(t), T_housing(t), T_clutch(t) on the missions [°C]", "T(t)", "S19.1 backward Euler, 1 s"),
    "Q_cooler_req": o("cooler heat rejection required at the worst sustained case [kW] and UA required [W/K]", "Q_cooler,req", "S19.3 inverted"),
    "warm_up": o("oil temperature vs time on a cold start [°C vs s], time to 60/80 °C [s] (an upper bound unless T_engine(t), T_coolant(t) are given) "
                 "and the extra loss energy [kJ]", "warm-up", "S19.1 with S18 and S20 at each step; RULINGS round 12 §278(e)", "Medium"),
    "node_temperatures": o("bearing, gear bulk, housing wall [°C]; motor/inverter node SYNTHETIC, not a design value", "T_node", "step 6"),
    "radiation_identity": o("converged balance: network radiation against ε σ A (T_h⁴ − T_amb⁴), |q_net/q_T⁴ − 1| [–]", "q_rad",
                            "S19.2; SPEC v0.2.0 §8 (RULINGS round 12 §278(b))"),
    "limits": o("margin to T_oil,max and to the clutch limit per mission [K]", "margin", "step 5"),
    "fluid_life": o("equivalent hours at 100 °C [h], factor 2^((T − 100)/10) at every T", "h_100", "step 7 (CAL_S19_ageing; §278(f))", "Medium"),
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S19_thermal-balance/schema.json",
          "title": "S19 Thermal balance — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": inputs}, "outputs": {"type": "object", "properties": outputs}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
