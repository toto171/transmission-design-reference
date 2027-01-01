# S08 · Final drive and differential — specification

Version 0.1.3 · 2026-11-07 · Stage 4/5 · Gate G3 · rulings round 7, round 8 and round 9 applied [E]

v0.1.1 (rulings 2026-11-02 round 7, RULINGS_2026-11-02_round7.md §162; applied by lane E 2026-11-06): (a) step 3 pitch cones with δ_2 as a design input, solved for tangency, checked against L09-032 Table 4.2.1; (b) step 5 β_v, Z_Hyp and the AGMA route flagged, §6 gains CAL_S08_J_fit and CAL_S08_beta_v; (c) S08.1 in the ISO form; (d) step 6 lever arm, washer annulus, δ and CAL_S08_SF_static; (e) S08.4 with preload. §162 does not rule BACKLOG 162(f)–(i); those stay as written (see BACKLOG 187).

v0.1.2 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §188, §187, 'Imported results'; applied by lane E 2026-11-07): (a) T_c per clutch pack, T_lock = T_pre + Σ_k T_c,k = T_pre + 2T_c for two packs [preload combination open, BACKLOG 188]; TBR = (T_case + T_lock)/(T_case − T_lock), the (T_case/2 ± T_lock) form of v0.1.1 (e) withdrawn; (b) S08.1a/S08.1b, presize inverted on the virtual pair, CAL_S08_presize_factors; (c) CAL_S08_backlash 0.10 mm (L07-097), CAL_S08_diff_spectrum and CAL_S08_KHbe stay CALIBRATE with a 'no held source' basis; (d) optional inputs t_B1, t_B2; (e) 'published example within 2 %' NOT_RUN until a held example exists; (f) the §10 tab line gains `Imports` after `Settings`; (g) 'L09-032 p. 10' becomes p. 9.

v0.1.3 (rulings 2026-11-07 round 9: RULINGS_2026-11-07_fable.md §188(d), §204, §209(c)(d); RULINGS_2026-11-07_round9.md §196, §198 and 'What the later rulings change in round 8'; applied by lane E 2026-11-07): (a) §3 gains `preload_arrangement` ∈ {between_gears (default), grounded}; T_lock is T_pre + Σ_k T_c,k for between_gears and max(T_pre, Σ_k T_c,k) for grounded, and the sheet reports both; the tag '[preload combination open, BACKLOG 188]', the 'no test separates' line and the 'provisional' flag go; (b) §196: b ≈ 0.33 R_m (L09-016 p. 55), α_n 20°/20° (L09-016 p. 56), the '180–220 mm' sentence out of step 2, d_e2,max 'no held source', E/d_e2 reported in step 3, the hypoid-oil flag in step 5, a §9 line on 'traction'/'thrust'; (c) §198: helical TBR is a measured or supplier input (NOT_RUN without one), ramp angle 30–80°, open-differential figures carried as INFO; (d) §2 states the v1.0 method for transfer cases and portal hubs (Fable 204); (e) §7 and §8 give the G31.75 tolerance (2 % on a and β_m2); (f) step 6 r_pin wording.

## 1 Purpose

Sizes and checks the final-drive stage and the differential: hypoid or spiral-bevel pair (longitudinal) or helical final drive (transverse), the bevel-gear differential (pin, side gears, pinion gears, case), limited-slip or locking devices, and the assembly settings (pinion mounting distance, backlash, preload). Produces the final-drive geometry S07 and S23 need and the ratio S01 assumed.

## 2 Position in the chain

Transfer cases and portal hubs (v1.0 method, spec owner 2026-11-07, Fable 204): assembly by parts. The range set is S14's simple planetary with its own case, the hub pair is an S03/S04 pair, and the clutch is this sheet; a dedicated range-set or hub-pair step is a v1.1 candidate.

Inputs from: S01 (i_fd, axle torque, wheel loads), S02 (spectrum at the axle, differential-action spectrum), S03 (helical final-drive pair when transverse — reuse S03/S04 for that case), S24 (materials), S20 (hypoid oil), user (packaging: offset, ring-gear diameter limit).
Outputs to: S04 (helical final drive rated there), S07 (pinion and differential bearing loads), S21 (hypoid mesh orders), S22 (carrier/housing loads), S23 (shim and backlash stacks), S26 (axle mass/cost), gate G3.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| i_fd | final-drive ratio | – | 2.7–4.5 | S01 |
| T_p | pinion torque (input to the final drive) per bin; T_p,max | Nm | — | S02 |
| T_axle,max | maximum axle torque incl. 1st-gear multiplication and traction limit | Nm | min(T_e i_1 i_fd η, μ W_axle r_dyn) | S01 |
| E | hypoid offset | mm | 20–45 (passenger); 0 for spiral bevel | user |
| d_e2,max | ring-gear outer diameter limit | mm | no held source; the limit is a user input | user |
| z_1, z_2 | tooth counts | – | pinion 7–13, ring 35–47 | chosen |
| β_m1 | pinion mean spiral angle | ° | 45–50 (hypoid) | chosen |
| δ_2 | ring-gear pitch angle, design input; start value tan δ_2 = u = z_2/z_1 (the zero-offset value) | ° | from u | chosen |
| Σ, α_n | shaft angle (90°), pressure angle (drive/coast) | ° | 20°/20° (L09-016 p. 56: "suitable standard pressure angles are 20°"); included angle 36–40° (same page). Held hypoid set: 17.393° "traction", 22.318° "thrust" (L09-032 Table 4.2.1, p. 54; sum 39.711°) | user |
| b | face width (ring gear, b_2) | mm | ≈ 0.33 R_m (L09-016 p. 55: "The optimal face width for bevel and hypoid gearsets is 33% of the mean cone distance") = 0.283 R_e, with R_e = R_m + b/2 | chosen |
| differential | type (open, clutch LSD, helical/Torsen, locker, eLSD), number of pinion gears (2 or 4), pin diameter | — | — | user |
| T_pre, θ_drive, θ_coast, n_f | LSD preload torque (total across the differential), ramp angles (drive/coast), clutch face pairs per pack | Nm, °, – | 30–80 Nm; 30–80° (L09-034 pdf p. 13 §F: "Typical angles ranging from 80° (virtually no locking) to 30° (heavy locking)"; motorsport units) | user |
| preload_arrangement | how the preload spring is seated: between_gears (spring between the side gears, the common Belleville/coil pack; default) or grounded (spring grounded to the case or the cross with a preload stop) | – | between_gears, grounded | user |
| t_B1, t_B2 | pinion and ring-gear mounting distances (optional; L09-032 Table 1.2.3 names them and gives no formula) | mm | — | user |
| spectrum_diff | differential-action spectrum: wheel speed difference vs time (cornering, split-μ) | rpm, s | from S02 or default | S02 `CALIBRATE` |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes E (global a_hyp).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| geometry | hypoid pair basic geometry (d_e1, d_e2, R_e, b, β_m1/β_m2, cone angles δ_1/δ_2, mean cone distances R_m1/R_m2, mounting distances) | mm, ° | S07, S23, drawing |
| S_H, S_F | bevel/hypoid pitting and bending safety at the spectrum (ISO 10300 form; AGMA 2003 route NOT_RUN, step 5) | – | gate G3 |
| F_t, F_r, F_a | pinion and ring-gear mesh forces (hypoid formulas, drive and coast) | N | S07, S22 |
| diff stresses | pin bending/shear, pinion-gear and side-gear tooth stress, thrust washer pressure, case bolt loads | MPa | gate G3 |
| TBR, T_lock | torque-bias ratio and locking torque of the LSD (drive/coast), for both preload arrangements: the one selected by `preload_arrangement` and the other beside it | –, Nm | S01 traction, calibration |
| settings | apex positions (the module's computed reference); mounting distance t_B1, t_B2 echoed from the input, NOT_RUN with that reason when not entered; backlash, bearing preload targets, shim classes | mm | S23 |
| i_actual | z_2/z_1 | – | S01 |

## 5 Method

1. **Tooth counts and ratio.** z_1 ≥ 7 (hypoid, with the pinion diameter enlarged by the offset), z_2 = round(i_fd z_1), check gcd = 1 and ratio error ≤ 1 %. *Source: Gleason and Klingenberg technical papers (collection 09); AGMA 2005/ISO 23509 geometry as summarised openly. Confidence High.*

2. **Preliminary ring-gear diameter.** From the Gleason pitting-based sizing: d_e2 ≈ K_d · (T_p i_fd)^{1/3} … the sheet uses the ISO contact-stress form (S04.2: Z_E, Z_H, Z_ε, Z_β on the virtual cylindrical gear of step 5) inverted for d_e2 at a target σ_HP with K ≈ 1.6 (as S03.1). The AGMA bevel geometry factor I enters only on the AGMA route (below, NOT_RUN without the held chart), with `CAL_S08_ZI_fit` = 0.12 (mid of the 0.1–0.15 range quoted for hypoids; `CALIBRATE` as a chart fit). Compare with the packaging limit. *Confidence Medium-high.*

   (S08.1) σ_H = Z_E Z_H Z_ε Z_β √[F_t,v (u_v + 1)/(d_v1 b_v u_v)] · √(K_A K_v K_Hβ K_Hα) (S04.2 on the virtual gear), solved for d_e2 at σ_H = σ_HP (T_2 = ring-gear torque, ψ = b/d_e2)

   Inversion (spec owner 2026-11-07, round 8 §187(c); symbol corrected by the reasoning agent): S08.1 is S03.1's stress on the virtual pair, inverted the same way with d_1 → d_v1, u → u_v, T_1 → T_v1.

   (S08.1a) d_v1,min = [2 T_v1 K (u_v + 1)(Z_E Z_H Z_ε Z_β)²/(ψ_d u_v σ_HP²)]^(1/3); T_v1 = T_1 d_v1/d_m1 = T_1/cos δ_1, in N·mm; ψ_d = b/d_v1; u_v = d_v2/d_v1

   (S08.1b) d_e2,min = [2 T_2 K (u_v + 1)(Z_E Z_H Z_ε Z_β)² cos δ_2 (cos β_m1/cos β_m2) /(ψ (1 − ψ sin δ_2)² σ_HP²)]^(1/3), T_2 in N·mm, ψ = b_2/d_e2. This is what presize uses. Back from d_v1 to d_e2: d_m2 = d_e2 (1 − ψ sin δ_2); d_v2 = d_m2/cos δ_2; d_v1 = d_v2/u_v.

   Zero offset (tan δ_2 = u): u_v = u² and β_m2 = β_m1, so d_e2,min = [2 T_2 K Z²/(ψ (1 − ψ sin δ_2)² cos δ_2 σ_HP²)]^(1/3); the classic √(u² + 1)/u bevel term is the hand check.

   Loop (E > 0): u_v, δ_1 and β_m2 are geometry outputs and u_v is far from u². Start from u_v = u², β_m2 = β_m1, δ_2 the §3 input; solve hypoid_geometry() at b_2 = ψ d_e2; update u_v and β_m2; repeat until d_e2 moves less than 0.1 mm. Factors at their preliminary values, `CAL_S08_presize_factors` (§6). b_v = b_2 is the sheet's reading (ISO 10300-1 cited, not held, C09-002), flagged with `CAL_S08_beta_v`. Source: L09-032 p. 9 (d_v = d_m/cos δ); F_n = F_mt1/(cos α_n cos β_m1) as the virtual gear's force (eq. 1.3, p. 21).

   (S08.1-AGMA, AGMA route only) d_e2 ≈ [2000 T_2 K (Z_E/σ_HP)² /(ψ Z_I)]^{1/3}, Z_I = `CAL_S08_ZI_fit`

3. **Hypoid basic geometry (ISO 23509 / Gleason method).** With E, Σ = 90°, z_1, z_2, d_e2, b and β_m1: the ring-gear pitch angle δ_2 is a design input (§3; start value tan δ_2 = u); the two pitch cones are solved for tangency at the mean point, giving the outputs δ_1, β_m2 (= β_m1 − pitch-plane offset angle), R_m1 and R_m2, and the result is checked against L09-032 Table 4.2.1 (FZG G31.75 hypoid set). Report E/d_e2 as INFO beside L09-016 p. 56's optimum 10–15 % and its 'low efficiency' above 20 % (the held G31.75 set is 18.9 %: d_e2 168.4 mm from R_e2 94.381 mm, δ_2 63.155°). Further: pinion pitch diameter enlarged by the offset (d_1 ≈ d_2 z_1/z_2 × (cos β_m2/cos β_m1)), limit pressure angle; addenda per the Gleason "duplex" or standard depth proportions; mounting distances. ISO 23509 Method 1 (face-milled, Gleason) is cited, not held (C-row): its fourth condition (cutter radius) is not available, which is why δ_2 is an input. Where a formula is not held the sheet uses the Gleason "basic geometry" equations from collection 09 and marks the step. *Confidence Medium-high.*

4. **Mesh forces (hypoid).** Pinion: F_t1 = 2000 T_1 /d_m1; axial F_a1 = F_t1 [tan α_n sin δ_1 ∓ sin β_m1 cos δ_1]/cos β_m1, radial F_r1 = F_t1 [tan α_n cos δ_1 ± sin β_m1 sin δ_1]/cos β_m1, with signs by hand of spiral and direction of rotation (drive vs coast flip them); gear forces by equilibrium with the offset. The standard design rule: choose the pinion hand so that the drive-side axial force pushes the pinion *out of mesh* (toward its locating bearing) — the sheet checks this. *Source: Gleason/AGMA formulas as reproduced in open texts and NASA spiral-bevel reports. Confidence High.*

   (S08.2) F_a1 = (F_t1/cos β_m1)(tan α_n sin δ_1 ∓ sin β_m1 cos δ_1); F_r1 = (F_t1/cos β_m1)(tan α_n cos δ_1 ± sin β_m1 sin δ_1)

5. **Rating (AGMA 2003-C10 / ISO 10300 form).** σ_H = Z_E √[2000 T_1 K_A K_v K_Hβ /(b d_m1² ) × Z_I-type geometry factor terms] and σ_F = (2000 T_1/(b d_m1 m_mn)) Y_J-type factor × K_A K_v K_Fβ in the AGMA form, with geometry factors I and J from the Gleason/AGMA charts (digitised fits — `CALIBRATE`) or computed by the ISO 10300 virtual-cylindrical-gear method (implemented: virtual gears per ISO 10300-1, then S04's factors on the virtual pair with the bevel-specific K_Hβ (bearing-mounting factor K_Hβ-be 1.1–1.5 for overhung pinions: value unverified; AGMA 2003 and ISO 10300-1 cited, not held, C09-001, C09-002; Low). Of the virtual-gear definitions only d_v = d_m/cos δ is held (L09-032 p. 9); the virtual helix angle β_v = (β_m1 + β_m2)/2 stays flagged as `CAL_S08_beta_v` ("builder's recollection of ISO 10300-1", unverified). The hypoid lengthwise-sliding factor Z_Hyp is not held and is carried by `CAL_S08_hypoid_derate`. The AGMA I/J route (`CAL_S08_ZI_fit`, `CAL_S08_J_fit`) has no held chart and is reported NOT_RUN.) Allowables: ISO 6336-5 values reduced for hypoid sliding (practice: σ_H,lim × 0.85–0.9 — `CALIBRATE`). Oil flag: E > 0.05 d_e2 gives 'hypoid oil with additives required' (L09-016 p. 56: "The possible disadvantages of hypoid offsets, above 5% of the ring gear diameter, are the required use of hypoid oils with additives and the potential for scoring during the break-in period"; 'ring gear diameter' read as d_e2), the class from S20 step 5; for 0 < E ≤ 0.05 d_e2 the flag reads INFO, because L09-013 p. 71 has no threshold ("The correct high-pressure hypoid oil is mandatory for hypoid gears"). Spectrum via Miner as in S04 (reuse the S04 engine on the virtual pair). *Source: ISO 10300 as summarised in open papers and the KISSsoft manual; AGMA 2003 via Gleason papers; NASA spiral-bevel test data. Confidence Medium-high.*

6. **Differential (bevel, open).** Load split: each side gear carries T_axle/2 when the differential does not slip (open) — the pinion gears carry the side-gear force on both flanks and are nearly static (they rotate only with speed difference). Pin: shear τ = (F_pin/2)/(π d_pin²/4) and bending at the case bore, the lever arm being half the free pin span between the case bores (input); F_pin = T_case /(n_pin r_pin) with n_pin pinion gears (2 or 4) and r_pin the radius of the pinion–side-gear mesh point from the axle axis (about the side-gear mean radius); thrust washer pressure from the axial separating forces F_a = F_t tan α cos δ (the side-gear thrust, δ = the pinion-gear pitch angle) over the washer annulus of outer and inner diameters D_o, D_i (inputs); tooth rating of the straight-bevel pinion/side gears for *static* strength at T_axle,max (S_F,static ≥ 1.2 = `CAL_S08_SF_static`, practice, against yield of the case-hardened tooth, Y_NT = 2.5) and for *fatigue* over the differential-action spectrum (cycles at speed difference). Case: bolt joint to the ring gear by S22 (VDI 2230), case wall stress at the pin bore. *Source: Naunheimer §6 final drives; open differential papers and patents (collection 09). Confidence Medium-high.*

   (S08.3) F_pin = T_case /(n_pin r_pin); τ_pin = 2 F_pin /(π d_pin²)

7. **Limited-slip devices.** Clutch-type: one clutch pack per side gear. The pin pushes on ramps of angle θ, axial force F_ax = T_case /(2 r_ramp tan θ) per side (L09-034 eq. 27); clutch torque per pack T_c = n_f μ F_ax r_m (S12 equations), n_f the clutch face pairs of that pack, r_m = (2/3)(R_o³ − r_i³)/(R_o² − r_i²) for uniform pressure (L09-034 eq. 28). Locking torque, the total across the differential, by `preload_arrangement` (spec owner, Fable 188(d)): between_gears (default), T_lock = T_pre + Σ_k T_c,k = T_pre + 2T_c for a symmetric two-pack unit, because the free body of a side gear carries the spring force and the ramp force in the same direction (the spec owner's free-body argument; no held source prints the sum; Eq. 28 of L09-034 covers Σ_k only; confidence Medium-high); grounded, T_lock = max(T_pre, Σ_k T_c,k), because the ramp force must first exceed the preload before the clamp rises (L09-034 Fig. 14c, L09-095 Fig. 3.17b). The sheet reports both. Ramp torque T_ramp = 2T_c for both. Bias ratio TBR (usual definition, T_high/T_low) as S08.4, drive and coast with their ramp angles; helical (Torsen-type): TBR is a measured or supplier input and the step is NOT_RUN without one (no relation is held: L09-095 pp. 40–41 describes the mechanism in words, L09-034 pdf p. 14 refers to its references, C09-003 is paywalled; C09-003 stays the sourcing item); Locker: full lock, torque limited by the dog/clutch; eLSD: clutch capacity from the actuator force (S12). Report the traction gain on split-μ: F_total = μ_low W (1 + TBR). *Source: L09-034, L09-095; Naunheimer; AWD coupling guide. Confidence Medium-high.*

   (S08.4) T_c = n_f μ r_m T_case /(2 r_ramp tan θ) per pack; T_lock = T_pre + Σ_k T_c,k = T_pre + 2T_c (between_gears) or T_lock = max(T_pre, Σ_k T_c,k) (grounded); TBR(T_case) = (T_case + T_lock)/(T_case − T_lock) for T_lock < T_case; T_lock ≥ T_case is the spool range (TBR → ∞), reported at the pack's test torque. At T_pre = 0, T_lock = 2T_c and TBR = (1 + 2T_c/T_case)/(1 − 2T_c/T_case), for both arrangements. Sources: L09-034 eqs. 27–38 (pdf pp. 11–12), L09-095 eqs. 3.5, 3.6, 3.10; the between_gears sum rests on the free-body argument above, the grounded maximum on L09-034 Fig. 14c and L09-095 Fig. 3.17b. T_pre is the total torque across the differential and counts in full. A_washer_pin stays an area input.

8. **Assembly settings.** Pinion mounting distance from the geometry (reference) ± the stack (S23); backlash default 0.10 mm (0.004 in), band 0.076–0.127 mm, AAM truck and SUV axles (L07-097 items 3 and 7; `CAL_S08_backlash`); pinion-bearing preload and carrier-bearing preload (rolling torque targets from S07); shim classes. The contact-pattern check (toe/heel, flank/root) is the field verification; the sheet prints the nominal pattern position expected from the mounting distance sensitivity (V–H check as in Gleason practice). *Confidence High (practice).*

9. **Transverse final drives** (helical pair on a FWD gearbox): geometry and rating by S03/S04; the sheet handles only the differential and the settings in that case.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S08_ZI_fit`, `CAL_S08_J_fit` | AGMA chart fits | digitised from open Gleason/AGMA papers | compare with Gleason/KISSsoft on a known pair |
| `CAL_S08_J_fit` | none held; AGMA route NOT_RUN | AGMA bending geometry factor J chart fit; no held chart | digitise a held chart or compare with Gleason/KISSsoft |
| `CAL_S08_beta_v` | (β_m1 + β_m2)/2 | builder's recollection of ISO 10300-1, unverified | a held ISO 10300-1 text |
| `CAL_S08_SF_static` | 1.2 | practice (static differential tooth check) | — |
| `CAL_S08_hypoid_derate` | 0.88 on σ_H,lim (also carries Z_Hyp) | practice for lengthwise sliding | axle pitting rig test |
| `CAL_S08_KHbe` | 1.25 (overhung pinion, one member straddle) | value unverified; AGMA 2003 and ISO 10300-1 cited, not held (C09-001, C09-002); confidence Low | a held AGMA 2003 or ISO 10300-1 text |
| `CAL_S08_diff_spectrum` | 5 % of life at Δn = 30 rpm, split-μ events 100 per life at T_axle,max | no held source; placeholder (searched without result: L09-017, L09-032, L09-104) | fleet data |
| `CAL_S08_mu_LSD` | 0.10 (paper in GL-5 with LSD additive) | friction literature | clutch pack rig |
| `CAL_S08_backlash` | 0.10 mm, band 0.076–0.127 mm | L07-097 item 3 ('0.003 to 0.005 on a new ring and pinion for any AAM application') and item 7 ('set backlash to 0.004'), p. 1; unit inches read from context; AAM truck and SUV axles | — |
| `CAL_S08_presize_factors` | Z_H and Z_β = 1/√cos β_v by the S03 functions at α_n (drive) and β_v at the current iterate; Z_ε at CAL_S03_eps_prelim (1.5, 1.0); Z_E as S03 | S03.1's preliminary values | the S04 factors at the step-5 rating |

## 7 Benchmark case

B1 rear axle (Camaro SS: ring-gear size, ratio and tooth counts from the GM service documentation if the pack holds them) and B6's transverse final drive ratio. Checks: ratio from tooth counts exact; with the axle torque from the S01 B1 application, S_H at the spectrum in 1.0–1.6 with the derated MQ allowable (log the result); hypoid force directions consistent with the production pinion-bearing arrangement (locating bearing position); LSD: with the pack's published TBR or clutch description, the sheet's TBR within 20 %. Hypoid geometry: the FZG G31.75 set of L09-032 Table 4.2.1 (pitch cones solved with δ_2 as input; δ_1, β_m2, R_m1, R_m2 against the table; tolerance 2 % on a and β_m2, since the printed set is approximate: it misses exact tangency by 1.08 % on a and 1.5 % on β_m2, which pass; spec owner, Fable 209(c)). Published ISO 10300/AGMA example within 2 %: NOT_RUN until a held example exists. The B1 ring-size, tooth-count, LSD and TBR checks are NOT_RUN on the same footing (pack B1 holds none of it). The held checks that run are G31.75 (Table 4.2.1, p. 54) and L09-034's TB pair.

## 8 Acceptance tests

- Pitch-cone tangency: with δ_2 given, δ_1, β_m2, R_m1, R_m2 reproduce L09-032 Table 4.2.1 (G31.75 tolerance 2 % on a and β_m2, §7).
- Zero-offset start: tan δ_2 = u gives δ_1 = 90° − δ_2 and β_m2 = β_m1.
- TBR(T_case) = (T_case + T_lock)/(T_case − T_lock); T_lock = T_pre at zero ramp torque; T_lock = 2T_c at zero preload (both hold for both arrangements); (TBR − 1)/(TBR + 1) gives 42 % at TBR 2.45 and 73 % at 6.34 (L09-034 eqs. 34–38). L09-034 Fig. 14 case (C_m 2800 Nm, P 300 Nm, ramp 42 %): grounded gives T_lock 1176 Nm, TBR 2.45, the printed point; between_gears gives 1476 Nm, TBR 3.23, the spec owner's form, for which no printed point exists.
- S08.1b reproduces the forward S08.1 stress on the solved geometry to 1e−6; the zero-offset form of S08.1b as hand check.
- Spiral-bevel (E = 0) special case: forces reduce to the textbook spiral-bevel formulas.
- Force equilibrium between pinion and gear including the offset moment.
- Open differential: side-gear torques equal; pin force consistent with T_case.
- TBR = 1 at zero clutch torque and zero preload; TBR → ∞ as 2T_c → T_case.
- Published ISO 10300/AGMA example within 2 %: NOT_RUN until a held example exists (a NOT_RUN skip with its reason counts as passing for 'Built means').

## 9 Pitfalls and source conflicts

- Hypoid "pinion torque" vs "ring-gear torque": rating formulas in AGMA are written for the pinion; the differential works on the case torque = ring-gear torque. Keep both named.
- Axial force sign depends on hand and rotation: the sheet requires both and prints a sketch-style statement ("drive: pinion pushed toward the head/heel"). A wrong sign puts the thrust on the wrong bearing — a classic field failure.
- Differential pinion gears are statically loaded most of the time; rating them by fatigue at the full cycle count of the ring gear overstates the problem by orders of magnitude; rating only statically misses split-μ fatigue. The sheet does both, with the differential-action spectrum.
- L09-034 uses ΔC in two senses: eq. 20 (pdf p. 9) has C_1,2 = C_m/2 ∓ ΔC, so ΔC is half the wheel difference (per pack); eqs. 28–38 and 'ΔC = |C_1 − C_2|' (pdf p. 13) use the full difference. S08's T_lock is the full (total) one.
- ISO 10300 and AGMA 2003 differ in their geometry factors and K_v treatment; results differ by 10–20 % on the same pair. The sheet reports both where the chart fits exist, and flags the difference.
- Pressure-angle words: L09-032 Table 4.2.1 labels its two angles 'traction' and 'thrust' (subscripts nZ, nS, read as Zug/Schub, drive/coast). L09-032 defines drive and coast flanks (Table 1.2.4; α_nD, α_nC on p. 21) and never defines 'traction' or 'thrust'. The sheet prints the two words as the source does and states no general rule on which flank has the larger angle; α_nD and α_nC are inputs and no §8 test uses them. The defining text would be ISO 23509, cited, not held.
- Helical (Torsen-type) units: L09-095 runs TBR 3.0 and 4.0 as model inputs (pp. 60, 65), not measurements (INFO).
- Open differential: S08 stays ideal (T/2 split, TBR = 1: L09-095 eq. 3.21, p. 31). Real friction is carried beside it as INFO, in this section and on the Differential tab, and is not used in the split: L09-095 p. 31 gives TBR 'around 1.1–1.2'; L09-036 Table 6.1 (p. 64) gives T2 − T1 at 18.20 % (Test 0) to 16.96 % (Test 1) of input torque, which with TBR = (1 + L)/(1 − L) is 1.445 and 1.408 (p. 62 prints 1,406 for the second). The thesis calls these "probably … the worst case scenario", static or quasi-static (p. 65).
- Ramp angle: the same L09-034 paragraph's '75° on power, 60° off power never overcome the preload' belongs to its Fig. 16a case and is not a limit.

## 10 Build notes

Module `s08_final_drive_differential.py`: `hypoid_geometry()`, `hypoid_forces()`, `virtual_cylindrical()` (→ S04 engine), `rate_hypoid()`, `differential_open()`, `lsd_clutch()` (returns T_c per pack and T_ramp = 2T_c), `lsd_helical()`, `settings()`, `run()`. Chart fits in `agma_bevel_fits.py` with digitisation source and residuals. Workbook: `Cover`, `Inputs`, `Geometry`, `Forces`, `Rating`, `Differential`, `LSD`, `Settings`, `Imports`, `Benchmark`, `Calibrations`. The tab list is compared as a set, not in order (test_tab_list_matches_spec; Fable 218). `Imports` (SPEC_CONVENTIONS 'Built means'; RULINGS round 8, 'Imported results'): the S04-engine values written as plain numbers (Rating: S_H1, S_H2, S_F1, S_F2, σ_H1, σ_F1, σ_F2, K_v; the differential tooth checks), with columns value name, value, unit, source sheet, source version, run id, date, called by; the Rating and Differential cells link to the Imports cells. The virtual-pair rows of Rating (d_v, z_v, T_v1, n_v1) stay live formulas. Run id = `<source sheet>-<h8>`, defined in RULINGS round 8, 'Imported results' (c). Presize (`run()`) takes d_e2 from S08.1b; `test_presize_iso_form` runs.
