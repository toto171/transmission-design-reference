# S10 · Dog clutches and sequential shift — specification

Version 0.3.1 · 2026-11-07 · Stage 6 · Gate G3 (racing and drag programmes; also motorcycle-type and EV dog engagement) · rulings round 7, round 8, round 9 and round 10 and fable-3 applied [E]

v0.3.1 (BACKLOG 268, 263; RULINGS_2026-11-07_fable-3.md §268, §263; applied by lane E 2026-11-07): (a) §268 the L08-060 row compares the measured phase durations with a 15 % tolerance (`CAL_S10_phase_tol`, spec owner); it is a pass/fail row, not INFO. (b) §268 the seamless peak (step 7, engine torque kept on) is gated: T_e + T_peak ≤ `CAL_S10_overload_factor` × T_rating, default 2.0. On the B13 inputs 1,544 N m against 1,220 N m is a FAIL, and that is a design finding, reported as such: an engine-on seamless shift exceeds the dog's overload rating on the B13 inputs, and the engine-torque share is the lever. (c) §263 the phase-2 and phase-4 ring-travel distances are as built (phase 2 over x_neutral = stroke/2 from rest; phase 4 over x_face + x_end with x_face = stroke/2; both inputs), under the marks `CAL_S10_x_neutral` and `CAL_S10_x_face`, basis practice. The disengagement travel out of the engaged dogs is not separated.

v0.3.0 (BACKLOG 202 remainder, 220, 225(a), 234, 235, 237, 244; RULINGS_2026-11-07_fable-2.md §220, §225(a), §234, §235, §237, §244; RULINGS_2026-11-07_round10.md §202; applied by lane E 2026-11-07): (a) §220 the step-9 input is Δω_sync, the speed difference between the motor-driven shaft and the target on the dog's shaft (replaces Δω_m); the power bound is t_sync ≥ ½ J Δω_sync²/(η_m P_batt,max) with η_m from S17 (default 0.9); (b) §225(a) the marks are CAL_S10_<quantity> as the builder named them; (c) §234 and §235 as built, no spec change (no L08-003 lower check; γ_b, η_cam and the timing marks as built); (d) §237 step 7 carries the engine torque kept on through a seamless shift, T_dog = T_e + T_peak sin ω_n t on lane B's undamped single-mass reading (labelled so), E = ∫ T_dog Δω dt with T_dog carrying the engine share, so the peak on the §7 case is 1,544 Nm, not 944; (e) §244 the step-6 ramp as built; the §7 Xtrac row tests the barrel geometry → shift-time chain and the L08-060 row tests the measured phase durations; F_f,req and w_mating as built; (f) round 10 §202 step 9 is the five-phase sequence, with x_end (new input, no default) and `CAL_S10_ramp_EV` (no default) in §3/§6, t_shift reported only when every term is present, φ_res defined in §3 with the eq. 17 engagement rule in step 9 and the alignment test against φ_res* NOT_RUN (SAE 2019-01-1303 not held; lane C adds a C-row); no ramp rate is ruled. BACKLOG 202 is closed.

v0.2 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): new motor-synchronised case (step 9): residual Δω and phase as inputs, motor torque and battery power bound the synchronising time, torque ramp in place of the torque cut, J_free the rotor's; §7 gains the Piracha no-clonk window +5 to −20 rpm (L02-010 Fig. 32, pp. 23–24). The forms of the bounds are given in v0.2.1 (c).

v0.2.1 (BACKLOG 208(b), 193, 202, 209; RULINGS_2026-11-02_round7.md §164, §165; RULINGS_2026-11-07_fable.md §193, §209; RULINGS_2026-11-07_round9.md 'Symbols in the spec owner's text that the specs do not have'; applied by lane E 2026-11-07): (a) round 7 carried into the body: t_window = Φ/Δω_dog with Φ = (g_d − w_mating)/r_d (L08-001 p. 20 eq. 2), w_lead removed; P_strike = 2 w_d/(w_d + g_d); the capture condition t_window ≥ h_lead/v_ax; Δω, J, k on the dog's shaft (L08-001 eq. 1, L08-003 eq. 1); k = CAL_S10_k_path reduced by (i_k i_fd)²; S10.3 as the incline with friction; held IDs for 'collection 08'; typicals and step-5/6 timings CALIBRATE, basis 'practice'; step 7 E = ∫ T_dog Δω dt with the S10.2 impact as the bound; §7 runnable cases the Xtrac 40° barrel-per-shift and L08-060, T_peak reproduction NOT_RUN. (b) §209(a): no t_window band; the design check is the actuator requirement v_ax,req ≤ 500 mm/s on the ruled form, and t_window is reported on the dog's shaft (B13: 2.80 ms with dogs at input speed, 4.00 ms on the output side of the 3–4 pair). (c) §193 step-9 bounds: t_sync ≥ J_dog Δω_m/T_m,max (torque) and t_sync ≥ ½ J_dog Δω_m²/P_bat (power), the larger governs; J_dog is J_free on the dog's shaft, Δω_m the speed change the motor makes (a new step-9 input) and T_m,max on the same shaft. (d) §209(b): Piracha's −20…+5 rpm is a pre-impact rig reading, not Δω_res at engagement; INFO reference only, not a check; the design limit is the engagement condition of §164(b). (BACKLOG 202: the torque-ramp timing and the use of φ_res were ruled in v0.3.0.)

## 1 Purpose

Designs the dog (face or ring) engagement of a sequential racing gearbox or an EV two-speed: dog count and geometry, engagement window versus speed difference, back angle for retention, impact energy and face stress at engagement, the barrel-cam track and shift time, and the engine torque-cut/ignition-cut timing that makes a clutchless shift possible. Also sizes the pneumatic/electro-hydraulic shift actuator.

## 2 Position in the chain

Inputs from: S01 (ratios, engine map, shift speeds), S02 (shift counts; racing duty from lap simulation if supplied), S03 (gear inertias), S09 (reflected inertia method), S11 (racing clutch, for launches), S24 (dog material and hardness), user (dog ring geometry, barrel geometry, actuator).
Outputs to: gate G3, S25 (dog durability test cycles), S14 (Lenco-type air-shifted planetary engagement uses the same impact logic), S21 (shift clunk), book Part IX.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| z_d | number of dogs per ring | – | 3–8 (racing), 6–12 (motorcycle) | user |
| w_d, g_d | dog face width (circumferential) and gap between dogs at the engagement radius | mm | w ≈ 0.3–0.5 pitch; gap = pitch − w | user |
| r_d | mean engagement radius | mm | 30–60 | user |
| h_e | axial engagement depth (full), chamfer lead-in | mm | 4–8; 0.5–1.5 | user |
| γ_b | back angle (undercut) of the dog flank | ° | 3–10 | user |
| Δω | speed difference at engagement (after torque cut, the free-side inertia is still at the old speed), on the dog's shaft (Δω_dog) | rad/s | from ratio step | S01/S09 |
| J_free | inertia of the side that must change speed (engine + clutch + input train for a clutchless upshift; the gear itself for pre-selected engagements), reduced to the dog's shaft | kg·m² | 0.05–0.3 incl. engine | S09 method |
| v_ax | sleeve/dog-ring axial velocity at engagement (from actuator) | mm/s | 300–1,500 | actuator model |
| F_act | actuator force at the fork | N | 300–1,500 | user |
| T_cut, t_cut | residual engine torque during the cut, and cut duration | Nm, ms | 0–10 % T_e; 30–80 ms | user / `CALIBRATE` |
| material | dog steel, surface hardness, allowable impact stress | — | case-hardened or through-hardened alloy, 58–62 HRC | S24 `CALIBRATE` |
| barrel | track profile (axial displacement vs barrel angle per fork), barrel inertia, detent | mm vs °, kg·m² | 30–45° per gear | user |
| N_shift | shifts per life (rebuild interval) | – | 10,000–100,000 | S02 / user |
| Δω_res, φ_res (motor-synchronised case) | residual speed difference after the motor has synchronised the free side; φ_res the relative alignment of the ring's and the gear's dog teeth at the end of synchronisation, on the dog's shaft (L05-005 eq. 4) | rad/s, rad | inputs | user |
| Δω_sync (motor-synchronised case) | speed difference between the motor-driven shaft and the target on the dog's shaft, which the motor must remove (replaces Δω_m; a different quantity from Δω_res) | rad/s | input | user |
| x_end (motor-synchronised case) | ring displacement into the oncoming gear's dogs at which the torque ramp up starts (L05-005 p. 576) | mm | no default; the held source prints the symbol and no value | user |
| T_m,max, P_bat (= P_batt,max), J_rot, η_m (motor-synchronised case) | motor torque available (on the dog's shaft), battery power available, rotor inertia (J_free is the rotor's, on the dog's shaft), motor-drive efficiency | Nm, kW, kg·m², – | η_m default 0.9 | S17 |
| t_rd, t_ru (motor-synchronised case) | torque ramp-down and ramp-up durations | ms | `CAL_S10_ramp_EV`, no default | user / `CALIBRATE` |

All typicals in this table and the timings in steps 5 and 6 are CALIBRATE values with basis 'practice' until a source is cited (RULINGS round 7 §165).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| t_window | time for the dog to pass one gap at Δω (engagement window), on the dog's shaft; reported, with no band (Fable 209(a)) | ms | gate G3 |
| P_engage | probability of first-pass engagement given v_ax, h_lead-in, t_window | – | gate G3 |
| E_imp, σ_imp | impact energy absorbed and face contact stress at engagement | J, MPa | gate G3, S25 |
| F_ret | retention force from the back angle under torque (must exceed the fork return/drag) | N | gate G3 |
| t_shift | total shift time: actuator travel + window + torque recovery; motor-synchronised case t_rd + t_neutral + t_sync + t_engage + t_ru, reported only when every term is present, else NOT_RUN naming the missing term | ms | gate G3 (racing: 30–80 ms) |
| t_sync bounds | motor-synchronised case: lower bounds on the synchronising time from motor torque and from battery power (with η_m) | ms | gate G3, S17 |
| cut timing | required cut start/duration relative to actuator command | ms | calibration |
| actuator | required force/pressure and cylinder size; barrel torque | N, bar, mm, Nm | design |
| dog wear/rounding budget | per life vs allowable | mm | S25 |

## 5 Method

1. **Engagement kinematics.** Relative angular speed Δω between dog ring and gear; the free angle Φ = (g_d − w_mating)/r_d, with w_mating the circumferential width of the mating dog, passes in t_window = Φ/Δω_dog (L08-001 p. 20 eq. 2; Δω, J and k are reduced to the dog's own shaft, L08-001 eq. 1 and L08-003 eq. 1). For the dog to enter rather than strike a face, the axial lead-in h_lead must be covered within t_window: the capture condition t_window ≥ h_lead/v_ax, reported with the strike probability. Probability of no contact P_no-contact = z_d Φ/2π (L08-001 eq. 2); with equal dogs on both halves, the probability of a face-to-face strike on first contact is P_strike = 2 w_d/(w_d + g_d) if the phase is random; each strike delays by one dog pitch period t_pitch = 2π/(z_d Δω) and may bounce — the sheet reports the expected number of attempts and the 95th-percentile engagement delay. *Source: L08-001/002/003, L08-015, L08-021/022/027, L08-060, B13-S09/S10 (RULINGS round 7 §165); Zeroshift/Xtrac patents for the geometry logic. Confidence Medium-high.*

   (S10.1) t_window = Φ/Δω_dog, Φ = (g_d − w_mating)/r_d; condition t_window ≥ h_lead/v_ax

2. **Design speed difference.** For a clutchless upshift with torque cut, the engine side free-wheels at the old speed while the gear (locked to the road) runs at ω_in/φ_k: Δω = ω_in (1 − 1/φ_k) — same as S09.2, but here nothing synchronises it; the dog engagement itself forces the engine side down through the dog impact and the drivetrain compliance. Pre-synchronising by the engine controller (holding the cut until the speed falls — "rev-matched" upshifts take 50–100 ms) reduces Δω and impact. Downshifts: auto-blip raises the engine to the target; the residual error defines Δω.

3. **Impact energy and stress.** Energy to be absorbed when the dogs lock: E_imp = ½ J_eq Δω², with J_eq = J_free J_road /(J_free + J_road) (two inertias coupled suddenly; J_road is the vehicle's reflected inertia, so J_eq ≈ J_free). The energy goes into drivetrain torsional strain (halfshafts, tyres) and local plastic/elastic deformation at the dog faces; the peak torque through the dogs from the torsional stiffness k_t of the dog-clutch path, reduced to the dog's shaft (CAL_S10_k_path, §6): T_peak ≈ Δω √(k_t J_eq) (energy balance ½ J_eq Δω² = ½ T²/k_t). Face contact pressure σ = T_peak /(z_d,eff r_d A_face) with z_d,eff = 1–2 dogs sharing on first contact (`CALIBRATE`), A_face = h_e,eff × radial depth, against an allowable impact/bearing stress for the hardened steel (≈ 1,000–1,500 MPa quasi-static, `CALIBRATE`). *Source: L08-001/002/003 and the held collection 08 documents named in step 1. Confidence Medium.*

   (S10.2) T_peak ≈ Δω √(k_t J_eq); σ_face = T_peak /(z_d,eff r_d A_face)

4. **Back angle (retention).** With the flank undercut by γ_b, the transmitted torque pulls the ring into engagement as a block on an incline with friction (RULINGS round 7 §164(e)): the net axial retention is F_ret = (T/r_d)(tan γ_b − μ_d)/(1 + μ_d tan γ_b) and must be ≥ the fork/spring/drag force trying to disengage, with margin; too large a γ_b makes disengagement under load impossible (the next shift needs the torque cut to release). Typical 5–8° racing. *Source: Hewland/Xtrac practice as described openly; patents; L08-021/022/027. Confidence Medium-high.*

   (S10.3) F_ret = (T/r_d)(tan γ_b − μ_d)/(1 + μ_d tan γ_b) ≥ F_release + margin

5. **Barrel cam and actuator.** Track profile: dwell–ramp–dwell per gear with ramp angle ψ; fork axial force F_f relates to barrel torque T_b = F_f r_b tan ψ /η_cam (+ detent); barrel angular acceleration limited by its inertia and the actuator; shift time t_act = time to rotate the barrel through its index angle with the actuator's force profile (pneumatic: cylinder force F = p A, flow-limited rise; electro-hydraulic similar; electric: motor torque–speed). Select cylinder bore for F_f,req (from step 1's required v_ax and the force to overcome dog friction under residual torque) at the available pressure (racing pneumatics 6–10 bar; electro-hydraulic 50–150 bar). *Source: L08-015, L08-021/022/027, L08-060 (Formula Student and racing gearbox theses). Confidence Medium-high.*

   (S10.4) T_b = F_f r_b tan ψ /η_cam + T_detent; t_act from the actuator dynamics

6. **Torque-cut timing.** Sequence: shift command → actuator pressure rise (10–20 ms) → ring leaves the current gear's dogs (requires torque ≤ T_cut: F_ret → 0) → travel through neutral → enters next gear's dogs within the window → torque re-applied with a ramp (20–50 ms) to limit T_peak. The sheet outputs the cut start (advance relative to the ring leaving), the minimum cut duration = ring travel time + window allowance, and the re-application ramp from the allowable T_peak. Racing targets: total torque-interruption 20–60 ms. *Confidence Medium-high.*

7. **Seamless/overlapping engagement (Zeroshift-type).** Two sets of dogs with opposite back angles allow the next gear to engage while the previous is still loaded; the ratchet action releases the lower gear's dogs. The sheet provides the kinematic check only (engagement of the second ring before the first ring's dogs unload) and the resulting zero-interruption shift energy E = ∫ T_dog Δω dt over the overlap, marked as an advanced option. The engine torque is kept on through the overlap, so T_dog carries the engine share: T_dog = T_e + T_peak sin ω_n t, on lane B's undamped single-mass reading (labelled so; BACKLOG 237), and the S10.2 impact on top of T_e is the bound; on the §7 case (T_e = 600 Nm) the peak is 1,544 Nm, not the 944 Nm of the torque-off case. The seamless peak is gated: T_e + T_peak ≤ `CAL_S10_overload_factor` × T_rating (default 2.0; fable-3 §268); the torque-cut case keeps its 2 × T_rating bound without T_e. *Source: Zeroshift patents (collection 08). Confidence Medium.*

8. **Durability.** Dog rounding/wear per engagement scales with E_imp and σ_face; with N_shift per rebuild, the sheet carries a wear budget placeholder `CALIBRATE` (no open wear law is reliable) and sets the rig test (S25) as the fill.

9. **Motor-synchronised case (EV dog engagement).** The motor synchronises the free side before the dogs meet, so the residual speed difference Δω_res and the phase φ_res are inputs in place of the ratio-step Δω of step 2. J_free is the rotor's inertia (with what turns with it). The timing is the five-phase sequence of the shift (L02-010 pp. 7–8; L05-005 p. 573; RULINGS_2026-11-07_round10.md §202): (1) torque ramp down, ending at zero motor torque before the ring moves (for the motor-synchronised case this replaces step 6's 'torque ≤ T_cut'); (2) sleeve to neutral; (3) speed synchronisation; (4) sleeve to gear engagement; (5) torque ramp up, which starts when the ring has moved the engagement depth x_end into the oncoming gear's dogs (L05-005 p. 576 §IV; L02-010 p. 11). The ring-travel phases (2) and (4) come from step 5's actuator: phase (2) over x_neutral = stroke/2 from rest (`CAL_S10_x_neutral`), phase (4) over x_face + x_end with x_face = stroke/2 (`CAL_S10_x_face`), both marks of basis practice (fable-3 §263). The ramp durations t_rd and t_ru are the mark `CAL_S10_ramp_EV`, with no default (no held page gives a value; L02-010 and L05-005 print none, and the racing `CAL_S10_cut_profile` does not transfer to a motor). The synchronising time t_sync is the larger of two lower bounds (spec owner, Fable 193): torque, t_sync ≥ J_dog Δω_sync/T_m,max; power, t_sync ≥ ½ J_dog Δω_sync²/(η_m P_bat) (P_bat = P_batt,max in W; η_m the motor-drive efficiency exported by S17, default 0.9; Fable-2 §220). Δω_sync is the speed difference between the motor-driven shaft and the target on the dog's shaft (it replaces the earlier Δω_m); J_dog is J_free on the dog's shaft, and Δω_sync and T_m,max are on the same shaft. The sheet reports each phase it can compute, and t_shift = t_rd + t_neutral + t_sync + t_engage + t_ru only when every term is present; otherwise t_shift is NOT_RUN with the missing term named. Engagement itself uses S10.1 with Δω = Δω_res and S10.2–S10.3 for the impact. φ_res is the relative alignment of the ring's and the gear's dog teeth at the end of synchronisation, on the dog's shaft (L02-010 pp. 10–11, Fig. 14; L05-005 p. 575 eqs. 3–4); it decides whether the teeth make frontal contact. Engagement rule (L05-005 p. 576 eq. 17; L05-023 p. 5): engagement must be started if and only if y_sg(t_synch) = y*_sg(t_synch), the residual speed difference being used to bring φ_rel into the range where the teeth enter the slots directly and the face-contact phase is avoided. The alignment test against the optimum φ_res* is NOT_RUN in v1.0, because the calculation of y*_sg is in Paper B of the thesis (Piracha et al., SAE 2019-01-1303, cited, not held); φ_res stays an input, echoed with its definition. No phase-in-gap check is built from S10.1's Φ in v1.0 (the alignment signal in the held pages is a sawtooth whose datum the pages do not fix). Piracha's −20 to +5 rpm (L02-010 Fig. 32, pp. 23–24) is a rig reading taken before the impact, not Δω_res at engagement; it is an INFO reference only, not a check, and the design limit is the engagement condition of §164(b) (t_window ≥ h_lead/v_ax) (Fable 209(b)). *Source: L02-010, L05-005, L05-023. Confidence Medium.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S10_zd_eff` | 1.5 | impact sharing on first contact | strain-gauged dog test |
| `CAL_S10_sigma_impact` | 1,200 MPa | hardened steel bearing-stress order | rig |
| `CAL_S10_mu_dog` | 0.10 | lubricated steel | — |
| `CAL_S10_k_path` | stiffness of the dog-clutch path on the dog's shaft: from S06 halfshaft and tyre torsional stiffness, default 5–10 kNm/rad at the wheel reduced by (i_k i_fd)² | CALIBRATE stand-in, basis 'practice' (RULINGS round 7 §164(d)) | driveline test |
| `CAL_S10_cut_profile` | 40 ms at ≤ 5 % torque, 30 ms ramp back | racing practice | vehicle calibration |
| `CAL_S10_wear_law` | none | — | dog durability rig |
| `CAL_S10_phase_tol` | 15 % on the L08-060 phase durations | spec owner, fable-3 §268 | measured shift trace |
| `CAL_S10_overload_factor` | 2.0 × T_rating, the gate on the seamless peak T_e + T_peak | the spec's former 2 × T_rating bound; fable-3 §268 | dog overload test |
| `CAL_S10_x_neutral`, `CAL_S10_x_face` | stroke/2 each (phase 2 and phase 4 travel to the faces) | practice (fable-3 §263) | actuator stroke measurement |
| `CAL_S10_ramp_EV` | none (t_rd and t_ru; no held page gives a value) | none; L02-010 and L05-005 print no duration or rate | motor torque-ramp test on the vehicle |

The marks are named CAL_S10_<quantity> as the builder named them (Fable-2 §225(a)); lane C lists them.

## 7 Benchmark case

B13 (Hewland LLS-200 / Xtrac): pack gives torque rating, mass and ratio options; published shift times are not in the pack, so the check is: with the pack's ratios and a 600 Nm input at 7,000 rpm, the sheet's engagement window at Δω for the 3–4 upshift (φ ≈ 1.2) and a plausible dog set (z_d = 6, w/g = 0.5, r_d = 45 mm, h_lead = 1 mm) gives a required v_ax,req ≤ 500 mm/s (the design check; v_ax,req 357 mm/s) — i.e. a pneumatic actuator at 8 bar with a 25–32 mm bore satisfies the engagement condition; t_window is reported on the dog's shaft with no band (2.80 ms with dogs at input speed, 4.00 ms on the output side of the 3–4 pair; Fable 209(a)); T_peak at Δω with a typical driveline stiffness stays below 2 × T_rating (torque-cut case). The B12 Lenco check is the air-shift engagement of a planetary section (the sprag/clutch engagement energy), computed with the same E = ½ J Δω² logic. The T_peak reproduction against a published measurement is NOT_RUN (no held measurement); the runnable cases are the Xtrac 40° barrel-per-shift row, which tests the barrel geometry → shift-time chain, and the L08-060 row, which tests the measured phase durations to a 15 % tolerance (`CAL_S10_phase_tol`; fable-3 §268; RULINGS round 7 §165; Fable-2 §244). For the seamless case (step 7) the B13 peak with the engine torque kept on is 1,544 Nm against 944 Nm with the torque off (Fable-2 §237). Gate (fable-3 §268): 1,544 Nm against `CAL_S10_overload_factor` × T_rating = 2.0 × 610 = 1,220 Nm is a FAIL, a design finding with the engine-torque share as the lever.

Motor-synchronised case: Piracha's −20 to +5 rpm (L02-010 Fig. 32, pp. 23–24) is reported as an INFO reference beside Δω_res (a pre-impact rig reading); the design limit is the engagement condition t_window ≥ h_lead/v_ax.

## 8 Acceptance tests

- t_window → ∞ as Δω → 0; the engagement condition passes trivially.
- E_imp equals ½ J Δω² for J_road → ∞.
- F_ret = 0 at tan γ_b = μ_d.
- Barrel torque equals F_f r_b tan ψ at η = 1 and zero detent.
- B13: v_ax,req ≤ 500 mm/s.
- Motor-synchronised case: with Δω_res = 0 the impact energy is zero and t_window → ∞; both t_sync bounds are reported and the larger governs; Piracha's window is INFO and is not tested.

## 9 Pitfalls and source conflicts

- Dog clutches do not synchronise; "shift time" for a dog box is actuator time plus the engagement wait, and the torque interruption is governed by the cut, not the dogs. Comparing with synchroniser shift times (S09) needs this distinction stated.
- Impact torque depends on driveline stiffness, which is mostly in the tyres and halfshafts: a stiff race driveline makes dog engagement harsher.
- Motorcycle-style dog rings with rounded "undercut" faces trade engagement ease for retention; the back angle and the chamfer are separate parameters and must not be merged.

## 10 Build notes

Module `s10_dog_clutches.py`: `engagement_window()`, `engagement_probability()`, `impact()`, `retention()`, `barrel_actuator()`, `cut_timing()`, `seamless_check()`, `run()`. Workbook: `Cover`, `Inputs`, `Engagement`, `Impact`, `Barrel_Actuator`, `CutTiming` (timeline chart), `Benchmark`, `Calibrations`.
