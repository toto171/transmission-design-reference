# S17 · EV reducer and two-speed — specification

Version 0.2.3 · 2026-11-07 · Stages 2–4 · Gates G2, G3 · rulings round 7 and round 8 applied [E] · rulings round 9 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E]

v0.2.3 (BACKLOG 256; RULINGS_2026-11-07_fable-3.md §256; applied by lane E 2026-11-07): the stage split follows the held designs: the motor-side stage takes the smaller ratio (lower pinion speed and pitch-line velocity at the motor), the output-side stage the larger. The v0.2 wording 'larger stage first', and the §7 first-stage band 3-4 that went with it, are struck (ERRATA 2026-11-07); `CAL_S17_stage_split` keeps the user override. The held first-stage ratios are Tesla 2.613 and Marano 2.304 (ch22 table 'splits').

v0.2.2 (RULINGS_2026-11-07_fable-2.md §220; applied by lane E 2026-11-07): S17 exports η_m, the motor-drive efficiency (default 0.9, basis practice, mark `CAL_S17_eta_m`), for S10 step 9's power bound t_sync ≥ ½ J Δω_sync²/(η_m P_batt,max); no other change.

v0.2.1 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change. Fable 193's φ (the ratio step, dimensionless) and the upshift at φ n_m,b are confirmed; no text change.

v0.2 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §182, round 7 §182/183; written by lane E from 05_Evidence/PartVII/ch22–25_notes.md): (a) target ratio 9.04 (EPA MY2019 RWD, High), 9.0363 from teeth 81/31 × 83/24 (teeth Low); (b) step 1 traction is a flag band, not a cap; (c) S17.1 mass GVW, θ_t a programme input, new top-speed power check S17.1b; (d) T_m,pk on the motor shaft, axle values derived; (e) planetary form of S17.2; (f) helix band for the first stage only; (g) base speed n_m,b, performance schedule, CAL_S17_shift_hyst, regen hold-off; (h) S17.6 η_unit on a DC-link basis, η_el and P_loss,mot+inv as outputs; (i) park lock per FMVSS 114, CAL_S17_ratchet_speed with no default; (j) B10 shift elements; (k) B10 single-speed window 4.32–8.54, not empty; (l) CAL_S17_ndm_limit refers to S07; (m) CAL_S17_T_design_NVH deleted, S05's rule applies; (n) new step 9, DHT machine sizing, with a `DHT` tab; (o) one loss map per machine.

## 1 Purpose

Matches an electric drive unit's gearing to the motor and the vehicle: single-speed reduction ratio from the top-speed and gradeability constraints, the stage split and layout (parallel-axis two-stage, coaxial planetary), the case for a second speed and its ratio pair and shift strategy, high-speed design checks (pitch-line velocity, bearing n·d_m, lubrication, helix and module choices for NVH), the efficiency map of motor + gearbox over the duty cycle, and the disconnect/park-lock sizing. Also covers the dedicated-hybrid (power-split) ratio choices via S14.

## 2 Position in the chain

Inputs from: S01 (vehicle, targets: v_max, grade, launch; the S01 run for an EV has one or two ratios), S02 (duty cycle time-at-point in motor coordinates), S14 (planetary option), S03/S04 (gear design and rating at the chosen ratios), S07 (high-speed bearings), S18 (loss model), S20 (e-fluid), S21 (orders), user (motor map: peak and continuous torque/power vs speed, loss map; inverter limits; package).
Outputs to: S01 (ratio set), S03 (pairs and torques: motor peak torque is the rating torque, with the S02 spectrum), S07, S18 (loss inputs, map), S19 (heat), S21 (orders and target helix/contact ratios), S26 (torque density of the unit), gate G2/G3, B9/B10 checks, book Part VII.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| T_m,pk(n), T_m,cont(n), P_m,pk, P_m,cont | motor torque–speed envelopes, on the motor shaft (axle values derived by i) | Nm, kW | 200–500 Nm; 100–300 kW; base speed 4,000–7,000 rpm; B9: 416 N m (Low), 3669 N m axle (L12-019 slide 11) | user |
| n_m,max | motor maximum speed | rpm | 12,000–20,000 | user |
| loss map | motor + inverter loss vs (T, n), one per machine (a DHT carries motor and generator) | kW | — | `CALIBRATE` (ORNL/ANL maps as defaults) |
| vehicle | m = GVW (S01's basis), C_dA, f_0, r_dyn, μ, ξ, targets; θ_t a stated programme input (grade); dynamic F_z,drive | — | — | S01 |
| layout | parallel-axis 2-stage / coaxial planetary / offset single stage | — | — | user |
| i_total,min/max | package and gear constraints | – | 7–13 (single-speed cars) | computed |
| two-speed option | shift element type (dog + synchroniser, brake + clutch, planetary with brake), shift time, torque fill | — | B10 Taycan: dog-lockable one-way clutch B1 on the sun and spring-applied wet clutch C1 (L04-058 pp.18–20; L10-017 pp.6–8) | user |
| e-fluid | ν(T), compatibility class | — | — | S20 |
| disconnect / park lock | required torque, actuation, programme grade (default 30 %), ratchet speed (`CAL_S17_ratchet_speed`, no default) | Nm, %, km/h | — | user |
| DHT architecture | planetary two-mode (k_1, k_2, k_f; T_ICE,max, T_WHL,max, P_WHL,max) or series–parallel (engine and generator power) | –, Nm, kW | from S14 | user, S14 |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes φ for the ratio step of step 5 and §8 (global φ_k,k+1).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| i_single | single-speed ratio (and the feasible window) | – | S01, S03 |
| i_1, i_2 | two-speed ratios and the gain they buy (efficiency, performance) | –, % | S01, decision |
| stage split | i_a, i_b and centre distances | –, mm | S03 |
| v_t, n·d_m, n_rel | high-speed checks per stage | m/s, mm/min, rpm | S03/S04/S07 |
| η_map(T_wheel, v) | drive-unit efficiency map (motor+inverter+gearbox) and cycle energy per km | –, Wh/km | S18, gate G3 |
| η_el(T, n), P_loss,mot+inv | motor-plus-inverter efficiency and loss (DC-link basis) | –, kW | S18 (η_el, §161(c)), S19 (P_loss,mot+inv) |
| DHT machine sizes | T_MG1,max, T_MG2,max, P_MG1,max, P_MG2,max (planetary); generator and traction machine (series–parallel) | Nm, kW | S14, S26 |
| shift schedule | two-speed shift line (v, T) from the efficiency maps; shift count over the cycle | — | S10/S12 |
| T_rating | gear rating torque (motor peak × overload rule) and the spectrum in motor coordinates; the peak torque is handed to S05 (CAL_S05_T_design 0.6 T_max applies) | Nm | S03, S04, S05 |
| disconnect/park | torque capacity, engagement window (S10 logic) | Nm | design |
| η_m | motor-drive efficiency, default 0.9 (`CAL_S17_eta_m`) | – | S10 step 9 |

## 5 Method

1. **Single-speed ratio window.** Upper bound from top speed: i ≤ 2π r_dyn n_m,max /(60 v_max) (motor at its max speed at v_max); lower bound from gradeability/launch: i ≥ r_dyn m g (sin θ_t + f_0 cos θ_t)/(T_m,pk η), m = GVW (S01's basis), θ_t a stated programme input, and from the acceleration target (0–100 km/h via S01.7 with the motor envelope). Traction is not a cap: S01.5a with the dynamic F_z,drive, and the output is the band where i exceeds the traction limit, reported as a flag (B9 exceeds the static form by 1.46× by design, ch22 notes item 2). Top speed is checked on power as well as speed (S17.1b). If the window is empty (v_max demands a low i, grade/launch a high one), a two-speed or a larger motor is needed — the sheet prints the window and the conflict. Typical passenger EVs: i = 8–11 (B9 Model 3 RWD: target 9.04, EPA MY2019 RWD, High; 9.0363 from teeth 81/31 × 83/24, whose teeth are Low; pack B9 v0.2). *Source: open EV transmission papers (collection 10); B9/B10 packs. Confidence High.*

   (S17.1) i_min = r_dyn m g (sin θ_t + f_0 cos θ_t)/(T_m,pk η) ≤ i ≤ 2π r_dyn n_m,max /(60 v_max)

   (S17.1b) T_m(n at v_max) i η/r_dyn ≥ road load at v_max (S01 road load)

2. **Stage split.** For a two-stage parallel-axis reducer i = i_a i_b: the motor-side stage i_a takes the smaller ratio (i_a ≤ i_b: lower pinion speed and pitch-line velocity at the motor; the held designs, Tesla 2.613 and Marano 2.304, do so), the output-side stage i_b the larger; keep the pinion ≥ 17–19 teeth at a small module (noise) and the pitch-line velocity of the first stage within v_t ≤ 30–40 m/s (ground gears, oil jet/splash design); the user may override the choice with `CAL_S17_stage_split` (fable-3 §256); coaxial planetary: i = 1 + z_r/z_s (ring fixed) with S14's constraints, 5–10 per stage. The sheet enumerates splits with S03's tooth-count logic and ranks by first-stage v_t, overall length and the total mesh count. *Confidence High.*

3. **High-speed checks.** Pitch-line velocity v_t = π d n/60,000; bearing n·d_m vs S07 limits (limit `CAL_S17_ndm_limit`, §6); planet relative speeds; lubrication regime (splash vs forced/oil jet, S20 film at the high sliding speeds), windage/churning sensitivity (S18 at high speed), seal surface speeds (≤ 25–35 m/s for lip seals), shaft critical speed (S06.6), rotor–pinion coupling (integral vs splined). *Source: e-drive papers (collection 10); SKF/Schaeffler e-mobility guidance (cited). Confidence Medium-high.*

   (S17.2) v_t = π d_w n /60,000; n d_m ≤ limit(bearing type, lubrication). Planetary form: v_t from the relative speed, n_rel = |n_k − n_c| (S14.1).

4. **NVH-driven gear choices.** For the first stage at 10–20 krpm: mesh orders up to 10 kHz; choose helix 20–30°, ε_γ ≥ 2.5 with ε_β near an integer (S03; helix and ε_β apply to the first stage only; held designs 30°/15°, ε_β 1.46/1.20, L09-026 pp.58–61; 19.5°/23.5°, L10-024 pp.5–7), module 1.0–1.5 mm, quality Q5–6, micro-geometry per S05, to which S17 hands the peak torque (S05's rule CAL_S05_T_design 0.6 T_max applies; the held EDU optimised 17 points on both flanks, L10-024 p.13), and avoid tonal orders coinciding with motor electromagnetic orders (pole/slot orders — user input) — the sheet lists the gear orders against the motor orders over the speed range (S21 does the full screen). *Confidence Medium-high.*

5. **Two-speed case.** With ratios i_1 (launch/grade) and i_2 (cruise/v_max): compute the performance gain (acceleration, grade, v_max) and the energy gain over the cycle from the combined efficiency map (motor at a better operating point in i_2 at highway speeds; the Taycan rationale per the B10 pack and L10-017: first gear for launch/traction, second for efficiency and top speed). Base speed n_m,b = 60 P_m,pk/(2π T_m,pk). Performance schedule: upshift at φ n_m,b, φ the ratio step i_1/i_2 (book ch23). Shift line: for each (v, T_wheel) pick the gear with the lower total loss, with hysteresis `CAL_S17_shift_hyst` (default 21 km/h: 75 up, 54 down; L04-058 p.10; S01's automatic uses 6 km/h); shifts counted over the cycle; regen hold-off: no downshift under braking (L04-058 p.10; L04-060 Table 49); shift element from S10 (dog/brake, torque interruption or torque-fill) or S12. Net benefit = cycle energy saving − added mass/loss/cost; reported for the gate G2 decision. *Source: two-speed papers (collection 10); B10 pack. Confidence High (method).*

6. **Efficiency map and cycle energy.** Basis DC-link, matching the battery-terminal Wh/km: P_loss,mot+inv = P_DC − P_shaft. η_el(T, n) and P_loss,mot+inv are outputs (S18 input of §161(c); S19). Map over the motor's operating region; cycle energy from S02's time-at-point in motor coordinates; Wh/km at the battery terminals for the drive unit (excluding auxiliaries); regeneration path with the same map (losses add in the other direction). Compare with ANL/ORNL measured drive-unit maps (B8, B9 packs when fetched); B9 cycle energy is NOT_RUN: no Model 3 map is held. *Confidence High (structure), maps calibration.*

   (S17.6) η_unit = P_out/(P_out + P_loss,mot+inv + P_loss,gear)

7. **Rating torque and spectrum.** Gears are rated with the S02 spectrum in motor coordinates; the peak design torque is the motor peak torque × a factor for the control's torque overshoot and road impacts (1.1–1.3 — `CALIBRATE`); the EV's gear sees high cycle counts at low torque (highway) and short high-torque bursts — exactly the spectrum shape where ISO 6336-6's Miner matters (S04). Regenerative braking loads the coast flank significantly (unlike ICE vehicles): the spectrum carries negative torque bins to S04 (coast flank rating).

8. **Disconnect and park lock.** Disconnect clutch (dog or friction) sized for the drag/torque it must carry when engaged and the engagement window when re-engaging at speed (S10.1 logic with the motor pre-synchronising); park pawl per FMVSS 114: hold on a 10 % grade with roll-back ≤ 150 mm (L10-080 pp.1, 11). The programme grade is an input, default 30 % (L12-019 slide 11; L10-082 pp.14, 21); ratchet torque at the pawl from the vehicle on that grade, pawl tooth and pin stresses, the engagement speed limit `CAL_S17_ratchet_speed` (no default: a visible empty cell; L10-080 p.11 defines the upper and lower engagement limits and prints no value) and the "park-on-slope" pawl load path through the gear train to the wheel.

9. **DHT machine sizing.** For dedicated-hybrid drives, from the notes' method. (i) Planetary two-mode, as printed (L10-018 eqs 39–42, 45, p.13; k_1, k_2 planetary ratios, k_f final drive, k_G2 = k_1 k_f/(k_2 + 1)), taking k_1, k_2 from S14: T_MG2,max = T_WHL,max/(k_2 k_f) − (k_1 + 1) T_ICE,max/(k_1 k_2); P_MG2,max = k_2 k_f T_MG2,max P_WHL,max/T_WHL,max; T_MG1,max = T_ICE,max/k_1; P_MG1,max ≈ (k_1 + k_2 + 1) P_WHL,max/((k_2 + 1)(k_1 + 1)). (ii) Series–parallel: generator ≥ engine power; traction machine to the traction limit at its one ratio (L04-050 pp.113, 124). Chen's form is his architecture's: the step names it. B8 stays S14's check (§1, §7). *Confidence Medium (printed forms, one architecture each).*

   (S17.9) as the four equations of (i) above

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S17_motor_loss_map` | one per machine (a DHT carries motor and generator); ORNL/ANL published map (2010 Prius MG2) scaled by rating; Model 3 map not held | collection 10 | supplier motor map |
| `CAL_S17_overload` | 1.2 | practice | torque measurement |
| `CAL_S17_eta_m` | 0.9 (motor-drive efficiency exported to S10 step 9) | practice | motor-plus-inverter efficiency map at the synchronising operating point |
| `CAL_S17_stage_split` | default: the motor-side stage takes the smaller ratio; the user may override i_a | held designs (Tesla 2.613, Marano 2.304; ch22), fable-3 §256 | gear-set design review |
| `CAL_S17_vt_limit` | 35 m/s splash, 50 m/s jet | e-drive papers | — |
| `CAL_S17_ndm_limit` | refers to S07: 1.8 × 10⁶ conventional, 2.1 × 10⁶ EV steel-ball (L10-084, L10-074); hybrid: CAL_S07_ndm_hybrid, no held figure | S07 | — |
| `CAL_S17_shift_hyst` | 21 km/h (75 up, 54 down) | L04-058 p.10; beside S01's 6 km/h for an automatic | shift test |
| `CAL_S17_ratchet_speed` | none (visible empty cell) | L10-080 p.11 prints no value; 3–5 km/h has no source | park-pawl test |

## 7 Benchmark case

B9 (Model 3 RWD): with the pack's motor peak torque (416 N m on the motor shaft, Low) and the vehicle data (S01 application) the single-speed window must contain the target 9.04 (EPA MY2019 RWD, High; 9.0363 from teeth 81/31 × 83/24, teeth Low) and the sheet's two-stage split with S03's logic must produce a motor-side stage ratio below the output-side one, in the band of the held designs (2.3–2.7: Tesla 2.613, Marano 2.304); the exact-integer check is against those teeth. B9 cycle energy is NOT_RUN (no Model 3 map held). B10 (Taycan): with held data the single-speed window is **4.32–8.54, not empty** (7.47 at 14 000 rpm; ch23 notes item 1; upper bound r 0.368 m, 16 000 rpm, 260 km/h gives 8.54); the check is that the sheet reproduces that window. i_2 lies inside it and i_1 above it, which is the performance case for two speeds. Ratios by teeth (L10-017 Fig. 3, p.5): i_2 = (82/29)(101/35) = 8.160; i_1 = i_2 · i_0/(i_0 − 1) with i_0 = 103/49 by S14.1 = 15.56, matching Fig. 4's GR 15.56 and 8.16; φ = 1.907. The pack's 15 and 8 stay as Porsche's approximate words (pack row BACKLOG 184). The front unit's 8.05 against its teeth is not settled and S17 does not use it. B8 (THS): handled by S14's power-split check. The cycle energy check for B9 is NOT_RUN until a map is held.

## 8 Acceptance tests

- Window bounds reproduce hand values for a given vehicle; S17.1b top-speed power check reproduced by hand.
- Two-stage enumeration respects S03's tooth-count constraints.
- Efficiency map integrates to the cycle energy of a constant-efficiency case exactly; η_unit on the DC-link basis closes with P_DC = P_shaft + P_loss,mot+inv.
- Shift line selection picks the lower-loss gear point by point and applies hysteresis; no downshift under braking.
- B10: the single-speed window 4.32–8.54 reproduced; i_2 = 8.160, i_1 = 15.56, φ = 1.907 from the teeth.
- Planetary v_t from n_rel = |n_k − n_c|.
- DHT sizing: the four planetary equations reproduced by hand; generator ≥ engine power for the series–parallel case.
- Park lock: ratchet-speed cell is empty (no default) and reported as such.

## 9 Pitfalls and source conflicts

- EV ratings quoted "at the motor" vs "at the wheel" differ by i; the packs carry both where published.
- Model 3 ratio: the target 9.04 is EPA MY2019 RWD (High); the tooth counts 81/31 × 83/24 behind 9.0363 are Low.
- Regenerative braking loads the coast flank — an ICE-derived spectrum with coast torque capped at engine braking under-rates EV coast flanks by an order of magnitude.
- Taycan: Porsche's press kit says "roughly 15" and "around 8" — the pack carries them as approximate; the charter's 15.5/8.05 figures were not confirmed and are withdrawn (decision-log row).
- "P710" labelling in the B8 brief was wrong: the 4th-gen Prius transaxle is the P610; P710 is the Camry/RAV4 family (per the pack's finding that no open document confirms the brief's label; the family naming is corrected in the charter errata).

## 10 Build notes

Module `s17_ev_reducer.py`: `ratio_window()`, `stage_split()`, `high_speed_checks()`, `nvh_choices()`, `two_speed_case()`, `efficiency_map()`, `cycle_energy()`, `rating_spectrum()`, `disconnect_parklock()`, `dht_sizing()`, `run()`. Workbook: `Cover`, `Inputs`, `Motor` (envelope chart), `RatioWindow`, `StageSplit`, `HighSpeed`, `TwoSpeed` (shift map chart), `Efficiency` (map), `Spectrum`, `ParkLock`, `DHT`, `Benchmark`, `Calibrations`.
