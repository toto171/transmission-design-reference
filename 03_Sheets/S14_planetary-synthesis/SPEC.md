# S14 · Planetary synthesis — specification

Version 0.5.2 · 2026-11-08 · Stage 3 · Gate G2 (concept), Stage 4 input · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E] · rulings fable-4 applied [E]

v0.5.2 (BACKLOG 277; RULINGS_2026-11-07_fable-4.md §277; applied by lane E 2026-11-08): the §266 test value is 7,124 N, not 5,130 N. The long pinion is one body with three physical meshes (small sun, short pinion, ring); each physical contact is counted once with its signed total force, so the ring contact carries the tangential sum of both paths (3,675 N) and one separating force (1,338 N). The 5,130 N of v0.5.1 counted the ring contact's separating force once per set, i.e. twice, and is superseded (ERRATA on batch 10a, not on the code). Operating point as built and reviewed (BACKLOG 277, review 2026-11-07_batch10a.md D-S14-8): 400 N m, 4,500 rpm, module 2 mm, planet mass 0.25 kg, n_p 3, gear 2, long pinion, centrifugal load at the planet-ring centre distance of 31 module (62 mm); gear 3 gives 5,896 N. Lane D re-derives the value from L01-037 Tables 5–6 with the one-body rule as the first item of its round-12 sheet batch.

v0.5.1 (BACKLOG 266, 255, 267; RULINGS_2026-11-07_fable-3.md §266, §255, §267; applied by lane E 2026-11-07): (a) §266 S14.4 computes bearing loads per physical planet, not per set: a pinion that meshes in more than one set (the Ravigneaux long pinion: small sun, short pinion, ring) carries the vector sum of all its mesh forces across all its sets, each at its mesh angle, plus its own centrifugal load; the output and the S07 hand-over carry one row per physical planet (a shared pinion is one row, not one per set); S14 does the sum because it owns the train topology, and S07 reads one row per planet; the 6HP26 / Lepelletier case is the test, expected 5,130 N on the shared pinion (superseded by v0.5.2: 7,124 N). (b) §255 the 20° α_wt fallback is accepted when the pair geometry is not given (neither S03 nor the user supplies α_wt); the output flags every mesh that used it. (c) §267 pp_side +1 = planet 2 displaced from the sun-planet-1 line in the positive angular direction (counter-clockwise seen from the input end); -1 is the mirror. The double-star provisional flag of v0.5.0(a) is retained only where the per-physical-planet sum is not built.

v0.5.0 (BACKLOG 236, 249; RULINGS_2026-11-07_fable-2.md §236, §249; applied by lane E 2026-11-07): (a) S14.4 planet bearing load is the vector sum of the full mesh forces on the planet (F_t and F_r = F_t tan α_wt at the mesh angles given by the triangle closure) plus the centrifugal load; the single-star set is the collinear special case of the same sum; α_wt per mesh is an S14 input, taken from S03 where the set is built there (this S03 sourcing is the reasoning agent's reading in RULINGS_2026-11-07_round10.md, not Fable's text); the parenthetical on the centrifugal force being in line is withdrawn; until the full-mesh-force form is built, double-star planet loads carry a provisional flag in the schema, and S07 and the round-10 sheets read them as provisional (the flag is the trigger); (b) `pp_side` (which side of the sun–ring line planet 2 sits, the sign of the triangle) is an input, default +1, with a note; (c) 'steps monotone' in step 5(e) is the S01 progression rule on the synthesised ratio set (non-increasing steps, the S01 v0.3 overdrive exemption); (d) the step-10 handover ends at t_ip, when the oncoming element carries the full torque at zero slip (end of the inertia phase); (e) the Benchmark tab's module record as values is accepted as an Imports-style record, with the comparison cells (deviation, pass/fail) live; (f) §249 the Lenco form i = 1 + z_s/z_r is single-planet by construction (each Lenco section is a simple planetary); no change of method.

v0.4 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): step 4 keeps 1- and 2-DOF combinations, labelled eCVT or electric, beside the fixed modes (L04-050 Tables 2–4), flagged and not discarded; new step 10, mode-change check (machine speed swing across a clutch-to-clutch change from S14.1 at the change point, slip energy to S12); step 9 gains the series–parallel non-planetary DHT template (fixed motor ratio, engine clutch, generator speed-up; L10-071 p.17).

v0.4.1 (BACKLOG 216(b), 217, 204; RULINGS_2026-11-07_fable.md §216(b), §204; ERRATA 2026-11-07 (two S14 rows); applied by lane E 2026-11-07): (a) step 6 and S14.4 by set kind: stepped F_pr = F_sp z_a/z_b (torque balance on the stepped planet), double-star F_sp = F_pp = F_pr along the chain (equal module), planet bearing load the vector sum of the mesh forces and the centrifugal load per planet; (b) the Ravigneaux path names in steps 5, 7 and S14.3 are swapped to the source (the large sun meshes the long planet, the single-star path; the small sun the short planet, the double-star path; L01-035 Fig. 1a text and Table 3, L01-037 6HP26), and the assembly locator is L01-035 eq. 9, the neighbour condition (eq. 8 is the coaxiality closure); no method changes, the module already follows the source; (c) §2 states the v1.0 method for transfer-case range sets (Fable 204).

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §137(e), §126(a), §143(a)–(c), §153(c)(d); applied by lane E): 137(e) the basic efficiency of a double-star set is η_0 = η_sp η_pp η_pr (three meshes), single-star η_0 = η_sp η_pr — S14.5, §3 and the Ravigneaux paths accordingly (corrects round-5 §100(a)); 126(a) η_sp, η_pr, η_pp confirmed; 143(a) synthesis enumerates single-star sets by default, double-star and stepped candidates when the user sets the flag, the triangle closure solved per candidate, planet ranges 15–40 teeth; 143(b) the stepped-planet assembly condition (z_s z_b + z_r z_a)/(n_p gcd(z_a, z_b)) integer is accepted, its source ID required in the docstring (§10), lane D verifies it on a stepped example; 143(c) the Simpson and Ravigneaux balance tests use L01-037's 6HP26 Ravigneaux set and the Simpson example in Part IV ch 13, otherwise INFO; 153(c) steps 7 and 9 raise a recirculation flag when P_el < 0; 153(d) B8 30/23/78 and the Camry reduction 23/18/57 are accepted as closing with profile shift (sun–planet Σx ≈ +1.13), the B8 note in §7 updated.

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §100, §93; applied by lane E): 100(a) efficiency by the standing-ratio method with the basic efficiency η_0 = η_sp · η_pr, the torque relation with losses T_r = −i_0 η_0^w T_s (w = +1 when the rolling power flows from sun to ring, −1 otherwise) and T_c = −(T_s + T_r), overall efficiency from the output/input power ratio of the connected sets, the rolling-power method as cross-check (0.002); 100(b) η_0 symbol row, schema name eta_0; 100(c) i_0 typical −1.5 … −4 (single-star), +1.3 … +3 (double-star); 100(d) assembly: single-star (z_s + z_r)/n_p integer, double-star (z_r − z_s)/n_p integer, Ravigneaux the single-star condition on the small-sun/long-planet/ring path and the double-star condition on the large-sun/short-planet/long-planet/ring path (L01-035 eqs. 8–9); 100(e) the single-star-only passages (step 1 planet-speed relation, step 2 lever analogy, §8 first bullet) are marked single-star; 93 symbols of the method text are in the symbol table after §4.

v0.3 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 87(2): double-star coaxiality is the triangle closure (L01-035 eq. 8), not a linear sum (ERRATA). Lane E aligns step 1/S14.1 (signed i_0, double-star), step 7 (standing-ratio primary) and §7/§8 (6HP26, Lepelletier) with the v0.2 header.

v0.2 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 78: step 1 covers single- and double-star sets with the signed basic ratio (i_0 = −z_r/z_s single-star, +z_r/z_s double-star; ω_s − i_0 ω_r − (1 − i_0) ω_c = 0; T_s : T_r : T_c = 1 : −i_0 : (i_0 − 1); L01-037 eq. 6); S14.3 as above; step 7 efficiency by the standing-ratio (basic-efficiency η_0) method as primary with the rolling-power method as the cross-check (tolerance 0.002); acceptance cases: 6HP26 kinematics, statics and efficiency from L01-037 Tables 5–7, Lepelletier enumeration 10 − 3 = 7 admissible pairs. NOTATION: i_0 row (lane C).

## 1 Purpose

Analyses and synthesises planetary gear trains: kinematics and torque balance of simple, compound, Ravigneaux and stacked sets (lever analogy and matrix form), the clutch/brake engagement table of a multi-speed automatic, member speeds and torques in every gear (the loads S03/S04/S07/S12 need and the drag speeds of open elements), planet-bearing loads, assembly and tip-clearance conditions, and the search for tooth counts that realise a target ratio set. Covers automatics (Simpson, Ravigneaux, Lepelletier, the 8HP/10R80 four-set layouts), power-split hybrids (THS), EV two-speeds and drag-racing stacked sections (Lenco-type).

## 2 Position in the chain

Inputs from: S01 (target ratio set), S13 (turbine torque), user (candidate architecture or tooth counts), B3/B4/B8/B12 packs (verification).
Transfer-case range sets (v1.0 method, spec owner 2026-11-07, Fable 204): assembly by parts. The range set is analysed here as a simple planetary set with its own case, the hub pair as an S03/S04 pair, and the clutch by S08; a dedicated range-set or hub-pair step is a v1.1 candidate.
Outputs to: S03/S04 (every mesh's torque, speed and tooth counts per gear), S07 (planet bearing loads and relative speeds; carrier bearings), S12 (element torques and open-element relative speeds), S15 (which elements apply per gear), S18 (mesh power flow and relative speeds for losses), S21 (planet phasing, mesh orders), S06 (shaft/carrier loads), S26, gate G2.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| architecture | graph: sets (sun, carrier, ring; planet(s)), couplings between members, shift elements (clutch between members, brake to housing), input and output members | — | — | user |
| i_0 (schema name i_0) | basic ratio of a set, sun→ring with the carrier fixed, signed: −z_r/z_s single-star, +z_r/z_s double-star | – | −1.5 … −4 (single-star), +1.3 … +3 (double-star) | derived |
| z_s, z_r, z_p (per set), n_p | tooth counts and planet count; planet tooth counts searched over 15–40 | – | z_s 25–50, z_r 70–110, n_p 3–5 | user / searched |
| i_target,k | target ratios (and reverse) | – | — | S01 |
| T_in, n_in | input torque and speed (per bin or point) | Nm, rpm | — | S13/S01 |
| element capacities | (optional) for the check | Nm | — | S12 |
| η_sp, η_pp, η_pr (η_mesh) | efficiency of the sun–planet (external), planet–planet (external; double-star sets and the Ravigneaux double-star path only) and planet–ring (internal) mesh, for power-flow loss; basis in `CAL_S14_eta_mesh` | – | 0.985 / 0.985 / 0.99 | S18 |
| α_wt (per mesh) | working pressure angle of each mesh, for the radial mesh force F_r = F_t tan α_wt in S14.4 | ° | 20–25; 20 as the fallback when the pair geometry is not given (flagged in the output, fable-3 §255) | S03 where the set is built there, else user |
| pp_side | which side of the sun–ring line planet 2 of a double-star set sits (the sign of the triangle closure): +1 = planet 2 displaced from the sun–planet-1 line in the positive angular direction (counter-clockwise seen from the input end), −1 the mirror | ±1 | default +1 (note: a −1 set mirrors the planet-2 position and changes the mesh angles on each planet, hence its bearing load) | user |
| η_0 (schema name eta_0) | basic efficiency of a set with the carrier held: η_0 = η_sp η_pr (single-star, two meshes), η_0 = η_sp η_pp η_pr (double-star, three meshes) | – | ≈ 0.97 (6HP26 benchmark); 0.961 (double-star, defaults above) | derived |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes A (global A_kin), b (b_rhs), c (c_rhs), w (w_RP), ω_p (ω_pl); ω_c keeps its letter (RULINGS round 7 §166).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| ratio table | realised ratio per gear and error vs target; steps; spread | – | S01 |
| engagement table | which elements are applied per gear (matrix) | — | S15, S12 |
| member speeds | speed of every member (sun, carrier, ring, planets rel. carrier) per gear at n_in | rpm | S07, S12 (drag), S18, S21 |
| member torques | torque at every member, mesh force at every sun–planet and planet–ring contact | Nm, N | S03, S04, S06 |
| element torques | torque carried by each applied element; max over gears | Nm | S12 |
| open-element Δn | relative speed across each open element per gear | rpm | S12 drag, S18 |
| planet loads | bearing load per physical planet, one row each, a pinion shared by two sets summed across all its meshes (fable-3 §266) (vector sum of the full mesh forces plus the centrifugal load; double-star loads flagged provisional until built), centrifugal load, relative speed | N, rpm | S07 |
| power flow / recirculation | gear efficiency (standing-ratio method, rolling-power cross-check); power through each set and sign (recirculating power flags; flag when P_el < 0 in a power-split set) | – ; kW | S18 |
| conditions | assembly, neighbour clearance, equal-spacing, phasing | pass/fail | design |
| synthesis | candidate tooth counts per set meeting the targets within tolerance, ranked | — | design |

### Symbols used in the method text

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| ω_s, ω_r, ω_c | angular speed of sun, ring, carrier | rad/s | — (computed, S14.1/S14.2) |
| ω_p | planet speed (absolute); ω_p − ω_c relative to the carrier | rad/s | — (computed) |
| T_s, T_r, T_c | torque on sun, ring, carrier | Nm | — (computed, S14.1/S14.5) |
| z_p | planet tooth count (z_p1, z_p2 for the two planet rings of a double-star set) | – | 15–40 (step 5d) |
| z_a, z_b | tooth counts of the two gears of a stepped (compound) planet, in the assembly condition of S14.3 | – | — |
| h_a* | addendum coefficient | – | — |
| w | sign index of the rolling power in the loss torque relation (+1 sun to ring, −1 otherwise; sign of T_s (ω_s − ω_c)) | – | ±1 |
| η_k | efficiency of gear k, output/input power of the connected sets | – | — (computed) |
| P_in, P_mesh | input power; rolling power through a mesh | kW | — (computed) |
| i_k | realised ratio of gear k | – | — (computed) |
| ω_in, ω_out, ω_a, ω_b | input and output node speed; speeds of the two nodes joined by a clutch | rad/s | ω_in = 1 in the matrix form |
| A, b | kinematic matrix and right-hand side of S14.2 | – | — |
| B, c | statics matrix and right-hand side of S14.2 | – | — |
| E, E_a | number of shift elements; number applied at once per gear | – | 8HP: 5, 3; 10R80: 6, 4 |
| d_s | sun pitch diameter | mm | — (from z_s and the module) |
| F_t, F_t,sp | tangential force at the sun–planet mesh | N | — (computed, S14.4) |
| K_γ | load-sharing factor | – | 1.0–1.3 (`CAL_S14_Kgamma`) |
| F_r,planet | radial planet-bearing load | N | — (computed) |
| m_p, r_c | planet mass; carrier (planet-centre) radius | kg, m | — |
| n_relative | speed of a mesh relative to the carrier | rpm | — (computed) |
| i (Lenco section) | reduction of a stacked section with the sun braked | – | 1.2–1.65 |
| T_MG1, ω_MG1, P_el | motor/generator 1 torque, speed and electrical power; P_el < 0 flags recirculation through the electrical branch | Nm, rad/s, kW | — (computed) |

## 5 Method

1. **Willis equation per simple set (single- and double-star).** With the signed basic ratio i_0 (sun→ring with carrier fixed; i_0 = −z_r/z_s for a single-star set, i_0 = +z_r/z_s for a double-star set): ω_s − i_0 ω_r − (1 − i_0) ω_c = 0. Torque balance (no losses): T_s : T_r : T_c = 1 : −i_0 : (i_0 − 1), and power balance Σ T ω = 0. Planet speed relative to the carrier (single-star set only): ω_p − ω_c = −(z_s/z_p)(ω_s − ω_c). *Source: book ch. 6; Müller "Epicyclic Drive Trains" (cited); Ravigneaux synthesis paper (library); Naunheimer §6.5; L01-037 eq. 6 (double-star). Confidence High.*

   (S14.1) ω_s − i_0 ω_r − (1 − i_0) ω_c = 0; T_s : T_r : T_c = 1 : −i_0 : (i_0 − 1)

2. **Lever analogy (single-star sets).** Each simple set is a lever with nodes S, C, R at distances proportional to 1 : (z_r/z_s) … (S–C distance z_r, C–R distance z_s, in the usual scaling); coupled members share a node; brakes pin a node; speeds are the lever's vertical displacements. The sheet builds the lever diagram automatically for display (SVG) and uses the matrix form for computation. *Source: Benford & Leising lever analogy (SAE 810102, cited; reproduced in open theses in collection 01). Confidence High.*

3. **Matrix kinematics for any architecture.** Unknowns: ω of every member node (after merging coupled members). Equations: one Willis equation per set, ω = 0 for each applied brake's node, ω_a = ω_b for each applied clutch, ω_in = 1. Solve the linear system; the output node's speed gives i_k = 1/ω_out. A singular system means the element combination does not define a gear (or it is neutral). Torques: unknown torques at members plus element torques; equations: torque ratio relations per set (2 per set), node equilibrium (Σ T = 0 at each merged node including element torques and input/output), element open → T = 0. Solve; element torques come out directly, which is how the clutch sizing (S12) and the one-way-clutch direction checks are obtained. *Confidence High (standard graph-theoretic method; open theses in collection 01).*

   (S14.2) A ω = b (kinematics); B T = c (statics) per gear

4. **Enumeration of gears.** For E shift elements and gears requiring E_a applied at once (E_a = 2 for 3-element sets like Simpson with 5 elements… 8HP: 5 elements, 3 applied per gear; 10R80: 6 elements, 4 applied), enumerate all combinations, solve kinematics, discard singular/zero/infinite ratios, list the realisable ratios; identify which combinations form a sequential shift pattern with single-transition shifts (one element off, one on between neighbouring gears) — the design rule that makes clutch-to-clutch shifting feasible; report skip-shift feasibility too. For hybrid architectures, combinations with one or two degrees of freedom are kept, labelled eCVT or electric modes, beside the fixed modes (L04-050 Tables 2–4); they are flagged and not discarded. *Confidence High.*

5. **Tooth-count search (synthesis).** The synthesis enumerates single-star sets by default; double-star and stepped candidates are enumerated when the user sets the flag, with the triangle closure solved per candidate and planet tooth counts ranged 15–40. For a chosen architecture and target ratios: search z_s, z_r per set in the allowed ranges with constraints: (a) same module within a set, coaxiality: single-star z_r = z_s + 2 z_p (for standard-depth gears; with profile shift sums allowed, z_r − z_s − 2 z_p ∈ {0, ±1} … the sheet enforces equality unless the user permits unequal shifts); double-star by the triangle closure of the three centre distances (L01-035 eq. 8, S14.3); (b) assembly with equally spaced planets (L01-035 eq. 9, the neighbour condition; eq. 8 is the coaxiality closure): single-star (z_s + z_r)/n_p integer; double-star (z_r − z_s)/n_p integer; Ravigneaux the single-star condition on the large-sun/long-planet/ring path and the double-star condition on the small-sun/short-planet/long-planet/ring path; stepped planet (z_a, z_b): (z_s z_b + z_r z_a)/(n_p gcd(z_a, z_b)) integer (source ID required in the docstring, §10); (c) neighbouring-planet clearance: (z_s + z_p) sin(π/n_p) > z_p + 2 h_a* (+ margin 2 teeth equivalent), and likewise between the two planet rings of a double-star set; (d) z_s ≥ 17–20 (undercut, strength), z_p from 15 to 40; (e) ratio error per gear ≤ tolerance (0.5–2 %) and the steps monotone (the S01 progression rule applied to the synthesised ratio set: non-increasing steps, with the S01 v0.3 overdrive exemption); (f) ring-gear diameter ≤ package. Rank solutions by max ratio error, then by ring diameter, then by hunting-tooth conditions (gcd(z_s, z_p) = gcd(z_p, z_r) = 1). Lenco-type stacked sections (the form i = 1 + z_s/z_r is single-planet by construction: each Lenco section is a simple planetary): each section is a simple set with the ring as input, carrier as output, sun braked (reduction i = 1 + z_s/z_r, range 1.2–1.65) or locked 1:1; overall ratio in a gear = product of the engaged sections' reductions; the search is per section. *Source: book ch. 6; Ravigneaux synthesis paper; Müller; B12 pack (Lenco's published tooth counts reproduce all 23 CS2 ratios to within 0.006 — the pack's finding, used here as the primary test). Confidence High.*

   (S14.3) single-star: z_r = z_s + 2 z_p, (z_s + z_r) mod n_p = 0; double-star (two planet rings z_p1, z_p2): coaxiality by the triangle closure of the sun–planet-1, planet-1–planet-2 and planet-2–ring centre distances (L01-035 eq. 8), (z_r − z_s) mod n_p = 0; Ravigneaux: the single-star condition on the large-sun/long-planet/ring path and the double-star condition on the small-sun/short-planet/long-planet/ring path (L01-035 eq. 9 for the assembly, eq. 8 for the closure; Fig. 1a text, Table 3); stepped planet: (z_s z_b + z_r z_a) mod (n_p gcd(z_a, z_b)) = 0; planet–planet tip clearance (z_s + z_p) sin(π/n_p) > z_p + 2 h_a* (and between the two planet rings of a double-star set); Lenco section: i = 1 + z_s/z_r

6. **Mesh loads for the rating sheets.** Per gear, the tangential force at a sun–planet mesh F_t = 2000 T_s /(n_p d_s) (load shared by n_p planets; apply a load-sharing factor K_γ = 1.0–1.3 for n_p ≥ 4 without a floating member — `CALIBRATE`, ISO 6336-1 gives guidance); the other meshes follow the set kind: single-star, the planet–ring mesh carries the same tangential force; stepped planet, F_pr = F_sp z_a/z_b (torque balance on the stepped planet); double-star, F_sp = F_pp = F_pr along the chain (equal module); the planet gear sees both meshes on opposite flanks → reversed bending (S04 applies Y_M), and its mesh cycle count per carrier revolution differs from the sun's — the sheet outputs, per gear and per mesh, (F_t, n_relative, cycles per output revolution) in S02's spectrum format so S04 can rate every mesh correctly. Planet bearing load, per physical planet (a pinion that meshes in more than one set, such as the Ravigneaux long pinion with the small sun, the short pinion and the ring, is one planet: the sum runs over all its meshes in all its sets, one output row, one S07 row) = the vector sum of the full mesh forces on the planet (tangential F_t and radial F_r = F_t tan α_wt, each at its mesh angle from the triangle closure; α_wt per mesh from S03 where the set is built there, else an S14 input) and the centrifugal load per planet m_p ω_c² r_c (radially outward), not a scalar sum; the two mesh forces on a double-star planet act at different angular positions around it (sun–p1 and p1–p2 on planet 1; p1–p2 and p2–ring on planet 2) and are not collinear; the single-star planet is the collinear special case of the same sum. Until this form is built the double-star planet loads carry a provisional flag in the schema; single-star and stepped loads are final. *Confidence High.*

   (S14.4) F_t,sp = 2000 T_s K_γ /(n_p d_s); F_pr = F_sp z_a/z_b (stepped); F_sp = F_pp = F_pr (double-star); F⃗_bearing = Σ (F⃗_t + F⃗_r)_mesh + F⃗_cf, F_r = F_t tan α_wt, F_cf = m_p ω_c² r_c

7. **Power flow and recirculation.** The gear efficiency η_k is computed by the standing-ratio method as primary: the basic efficiency of each set (carrier held) is the product of its mesh efficiencies (per mesh, from S18 or `CAL_S14_eta_mesh`): η_0 = η_sp η_pr for a single-star set, η_0 = η_sp η_pp η_pr (three meshes) for a double-star set; in a Ravigneaux, η_sp η_pr on the large-sun/long-planet/ring path and η_sp η_pp η_pr on the small-sun/short-planet/long-planet/ring path; the torque relation with losses is T_r = −i_0 η_0^w T_s, with w = +1 when the rolling power flows from sun to ring and w = −1 otherwise (the sign of T_s (ω_s − ω_c)), and T_c = −(T_s + T_r); η_k is the ratio of output to input power of the connected sets. The rolling-power method is the cross-check: power through each set's meshes P_mesh = T ω_relative-to-carrier (the "rolling power"), with per-mesh efficiency η the gear's efficiency η_k = 1 − Σ losses /P_in, and the two agree within 0.002 or the gear is flagged. Recirculating-power layouts (where |P_mesh| > P_in) are flagged from the rolling power — the primary reason some ratio solutions are rejected — and a power-split set is flagged as recirculating when P_el < 0 (step 9). Feeds S18. *Source: Müller; Naunheimer §6.5; book ch. 6. Confidence High.*

   (S14.5) η_0 = η_sp η_pr (single-star), η_0 = η_sp η_pp η_pr (double-star); T_r = −i_0 η_0^w T_s, w = +1 (rolling power sun → ring) or −1 (otherwise); T_c = −(T_s + T_r); η_k = P_out/P_in

8. **Phasing and NVH screen.** Planet mesh phasing: with n_p equally spaced planets, the sun–planet meshes are in phase if z_s/n_p is an integer, sequentially phased otherwise (which cancels some mesh harmonics); same for the ring. Output to S21 with the mesh orders relative to carrier speed. *Confidence High.*

9. **Hybrid power-split (THS-type).** Same matrix method with the motor/generator torques as inputs: given engine torque and speed and the vehicle speed, solve MG1 speed/torque from the Willis constraint; electrical path power P_el = T_MG1 ω_MG1; report the mechanical-point speed where P_el = 0, flag recirculation through the electrical branch when P_el < 0, and the node (e.g. 2-mode) analysis. Checked against B8 (ORNL data). Template: the series–parallel non-planetary DHT, with a fixed motor ratio, an engine clutch and a generator speed-up (L10-071 p.17). *Confidence High.*

10. **Mode-change check.** Across a clutch-to-clutch mode change, the machine speed swing is computed from S14.1 at the change point (speeds of the machines before and after the change at the same vehicle speed), and the slip energy of the change goes to S12 (S12.8). The handover ends at t_ip, when the oncoming element carries the full torque at zero slip (end of the inertia phase). *Source: RULINGS round 8 §183. Confidence Medium.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S14_Kgamma` | 1.0 (n_p = 3, one floating member), 1.15 (n_p = 4), 1.25 (n_p ≥ 5) | ISO 6336-1 guidance and open load-sharing papers | strain-gauged planet pins |
| `CAL_S14_ratio_tol` | 1 % | practice | — |
| `CAL_S14_eta_mesh` | 0.985 external (sun–planet, planet–planet), 0.99 internal (basic) | Niemann/Winter guide values (cited); L01-037 Table 7 reproduces at η_0 ≈ 0.97, which the benchmark uses for that case | S18 once built |

Kinematics and statics need no calibration.

## 7 Benchmark case

Primary (exact): B12 — Lenco CS2 tooth counts → all published section ratios within 0.006 (the pack confirms the data exist); B3 — ZF 8HP with the published 4-set layout (tooth counts from the EPA teardown or ZF patents; if only ratios are public, the synthesis search must *find* a tooth-count set that reproduces all eight ratios and reverse within 0.5 %, with the published 5-element, 3-applied engagement table emerging from the enumeration); B4 — 10R80/10L80 ratios reproduced from its 4-set, 6-element layout similarly; B8 — THS 2010 Prius: ORNL tooth counts (sun 30, planets 23, ring 78 — the row does not close at standard centres with equal modules: 30 + 2·23 = 76 ≠ 78; the same counts appear in two ORNL teardowns (L10-001, L10-002); the sheet flags the standard-centre coaxiality FAIL and accepts the set as closing with profile shift, sun–planet Σx ≈ +1.13 with the ring mesh standard; the Camry reduction set 23/18/57 likewise; the pack notes it). 6HP26 (L01-037 Tables 5–7): kinematics, statics and efficiency of every gear reproduced, efficiency by the standing-ratio method at η_0 ≈ 0.97 with the rolling-power cross-check within 0.002. Lepelletier (6-speed): the enumeration of 10 element pairs gives 10 − 3 = 7 admissible pairs. Expected: ratios exact where tooth counts are public; engagement tables matching the published ones.

## 8 Acceptance tests

- Single-star simple set: carrier fixed gives ω_r/ω_s = −z_s/z_r; sun fixed gives ω_r/ω_c = 1 + z_s/z_r; ring fixed gives ω_s/ω_c = 1 + z_r/z_s.
- Torque balance Σ T = 0 and power balance Σ Tω = 0 for every gear of L01-037's 6HP26 Ravigneaux set and of the Simpson example in Part IV ch 13 (lane B names it); a test without its example is INFO.
- Enumeration of the 8HP: 5 elements choose 3 = 10 combinations → 8 forward + 1 reverse + 1 invalid/neutral (or as the published table states).
- Lenco CS2 ratios from tooth counts.
- 6HP26 kinematics, statics and efficiency reproduce L01-037 Tables 5–7 (efficiency by the standing-ratio method at η_0 ≈ 0.97; the rolling-power cross-check agrees within 0.002).
- Lepelletier enumeration: 10 pairs − 3 inadmissible = 7 admissible pairs.
- Shared pinion (fable-3 §266): the 6HP26 / Lepelletier Ravigneaux long pinion's bearing load, summed across both sets, is 7,124 N (fable-4 §277), the ring contact carrying 3,675 N with one separating force 1,338 N; operating point 400 N m at 4,500 rpm, module 2 mm, 0.25 kg, n_p 3, gear 2, long pinion, 62 mm centrifugal radius (BACKLOG 277). The 5,130 N of v0.5.1 is superseded.
- A double-star set gives i_0 = +z_r/z_s and T_s : T_r : T_c = 1 : −i_0 : (i_0 − 1); a single-star set gives i_0 = −z_r/z_s.
- Standing-ratio torque relation: T_r = −i_0 η_0^w T_s and T_c = −(T_s + T_r) with w from the sign of T_s (ω_s − ω_c); η_k equals output/input power.
- Assembly condition rejects a single-star set with (z_s + z_r) not divisible by n_p and a double-star set with (z_r − z_s) not divisible by n_p; a Ravigneaux must satisfy both its path conditions.
- A double-star set's basic efficiency is η_sp η_pp η_pr (0.961 with the §3 defaults), a single-star set's η_sp η_pr (0.975).
- Stepped-planet assembly condition: lane D verifies (z_s z_b + z_r z_a)/(n_p gcd(z_a, z_b)) on a stepped example.
- Power-split set with P_el < 0 is flagged as recirculating.

## 9 Pitfalls and source conflicts

- Sign convention: ring tooth counts are entered positive; i_0 carries the sign (−z_r/z_s single-star, +z_r/z_s double-star). Mixing conventions flips carrier speeds.
- Torque on the planet carrier is the reaction ((i_0 − 1) times the sun torque, i.e. −(1 + z_r/z_s) for a single-star set); a sheet that forgets the sign double-counts carrier bearing loads.
- Planet gear tooth cycles: a planet tooth sees one cycle per *relative* revolution on each flank; rating at carrier or absolute speed is wrong by the ratio.
- Equal spacing with unequal planet counts (e.g. 4 planets, (z_s + z_r) not divisible by 4) is possible with non-uniform spacing, used in production for NVH; the sheet flags it rather than rejecting when the user allows unequal spacing.
- ORNL's THS tooth counts: see benchmark note — do not "correct" data silently; log.

## 10 Build notes

Module `s14_planetary.py`: `Architecture` graph class (JSON-described: sets, couplings, elements, input/output), `kinematics(arch, applied)`, `statics(arch, applied, T_in)`, `enumerate_gears()`, `shift_pattern_check()`, `synthesise(arch, targets, constraints)` (single-star by default; double-star and stepped candidates on a flag; the docstring names the source ID of the stepped-planet assembly condition), `mesh_loads()`, `planet_bearing_loads()`, `power_flow()` (standing-ratio efficiency with the rolling-power cross-check), `phasing()`, `lever_svg()`, `run()`. Predefined architectures (including the series–parallel non-planetary DHT template of step 9): Simpson, Ravigneaux, Lepelletier (6-speed), 8HP (4 sets/5 elements), 10R80 (4 sets/6 elements), THS single-mode, Lenco N-section. Workbook: `Cover`, `Architecture`, `ToothCounts`, `Gears` (ratio and engagement table), `Speeds`, `Torques`, `MeshLoads` (export to S04), `Planets`, `Synthesis`, `Benchmark`, `Calibrations`. The `Benchmark` tab may hold the module's record as values, as an Imports-style record; its comparison cells (deviation, pass/fail) stay live formulas.
