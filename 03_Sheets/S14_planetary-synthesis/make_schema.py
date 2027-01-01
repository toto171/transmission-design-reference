"""Writes schema.json (JSON Schema 2020-12) for S14; x-symbol per NOTATION.md (i_0 signed, eta_0)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s14_planetary as M


def o(d, sym, src="S14 §5", conf="High", t="number"):
    return {"type": [t, "null"], "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


def c(t, d, sym, src, conf):
    return {"type": t, "description": d, "x-symbol": sym, "x-source": src, "x-confidence": conf}


pset = {"name": {"type": "string"}, "kind": {"enum": ["single", "double", "stepped"]},
        "s": {"type": "string", "description": "sun shaft"}, "r": {"type": "string", "description": "ring shaft"},
        "c": {"type": "string", "description": "carrier shaft"},
        "z_s": {"type": ["integer", "null"], "x-symbol": "z_s"}, "z_r": {"type": ["integer", "null"], "x-symbol": "z_r"},
        "z_p": {"type": ["integer", "null"], "x-symbol": "z_p"}, "z_p1": {"type": ["integer", "null"], "x-symbol": "z_p1"},
        "z_p2": {"type": ["integer", "null"], "x-symbol": "z_p2"}, "z_a": {"type": ["integer", "null"], "description": "stepped planet, meshes the sun"},
        "z_b": {"type": ["integer", "null"], "description": "stepped planet, meshes the ring"}, "n_p": {"type": "integer", "x-symbol": "n_p"},
        "i0_given": {"type": ["number", "null"], "x-symbol": "i_0", "description": "signed basic ratio overriding the tooth counts"},
        "m_n": {"type": ["number", "null"], "x-symbol": "m_n"}, "beta": {"type": "number", "description": "helix angle [deg]"},
        "m_planet_kg": {"type": ["number", "null"], "x-symbol": "m_p", "description": "planet mass [kg]; a double-star set's first planet"},
        "m_planet2_kg": {"type": ["number", "null"], "x-symbol": "m_p", "description": "double-star second planet [kg]; m_planet_kg if null"},
        "pp_side": {"enum": [1, -1], "default": 1, "description": "double-star: +1 = planet 2 displaced from the sun-planet-1 line in the positive angular direction (counter-clockwise seen from the input end, the sense of positive ω and T in S14.1/S14.2), -1 the mirror (Fable-3 §267); default +1; a -1 set mirrors the planet-2 position and changes the mesh angles on each planet, hence its bearing load (SPEC v0.5.0 §3; Fable-2 §236(b))"},
        "alpha_wt_sp": {"type": ["number", "null"], "x-symbol": "α_wt", "description": "working transverse pressure angle, sun-planet mesh [deg], from S03 where the set is built there, else user; null: alpha_t from alpha_n at standard centres (S03 step 3)"},
        "alpha_wt_pp": {"type": ["number", "null"], "x-symbol": "α_wt", "description": "working transverse pressure angle, planet-planet mesh (double-star) [deg]; null as above"},
        "alpha_wt_pr": {"type": ["number", "null"], "x-symbol": "α_wt", "description": "working transverse pressure angle, planet-ring mesh [deg]; null as above"},
        "alpha_n": {"type": ["number", "null"], "default": 20.0, "x-symbol": "α_n", "description": "normal pressure angle [deg] for the alpha_wt fallback (S03 §3 typical 20); null: no angle, the radial mesh components are left out and double-star loads are flagged provisional"}}
schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": "T/03_Sheets/S14_planetary-synthesis/schema.json",
          "title": "S14 Planetary synthesis — transmission design calculation sheet", "version": M.VERSION, "type": "object",
          "properties": {
              "inputs": {"type": "object", "properties": {
                  "architecture": {"type": "object", "properties": {
                      "sets": {"type": "array", "items": {"type": "object", "properties": pset}},
                      "elements": {"type": "object", "description": "name -> ['brake', shaft] or ['clutch', shaft_a, shaft_b]"},
                      "input": {"type": "string"}, "output": {"type": "string"}, "grounded": {"type": "array"},
                      "machines": {"type": "array", "description": "motor/generator shafts; non-empty marks a hybrid architecture (step 4)"}}},
                  "gears": {"type": "object", "description": "gear -> applied elements"},
                  "T_in": {"type": "number", "x-symbol": "T_in"}, "n_in": {"type": "number", "x-symbol": "n_in"},
                  "eta_mesh": {"type": "object", "description": "external/internal mesh efficiency (CAL_S14_eta_mesh or S18)", "x-symbol": "η_sp, η_pr"}}},
              "outputs": {"type": "object", "properties": {
                  "i_0": o("signed basic ratio per set: −z_r/z_s single-star, +z_r/z_s double-star", "i_0", "S14.1; ruling §100(c)"),
                  "eta_0": o("basic efficiency per set (carrier held): η_sp η_pr single-star/stepped, η_sp η_pp η_pr double-star", "η_0", "S14.5; rulings §100(a), round 6 §137(e)"),
                  "P_el": o("power into the electrical branch of a power-split set, −T_s ω_MG1; < 0 flags recirculation", "P_el", "S14 step 9; ruling round 6 §153(c)"),
                  "ratio": o("ratio per gear", "i_k", "S14.2"),
                  "speeds": c("object", "shaft speeds per gear [rpm]", "ω", "S14.2", "High"),
                  "member_torques": c("object", "T_s, T_r, T_c per set and gear [N m]", "T_s, T_r, T_c", "S14.1/S14.2", "High"),
                  "element_torques": c("object", "torque per applied element and grounded shaft [N m]", "T", "S14.2", "High"),
                  "open_element_dn": c("object", "relative speed across each open element per gear [rpm]", "Δn", "S14 §4; S14.2", "High"),
                  "eta_k": o("gear efficiency, standing-ratio method", "η_k", "S14.5; ruling §100(a)"),
                  "eta_rolling_power": o("rolling-power cross-check (agreement within 0.002)", "η_k", "S14.5"),
                  "mesh_loads": c("array", "per gear and set: F_t,sp, F_t,pp, F_pr [N] by set kind (stepped F_pr = F_sp z_a/z_b, double-star F_sp = F_pp = F_pr), speeds relative to the carrier [rpm], cycles per output revolution, per-mesh rows for S04 with 'alpha_wt_deg' and 'alpha_wt_fallback' (true where α_wt is the fallback α_t from α_n, 20° default, because neither S03 nor the user gives it; Fable-3 §255) and 'alpha_wt_fallback_used' per row; the planet-ring contact of a shared planet is one 'meshes' row in the first set of the group, F_t the signed sum of the sets' ring forces ('shared' true, 'sets'); F_t with m_n", "F_t, F_pr, n_relative", "S14.4; RULINGS_2026-11-07_fable.md §216(b)", "High"),
                  "planet_loads": c("array", "per physical planet (Fable-3 §266): a planet in Architecture.shared_planets (the Ravigneaux long pinion, P2.p+P3.p2) is one row in the first set of its group, key 'shared' true and 'members', carrying the vector sum of all its contacts across the sets in its own radial/tangential frame with the common ring contact taken once (signed tangential sum, separating part |sum| tan α_wt) and one F_cf at the planet-ring centre distance; the per-set partial rows are not output. Per planet: full mesh forces (F_t and F_r = F_t tan α_wt at each contact, at the mesh angles from the triangle closure) and F_cf = m_p ω_c² r_c in the carrier frame, bearing load as their vector sum [N]; single-star the collinear case of the same sum. Key 'provisional' (boolean, BACKLOG 252): true only on a double-star planet whose sum lacks the radial mesh components (no pressure angle resolvable, or the module constant FULL_MESH_FORCE_SUM false); false from v0.5.0 whenever α_wt or α_n is given. S07 reads it as the trigger (Fable-2 §236)", "F_r,planet", "S14.4; Fable-2 §236(a)", "High"),
                  "planet_loads_provisional": c("boolean", "per mesh-load row: true when any planet-load row of the set is provisional (BACKLOG 252)", "–", "S14.4; Fable-2 §236(a)", "High"),
                  "conditions": c("array", "coaxiality, assembly, neighbour clearance and step 5(c) margin per set", "–", "S14.3; L01-035 eqs. 8-9; L10-064 p. 20", "High"),
                  "modes": c("array", "step 4 per combination: dof, mode (fixed, eCVT, electric, locked), flagged, electric_possible", "–", "S14 step 4; L04-050 Tables 2-4; L10-071 p. 17", "High"),
                  "mode_change": c("object", "step 10: machine and engine speeds before and after a change at the same vehicle speed, swing [rpm]; Δω_0 [rad/s] and T_c [N m] of the oncoming element for S12.8", "Δn, Δω_0, T_c", "S14 step 10; round 8 §183", "Medium"),
                  "synthesis": c("object", "fitted i_0, ranked tooth-count sets, counts rejected on ratio tolerance, the steps rule (ratios falling and the S01 progression rule: non-increasing steps, overdrive steps exempt, 8+-speed AT steps 1-3; Fable-2 §236(c)) and package", "z_s, z_p, z_r", "S14 step 5", "High")}}}}
with open(os.path.join(HERE, "schema.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(schema, f, indent=1, ensure_ascii=False)
print("ok")
