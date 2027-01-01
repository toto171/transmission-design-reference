"""Writes schema.json (JSON Schema 2020-12) for S07. Bearing C stays bare (BACKLOG 15 ruling: C = basic dynamic load rating)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def o(d, sym, src="S07 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def i(d, sym, t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym}


part = {"name": {"type": "string"}, "kind": {"enum": ["ball", "roller", "taper", "needle"]}, "d": i("bore [mm]", "d"), "D": i("outside diameter [mm]", "D"),
        "C": i("basic dynamic load rating [N]", "C"), "C0": i("basic static load rating [N]", "C_0"), "Cu": i("fatigue load limit [N]", "C_u"),
        "e": i("limit F_a/F_r (taper)", "e"), "Y": i("axial load factor (taper, per bearing, maker's value)", "Y"), "Y0": i("static axial factor", "Y_0"),
        "f0": i("deep-groove factor", "f_0"), "n_lim": i("limiting speed, oil [rpm]", "n_lim"), "source": {"type": "string"}}
pos = {"bearing": {"type": "string"}, "Fr": i("radial load [N] (S06)", "F_r"), "Fa": i("axial load [N] (S06 / taper rule)", "F_a"),
       "n": i("speed [rpm] (S02; planets: relative)", "n"), "bins": {"type": "array", "description": "spectrum bins {Fr, Fa, n, t} (S02 x S06)"}}
out = {
    "P": o("dynamic equivalent load [N]", "P", "S07.1; ISO 281 via L07-054"),
    "P_m": o("spectrum-equivalent load [N]", "P_m", "S07.2"), "n_m": o("mean speed [rpm]", "n_m", "S07.2"),
    "L10h": o("basic rating life [h]", "L_10h", "S07.2"),
    "kappa": o("viscosity ratio nu_op/nu_1", "κ", "S07 step 3; L07-054 formulas 3.10/3.11"),
    "a_ISO": o("life modification factor (ball L05-048 eq. 19; roller: L07-057 eqs. 5.11-5.13 as printed, ruling §116; superseded round-2 form alongside)", "a_ISO", "S07.3", "High"),
    "a_ISO_claimed": o("a_ISO used for the claim (capped at CAL_S07_aiso_claim_cap unless e_C measured)", "a_ISO", "SPEC §9", "Medium"),
    "Lnmh": o("modified rating life [h]", "L_nmh", "S07.3", "Medium"),
    "D_bearing": o("Miner damage per hour over the spectrum", "D_bearing", "S07 step 2"),
    "S0": o("static safety C_0/P_0", "S_0", "S07 step 5"),
    "n_dm": o("speed factor n·d_m [mm/min] vs held limits", "n·d_m", "L10-084, L10-074, L05-075", "Medium-high"),
    "taper_pair": {"type": "object", "description": "induced loads F_r/(2Y), axial loads per bearing, loaded bearing", "x-symbol": "F_a,ind",
                   "x-source": "S07.1; L07-054 ex. 4", "x-confidence": "High"},
    "s_op": o("operating axial clearance cold/hot [um] (negative = preload)", "s_op", "S07.4", "Medium-high"),
    "k_r": o("radial tangent stiffness [N/um] (to S06)", "k_r", "S07 step 7", "Medium-high"),
    "ts16281_life_ratio": o("ISO/TS 16281 simplified life ratio to zero clearance", "L_16281/L_0", "S07 step 4; L07-057 eqs. 5.6-5.8", "Medium"),
    "F_c": o("centrifugal ball load K_B n^2 [N] (K_B(6207) 25.5e-8 N/rpm^2 held; others input)", "F_c", "S07 step 8; L07-053 pp. 250-251", "Medium-high"),
    "wave_spring_split": {"type": "object", "description": "F_A = F_ws + F_ext, F_B = F_ws; NOT_RUN without F_ws (L10-020 withholds values)", "x-symbol": "F_ws",
                          "x-source": "S07.4 variant, SPEC v0.3.4", "x-confidence": "Medium"},
    "electrical_screening": {"type": "object", "description": "U_b = BVR U_cm at BVR 3 % and 10 %; withstand 15 V/um x S20 film; flags", "x-symbol": "U_b",
                             "x-source": "S07.11; L10-052 p. 9; L10-074 p. 3", "x-confidence": "Medium"},
    "friction_inputs": {"type": "object", "description": "type, d_m, loads, viscosity, speed for S18", "x-source": "S07 step 10", "x-confidence": "High"},
}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S07_bearings/schema.json",
          "title": "S07 Bearings — transmission design calculation sheet", "version": "0.1.2", "type": "object",
          "properties": {"inputs": {"type": "object", "properties": {
              "catalogue": {"type": "object", "additionalProperties": {"type": "object", "properties": part}},
              "positions": {"type": "array", "items": {"type": "object", "properties": pos}},
              "nu_op": i("oil viscosity at operating temperature [mm2/s] (S20/S19)", "ν_op"),
              "e_C": i("contamination factor (CAL_S07_eC)", "e_C"), "a1": i("reliability factor (CAL_S07_a1)", "a_1"),
              "L_req": i("required life [h]", "L_req"),
              "U_cm": i("common-mode voltage [V] (user)", "U_cm"), "h_film": i("S20 oil-film thickness [um]", "h_film"),
              "F_ws": i("wave-spring preload [N] (input; none defaulted)", "F_ws"), "K_B": i("centrifugal ball-load constant [N/rpm^2]", "K_B")}},
              "outputs": {"type": "object", "properties": out}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
