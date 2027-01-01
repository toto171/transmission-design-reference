# S22 · Housing and joints — specification

Version 0.5.0 · 2026-11-08 · Stage 5 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E] · rulings fable-4 applied [E] · rulings round 12 applied [E]

v0.5.0 (BACKLOG 276(c)–(k), 290(a); RULINGS_2026-11-08_round12.md §276, §290; applied by lane E 2026-11-08): (290a) ΔF_Vth in S22.2 is the thermal preload loss, positive for a loss: ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P) (v0.2 to v0.4.5 had the opposite sign); F_M,min is the largest over ambient (ΔF_Vth = 0) and the ΔT cases in which the working load acts; a preload gain is never credited in F_M,min; in the bolt maximum load a gain raises F_S,max by |ΔF_Vth| and a loss is set to zero (L07-014 pp. 783, 791, 805); the approximate form is flagged per L07-082 p. 4. (276c) F_M,zul is an input: the tabulated preload at utilisation ν of R_p0.2 (0.9 default, up to 1.0 for yield-/angle-controlled tightening) and μ_G,min; the closed form is NOT_RUN. (276d) δ_S and δ_P by the L07-081 pdf pp. 13–14 forms, unit mm/N, either overridable; n a required input with no default; §9 n-pitfall corrected. (276e) σ_a on A_d3; σ_ASG only when F_Sm/F_0.2min is given. (276f) M_A at F_M,zul with μ_G,min and μ_K,min, M_A at F_M,max beside it. (276g) `CAL_S22_S_slip` 1.5. (276h) §7(b) NOT_RUN. (276i) `Mass` tab after `Modes` in the §10 tab line. (276j) bore-to-bore beam mode not built. (276k) `CAL_S22_wall_rules`, NADCA INFO. BACKLOG 291 (F_K,req: max of three, or sealing plus opening) is escalated to the human and open: the sheet builds the v0.4.5 form and prints the VDI 2230:2015 form (L07-014 p. 785) as INFO.

v0.4.5 (BACKLOG 276(a)(b); RULINGS_2026-11-07_fable-4.md §276; applied by lane E 2026-11-08): the v0.4.3 clause is corrected. F_K,A is the clamp load against one-sided opening under eccentric loading only (zero for concentric loading, or the prescribed residual clamp); (1 − Φ_n) F_A + F_Z are no longer inside F_K,A and appear once, in S22.2 (VDI 2230 R8: F_M,min = F_K,req + (1 − Φ_n) F_A + F_Z + ΔF_Vth, F_K,req = max(F_K,Q, F_K,P, F_K,A)); round 6 §127(d) is in ERRATA. M_A = F_M [0.16 P + 0.58 d_2 μ_G + (D_Km/2) μ_K] with D_Km = (d_W + d_h)/2 (d_W head-bearing outer diameter, d_h hole diameter), a symbol-table row; the L07-081 worked example is expected within 1 %.

v0.4.4 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change.

v0.4.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §127(d); applied by lane E): the step-4 clamp-load clause is F_K,A = F_K,Q + (1 − Φ_n) F_A + F_Z and F_K,req = max(F_K,Q, F_K,P, F_K,A); F_K,req is no longer its own argument.

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §103, §93; applied by lane E): §103 the α_A bands are 1.0 yield-/angle-controlled (dimensioning), 1.4–1.6 torque wrench with experimentally determined tightening torque, 1.6–2.0 torque wrench with friction class B (estimated), 1.7–2.5 class A, default 2.0 (class B, upper end); the required clamp load has one name, F_K,req (F_K,erf is dropped); ΔF_th = ΔF_Vth, one name; §93 every symbol of the method text has a symbol-table row.

v0.4 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 79a: α_A default 2.0 in §6 as in step 4; the bands as L07-014 prints them.

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 56: thread endurance forms (VDI 2230:2015 designed on, L07-068 reported at its own cycle basis), one mark name CAL_S22_alpha_A, ΔF_Vth in the step-4 text.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): S22.1 projection corrected (× b / L_span), C_bore; S22.2 carries ΔF_Vth; σ_ASV/σ_ASG labels and cycle basis; α_A bands per VDI 2230:2015.

## 1 Purpose

Sets the housing's structural requirements and checks its joints: bearing-bore stiffness and the bore misalignment it contributes under load (for S05), wall-thickness and rib rules for die-cast aluminium and magnesium, the FEA load cases and acceptance criteria the design must pass, bolted joints by VDI 2230 (housing split line, bell-housing, ring-gear bolts, cover bolts), bearing-bore fits with thermal effects (with S23), and a first-mode estimate for S21. The sheet defines what the FE analysis must show; it does not replace it.

## 2 Position in the chain

Inputs from: S06/S07 (bearing loads per gear and overload), S03 (bore positions and centre distances), S19 (temperatures), S24 (alloy properties), S14 (planetary carrier/housing loads), S08 (ring-gear bolt loads), S02 (overload events), user (geometry concept, bolt pattern).
Outputs to: S05 (f_housing), S21 (modes), S23 (bore tolerances and fits), S26 (housing mass estimate), S25 (housing test cases: burst, misuse, thermal cycling), gate G3, book Part II.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| bearing loads | radial/axial per bore per gear; overload events | N | — | S06/S07/S02 |
| geometry | bore diameters, wall thickness t, span between bores, rib pattern, panel sizes | mm | t 4–6 (Al die-cast), 3–4 (Mg) | user |
| alloy | E, ν, ρ, R_p0.2, fatigue strength (die-cast AlSi9Cu3/AlSi10Mg: E 70–75 GPa, R_p 140–180 MPa; Mg AZ91: E 45 GPa) | — | — | S24 |
| bolts | size, class (8.8/10.9), count, pattern, clamped parts, friction coefficients, tightening method | — | M8–M12; μ_G, μ_K 0.08–0.16 | user |
| sealing | flange width, sealant type, required contact pressure | mm, MPa | — | user |
| temperatures | housing/bolt ΔT cases (−40 … +140 °C) | °C | — | S19 |
| ring gear | torque, bolt circle, bolt count (S08) | — | — | S08 |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes k_1, k_2 (global k_bore,1, k_bore,2), P (P_th), ΔT (ΔT_asm).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| k_bore | radial stiffness per bore (estimate or FE target) | N/µm | S06 (support springs), S05 |
| f_housing | bore misalignment under load per mesh | µm | S05 |
| FEA load cases | table of cases with loads, constraints and acceptance criteria | — | design/FE |
| wall/rib rules | thickness, rib spacing, draft, fillet radii check list | — | design |
| bolt results | per joint: F_M, F_K,req, S against slip/opening/yield, embedding, tightening torque | N, –, Nm | gate G3, drawing |
| fits | bore fit class and interference at cold/hot (with S23) | — | S23 |
| mode estimate | first panel/bore modes | Hz | S21 |
| mass estimate | housing mass from geometry (own `Mass` tab) | kg | S26 |

Symbols used in the method text and not listed in the tables above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| b_w, d_bore | width of the bore region, bore diameter | mm | — |
| C_bore | bore geometry factor | – | 2–6 (`CAL_S22_C_bore` 4) |
| F_1, F_2, k_1, k_2 | bore reactions and bore radial stiffnesses of the two bores | N, N/µm | S06 |
| δ_bore,1, δ_bore,2 | bore displacements = F/k_bore in the plane of action | µm | — |
| L_span, b | bore span, face width | mm | S03 |
| t_wall, t_rib | wall and rib thickness | mm | 4–5 (wall at bores) |
| d_bolt | bolt nominal diameter | mm | M8–M12 |
| F_K,req | required clamp load, one name (VDI 2230 F_Kerf) | N | — |
| F_K,Q, F_K,P, F_K,A | clamp load for transverse slip, for sealing, against one-sided opening under eccentric loading (opening clamp only; zero if concentric) | N | — |
| F_Q, F_A | transverse and axial working load per bolt | N | — |
| q_F, μ_T | number of friction interfaces, friction coefficient in the joint interface | –, – | μ_T 0.12 (Al/Al with sealant) |
| p_seal, A_seal, n_bolts | required sealing pressure, sealed area, bolt count | MPa, mm², – | p_seal 1.0 MPa |
| Φ_n, n | load factor Φ_n = n δ_P/(δ_S + δ_P); load-introduction factor n (required input, no default) | – | §7(a) uses 0.3 |
| F_Z, f_Z | embedding loss, embedding amount | N, µm | f_Z 3 µm per interface |
| δ_S, δ_P | bolt and clamped-part resilience (formulas in step 4, either overridable) | mm/N | — |
| F_M,min, F_M,max, F_M,zul | minimum, maximum and permissible assembly preload; F_M,zul an input (tabulated at utilisation ν and μ_G,min) | N | ν 0.9 default, up to 1.0 for yield-/angle-controlled tightening |
| ν | utilisation of R_p0.2 behind F_M,zul | – | 0.9 (L07-014 p. 798) |
| S_slip | ring-gear bolt slip safety | – | `CAL_S22_S_slip` 1.5 |
| A_d3, A_N, E_S, E_P, l_i, l_G, l_M, D_A | thread minor-diameter area, shank area, bolt and clamped-part moduli, section lengths, thread-engagement and nut lengths, outer diameter of the clamped part | mm², MPa, mm | step 4 |
| ΔF_Vth | thermal preload loss, positive for a loss (one name) | N | step 4 |
| α_A | tightening factor | – | default 2.0 |
| α_P, α_S, α_housing, α_steel | thermal expansion coefficients (clamped part, bolt, housing, steel) | 1/K | Al ≈ 23 × 10⁻⁶, steel ≈ 12 × 10⁻⁶ |
| ΔT, l_K | temperature change, clamping length | K, mm | −40 … +140 °C cases |
| R_p0.2, F_0.2min, F_Sm | proof strength, minimum proof load, mean load of the bolt | MPa, N, N | — |
| σ_ASV, σ_ASG | thread endurance amplitude, rolled before / after heat treatment | MPa | `CAL_S22_sigma_AS` |
| N_D | endurance cycle basis | – | 2 × 10⁶ |
| d, P, d_2, D_Km | thread nominal diameter, pitch, pitch diameter, effective head-contact diameter, D_Km = (d_W + d_h)/2 | mm | — |
| d_W, d_h | outer diameter of the head bearing surface, diameter of the clearance hole | mm | — |
| μ_G, μ_K | thread and head friction coefficients (μ_G,min, μ_K,min for M_A and F_M,max; the maxima for F_M,min) | – | 0.08–0.16 |
| M_A | tightening torque | Nm | — |
| T, D_bc, n_b | ring-gear torque, bolt circle diameter, bolt count | Nm, mm, – | S08 |
| Δd_fit | fit change between bore and outer ring | µm | 88 (d = 80 mm, ΔT = 100 K) |

## 5 Method

1. **Bore stiffness and misalignment.** Estimate: the bore region as a ring of width b_w and thickness t in a wall: k_bore ≈ E t b_w /(C_bore d_bore) with C_bore a geometry factor 2–6 (`CALIBRATE`, from FE of typical housings in collection 07/11); target k_bore ≥ 50–200 N/µm so that the housing contributes ≤ 10–20 µm of mesh misalignment at the rating load: f_housing = (F_1/k_1 − F_2/k_2)-type relative displacements of the two bores projected on the face width — the sheet computes the relative bore displacement from the S06 reactions and the k_bore values, in the plane of action, as S05's `f_housing` input, with the FE-derived value replacing the estimate when available. *Source: open housing-deflection studies (collection 07, 11); Niemann. Confidence Medium (estimate), High once FE data exist.*

   (S22.1) f_housing = |δ_bore,1 − δ_bore,2|_plane-of-action · b / L_span, δ = F/k_bore (relative bore displacement over the bore span L_span, projected onto the face width b)

2. **Wall and rib rules (die-cast).** Minimum wall 3.0–3.5 mm (Al HPDC), typical 4–5 mm at bores; uniform thickness ±25 %; ribs t_rib ≈ 0.6–0.8 t_wall, height ≤ 5 t_rib, draft 1–2°, fillets ≥ 2–3 mm (`CAL_S22_wall_rules`: wall FAIL below 3.0 mm, WARN 3.0–3.5 mm, PASS above 3.5 mm; fillet FAIL below 2 mm, WARN 2–3 mm, PASS above 3 mm); bosses for bolts with ≥ 1.5 d_bolt wall; avoid flat unsupported panels > 100 mm (noise, S21). The sheet checks the user's geometry table against the rules and prints the NADCA/Al-association guidance references as INFO (collection 12 for the cost side; casting design guides cited); the held NADCA guide, L07-094, is a looser general floor: typical average die-cast walls 1.0–5.1 mm (pdf p. 6) and a 1.5 mm minimum radius at metal savers (pdf p. 25). *Confidence High (design guides).*

3. **FEA load cases.** The standard set for a passenger-car housing: (a) max torque per gear (bearing loads from S06, bolted to the engine/mounts), (b) overload events (S02: clutch dump 1.8×, curb strike), (c) misuse/burst: 2–2.5 × max torque without fracture (`CALIBRATE` programme rule), (d) mount loads (vehicle inertial loads 3–5 g on the gearbox mass, torque reaction), (e) thermal: −40 °C assembly stress and +140 °C with the steel bearings' differential expansion, (f) bolt preload case for the split-line sealing, (g) modal: free-free and installed, first 10 modes, (h) stiffness: bore deflection under (a) ≤ target. Acceptance: von Mises ≤ R_p0.2/1.2 (static), fatigue safety ≥ 1.5 on the alloy's S-N at (a) with the spectrum (S02), bore ovalisation ≤ 20 µm, flange opening ≤ 0 at sealing pressure. *Confidence High (practice).*

4. **Bolted joints — VDI 2230 (single-bolt method, R0–R13).** Required clamp load F_K,req = max(F_K,Q, F_K,P, F_K,A) (BACKLOG 291, open: the sheet also prints F_K,req = max(F_K,A + F_K,P, F_K,Q), the VDI 2230:2015 form of L07-014 p. 785, as INFO; the two differ only for a joint with both a sealing requirement and eccentric opening), with F_K,Q = F_Q /(q_F μ_T) for transverse slip, F_K,P = p_seal A_seal/n_bolts for sealing, and F_K,A the clamp load against one-sided opening under eccentric loading only (zero for concentric loading, or the prescribed residual clamp), the working-load share (1 − Φ_n) F_A (axial working load F_A, load factor Φ_n) and F_Z entering once, in F_M,min; assembly preload F_M,min = F_K,req + (1 − Φ_n) F_A + F_Z + ΔF_Vth (embedding loss F_Z = f_Z /(δ_S + δ_P) with f_Z from the number and roughness of interfaces, ~3–10 µm; ΔF_Vth is the thermal preload loss, positive for a loss, see below); tightening factor α_A per VDI 2230:2015 Table A8 (L07-014 pp. 799–800): 1.0 yield-/angle-controlled (dimensioning), 1.4–1.6 torque wrench with experimentally determined tightening torque, 1.6–2.0 torque wrench with friction class B (estimated), 1.7–2.5 class A; default 2.0 (class B, upper end; `CAL_S22_alpha_A` — the single name for this mark); F_M,max = α_A F_M,min ≤ F_M,zul; F_M,zul is an input (R12 §276c): the tabulated assembly preload at utilisation ν of R_p0.2 under combined tension and tightening torsion, at the stated μ_G,min (ν = 0.9 default; up to 1.0 for yield- or angle-controlled tightening, L07-014 p. 798; L07-081 pdf p. 4, Tables 1–4; VDI 2230:2015 §5.5.1 and Table A1 cited, not held), and the sheet echoes ν and μ_G beside it; the closed-form equation is NOT_RUN in v1.0. Resiliences (L07-081 pdf pp. 13–14, mm/N, each overridable by an FE or measured value): δ_S = δ_K + δ_1 + δ_3 + δ_GM with δ_K = 0.4 d/(E_S A_N), δ_i = l_i/(E_S A_i) (A_N for the shank, A_d3 for the free thread), δ_GM = l_G/(E_S A_d3) + l_M/(E_S A_N), l_G = 0.5 d, l_M = 0.4 d; δ_P = l_K/(A_ers E_P) with A_ers = (π/4)(d_W² − d_h²) + (π/8) d_W l_K [(x + 1)² − 1], x = ∛(l_K d_W/D_A²), for D_A ≥ d_W + l_K (D_A then taken as d_W + l_K); for a narrower clamped part δ_P is an input (VDI 2230:2015 §5.1.2, cited, not held). Φ_n = n δ_P/(δ_S + δ_P) with n a required input, no default (the §7(a) case uses the example's 0.3). Bolt stress check and the thermal case: Al clamped parts with a steel bolt lose preload cold and gain it hot: ΔF_Vth = (α_S − α_P) ΔT l_K /(δ_S + δ_P), with ΔT the bolt-and-clamped-parts temperature change from assembly (one temperature for both; separate temperatures are v1.1). F_M,min is evaluated at ambient (ΔF_Vth = 0) and at each §3 ΔT case in which the working load acts, and the largest value governs (for Al housing and steel bolts, the cold case); a preload gain (negative ΔF_Vth) is never credited in F_M,min unless the user states that the working load acts only at that temperature. Where the bolt's maximum load F_S,max is computed, a gain enters with its sign (F_S,max rises by |ΔF_Vth| when ΔF_Vth < 0) and a loss (ΔF_Vth > 0) is set to zero (L07-014 pp. 783, 791, 805). The approximate form is the one VDI 2230:2015 restricts (L07-082 p. 4, 'restriction on the use of the approximate additional thermal load'); the sheet says so. fatigue of the bolt from the alternating stress σ_a = Φ_n F_A /(2 A_d3) (on the thread minor-diameter area A_d3, L07-081 pdf p. 15, R9) against the thread's endurance (VDI 2230:2015 forms, cited not held — `CAL_S22_sigma_AS`: σ_ASV = 0.85 (150/d + 45) MPa for threads rolled *before* heat treatment and σ_ASG = (2 − F_Sm/F_0.2min) σ_ASV for threads rolled after, computed only when F_Sm/F_0.2min is given, with σ_ASV the default; both at N_D = 2 × 10⁶; the held L07-068 gives an older form, σ_ASV = 0.75 (180/d + 52) at 10⁷ cycles, which for M12 is 54 % above the VDI 2230:2015 value when both are brought to 2 × 10⁶ — the sheet computes both, designs on the VDI 2230:2015 form and reports the L07-068 value at its own cycle basis); tightening torque M_A = F_M [0.16 P + 0.58 d_2 μ_G + (D_Km/2) μ_K] with D_Km = (d_W + d_h)/2 (VDI 2230), the design torque being M_A at F_M,zul with μ_G,min and μ_K,min (L07-081 pdf p. 14; L07-014 p. 800), and M_A at F_M,max reported beside it. *Source: VDI 2230 as summarised in open sources (collection 07 cited; open bolt-calculation references, e.g. the KISSsoft/MESYS bolt documentation held), Niemann. Confidence High (method), the friction coefficients are calibration.*

   (S22.2) F_M,min = F_K,req + (1 − Φ_n) F_A + F_Z + ΔF_Vth; F_M,max = α_A F_M,min ≤ F_M,zul, ΔF_Vth = (α_S − α_P) ΔT l_K/(δ_S + δ_P) positive for a loss, F_M,min the largest over ambient and the working-load ΔT cases (VDI 2230:2015 R8, L07-014 eq. 42.2 and p. 791; R12 §290a)
   (S22.3) M_A = F_M [0.16 P + 0.58 d_2 μ_G + (D_Km/2) μ_K], D_Km = (d_W + d_h)/2

5. **Ring-gear bolts (S08 case).** Transverse load per bolt from the ring-gear torque at the bolt circle F_Q = 2T/(D_bc n_b); friction-grip design (no shear on bolts) with the required clamp load at μ_T 0.10–0.15 and a safety S_slip (band 1.3–1.5, `CAL_S22_S_slip` default 1.5, upper end); alternatively fitted bolts/dowels or a welded ring gear (practice in modern axles — the sheet notes the alternative).

6. **Bearing-bore fits and thermal.** Outer-ring fit in an Al bore: at 20 °C a light interference (e.g. P6/N6) that becomes clearance at 120 °C because α_Al ≈ 23 × 10⁻⁶ vs steel 12 × 10⁻⁶: Δd = (α_Al − α_st) d ΔT (e.g. d = 80 mm, ΔT = 100 K → 88 µm growth of the bore relative to the ring) — the classic problem solved by steel inserts, fixing lips/retainers, or accepting creep with anti-rotation features; the sheet reports the hot/cold fit and recommends. Hands over to S23 for the tolerance stack. *Confidence High.*

   (S22.4) Δd_fit(T) = (α_housing − α_steel) d (T − 20 °C)

7. **Mode estimate.** Panel modes from the plate estimate (the S21 step-6 form; Leissa, NASA SP-160, cited, not held); the bore-to-bore beam mode is not built in v1.0 (no held page gives its formula or boundary conditions) and comes from FE. Order-of-magnitude for S21; FE replaces.

8. **Mass estimate** (own `Mass` tab). From the wall thickness × area + bosses + ribs (user geometry) × ρ: an early input to S26.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S22_C_bore` | 4 | FE studies | housing FE |
| `CAL_S22_burst_factor` | 2.2 × T_max | programme practice | burst test |
| `CAL_S22_mu_T` | 0.12 (Al/Al with sealant) | VDI 2230 table range | friction test |
| `CAL_S22_mu_G_K` | 0.12 / 0.12 | VDI 2230 class B | tightening test |
| `CAL_S22_alpha_A` | 2.0 (class B, upper end of 1.6–2.0; bands: 1.0 yield-/angle-controlled, 1.4–1.6 experimentally determined torque, 1.6–2.0 class B, 1.7–2.5 class A) | VDI 2230:2015 Table A8 via L07-014 | process capability |
| `CAL_S22_sigma_AS` | σ_ASV = 0.85 (150/d + 45) MPa (threads rolled before heat treatment), σ_ASG = (2 − F_Sm/F_0.2min) σ_ASV (after), N_D = 2 × 10⁶; L07-068 form 0.75 (180/d + 52) MPa at 10⁷ reported at its own cycle basis | VDI 2230:2015 forms (cited, not held); L07-068 | bolt fatigue test |
| `CAL_S22_fZ` | 3 µm per interface (R_z ≤ 16) | VDI 2230 table | — |
| `CAL_S22_p_seal` | 1.0 MPa (liquid sealant) | sealant supplier | — |
| `CAL_S22_S_slip` | 1.5 (ring-gear bolt slip safety; band 1.3–1.5, upper end) | spec band, upper end; no page | ring-gear bolt test |
| `CAL_S22_wall_rules` | wall FAIL < 3.0 mm, WARN 3.0–3.5 mm, PASS > 3.5 mm; fillet FAIL < 2 mm, WARN 2–3 mm, PASS > 3 mm; NADCA L07-094 pdf pp. 6, 25 printed as INFO | spec practice values | casting supplier rules |
| `CAL_S22_alloy` | AlSi9Cu3: R_p 160 MPa, fatigue 60 MPa at 10⁷ | typical data sheet | supplier |

## 7 Benchmark case

(a) VDI 2230 worked example from an open source (held bolt-calculation documentation or thesis in collection 07) reproduced on F_M,min, F_M,max, M_A and the bolt fatigue safety within 2 %; the L07-081 worked example (VDI 2230 R-steps, F_M,min and M_A) is expected within 1 %, with F_M,zul taken from its Table 1 value (56 kN at μ_G 0.14), n = 0.3, and its fatigue check against the printed σ_A = ± 51 N/mm² reported as INFO (the design value stays `CAL_S22_sigma_AS`, 48.9 N/mm² for M12). (b) NOT_RUN in v1.0, kept here: B6 (DQ381/DQ500) or B2 housing plausibility. What would run it: from the B6 or B2 pack, the split-line bolt count and size, the bolt-circle or pattern, the sealed area A_seal, and a per-bolt F_Q and F_A for the 300–400 N m case; no pack holds them today. The check: a 300–400 Nm transverse DCT housing with 12–16 M8/M10 split-line bolts passes the sealing + slip clamp-load requirement with 10.9 bolts at α_A = 2.0 — logged. (c) Thermal fit: d = 80 mm bore, ΔT = 100 K gives Δd = 88 µm (hand check).

## 8 Acceptance tests

- VDI 2230 example within 2 %.
- Φ_n limits: Φ_n → 0 for a very stiff clamped part (all working load goes to the clamp), consistent with the formula.
- Thermal fit hand check exact.
- Rib/wall rule flags fire on a deliberately thin wall.
- Ring-gear bolt friction grip: safety scales with clamp load.

## 9 Pitfalls and source conflicts

- Housing stiffness is often the largest contributor to mesh misalignment in die-cast transverse gearboxes; treating the housing as rigid in S05/S06 is the most common cause of a contact-pattern surprise at the first prototype.
- VDI 2230's load factor Φ_n depends on where the working load is introduced (n factor); a larger n raises Φ_n and lowers the clamp-relief term (1 − Φ_n) F_A, so F_M,min falls, while σ_a = Φ_n F_A/(2 A_d3) rises. n = 1 (load at the bolt head/nut faces) is therefore conservative for bolt fatigue and not for opening or clamp loss; n → 0 is the conservative end for the clamp (L07-081 pdf pp. 14–15; corrects the earlier wording, ERRATA).
- The sign of ΔF_Vth: positive for a loss. The v0.2 form (α_P − α_S) had the opposite sign (ERRATA).
- Aluminium bolt bosses: thread engagement ≥ 2 d for 10.9 bolts in Al (thread stripping governs, not bolt yield); the sheet checks engagement length.
- Magnesium housings need isolation against galvanic corrosion and lose stiffness (E = 45 GPa): the bore misalignment rises by ~55 % at equal geometry.

## 10 Build notes

Module `s22_housing_joints.py`: `bore_stiffness()`, `bore_misalignment()`, `wall_rib_check()`, `fea_load_cases()`, `vdi2230_joint()`, `ring_gear_bolts()`, `thermal_fit()`, `mode_estimate()`, `mass_estimate()`, `run()`. Workbook: `Cover`, `Inputs`, `Bores`, `Rules`, `FEA_Cases`, `Joint_<name>`, `RingGearBolts`, `ThermalFits`, `Modes`, `Mass`, `Benchmark`, `Calibrations`.
