"""Writes schema.json (JSON Schema 2020-12) for S05; x-symbol per NOTATION.md (θ_sh local use for φ_sh)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s05_micro_geometry as M


def o(d, sym, src="S05 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


budget = {"T_max": i("maximum pinion torque [Nm]", "T_max"),
          "slopes": {"type": "array", "description": "[(T Nm, θ_t µrad, θ_r µrad)] relative shaft slope at the mesh (S06)", "x-symbol": "θ_sh,1 − θ_sh,2"},
          "side": i("flank side of the plane of action for the radial component (+1/−1)", "—"),
          "tors_um_at_Tmax": i("pinion torsional wind-up over b at T_max [µm]", "δ_tors"),
          "f_housing": i("housing term over 25 mm at T_max [µm] (CAL_S05_f_housing)", "f_housing"),
          "f_thermal": i("thermal parallelism [µm] (CAL_S05_thermal_parallel)", "f_th"),
          "f_ma": i("tolerance term from S23, RSS [µm] (required, ruling §95)", "f_ma,rss"),
          "f_ma_wc": i("tolerance term from S23, worst case [µm] (required, ruling §95)", "f_ma,wc"),
          "f_Hb1": i("helix slope deviation pinion [µm] (crown lower bound)", "f_Hβ"), "f_Hb2": i("helix slope deviation wheel [µm]", "f_Hβ"),
          "end_effect": {"type": ["null", "string"], "description": "CAL_S05_end_effect face-end stiffness weight w(z/b); null = off (ruling §120)"},
          "f_pt": i("single pitch deviation [µm]", "f_pt"), "T_design": i("design torque [Nm] (CAL_S05_T_design)", "T_design"),
          "dT_housing": i("housing temperature rise [K] (S19)", "ΔT_housing")}
out = {"F_bx": o("effective mesh misalignment per torque, RSS and worst case", "F_βx", "S05.1"),
       "f_hc": o("helix correction amount at T_design (pinion, over b)", "—", "S05 step 2"),
       "C_beta": o("lead crown [µm]", "C_β", "S05.2"), "B1": o("crowning factor for S04", "B_1", "ISO 6336-1 via S05 step 3"),
       "C_a": o("tip relief amount [µm]", "C_a", "S05.3; L07-032 eq. 2"), "L_a": o("relief roll length short/long [mm]", "L_a", "S05 step 4"),
       "c_prime": o("single-pair stiffness [N/(mm µm)]", "c′", "ISO 6336-1 via s04_factors (L07-084)", "Medium-high"),
       "TE_pp": o("peak-to-peak loaded TE at 25/50/75/100 % T_max [µm]", "TE_pp", "S05.4", "Medium"),
       "K_Hb_strip": o("strip-model face load factor", "K_Hβ", "S05.5", "Medium-high"),
       "edge_check_Tmax": {"type": "object", "description": "worst-case strip model at T_max: K_Hβ, contact extent, edge pressure ratio (ruling §95)",
                           "x-symbol": "K_Hβ", "x-source": "S05.1/S05.5, ruling §95", "x-confidence": "Medium-high"},
       "k_chart": {"type": "object", "description": "micro-geometry per gear (crown, helix modification, tip relief, root relief)", "x-symbol": "—",
                   "x-source": "S05 step 8", "x-confidence": "High"},
       "s04_inputs": {"type": "object", "description": "f_ma, f_sh, C_β, C_a, B_1, B_2 for S04", "x-symbol": "—", "x-source": "S05 §4"}}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S05_micro-geometry-and-misalignment/schema.json",
          "title": "S05 Micro-geometry and misalignment — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": {
              "pair": {"type": "object", "description": "S03 GearPair", "x-source": "S03"},
              "budget": {"type": "object", "properties": budget, "x-source": "S06, S07, S22, S23, S19, S02"}}},
              "outputs": {"type": "object", "properties": out}}}
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("ok")
