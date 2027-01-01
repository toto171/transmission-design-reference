"""Writes schema.json (JSON Schema 2020-12) for S03; x-symbol per NOTATION.md (beta = ISO helix angle, bare)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def o(d, sym, src="S03 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}
def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}
pair_in = {"z1": i("pinion teeth", "z_1", "integer"), "z2": i("wheel teeth", "z_2", "integer"), "mn": i("normal module [mm]", "m_n"),
           "beta": i("helix angle [deg]", "β"), "alpha_n": i("normal pressure angle [deg]", "α_n"),
           "x1": i("pinion profile-shift coefficient", "x_1"), "x2": i("wheel profile-shift coefficient", "x_2"),
           "a": i("working centre distance [mm] (null: from x_1 + x_2)", "a"), "b1": i("pinion face width [mm]", "b_1"),
           "b2": i("wheel face width [mm]", "b_2"), "haP": i("basic-rack addendum coefficient", "h_aP*"),
           "hfP": i("basic-rack dedendum coefficient", "h_fP*"), "rhofP": i("basic-rack root radius coefficient", "ρ_fP*"),
           "hand1": {"enum": ["R", "L"], "description": "pinion hand"}, "E_sn1": i("tooth-thickness allowance pinion [mm]", "E_sn1"),
           "E_sn2": i("tooth-thickness allowance wheel [mm]", "E_sn2"), "da_tol": i("centre-distance increase for backlash [mm]", "Δa"),
           "i_target": i("target ratio", "i_k"), "shaft": {"type": ["string", "null"], "description": "shaft-pair id; pairs with one id share a"}}
out = {"alpha_t": o("transverse pressure angle [rad]", "α_t"), "m_t": o("transverse module [mm]", "m_t"),
       "d1": o("reference diameter pinion [mm]", "d_1"), "d2": o("reference diameter wheel [mm]", "d_2"),
       "db1": o("base diameter pinion [mm]", "d_b1"), "db2": o("base diameter wheel [mm]", "d_b2"),
       "a_d": o("reference centre distance [mm]", "a_d"), "a": o("working centre distance [mm]", "a"),
       "alpha_wt": o("working transverse pressure angle [rad]", "α_wt", "S03.3"), "x_sum": o("sum of profile shifts", "x_Σ", "S03.3"),
       "k": o("tip-shortening coefficient", "k"), "da1": o("tip diameter pinion [mm]", "d_a1"), "da2": o("tip diameter wheel [mm]", "d_a2"),
       "df1": o("root diameter pinion [mm]", "d_f1"), "df2": o("root diameter wheel [mm]", "d_f2"),
       "dw1": o("working pitch diameter pinion [mm]", "d_w1"), "dw2": o("working pitch diameter wheel [mm]", "d_w2"),
       "u": o("gear ratio z2/z1", "u"), "eps_alpha": o("transverse contact ratio", "ε_α", "S03.4"),
       "eps_beta": o("overlap ratio", "ε_β", "S03.4"), "eps_gamma": o("total contact ratio", "ε_γ", "S03.4"),
       "s_an1": o("normal tip thickness pinion [mm]", "s_an"), "s_an2": o("normal tip thickness wheel [mm]", "s_an"),
       "zeta_f1": o("specific sliding pinion root", "ζ_f"), "zeta_f2": o("specific sliding wheel root", "ζ_f"),
       "zeta_a1": o("specific sliding pinion tip", "ζ_a"), "zeta_a2": o("specific sliding wheel tip", "ζ_a"),
       "j_bn": o("normal backlash [mm]", "j_bn", "S03.9 (SPEC v0.2)"),
       "F_t": o("tangential force [N]", "F_t", "S03.5"), "F_r": o("radial force [N]", "F_r", "S03.5"),
       "F_a": o("axial force [N]", "F_a", "S03.5"), "v_t": o("pitch-line velocity [m/s]", "v_t", "S03.5"),
       "checks": {"type": "array", "description": "step 2, 5, 6, 7 checks: INFO against CAL_S03_bands, FLAG for undercut, interference, negative tip",
                  "x-source": "SPEC v0.2 step 7; Niemann/Winter guide values (cited)", "x-confidence": "Medium-high"},
       "presize": {"type": "object", "description": ("S03.1 d_1,min [mm], a [mm], Z_H, Z_ε, Z_β, Z_NT, σ_HP,eff [MPa], basis "
                   "('spectrum': T_eq vs endurance σ_HP; 'peak': T_peak vs Z_NT(CAL_S03_peak_cycles) σ_HP); layshaft constant-mesh search"),
                   "x-source": "S03.1; SPEC v0.3 header (BACKLOG 84/89); Z_β = 1/√cos β per ISO 6336-2, checked against L07-009; Z_NT log-log (ruling §106)",
                   "x-confidence": "Medium-high", "x-symbol": "d_1,min, a, Z_NT"},
       "centre_distances": {"type": "object", "description": "centre distance per shaft id; pairs with one id share a (two-countershaft DCT: two)",
                            "x-source": "SPEC v0.3 header (BACKLOG 90b)", "x-confidence": "High", "x-symbol": "a"}}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S03_gear-macro-geometry/schema.json",
          "title": "S03 Gear macro-geometry — transmission design calculation sheet", "version": "0.3.1", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": {
              "pairs": {"type": "array", "items": {"type": "object", "properties": pair_in, "required": ["z1", "z2", "mn"]}},
              "T1": {"type": "array", "items": {"type": ["number", "null"]}, "description": "pinion torque per pair [Nm]", "x-symbol": "T_1"},
              "n1": {"type": "array", "items": {"type": "number"}, "description": "pinion speed per pair [rpm]", "x-symbol": "n_1"}}},
              "outputs": {"type": "object", "properties": out}}}
json.dump(schema, open(os.path.join(HERE, "schema.json"), "w"), indent=1, ensure_ascii=False)
print("ok")
