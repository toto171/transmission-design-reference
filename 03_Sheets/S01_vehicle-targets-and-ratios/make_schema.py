"""Writes schema.json (JSON Schema 2020-12) for S01 inputs and outputs."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
num = lambda d, **k: dict({"type": "number", "description": d}, **k)
numn = lambda d: {"type": ["number", "null"], "description": d}
arr = lambda d: {"type": "array", "items": {"type": "number"}, "description": d}
def out(d, src, conf, typ="number"):
    return {"type": [typ, "null"] if typ != "array" else "array", "description": d, "x-source": src, "x-confidence": conf}
schema = {
 "$schema": "https://json-schema.org/draft/2020-12/schema",
 "$id": "T/03_Sheets/S01_vehicle-targets-and-ratios/schema.json",
 "title": "S01 Vehicle targets and ratios — transmission design calculation sheet",
 "version": "0.4.0",
 "type": "object",
 "properties": {
  "inputs": {"type": "object", "properties": {
   "vehicle": {"type": "object", "required": ["m_kerb", "m_gvw"], "properties": {
     "m_kerb": num("kerb mass [kg]"), "m_gvw": num("gross vehicle mass [kg]"), "m_tow": num("trailer mass [kg]"),
     "tyre": {"type": ["string", "null"], "description": "tyre designation, e.g. 305/30ZR20"},
     "r_dyn_mm": numn("dynamic radius override [mm]"), "rev_per_km": numn("ETRTO rev/km [1/km]"),
     "k_dyn": num("r_dyn/r_0 [-], CALIBRATE CAL_S01_kdyn"), "f0": num("rolling resistance [-], CAL_S01_f0_f1"),
     "f1": num("rolling resistance speed term [s/m], CAL_S01_f0_f1"), "CdA": numn("drag area [m^2]"),
     "ABC_rl": {"type": ["array", "null"], "items": {"type": "number"}, "description": "road-load coefficients A_rl [N], B_rl [N s/m], C_rl [N s^2/m^2]"},
     "road_load_includes_driveline": {"type": "boolean"}, "xi": num("driven-axle static load share [-]"),
     "mu_max": num("adhesion [-], CAL_S01_mu_max"), "J_wheels": num("wheel inertia, total [kg m^2]"),
     "m_test": numn("mass for acceleration [kg]")}},
   "engine": {"type": "object", "required": ["n_rpm", "T_Nm"], "properties": {
     "n_rpm": arr("full-load curve speeds [rpm]"), "T_Nm": arr("full-load torque [Nm]"),
     "n_idle": numn("idle [rpm]"), "n_max": numn("max speed [rpm]"), "n_launch": numn("launch speed [rpm]"),
     "J_e": num("engine + flywheel inertia [kg m^2]"), "kind": {"enum": ["ICE", "EV"]},
     "n_eco_up": num("part-load upshift speed [rpm], CAL_S01_n_eco_up")}},
   "targets": {"type": "object", "properties": {
     "v_max_kmh": numn("[km/h]"), "grade_pct": num("[%] at GVW"), "grade_tow_pct": numn("[%] GVW + trailer"),
     "t0100_s": numn("[s]"), "n_cruise_rpm": numn("top gear at v_cruise [rpm]"), "v_cruise_kmh": num("[km/h]"),
     "n_gears": {"type": "integer", "minimum": 1, "maximum": 10}, "phi2": num("progression factor [-]"),
     "i_fd": numn("final drive for synthesis [-]")}},
   "ratio_set": {"type": ["object", "null"], "properties": {
     "ratios": arr("gear ratios 1..n [-]"), "i_fd": {"description": "final drive, one value or per gear"},
     "i_R": numn("reverse [-]")}},
   "arch": {"enum": ["manual", "DCT", "AT", "EV"]}}},
  "outputs": {"type": "object", "properties": {
   "r_dyn_mm": out("dynamic tyre radius [mm]", "S01.1; ETRTO via C06-052", "Medium-high"),
   "i_n_i_fd": out("top gear overall, overdrive convention [-]", "S01.4; C06-052 §5.2, RevA-I ch.1", "High"),
   "i_n_i_fd_power_matched": out("top gear overall, power-matched [-]", "SPEC §5 step 4", "High"),
   "first": {"type": "object", "description": "S01.5 candidates (overall): grade, startability, traction, chosen", "x-source": "S01.5; C06-052 §5.2, L13-004, C11-014", "x-confidence": "High"},
   "ratios": out("synthesised gear ratios [-]", "S01.6; C06-052 §5.3", "High", "array"),
   "overall": out("overall ratios of the evaluated set [-]", "S01.3", "High", "array"),
   "steps": out("phi_k = i_k/i_k+1 [-]", "SPEC §5 step 7", "High", "array"),
   "spread": out("i_1/i_n [-]", "SPEC §5 step 6", "High"),
   "n_at_v_cruise_rpm": out("engine speed at v_cruise in top gear [rpm]", "S01.3", "High"),
   "v_max_kmh": out("top speed, 0.5 km/h grid [km/h]", "S01.2, S01.3", "High"),
   "gear_vmax": out("gear carrying v_max", "S01.3", "High", "integer"),
   "grade_launch": {"type": "object", "description": "1st-gear launch gradeability [%], engine- and traction-limited, GVW and GVW+trailer", "x-source": "S01.5 inverted", "x-confidence": "High"},
   "grade_max_by_gear_GVW_pct": out("max grade per gear at GVW [%]", "S01.2, S01.3", "High", "array"),
   "t_0_100_s": out("0-100 km/h, ideal shifts [s]", "S01.7, SPEC §5 step 9", "High"),
   "t_80_120_s": out("80-120 km/h [s]", "S01.7", "High"),
   "shift_map": {"type": "array", "description": "per upshift: full-load and economy lines, pedal 0-100 % up/down speeds [km/h]", "x-source": "SPEC §5 step 8; C06-052 §5.4", "x-confidence": "Medium-high"},
   "T_in_max_Nm": out("input torque rating [Nm]", "SPEC §5 step 10", "High"),
   "n_in_max_rpm": out("input speed rating [rpm]", "SPEC §5 step 10, CAL_S01_overrun", "Medium")}}}}
# v0.2 inputs (S01.5a, S01.5b)
vp = schema["properties"]["inputs"]["properties"]["vehicle"]["properties"]
vp.update({
    "vehicle_class": {"enum": ["passenger", "commercial", "performance"], "description": "decides which first-gear candidate governs (SPEC v0.2 step 5)"},
    "drive": {"enum": ["RWD", "FWD", "AWD", None], "description": "driven axle for S01.5a"},
    "wheelbase_mm": numn("wheelbase L [mm]"),
    "h_cg": num("CG height h [m], CAL_S01_h_cg"),
    "lf_L": num("l_f/L, front axle to CG over wheelbase [-], CAL_S01_lf_L"),
    "v1_target_kmh": numn("v_1,target, road speed at n_max in 1st [km/h], CAL_S01_v1_target"),
    "performance_subclass": {"enum": ["hot-hatch/sports", "muscle/GT", "supercar", None], "description": "SPEC v0.3 v_1 sub-class"}})
op = schema["properties"]["outputs"]["properties"]
op["first"]["description"] = ("S01.5/5a/5b candidates (overall i_1 i_fd): gradeability, startability, static traction, "
                              "dynamic traction (F_z,drive), first-gear speed, ceiling used, governing rule, chosen")
op["first"]["x-source"] = "S01.5, S01.5a, S01.5b; C06-052 §5.2, L13-004, C11-014; SPEC v0.2"
schema["properties"]["inputs"]["properties"]["targets"]["properties"]["grade_pct"]["x-symbol"] = "grade_target (θ_g = atan(grade/100))"
schema["properties"]["inputs"]["properties"]["targets"]["properties"]["phi2"]["x-symbol"] = "φ_2"
op["step_kinds"] = out("per step: 'progression' or 'overdrive' (SPEC v0.2 §7)", "SPEC v0.2 §7", "High", "array")
# notation symbols (NOTATION.md; ISO/DIN quantity owns the bare symbol, BACKLOG 15 ruling)
sym = {"r_dyn_mm": "r_dyn", "i_n_i_fd": "i_n i_fd", "i_n_i_fd_power_matched": "i_n i_fd", "first": "i_1 i_fd",
       "ratios": "i_1 … i_n", "overall": "i_k i_fd", "steps": "φ_k,k+1", "step_kinds": "φ_k,k+1", "spread": "i_1/i_n",
       "n_at_v_cruise_rpm": "n_cruise", "v_max_kmh": "v_max", "gear_vmax": "k(v_max)", "grade_launch": "grade_k",
       "grade_max_by_gear_GVW_pct": "grade_k", "t_0_100_s": "t_0-100", "t_80_120_s": "t_80-120",
       "shift_map": "shift map", "T_in_max_Nm": "T_in,max", "n_in_max_rpm": "n_in,max"}
for k, v in sym.items():
    op[k]["x-symbol"] = v
isym = {"m_kerb": "m_k", "m_gvw": "m_GVW", "m_tow": "m_tow", "tyre": "r_tyre", "k_dyn": "k_dyn", "f0": "f_0",
        "f1": "f_1", "CdA": "C_d A", "ABC_rl": "A_rl, B_rl, C_rl",
        "xi": "ξ (CAL_S01_xi)", "mu_max": "μ_max", "J_wheels": "ΣJ_w", "wheelbase_mm": "L", "h_cg": "h", "lf_L": "l_f/L",
        "v1_target_kmh": "v_1,target", "performance_subclass": "-"}
for k, v in isym.items():
    vp[k]["x-symbol"] = v
ep = schema["properties"]["inputs"]["properties"]["engine"]["properties"]
for k, v in {"n_rpm": "n", "T_Nm": "T_e(n)", "n_idle": "n_idle", "n_max": "n_max (engine)", "n_launch": "n_launch (CAL_S01_n_launch, 1,500 rpm)", "J_e": "J_e"}.items():
    ep[k]["x-symbol"] = v
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w"), indent=1, ensure_ascii=False)
print("ok")
