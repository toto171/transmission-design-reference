# S13 · Torque converter matching — specification

Version 0.3.4 · 2026-11-07 · Stage 3/6 · Gates G2, G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E]

v0.3.4 (BACKLOG 216(a); RULINGS_2026-11-07_fable.md §216(a); RULINGS_2026-11-07_round9.md, 'Earlier rounds'; applied by lane E 2026-11-07): S13.6 as L01-021 p. 9 prints it, on lane D's reading (ERRATA 2026-11-07): the oil in the piston chamber turns at ω̄ = (ω_e + ω_t)/2, the datum is at r_o, and the form is F_bias = (π ρ/4)(ω̄² − ω_t²)(r_o² − r_i²)²; F_bias is an upper bound, because through-flow brings the piston towards zero thrust, and the sheet says so. The round-5 §99(c) form (both chambers full to the axis datum, (ω_cover² − ω_turb,side²)(r_o⁴ − r_i⁴)) is superseded (§99 is in RULINGS_2026-11-02_round5.md, not round 6 as the spec owner's text has it), and ω_cover = ω_e of v0.3.3 no longer feeds S13.6.

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §125, §140/§132, §144(b)(c); applied by lane E; corrects round-5 §99(e)): §125/§144(b) the pump speed is ω_pump; ω_cover = ω_e (the cover turns with the engine), ω_turb,side = ω_t (the piston chamber turns with the turbine), L01-021 p. 9, at lock-up SR 0.9–1.0; F_bias positive towards the cover adds to the apply force, F_a,eff = F_a + F_bias in the S12.1 balance (S12.1 states it too); §140/§132 CAL_S13_KT_stall is the whole-converter K_T = T_pump/ω_pump² in Nm/(rad/s)²: default 4.0 × 10⁻³, band 3.3–4.3 × 10⁻³ (L01-006 3.27 × 10⁻³; L01-054 4.29 × 10⁻³ = λ ρ D⁵), λ_stall listed beside each case as K_T/(ρ D⁵) with that case's ρ and D (L01-054: 3.1 × 10⁻³ at D 276.2 mm, ρ 860), L01-003 (400 mm, K_T ≈ 4.5 × 10⁻²) dropped from the car band, K_stall = 9.549/√K_T → 146–166 rpm/√Nm replaces 130–170; §144(c) force form only, no p_bias.

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §99(a)–(e), §114(c), §93; applied by lane E): §99(a) the converter's torque and speed are T_pump, n_pump (T_p/n_p stay S08/S14); §99(b) λ_stall = K_T,stall/(ρ D⁵) is derived, no new mark (S13.3 and step 5); §99(c) rotation-bias force on the lock-up piston, both chambers full to the axis datum, F_bias = (π ρ/4)(ω_cover² − ω_turb,side²)(r_o⁴ − r_i⁴), positive towards the cover when the cover side spins faster (L01-021 p. 9), new equation S13.6; §99(d) S13.4 k_eff and S13.5 R/r = n² confirmed; §99(e) §3 K_stall row states the derived 130–170 rpm/√Nm beside the 100–200 band (held K_T 3.1–5.3 × 10⁻³ Nm/(rad/s)²); §114(c) history clauses deleted; §93 symbols of the method text in a symbol table.

v0.3 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 87(1): §6 λ is the dimensionless pump torque coefficient (T_p/(ρ ω² D⁵)); the stall 'λ' of CAL_S13_lambda_stall is the dimensional whole-converter coefficient K_T = T_p/ω² in Nm/(rad/s)² — renamed CAL_S13_KT_stall to end the clash; symbol table T_p, n_p per NOTATION; step 8 body gains the lock-up capacity, shudder screen, damper secant k_eff and pendulum R/r = n² of the v0.2 header; §7/§8 bodies cite L01-013/L01-006/L01-054.

v0.2 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 76: λ_stall unit fixed (per (rad/s)²) with the held values; K/stall-speed sense corrected; §7 benchmark uses the held converter cases L01-013, L01-006, L01-054 (B3/B4 hold no converter data — NOT_RUN); step 8 gains the lock-up and damper equations: lock-up clutch capacity by the S12 form with the converter's rotation-bias pressure, shudder screen by S12's dμ/dv rule at lock-up slip, damper effective stiffness as the secant k_eff = T(θ)/θ at the operating torque (also S11), pendulum absorber tuning order n with R/r = n² (S21 references it), each with a held-source case (L01-013/L01-006) as the acceptance test.

## 1 Purpose

Matches a hydrodynamic torque converter to the engine and the gearbox: from the converter's dimensionless characteristic (K-factor or capacity factor, torque ratio and efficiency vs speed ratio) finds the stall point on the engine curve, the launch torque multiplication, the coupling point, the slip losses over the duty cycle and the lock-up schedule. Sizes the converter diameter for a new design from the required capacity.

## 2 Position in the chain

Inputs from: S01 (engine curve, 1st-gear ratio, vehicle model), S02 (time at operating points, launch counts), S14 (input torque to the gear set), S15 (charge pressure), S19 (oil temperature), user (converter characteristic: measured K(SR), TR(SR) or a family curve; lock-up clutch and damper data).
Outputs to: S01 (effective launch torque, T_in,max = T_e × TR_stall for the gear set rating), S14 (turbine torque per gear), S12 (lock-up clutch as a wet clutch: slip energy), S18 (converter losses per bin), S19 (converter heat), S21 (damper and lock-up NVH screen), gate G2 (converter choice), book Part IV.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| T_e(n), P_e(n) | engine full-load curve and part-load map (optional) | Nm, kW | — | S01 |
| K(SR) | capacity factor K = n_pump /√T_pump (rpm/√Nm) vs speed ratio SR = n_t/n_pump (or the dimensionless λ(SR) = T_pump/(ρ ω_pump² D⁵), ω_pump in rad/s; the whole-converter stall coefficient is K_T,stall = T_pump/ω_pump², `CAL_S13_KT_stall`) | rpm/√Nm | K_stall 100–200 rpm/√Nm (cars); K_stall = 9.549/√K_T from the K_T,stall band 3.3–4.3 × 10⁻³ Nm/(rad/s)²: 146–166 rpm/√Nm | user / family curve `CALIBRATE` |
| TR(SR) | torque ratio T_t/T_pump vs SR; TR_stall | – | 1.7–2.5 at stall → 1.0 at coupling | user |
| D | converter torus outer diameter | mm | 220–280 (cars) | user / sized |
| ρ | fluid density at temperature | kg/m³ | 820–850 | S20 |
| i_1, i_fd, vehicle | for launch and stall-in-gear | — | — | S01 |
| lock-up clutch | capacity, slip strategy (controlled slip rpm), damper stiffness/stages, inertias | Nm, rpm, Nm/rad | — | user / S12 |
| lock-up piston | piston radii r_o, r_i; engine and turbine speeds ω_e, ω_t, whose mean ω̄ = (ω_e + ω_t)/2 is the speed of the oil in the piston chamber (for F_bias) | mm, rad/s | at lock-up SR 0.9–1.0 | user / S01 |
| spectrum | time at (T_e, n_e, gear) | — | — | S02 |
| T_oil,max | oil temperature limit for converter operation | °C | 120–140 | S19/S20 |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes D (global D_t), n (n_ord), η (η_tc), θ (θ_d); r and TR keep their letters (RULINGS round 7 §166).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| n_stall, T_pump,stall, T_t,stall | stall speed and torques on the engine curve | rpm, Nm | S01, S14 |
| T_t(n_e, SR) | turbine torque map; effective launch torque multiplication to the gear set | Nm | S14, S01 |
| SR_coupling, n_coupling | coupling point | –, rpm | report |
| η(SR) = TR × SR; P_loss | converter efficiency and loss per bin; cycle energy loss | –, kW, kJ | S18, S19 |
| lock-up schedule | gear/speed/pedal lines where lock-up engages or slips; slip energy in controlled-slip mode | — | S12, calibration |
| D_req | converter diameter required for a target K_stall (new design) | mm | design |
| damper screen | lock-up damper resonance vs firing orders (as S11.5) | Hz | S21 |
| creep torque, idle load | turbine torque at idle in gear (creep), engine load at idle | Nm, kW | S19, S15 |

### Symbols used in the method text

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| T_pump | converter pump (impeller) torque | Nm | on the engine curve |
| n_pump | converter pump speed | rpm | — |
| ω_pump | pump speed in rad/s | rad/s | (2π/60) n_pump |
| ω_e, ω_t | engine and turbine speed in rad/s | rad/s | S01 |
| T_t, n_t | turbine torque and speed | Nm, rpm | — |
| SR | speed ratio n_t/n_pump | – | 0 … 1 |
| λ(SR) | dimensionless pump torque coefficient T_pump/(ρ ω_pump² D⁵) | – | — |
| λ_stall | λ at stall = K_T,stall/(ρ D⁵) (derived), listed per case with that case's ρ and D | – | L01-054: 3.1 × 10⁻³ (D 276.2 mm, ρ 860) |
| K_T, K_T,stall | whole-converter coefficient T_pump/ω_pump², at stall | Nm/(rad/s)² | 3.3–4.3 × 10⁻³ (default 4.0 × 10⁻³) |
| ρ, D | fluid density; torus outer diameter (of the case) | kg/m³, mm | S20 / user |
| K(SR), K_stall | capacity factor n_pump/√T_pump, at stall | rpm/√Nm | 100–200; K_stall = 9.549/√K_T: 146–166 |
| K_stall,req | required stall K for the target stall speed | rpm/√Nm | — |
| TR, TR_stall | torque ratio T_t/T_pump, at stall | – | 1.7–2.5 at stall |
| SR_c | coupling-point speed ratio (TR = 1) | – | 0.85–0.9 |
| η, P_loss | converter efficiency TR × SR; loss | –, kW | — |
| n_stall, T_pump,stall, T_t,stall | stall speed and torques | rpm, Nm | — |
| n_stall,target | target stall speed (sizing) | rpm | — |
| D_req | required torus diameter | mm | — |
| n_idle, T_pump,idle, T_t,idle | idle speed; pump and turbine torque at idle in gear | rpm, Nm | — |
| r | wheel (rolling) radius | m | S01 |
| k_eff | damper secant stiffness T(θ)/θ | Nm/rad | — |
| T(θ), θ | damper torque and deflection | Nm, rad | — |
| n, R/r | pendulum tuning order; path radius ratio | –, – | order 2 for 4-cyl |
| f_abs | absorber frequency order × n/60 | Hz | — |
| F_bias | rotation-bias force on the lock-up piston; an upper bound (no through-flow) | N | — |
| ω̄ | speed of the oil in the piston chamber, (ω_e + ω_t)/2 | rad/s | L01-021 p. 9; at lock-up SR 0.9–1.0 |
| F_a, F_a,eff | apply force of the lock-up clutch (S12.1); with the bias force, F_a + F_bias | N | — |
| r_o, r_i | lock-up piston outer and inner radius | mm | — |


## 5 Method

1. **Characteristic.** Dimensionless form: T_pump = λ(SR) ρ ω_pump² D⁵ (SI) with λ the dimensionless pump torque coefficient (ω_pump in rad/s) and K_T = T_pump/ω_pump² = λ ρ D⁵ the dimensional whole-converter coefficient in Nm/(rad/s)²; the common engineering form K = n_pump/√T_pump (rpm/√Nm) is K(SR) = 1/√(λ ρ (2π/60)² D⁵) — the sheet stores both and converts. A converter is "looser" (higher stall speed for a given torque) when K is high and "tighter" when K is low. If only K_stall and TR_stall are known, the sheet uses a normalised family curve (K rising ~15–40 % from stall to coupling, TR falling linearly to 1.0 at SR_c ≈ 0.85–0.9, then the coupling-phase λ drop) as `CALIBRATE` with the warning that the real curve must replace it. *Source: book ch. 4–5; June torque-converter guide; Chalmers/OSU theses (collection 01); SAE J643 scope for the test definition. Confidence High (definitions), the family curve is Medium.*

   (S13.1) T_pump = λ(SR) ρ ω_pump² D⁵; K(SR) = n_pump /√T_pump

2. **Stall point.** Solve T_e(n) = T_pump(n, SR = 0) = (n/K_stall)² for n_stall (intersection of the engine curve with the converter's stall parabola). Report n_stall and the engine torque there; T_t,stall = TR_stall T_pump,stall is the launch torque delivered to the gearbox; the effective "input torque" for rating the gear set at launch is T_t,stall (so T_in,max for S03/S14 = max over SR of T_t). Also stall-in-gear check (brake-torque test): the driveline must carry T_t,stall i_1 i_fd at the wheel without exceeding traction (S01). *Confidence High.*

   (S13.2) T_e(n_stall) = (n_stall /K_stall)²; T_t,stall = TR_stall · T_e(n_stall)

3. **Operating points.** For a given engine torque (throttle) and turbine speed (vehicle speed × gear), the pump speed follows from T_e(n_pump) = (n_pump/K(SR))² with SR = n_t/n_pump — solved iteratively; gives slip, efficiency η = TR · SR and loss P_loss = T_pump ω_pump (1 − η). The converter's operating line on the engine map (the "converter load line") is the output used for drive-away and kick-down behaviour. *Confidence High.*

4. **Coupling point and lock-up.** SR_c where TR = 1 (stator freewheels); beyond it the unit is a fluid coupling with η = SR. Lock-up schedule: lock when the slip loss over the cycle exceeds the NVH-acceptable boundary — practically from a gear/speed/throttle map: lock-up in all gears above ~15–25 km/h in modern ATs with controlled slip (20–50 rpm) to isolate torsionals; the sheet computes the cycle energy loss with and without early lock-up (S18 feed) and the slip energy of the lock-up clutch in controlled-slip mode (to S12 as E, q). *Source: book ch. 5; ZF 8HP technical descriptions (B3 pack); OSU theses. Confidence High (method), the schedule is calibration.*

5. **Diameter sizing (new converter).** For a target n_stall at the engine's torque: K_stall,req = n_stall,target /√T_e(n_stall,target); from the family λ_stall (= K_T,stall/(ρ D⁵) from the held converter's `CAL_S13_KT_stall` with that case's ρ and diameter D; derived, no separate mark): D = [1/(λ_stall ρ (2π/60)² K_stall,req²)]^{1/5}. The D⁵ law makes small diameter changes large in K; blade re-design (λ) is the other lever. *Confidence High.*

   (S13.3) D_req = [1/(λ_stall ρ (2π/60)² K_stall,req²)]^{1/5}; λ_stall = K_T,stall/(ρ D⁵)

6. **Launch performance.** With the S01 vehicle model, integrate the launch from rest with the converter operating points (step 3) at full throttle: acceleration and 0–100 km/h comparison with the manual/DCT equivalent; "stall × TR" explains why ATs launch well despite lower 1st ratios — the sheet produces the tractive-force diagram including the converter (S01's F_t for AT programmes).

7. **Idle and creep.** At SR ≈ 0 with the engine at idle: T_pump,idle = (n_idle/K_stall)² — the engine's idle load from the converter (fuel and heat), and the creep torque at the wheels T_t,idle TR_stall i_1 i_fd /r; reported for S19 (heat at idle in Drive) and S15 (pump at idle).

8. **Lock-up, damper and NVH screen.** Lock-up clutch capacity by the S12 form (S12.1, with S12.2 for the centrifugal term) evaluated with the converter's rotation-bias force F_bias (S13.6) included in the piston force; it is the lock-up torque criterion. F_bias is positive towards the cover when ω_e > ω_t (L01-021 p. 9: oil in the piston chamber at ω̄ = (ω_e + ω_t)/2, datum at r_o), at lock-up SR 0.9–1.0. It is an upper bound: through-flow brings the piston towards zero thrust. A positive F_bias adds to the apply force: F_a,eff = F_a + F_bias in the S12.1 balance. Shudder screen at the lock-up slip speed by S12's dμ/dv rule (S12 step 6: dμ/dv ≥ `CAL_S12_dmu_dv_min`). Lock-up damper (turbine damper, twin dampers, centrifugal pendulum absorber) treated like S11's DMF: resonance vs firing order at the lowest lock-up speed, with the damper effective stiffness taken as the secant k_eff = T(θ)/θ at the operating torque (also S11). CPA order tuning check: the pendulum absorber tuning order n (absorber tuned to order 2 for 4-cyl: f_abs = order × n/60 at all speeds by design) is set by the path ratio R/r = n² (S21 references it). *Confidence High (method).*

   (S13.4) k_eff = T(θ)/θ at the operating torque

   (S13.5) R/r = n²

   (S13.6) F_bias = (π ρ/4)(ω̄² − ω_t²)(r_o² − r_i²)², ω̄ = (ω_e + ω_t)/2 (upper bound)

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S13_family_curve` | normalised K(SR), TR(SR) family | OSU/Chalmers thesis curves | converter dynamometer test (SAE J643-type) of the actual unit |
| `CAL_S13_KT_stall` | K_T,stall = T_pump/ω_pump² at stall for the whole converter: 4.0 × 10⁻³ Nm/(rad/s)², band 3.3–4.3 × 10⁻³ (L01-006: K_T 3.27 × 10⁻³; L01-054: K_T 4.29 × 10⁻³ = λ ρ D⁵, λ_stall 3.1 × 10⁻³ at D 276.2 mm, ρ 860; λ_stall = K_T/(ρ D⁵) listed beside each case with that case's ρ and D; L01-003, 400 mm, K_T ≈ 4.5 × 10⁻², is not a car converter and is outside the band) | held converter models | measured |
| `CAL_S13_lockup_slip` | 30 rpm controlled slip | ZF practice as described | NVH calibration |
| `CAL_S13_lockup_schedule` | lock above 20 km/h in 2nd+ | typical | calibration |

## 7 Benchmark case

The held converter cases L01-013, L01-006 and L01-054 (B3 and B4 hold no converter data: NOT_RUN). Checks: (a) with the case's K_stall (or K_T,stall) and the engine curve, the sheet's n_stall within 10 % of the published stall speed; (b) where the case gives a launch or vehicle figure, the launch simulation's 0–100 km/h within 10 % (with S01's vehicle data); (c) the family-curve efficiency peak ≈ 0.85–0.9 at SR 0.8 in the converter phase; (d) a published converter characteristic from L01-054 / L01-006 (test data) within 5 % on K(SR) after fitting K_T,stall.

## 8 Acceptance tests

- K ↔ λ conversion round-trips.
- Stall solver converges for monotone engine curves; returns the lowest intersection for curves with a torque dip.
- η = TR × SR; η → SR beyond coupling.
- D⁵ law: doubling K_stall requires D × 2^{−2/5}.
- Step 8: lock-up clutch capacity (S12 form with the rotation-bias force F_bias, S13.6), shudder screen (dμ/dv at lock-up slip), damper secant k_eff = T(θ)/θ and pendulum R/r = n² reproduce the held-source cases L01-013 and L01-006.

## 9 Pitfalls and source conflicts

- K-factor units: rpm/√(lb·ft) in US literature vs rpm/√Nm here; the factor is √1.3558. The sheet stores Nm-based and converts on input.
- "Stall torque ratio" quoted in brochures is at true stall (SR = 0); the launch multiplication at a real drive-away (SR 0.1–0.3) is lower; the sheet reports both.
- The converter loads the engine at idle in Drive; neglecting it under-predicts idle fuel and oil heat.
- Modern ATs lock early; converter-phase efficiency matters mainly for launch and the first seconds — the cycle loss is dominated by lock-up slip control and the pump (S15/S18), not the converter phase.

## 10 Build notes

Module `s13_torque_converter.py`: `Characteristic` (table or family), `stall_point()`, `operating_point()`, `efficiency_map()`, `coupling_point()`, `size_diameter()`, `launch_sim()` (uses S01 vehicle model), `idle_creep()`, `lockup_schedule()`, `damper_screen()`, `run()`. Workbook: `Cover`, `Inputs`, `Characteristic` (chart), `Stall`, `Operating` (load line on engine map chart), `Launch`, `Lockup`, `Damper`, `Benchmark`, `Calibrations`.
