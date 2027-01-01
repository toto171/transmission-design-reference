"""Writes schema.json (JSON Schema 2020-12) for S04; x-symbol per NOTATION.md."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, HERE)
import s04_gear_rating as M


def o(d, sym, src="S04 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


mat = {"cls": {"enum": ["Eh", "IF", "NT", "NV", "V"], "description": "ISO 6336-5 material class"},
       "sigma_Hlim": i("allowable contact stress number [MPa] (null: CAL_S04_sigmaHlim_Eh)", "σ_H,lim"),
       "sigma_FE": i("allowable stress number for bending = σ_F,lim Y_ST [MPa] (null: CAL_S04_sigmaFE_Eh)", "σ_FE"),
       "Rz_flank": i("flank roughness [µm]", "R_z"), "Rz_root": i("root roughness [µm]", "R_z"), "E": i("Young's modulus [MPa]", "E"),
       "nu": i("Poisson's ratio", "ν"), "HV_surf": i("surface hardness", "HV"), "HV_core": i("core hardness", "HV"),
       "CHD": i("case depth at 550 HV [mm]", "CHD")}
oil = {"nu40": i("kinematic viscosity at 40 °C [mm²/s]", "ν_40"), "nu100": i("at 100 °C [mm²/s]", "ν_100"),
       "theta_oil": i("oil temperature [°C]", "θ_oil"), "rho15": i("density at 15 °C [kg/m³]", "ρ"),
       "alpha_pv": i("pressure-viscosity coefficient [m²/N]", "α"), "lambda_GFT": i("FVA 54 GFT value", "λ_GFT"),
       "theta_S": i("scuffing temperature [°C] (CAL_S04_theta_S)", "θ_S")}
tol = {"f_pb": i("base pitch deviation [µm]", "f_pb"), "f_fa": i("profile form deviation [µm]", "f_fα"),
       "f_Hb": i("helix slope deviation [µm]", "f_Hβ"), "f_ma": i("manufacturing misalignment [µm]", "f_ma"),
       "C_a": i("tip relief [µm]", "C_a"), "B1": i("crowning factor on f_sh", "B_1"), "B2": i("crowning factor on f_ma", "B_2"),
       "F_bx": i("initial equivalent misalignment, overrides 1.33 B_1 f_sh + B_2 f_ma [µm]", "F_βx")}
out = {"S_H1": o("pitting safety pinion at the load point", "S_H", "S04.2"), "S_H2": o("pitting safety wheel", "S_H", "S04.2"),
       "S_F1": o("bending safety pinion", "S_F", "S04.1"), "S_F2": o("bending safety wheel", "S_F", "S04.1"),
       "D": {"type": "object", "description": "Miner sums H1, H2, F1, F2", "x-symbol": "D_H, D_F", "x-source": "S04.3", "x-confidence": "High"},
       "equivalent": {"type": "object", "description": "torque factor k_T with D(k_T T) = 1 and S_eq per gear and mode",
                      "x-symbol": "S_H, S_F", "x-source": "S04 step 7", "x-confidence": "High"},
       "K_v": o("dynamic factor (Method B)", "K_v", "ISO 6336-1 (transcribed; L07-009 −0.3 %)", "Medium-high"),
       "K_Hb": o("face load factor, flank", "K_Hβ"), "K_Fb": o("face load factor, root", "K_Fβ"),
       "K_Ha": o("transverse load factor, flank, with max(f_pb, f_fα)", "K_Hα", "ISO 6336-1:2006 §8.3.4, ruling §118; L07-009 +0.4 %", "Medium-high"),
       "K_Fa": o("transverse load factor, root", "K_Fα", "ISO 6336-1 (transcribed)", "Medium"),
       "S_S": o("scuffing safety (θ_S − θ_oil)/(θ_B,max − θ_oil)", "S_S", "S04 step 8; L07-040, L07-043", "Medium"),
       "S_lambda": o("micropitting safety λ_GF,min/λ_GFP", "S_λ", "S04 step 9", "Medium"),
       "A_FF_max": o("flank-fracture material exposure (indicative; K_τ,per 0.45, K_material 1.0 from L05-017 Fig. 5 / Table 1, ruling round 6 §137a)", "A_FF", "S04 step 10; L05-017 eqs. 1-3", "Medium"),
       "iso_edition": {"enum": ["2019", "2006"], "description": "ISO 6336 edition switch (ruling §118): 2019 default, 2006 for L07-009", "x-symbol": "—"},
       "S_static": {"type": "array", "description": "static safety factors at the overload events", "x-symbol": "S_static",
                    "x-source": "S04 step 11", "x-confidence": "High"},
       "governing": {"type": ["string", "null"], "description": "failure mode with the lowest margin", "x-symbol": "—"},
       "agma": {"type": "object", "description": "AGMA 2101 cross-check: Z_I, L_min, s_c, s_t, flags", "x-symbol": "Z_I, s_c, s_t",
                "x-source": "S04 step 12; L07-009 I = 0.2363 reproduced", "x-confidence": "Medium-high"}}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S04_gear-rating/schema.json",
          "title": "S04 Gear rating — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {"inputs": {"type": "object", "properties": {
              "pair": {"type": "object", "description": "S03 GearPair (see S03 schema)", "x-source": "S03"},
              "spectrum": {"type": "array", "description": "[(T1 Nm, n1 rpm, N1 pinion cycles)] from S02, K_A = 1", "x-source": "S02"},
              "materials": {"type": "array", "items": {"type": "object", "properties": mat}, "minItems": 2, "maxItems": 2},
              "oil": {"type": "object", "properties": oil, "x-source": "S20"},
              "tolerances": {"type": "object", "properties": tol, "x-source": "S23, S24, S05"},
              "overloads": {"type": "array", "description": "[(T Nm, n rpm)] overload events from S02", "x-source": "S02"},
              "overrides": {"type": "object", "description": "K_v, K_Hb (S05), K_Fb, K_Ha, K_Fa replacing the computed factor"}}},
              "outputs": {"type": "object", "properties": out}}}
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("ok")
