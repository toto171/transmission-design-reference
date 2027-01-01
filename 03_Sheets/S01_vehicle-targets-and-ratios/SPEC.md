# S01 · Vehicle targets and ratios — specification

Version 0.5.3 · 2026-11-08 · Stages 1 and 2 · Gates G1 (targets frozen) and G2 (concept chosen) · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings fable-4 applied [E]

v0.5.3 (BACKLOG 280; RULINGS_2026-11-07_fable-4.md §280; applied by lane E 2026-11-08): the longitudinal acceleration is a_x (symbol table, step 5 traction bullet); a is the centre distance (ISO 21771). Notation only, no method change.

v0.5.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §105(d), §114(b)(c), §93; applied by lane E): §105(d): one traction form, F_z,drive of S01.5a, in steps 3 and 5, and the static traction bullet is evaluated at kerb + 75 kg; §114(b): the step-5 gradeability bullet uses T_e(n_launch), not T_e,max; §114(c): body history clauses may be deleted where the ERRATA or DECISION_LOG row records them; §93: symbols used only in the method text are listed in a symbol table in §3.

v0.5 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 90(a)(j): i_fd becomes a per-gear vector i_fd,k (scalar broadcast for single-final-drive boxes; DCTs with two final drives give the assignment per gear, as the B6 pack records it); in S01.7 the reflected engine/clutch inertia term is not multiplied by η_dl (efficiency applies to the transmitted torque, not the inertia — Olivi's form).

v0.4 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 59, 66a: n_launch, ξ, h_cg, l_f/L and v1_target carry CALIBRATE marks in §6 (module default for n_launch is 1,500 rpm, not n_idle); the static ceiling uses T_e(n_launch); shift hysteresis default 6 km/h from L04-042.

v0.3 (ruling 2026-11-01, BACKLOG 31–32): traction ceiling at kerb + driver for all classes, a cap for passenger/commercial and a reported flag for performance; v_1 target by sub-class; performance-class i_1 check at 25 % / INFO without a published v_1; progression check for 8+-speed ATs on steps 1–3 only.

v0.2 (reasoning ruling, DECISION_LOG 2026-10-31): step 5 gains the dynamic traction limit with load transfer and a first-gear road-speed candidate for performance programmes; §7 step criterion exempts the overdrive steps. Method of steps 1–4 and 6–9 unchanged.

## 1 Purpose

Turns a vehicle and engine (or motor) definition into the transmission's top-level targets — torque and speed at the input, gradeability, top speed, launch and acceleration — and derives the gear count, the end ratios, the intermediate ratios and a first shift map. It is the first sheet a programme runs and the one every other sheet takes its boundary conditions from.

## 2 Position in the chain

Inputs from: user (vehicle, engine, tyres, targets), benchmark packs (for checks), S27 (regulatory targets such as cycle definitions).
Outputs to: S02 (vehicle model and shift map), S03 (ratios per pair, input torque), S13 (engine curve), S14 (ratio set for planetary synthesis), S16, S17, S18 (gear-by-gear operating points), S26 (torque class).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| m_k, m_GVW, m_tow | kerb mass, gross mass, trailer mass | kg | 1,000–2,500; +0–3,500 | user |
| T_e(n), P_e(n) | full-load engine torque and power curves | Nm, kW vs rpm | tabulated | user / pack |
| n_idle, n_max | idle and maximum engine speed | rpm | 700–900; 5,500–7,500 | user |
| r_tyre | tyre designation → r_dyn | mm | 280–400 | user |
| f_0, f_1 | rolling-resistance coefficients, F_roll = m g (f_0 + f_1 v) | –, s/m | 0.008–0.012; 0–0.0001 | user or `CALIBRATE` |
| C_d A | drag area | m² | 0.55–1.2 | user |
| A, B, C | coast-down coefficients (alternative to the above), F_road = A + Bv + Cv² | N, N·s/m, N·s²/m² | from EPA/ARAI data | user |
| η_dl | driveline efficiency per gear | – | 0.92–0.97 | S18 (iteration) or default |
| μ_max | tyre–road adhesion used for the traction limit | – | 0.8–1.0 | `CALIBRATE` |
| ξ | driven-axle load share at launch (static) | – | 0.5–0.7 | user, else `CAL_S01_xi` from the pack's axle-load split |
| n_launch | engine speed held during launch | rpm | 1,200–1,800 | `CAL_S01_n_launch` |
| h, l_f/L | centre-of-gravity height, front-axle distance share | m, – | 0.5; 0.5 | `CAL_S01_h_cg`, `CAL_S01_lf_L` |
| θ_g | road gradient angle (targets) | ° | 0–30 | targets |
| φ_1, φ_2 | progression base step and progression factor (S01.6); the step between gears k and k+1 is φ_k,k+1 | – | 1.1–1.7; 1.0–1.2 | design |
| v_max,target, grade_target, t_0-100,target | performance targets | km/h, %, s | — | user |
| n_cruise,target | engine speed at 100 or 120 km/h in top gear | rpm | 1,800–2,500 | user |
| layout | FWD/RWD/AWD, transverse/longitudinal | – | — | user |

Local use (NOTATION.md v0.3, BACKLOG 27): this sheet writes A, B, C for the coast-down coefficients, φ_k for the step between gears k and k+1, and θ in its method text for the road gradient angle; the global symbols are A_rl, B_rl, C_rl, φ_k,k+1 and θ_g.

Symbols used in the method text (BACKLOG 93; the rows above are not repeated):

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| D_rim, W, AR | rim diameter (in), tyre section width (mm), aspect ratio (%) in the tyre designation | in, mm, % | — (tyre designation) |
| r_0, r_dyn, r_static | undeflected tyre radius, dynamic rolling radius, static loaded radius | mm | r_dyn 280–400 (r_static only named as the value not to mix with r_dyn) |
| k_dyn | dynamic-radius factor, r_dyn/r_0 | – | ≈ 0.97 radial passenger tyres (`CAL_S01_kdyn`) |
| ρ, g | air density; gravitational acceleration | kg/m³, m/s² | 1.2 at 20 °C, 1.0 m; standard gravity |
| m | vehicle mass in the step (kerb + 75 kg, GVW or GVW + trailer as the step states) | kg | from m_k, m_GVW, m_tow |
| v, a_x, θ | road speed, longitudinal acceleration (a_x; a is the centre distance, ISO 21771), road gradient angle (local spelling of θ_g) | m/s (km/h at the interface), m/s², ° | — |
| F_road, F_t, F_roll | road load, tractive force, rolling-resistance force | N | — |
| i_k, i_n, i_1, i_R, i_fd,k | gear ratio k, top gear, first gear, reverse; final drive in gear k | – | see outputs |
| n_k(v), n_s, n_up, n_Pmax | engine speed in gear k at road speed v; upshift engine speed; upshift line speed; speed at maximum power | rpm | — |
| v_cruise | road speed at which n_cruise,target applies | km/h | 100 or 120 |
| F_z,drive | driven-axle load at the traction limit (S01.5a) | N | — |
| L, l_f, l_r | wheelbase; CG distance to front and rear axle | m | l_f/L 0.5 (`CAL_S01_lf_L`) |
| v_1,target | road speed at n_max in first gear (performance class) | km/h | 65 / 95 / 105 by sub-class (`CAL_S01_v1_target`) |
| vehicle_class | passenger / commercial / performance | – | — |
| T_e,max, P_max | peak engine torque and power | Nm, kW | from T_e(n), P_e(n) |
| δ_k | rotating-mass factor in gear k | – | — |
| J_w, J_e (J_eng) | wheel inertia (sum over wheels); engine and clutch inertia | kg·m² | — |
| t_shift | zero-tractive-force time per upshift | s | manual 0.3–0.5; DCT ≈ 0; AT 0.1–0.3 power-on |
| α_pedal | pedal position | – | — |
| v_max, n_vmax | top speed and engine speed at it | km/h, rpm | see outputs |
| t_80-120 | elasticity time in the relevant gears | s | — |
| overload factor | architecture factor on T_e,max in the input rating | – | manual 1.0; AT from S13 stall ratio; EV motor peak |
| road_load_includes_driveline | switch: coast-down A, B, C already include driveline drag | – | — |

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| T_in,max, n_in,max | input torque and speed rating | Nm, rpm | S03–S07, S09–S12, S26 |
| i_1 … i_n, i_R, i_fd,k | gear ratios, reverse, final drive per gear (scalar broadcast for single-final-drive boxes) | – | S02, S03, S14 |
| φ_k | step between gears k and k+1 | – | S09 (synchroniser work), S21 |
| v(n, k) | road speed per gear per engine speed | km/h | S02 |
| F_t(v, k) | tractive-force diagram | N | S02, report |
| grade_k | gradeability per gear at GVW and at GVW+trailer | % | gate G1 |
| v_max, n_vmax | top speed and engine speed at it | km/h, rpm | gate G1 |
| t_0-100 | acceleration time with ideal shifts | s | gate G1 |
| shift map | upshift and downshift lines (v, pedal) | km/h | S02 |

## 5 Method

1. **Dynamic tyre radius.** From the tyre designation: r_0 = 25.4·D_rim/2 + W·AR/100 (mm); r_dyn = k_dyn · r_0 with k_dyn ≈ 0.97 for radial passenger tyres (ETRTO revolutions-per-kilometre tables give the exact value when available: r_dyn = 10⁶/(2π · rev/km)). *Source: ETRTO standards manual as summarised in open tyre-maker data; Naunheimer ch. 5. Confidence Medium-high; k_dyn is a `CALIBRATE` default.*

   (S01.1) r_dyn = k_dyn (12.7 D_rim + 0.01 W·AR) [mm]

2. **Road load.** F_road(v, θ) = m g (f_0 + f_1 v) cos θ + m g sin θ + ½ ρ C_d A v², or the coast-down form A + Bv + Cv² plus the grade term. ρ = 1.2 kg/m³ at 20 °C, 1.0 m. *Confidence High (textbook physics).*

   (S01.2) F_road = m g (f_0 + f_1 v) cos θ + m g sin θ + ½ ρ C_d A v²

3. **Tractive force per gear.** F_t(v, k) = T_e(n) · i_k · i_fd,k · η_dl / r_dyn with n = v · i_k · i_fd,k · 60/(2π r_dyn). The final drive is a per-gear vector i_fd,k: a scalar broadcast for single-final-drive boxes; DCTs with two final drives take the assignment per gear as the pack records it (B6). Traction limit F_t ≤ μ_max F_z,drive, with F_z,drive the single traction form of S01.5a (evaluated as in step 5). *Confidence High.*

   (S01.3) F_t,k(v) = T_e(n_k(v)) i_k i_fd,k η_dl / r_dyn, n_k(v) = 60 v i_k i_fd,k /(2π r_dyn)

4. **Top gear from top speed.** Choose i_n i_fd,n so that the F_t curve of top gear meets F_road at v_max,target. Two conventions: *power-matched* (n_vmax = n at P_max → highest v_max, lower economy) and *overdrive* (n_vmax below n_Pmax, v_max slightly reduced, better cruise economy). Automotive practice for 6+ speeds: top gear is an overdrive sized for n_cruise,target at 100–120 km/h, and v_max is reached in gear n−1 or n−2. The sheet computes both and reports which gear carries v_max. *Source: Naunheimer §5.2; book ch. 1. Confidence High.*

   (S01.4) i_n i_fd,n = 2π r_dyn n_cruise,target /(60 v_cruise)

5. **First gear from gradeability, startability, traction and first-gear speed.** Candidate values; the vehicle class (input `vehicle_class`: passenger / commercial / performance) decides which governs. Passenger and commercial: the largest of the gradeability and startability candidates that does not exceed the traction limit. Performance (sports and muscle cars, B1 applications, B5, B13): the first-gear road-speed candidate governs, checked against the dynamic traction limit; gradeability is reported but does not size 1st gear.
   - gradeability at GVW (+trailer where required): i_1 i_fd,1 ≥ r_dyn [m g (sin θ + f_0 cos θ)] /(T_e(n_launch) η_dl) using the torque at the launch engine speed, not the peak;
   - startability on grade at crawl speed (v ≈ 5 km/h) with the engine at n_launch (1,200–1,800 rpm);
   - traction, static (reported for comparison): i_1 i_fd,1 ≤ r_dyn μ_max ξ (m_k + 75 kg) g /(T_e(n_launch) η_dl), at kerb mass + 75 kg — the same launch torque as the gradeability candidate, not T_e,max (a 1st gear that spins the wheels at the launch torque is wasted ratio);
   - traction, dynamic (the ceiling used for the check): the axle load at launch includes the longitudinal load transfer m a_x h/L; at the limit a_x = μ_max F_z,drive/m, so for a rear-driven car F_z,r = m g (l_f/L)/(1 − μ_max h/L) and for a front-driven car F_z,f = m g (l_r/L)/(1 + μ_max h/L); AWD uses m g. Then i_1 i_fd,1 ≤ r_dyn μ_max F_z,drive /(T_e(n_launch) η_dl), evaluated at kerb mass + 75 kg (the lightest normal state); a cap for the passenger and commercial classes, a reported flag for the performance class (production performance cars sit above it: launch at part torque with clutch slip, torque management, performance tyres with μ > 1). h and l_f/l_r are inputs (`CALIBRATE`: h = 0.5 m, l_f/L = 0.5 when the pack has none);
   - first-gear road speed (performance class): i_1 i_fd,1 = 2π r_dyn n_max /(60 v_1,target) with v_1,target the speed at n_max in 1st (`CAL_S01_v1_target` by sub-class: hot-hatch/sports 65 km/h, muscle/GT (T_max ≥ 600 Nm, rear-driven) 95 km/h, supercar 105 km/h; from the pack where a production v_1 is published).
   Typical targets: passenger car 30–35 % laden; with trailer 12 % at GVW + trailer; SUV/pick-up 40–50 %. *Source: Naunheimer §5.2, SAE J2807 scope (trailer grade launch), ARAI/CMVR gradeability rules via collection 13 for Indian programmes. Confidence High for the method; the targets are programme inputs.*

   (S01.5) i_1 i_fd,1 = r_dyn m g (sin θ_target + f_0 cos θ_target) /(T_e(n_launch) η_dl)

   (S01.5a) F_z,drive (RWD) = m g (l_f/L)/(1 − μ_max h/L); (FWD) = m g (l_r/L)/(1 + μ_max h/L); i_1 i_fd,1 ≤ r_dyn μ_max F_z,drive /(T_e(n_launch) η_dl)

   (S01.5b) i_1 i_fd,1 = 2π r_dyn n_max /(60 v_1,target)  (performance class)

6. **Gear count and spread.** Spread i_1/i_n. Benchmarks by architecture (from packs B1–B10): 6-speed manual 5.5–6.5; 7-speed DCT 7–8.5; 8-speed AT 7–9.5; 10-speed AT ≈ 7.4; CVT 6–7.7 (+launch gear). Gear count n is chosen so that the geometric step φ stays in 1.15–1.45 (cars) and the engine speed drop at upshift keeps the engine inside its efficient band. *Confidence High (derived in the sheet from the packs).*

7. **Progression.** Geometric: φ = (i_1/i_n)^{1/(n−1)}, i_k = i_n φ^{n−k}. Progressive (Naunheimer): i_k = i_n φ_1^{n−k} φ_2^{½(n−k)(n−k−1)} with base step φ_1 and progression factor φ_2 = 1.0–1.2, so the steps shrink towards top gear (close steps where the car spends its time). The sheet exposes φ_1, φ_2 and reports every step φ_k = i_k/i_{k+1}; a step above 1.6 or a step larger than the one below it is flagged. *Source: Naunheimer §5.3 eq. for progressive ratio steps; confirmed against B1–B6 ratio sets in the benchmark case. Confidence High.*

   (S01.6) i_k = i_n · φ_1^{(n−k)} · φ_2^{½(n−k)(n−k−1)}, k = 1 … n

8. **Speed drop and shift map.** At an upshift k→k+1 at engine speed n_s, the engine falls to n_s/φ_k. Full-load upshift line: the speed where F_t,k = F_t,k+1 (tractive-force crossing) or n_max, whichever comes first; part-load lines scale with pedal position (α_pedal) between an economy line (n_up = n at best BSFC band) and the full-load line; downshift lines sit below the upshift line by the shift hysteresis to avoid hunting (`CAL_S01_shift_hyst`, default 6 km/h, band 5–8 km/h). *Source: Naunheimer §5.4; book ch. 1. Confidence Medium-high.*

9. **Acceleration time.** Integrate dv/dt = (F_t(v,k) − F_road(v)) /(m δ_k) with rotating-mass factor δ_k = 1 + (Σ J_wheel)/(m r_dyn²) + J_eng i_k² i_fd,k² /(m r_dyn²); shift time t_shift per upshift with zero tractive force (manual 0.3–0.5 s, DCT ≈ 0, AT 0.1–0.3 s power-on). Report t_0-100 and t_80-120 in the relevant gears. *Confidence High.*

   (S01.7) δ_k = 1 + Σ J_w /(m r_dyn²) + J_e i_k² i_fd,k² /(m r_dyn²)

10. **Input rating.** T_in,max = max engine torque × overload factor for the architecture (manual: 1.0 with clutch slip limit from S11; AT: converter stall ratio from S13; EV: motor peak). n_in,max = n_max (+ overrun margin 5–10 %). Written to the targets table with its source for gate G1.

11. **Reverse ratio.** i_R ≈ i_1 (0.9–1.1 i_1) for manuals; from the planetary synthesis for ATs (S14).

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S01_kdyn` | 0.97 | ETRTO tables for common radial sizes | rev/km from the tyre maker's data sheet |
| `CAL_S01_f0_f1` | 0.010, 0 | open coast-down data (EPA test car list gives A, B, C per vehicle — use those when available) | coast-down test (SAE J2263) or EPA coefficients |
| `CAL_S01_mu_max` | 0.9 dry | tyre literature | tyre data at the programme's fitment |
| `CAL_S01_eta_dl` | 0.95 manual/DCT, 0.90 AT (unlocked converter excluded), 0.96 EV | S18 defaults | S18 once built |
| `CAL_S01_shift_hyst` | 6 km/h (held: 5–8 km/h, L04-042 pp. 7, 12) | L04-042 | calibration vehicle data |
| `CAL_S01_n_launch` | 1,500 rpm (band 1,200–1,800) | practice | launch measurements |
| `CAL_S01_xi` | from the pack's axle loads, else 0.5 | pack | weighbridge |
| `CAL_S01_h_cg` | 0.5 m | typical | tilt-table |
| `CAL_S01_lf_L` | 0.5 | typical | weighbridge |
| `CAL_S01_v1_target` | 65 / 95 / 105 km/h by performance sub-class | packs (ZL1 implies 98) | programme target |

## 7 Benchmark case

Packs B1 (TR-6060, Camaro SS application), B3 (ZF 8HP, a BMW application), B6 (DQ381, Golf GTI), B9 (Model 3 RWD) with the application rows the packs provide (engine torque curve or peak, kerb mass, tyre, final drive).

Checks, per application:
- feed the production ratio set through steps 2–9: 1st-gear gradeability ≥ 30 % at GVW (passenger) and the top speed reached inside the engine's speed range — **pass/fail**;
- the overdrive engine speed at 120 km/h within 1,600–2,600 rpm — **pass/fail**;
- steps φ_k all within 1.1–1.7 — **pass/fail**; non-increasing from 1st gear up to the last gear of the progression (allow one exception for the 1st–2nd step in performance cars) — **pass/fail**; the overdrive steps (gears with i_k < 1.0, and in 8+-speed ATs the last two) are reported separately and only need φ ≤ 1.6; for 8+-speed ATs the non-increasing test applies to steps 1–3 only and the middle steps are INFO (the 8HP's 1.26 → 1.29 → 1.29 is a design choice, not a defect), because the top gears follow n_cruise (step 4), not the progression (production: SS 1.30→1.35→1.48, ZL1 1.21→1.22→1.52, 8HP 1.19→1.25 all widen at the top);
- synthesise a ratio set from the same targets with steps 4–7, using the pack's vehicle class: i_n within **5 %** of production, i_1 within **10 %** (1st gear carries manufacturer-specific launch and durability choices the targets do not capture; for the performance class the check uses the road-speed candidate S01.5b with the sub-class default v_1 target, tolerance 25 %, reported as INFO when the pack has no published v_1), spread within 10 %.

A B9 run has one ratio: check it reproduces the published reduction within 5 % from v_max at the motor's n_max and the stated gradeability.

## 8 Acceptance tests

- `test_benchmark.py` runs the four applications above and asserts the tolerances.
- Unit tests: r_dyn for three tyre sizes against ETRTO rev/km; F_road at 100 km/h against a published coast-down (EPA test-car list entry); geometric and progressive progression reproduce a hand-calculated 6-ratio set.
- Every output cell in the workbook has a formula, not a pasted value; the module and the workbook agree to 4 significant figures on the benchmark inputs.

## 9 Pitfalls and source conflicts

- Mixing r_static and r_dyn changes ratios by ~3 %; the sheet uses r_dyn everywhere and prints which value it used.
- Gradeability must use the torque available at the launch engine speed (the clutch is slipping near n_launch, not at peak-torque speed). Using T_e,max overstates gradeability by 10–20 % on turbocharged engines.
- The book's chapter 1 derives the "optimum" ratio for v_max at P_max; production top gears are overdrives. Both are correct for different objectives; the sheet reports both (erratum candidate for Revision B if ch. 1 implies only one).
- Coast-down A, B, C coefficients already include driveline drag measured in neutral-coast tests; do not add η_dl losses twice when using them. The sheet has a switch `road_load_includes_driveline`.
- Indian gradeability rules (CMVR) are expressed as a minimum grade the vehicle must restart on at GVW; take the exact wording from collection 13 before freezing targets.

## 10 Build notes

Module `s01_vehicle_targets_ratios.py`: dataclasses `Vehicle`, `Engine`, `Targets`, `RatioSet`; functions `r_dyn()`, `road_load()`, `tractive_force()`, `top_gear_ratio()`, `first_gear_ratio()`, `progression()`, `shift_map()`, `accel_time()`, `run(vehicle, engine, targets) -> Results`. Workbook: `Cover`, `Inputs`, `Targets`, `Ratios`, `TractiveForce` (chart), `ShiftMap`, `Accel`, `Benchmark`, `Calibrations`. Engine curve entered as a 10–20-point table and interpolated linearly.
