# S15 · Hydraulic system — specification

Version 0.3.7 · 2026-11-08 · Stage 6 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 7 and round 9 applied [E] · rulings round 10 applied [E] · rulings fable-3 applied [E] · rulings fable-4 applied [E]

v0.3.7 (BACKLOG 274(a); RULINGS_2026-11-07_fable-4.md §274; applied by lane E 2026-11-08): the droop form p_line = p_set − `CAL_S15_reg_droop` × (Q_reg − Q_ref), p_set the line pressure at Q_ref, is confirmed as written in v0.3.6; no body change.

v0.3.6 (BACKLOG 253; RULINGS_2026-11-07_fable-3.md §253; applied by lane E 2026-11-07): the droop reference flow Q_ref is the hot-idle flow of step 1 (Q_demand,idle); the droop is written against it, p_line = p_set − `CAL_S15_reg_droop` × (Q_reg − Q_ref), so p_set is the line pressure at Q_ref (the form confirmed in v0.3.7, fable-4 §274). The v0.3.5 sentence that the flow was unnamed is withdrawn. §271: the §10 module name `passage_losses()` is `passage_dp_bar()` as built.

v0.3.5 (BACKLOG 232; RULINGS_2026-11-07_fable-2.md §232; applied by lane E 2026-11-07): step 4's regulator is ideal by default, p_line = p_set; an optional droop `CAL_S15_reg_droop` (bar per L/min, default 0, basis practice) models a mechanical regulator. The flow the droop multiplies is not named in the ruling; the body reads it as the flow the regulator passes (BACKLOG 253).

v0.3.4 (BACKLOG 216(c)(d), 217, 218; RULINGS_2026-11-02_round7.md §161(b)(c)(e); RULINGS_2026-11-07_fable.md §216(c)(d), §218; review 2026-11-07_batch8b.md D-S15-2, D-S15-3, D-S15-4; applied by lane E 2026-11-07): (a) S15.2 P_pump = p Q_pump/(600 η_vol η_mech) with Q_pump the delivered flow, η_pump = η_vol η_mech is an output and S18 reads it (round 7 §161(c), Fable 216(c)); (b) CAL_S15_C_struct default from a thin cylinder (bore d, wall t, stroke length l): ΔV/Δp = π d³ l/(4 E t) (round 7 §161(e)), and a missing parameter makes only that part of the fill check structural (§161(b)); (c) §7: the 3–8× cold-fill band is kept as the illustrative band, INFO, and the method test is the series-restriction form (Fable 216(d)); the Appendix C fill case stays structural, the part that runs being the spring floor F_initial/A_N = 6.0 and 2.2 bar against the held kiss pressures (review batch 8b, Appendix C mapping); (d) the §10 Workbook line gains `BetaEff` and `Accumulator`, and tab lists compare as sets (Fable 218).

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §126(b)(c), §133/148, §153(a); applied by lane E): 126(b) CAL_S15_dT_pack is computed, ΔT_pack = P_fric/(ρ c_p Q_cool) with the step-7 flow; the mark holds the default Q_cool per pack 2–5 L/min, basis energy balance, test pack outlet thermocouple (replaces the round-5 10–20 K constant); 126(c) the book follows the ruling, the S15.4 label stays; 133/148 1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n)/(p n) with p absolute, the 'air_at_p' form is the default, the 165/33-bar checks stay; fill case from L02-024 Appendix C (02E simulation parameters), structural where it does not print what is needed; cold flow Δp = Q/K₁ + ρQ²/(2 C_d² A²) is the sheet's form, a solenoid flow curve at temperature replaces it when held; 153(a) S15.3 carries the structural compliance in parallel, dp/dt = (Q_in − Q_out − A_p ds/dt)/(V/β_eff + C_struct), C_struct from the cylinder (≈ 15 × the oil's for a variator cylinder), p_min per consumer (variator from S16), β_eff on absolute pressure.

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §101, §112(a)(b), §93; applied by lane E): 101(a) CAL_S15_dT_pack 10–20 K at the step-7 cooling flow, feeding S19 (oil temperature) and S12 (plate temperature); 101(b) β_oil joins the S20 fluid record (S20 → S15); 101(c) §9 entrained air lowers β by ~500× at 3 % air near atmospheric (L02-057 p. 57), falling with pressure; 101(d) labels kept (the book cites S15.3/S15.4), the fill and release text (S15.3) now precedes the line-pressure text (S15.4), steps 3 and 4 exchanged; 101(e) step 8 confidence Medium; 112(a) β_oil = 16,760 bar (L02-057 p. 57); 112(b) 167.6 bar is Olivi's fitted effective modulus (reduction factor 100) matched to a measured ramp at x_air 0.6 %, relabelled, and the §7/§8 check uses x_air = 0.6 % expecting 165 bar by L02-057 eq. 4.4; 93 symbols of the method text are in the symbol table after §4.

v0.3 (ruling 2026-11-02 round 4, DECISION_LOG; body text to be aligned by lane E): BACKLOG 87(1)(4), 90(e)(g): p_req of step 3 is labelled (S15.4); §7 body per the v0.2 header (L01-056 fill case; B3/B4 NOT_RUN); CAL_S15_beta_eff becomes a function: 1/β_eff = 1/β_oil + x_air/(p · n_poly) with β_oil ≈ 15,000 bar, x_air the entrained air fraction at 1 bar and n_poly 1.0–1.4 — L02-057 p. 57 (≈ 33 bar at 3 % air near atmospheric; the measured 167.6 bar point is the check), not a fixed 7,000 bar; new mark CAL_S15_dT_pack (oil temperature rise through a clutch pack).

v0.2 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 77b–d: laminar fill term and spring pressure floor in S15.3; S_T on the torque term only; §7 fill case from L01-056, B3/B4 pump checks NOT_RUN.

## 1 Purpose

Sizes the hydraulic supply and control of an automatic, DCT, CVT or AWD coupling: pump displacement and type from the flow budget at the worst case (hot idle), line-pressure schedule against torque, pressure drops and leakage, clutch fill and release times through solenoids and orifices, accumulator/damping, cooler and lubrication flow split, and the resulting pump power — the largest single parasitic loss in an AT or DCT and a direct S18 input.

## 2 Position in the chain

Inputs from: S12 (piston areas, fill volumes, required pressures, cooling flows), S13 (converter charge pressure/flow), S14 (which elements per gear; shifts per S02), S16 (CVT clamping pressures and flows), S18/S19 (lubrication and cooling flow demands, oil temperature), S20 (fluid viscosity/temperature), S01 (engine speed range: idle and max), user (pump type, solenoid data).
Outputs to: S18 (pump power map), S19 (heat, cooler flow), S12 (achievable fill times and pressure), S22 (valve body/housing passages), gate G3, calibration (pressure schedule, fill parameters), book Part IV ch. 7.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| V_d | pump displacement per revolution | cm³/rev | 10–20 (cars) | chosen |
| pump type | gear (crescent/gerotor), vane (fixed/variable), off-axis chain-driven, electric auxiliary | — | — | user |
| i_pump | pump drive ratio to engine | – | 1.0 (converter hub), 0.8–1.2 off-axis | user |
| n_idle, n_max | engine speed range | rpm | 650–750 idle (hot, in Drive) | S01 |
| η_vol(p, n, ν), η_mech | volumetric and mechanical efficiency maps; η_pump = η_vol η_mech | – | 0.85–0.95 / 0.8–0.9 | `CALIBRATE` (pump supplier) |
| leakage | internal leakage per rotating clutch seal, per valve spool, per solenoid at pressure and temperature | L/min at bar | 0.2–1 L/min per clutch hot | `CALIBRATE` |
| Q_lube, Q_cool | lubrication flow (bearings, gears), cooling flow to clutches (launch) and to the cooler | L/min | 2–6; 5–15 | S18/S19/S12 |
| converter | charge pressure, through-flow | bar, L/min | 2–5; 5–10 | S13 |
| elements | A_p, V_fill, p_req per element per gear, shift profile | — | — | S12/S14 |
| solenoids | type (VBS/VFS, PWM on-off), flow at Δp (a flow curve at temperature, when held, replaces the series restriction of S15.3), response | L/min at bar, ms | 4–8 L/min at 10 bar; 10–20 ms | user |
| p_line schedule | line pressure vs input torque (or per-element pressure control) | bar vs Nm | 4–6 bar min, 18–25 bar max | computed |
| orifices, accumulators | geometry | mm, cm³ | — | user |
| fluid | ρ, ν(T), β_oil, x_air,0, n_poly (entering β_eff(p, x_air,0), §6) | —, bar, –, – | β_oil = 16,760 bar (L02-057 p. 57); n_poly 1.0–1.4 | S20 (fluid record, which carries β_oil) |
| K₁ (schema K1_lam) | laminar flow coefficient of a fill passage, the series term Δp = Q/K₁ (S15.3) | L/min per bar | — | computed from passage geometry and ν(T) |
| C_struct | structural compliance of the pressure chamber (cylinder, piston, plates), in parallel with the oil's V/β_eff (S15.3); default for a thin cylinder (bore d, wall t, stroke length l) ΔV/Δp = π d³ l/(4 E t) (`CAL_S15_C_struct`) | cm³/bar | ≈ 15 × the oil's for a variator cylinder at 30 bar (L03-109 eq. 3.31 p. 92, Table A.2) | from the cylinder (S12 / S16 / user) |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes A (global A_or), p (p_ch), p_min (p_floor), ν (ν_oil).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| Q_demand(n, T) | flow budget table at hot idle and other points | L/min | design |
| V_d,req | required pump displacement; margin at hot idle | cm³/rev, % | design |
| P_pump(n, p, T) | pump shaft power map over the duty cycle; cycle energy | kW, kJ | S18 |
| η_pump | overall pump efficiency η_vol η_mech | – | S18 |
| p_line(T_in) | line-pressure schedule and the regulator setting | bar | calibration |
| t_fill, t_release | per element at hot/cold, with the pressure profile (fill, stroke, ramp) | ms | S12, calibration |
| Δp_passages | pressure drops in the main passages at max flow | bar | S22 |
| cooler/lube split | flows and pressures to cooler and lube circuit at idle and max | L/min, bar | S19 |
| variable-displacement benefit | pump energy saving vs fixed over the cycle | kJ, % | S18, S26 |

### Symbols used in the method text

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| Q_leak,i | leakage flow of consumer i (clutch seal, spool, solenoid) | L/min | `CAL_S15_leak_clutch`, `CAL_S15_leak_valve` |
| Q_TC, Q_CVT | converter flow; CVT clamping flow | L/min | 5–10 (converter); — |
| Q_demand,idle | flow demand at hot idle | L/min | — (computed, S15.1) |
| Q_pump | pump delivery | L/min | — (computed) |
| n_pump | pump speed, n i_pump | rpm | — |
| V_fill, t_fill | fill volume and fill time of an element | cm³, ms | — (S12; computed) |
| Q_shift | transient shift flow, V_fill/t_fill | L/min | — |
| p_line, p_line,min | line pressure; its minimum | bar | 4–6 min, 18–25 max |
| S_T | torque safety factor (on the torque term only) | – | — (S12) |
| T_req | torque to be carried by the element | Nm | — (S12/S14) |
| n_f, μ, r_m | friction-surface count, friction coefficient, mean friction radius | –, –, mm | — (S12) |
| F_spring, F_cf, F_seal | return-spring, centrifugal and seal force on the piston | N | — (S12) |
| A_p | piston area | mm² | — (S12) |
| p_req | required element pressure | bar | — (S15.4) |
| Δp_control | control margin on the line pressure | bar | 1–2 |
| p_min | line-pressure floor per consumer (`CAL_S15_p_min`; the variator's from S16) | bar | 4.5 |
| C_d, A | orifice discharge coefficient and area | –, mm² | 0.6–0.7; — |
| Δp, p_supply, p_chamber | pressure drop across the orifice; supply and chamber pressure | bar | — |
| Q, Q_in, Q_out | flow through the orifice/passage; into and out of the chamber | L/min | — |
| t_solenoid, Q_mean | solenoid delay; mean fill flow | ms, L/min | 10–20 ms; — |
| s, s_kiss, V_dead | piston stroke; stroke to the kiss point; dead volume | mm, mm, cm³ | — |
| V | chamber volume in the pressure-rise equation | cm³ | — |
| β_eff | effective bulk modulus of the chamber oil with entrained air, on absolute pressure | bar | ≈ 33 at 3 % air near atmospheric |
| β_oil | bulk modulus of air-free oil (S20 fluid record) | bar | 16,760 (L02-057 p. 57) |
| x_air,0, n_poly | entrained air fraction at the reference pressure p_0; polytropic exponent | –, – | — ; 1.0–1.4 |
| p_0 | reference pressure of x_air,0 | bar | 1 (absolute) |
| p | absolute pressure of the chamber oil | bar | — |
| ρ, ν | oil density and kinematic viscosity | kg/m³, mm²/s | S20 |
| c_p, ΔT_allow, P_heat | oil specific heat; allowed oil temperature rise; heat load of a consumer | J/(kg K), K, kW | —; —; S19 |
| ΔT_pack | oil temperature rise through a clutch pack, computed in step 7 (`CAL_S15_dT_pack`) | K | — (computed) |
| P_fric | frictional (heat) power dissipated in a clutch pack | kW | — (S12) |
| Q_cool (per pack) | cooling flow through one pack, from the step-7 split | L/min | 2–5 (`CAL_S15_dT_pack`) |

## 5 Method

1. **Flow budget.** At each operating point: Q_demand = Σ leakage(p, T) + Q_lube + Q_cool(mode) + Q_converter + Q_CVT-clamp(ratio-change rate) + Q_shift (transient: V_fill /t_fill during a shift). The sizing point is hot idle in Drive (max leakage, min pump speed) with a shift in progress: the pump must still hold p_line,min. *Source: book ch. 7; Watechagit thesis (collection 01); open AT hydraulics papers. Confidence High (structure); leakage values are calibration.*

   (S15.1) Q_demand = Σ_i Q_leak,i(p,T) + Q_lube + Q_cool + Q_TC + Q_CVT + V_fill/t_fill

2. **Pump sizing.** Q_pump = V_d n_pump η_vol(p, n, ν) /1000 (L/min with cm³/rev and rpm); V_d,req = Q_demand,idle /(n_idle i_pump η_vol,hot) × 1.1 margin; check that at n_max the excess flow dumped by the regulator (Q_pump − Q_demand) and its power are acceptable — the case for variable-displacement vane pumps and off-axis/electric pumps. Pump power P = Δp Q_pump /(600 η_vol η_mech) (kW with bar and L/min; Q_pump the delivered flow, η_pump = η_vol η_mech, which S18 reads), and the regulator dumps the surplus at p_line: the loss is p_line × Q_pump whether or not the flow is used — the sheet computes P over the S02 duty cycle for fixed and variable displacement. *Confidence High.*

   (S15.2) V_d,req = 1.1 Q_demand,idle /(n_idle i_pump η_vol); P_pump = p_line Q_pump /(600 η_vol η_mech), η_pump = η_vol η_mech

3. **Fill and release dynamics.** Fill: flow through the control solenoid/orifice at Δp = p_supply − p_chamber, as a restriction with losses in series, Δp = Q/K₁ + ρQ²/(2 C_d² A²) (C_d ≈ 0.6–0.7 sharp orifice; this gives the physical cold limit; a solenoid flow curve at temperature replaces it when held); chamber pressure rises only after the piston strokes to the kiss point (volume V_fill filled at low pressure), then the pressure ramps as the compliance (oil with entrained air at the effective bulk modulus β_eff(p, x_air,0) of §6, in parallel with the structural compliance C_struct of the cylinder, seal and plate compliance) is loaded: t_fill = V_fill/Q_mean + t_solenoid. Release: through the exhaust orifice under spring force. Reports hot (thin oil, max leakage) and cold (−20 °C: ν high, flow limited — long fills) values and the cold-shift feasibility (the classic "no 2nd gear cold" problem). Lumped 1-D model solved numerically (0.5 ms steps). *Source: Watechagit thesis; book ch. 7; open valve-body papers (L02-005 review). Confidence High (model), parameters calibration.*

   (S15.3) Δp = Q/K₁ + ρ Q²/(2 C_d² A²) (losses in series; K₁ from the passage geometry and ν(T)); V_fill = A_p s_kiss + V_dead; dp/dt = (Q_in − Q_out − A_p ds/dt)/(V/β_eff + C_struct) with β_eff at the absolute pressure p, and p ≥ (F_spring(s) + F_seal)/A_p as the pressure floor during the stroke

4. **Line-pressure schedule.** For each gear the governing element needs the required pressure p_req of (S15.4) (S12.1 inverted; the safety factor S_T multiplies the torque demand only, not the spring term); p_line(T_in) = max over applied elements + Δp_control (1–2 bar) — a rising line with a floor p_min per consumer at low torque for lubrication and control stability (the variator's floor from S16); modern units control each element's pressure directly (VFS per clutch) so p_line follows the highest demand. The sheet outputs the schedule and the regulator spring/solenoid characteristic. The regulator is ideal by default, p_line = p_set; for a mechanical regulator the optional droop applies, p_line = p_set − `CAL_S15_reg_droop` × (Q_reg − Q_ref) (bar per L/min, default 0), Q_reg the flow the regulator passes and Q_ref the hot-idle flow of step 1, Q_demand,idle (fable-3 §253). *Confidence High.*

   (S15.4) p_req = (S_T T_req/(n_f μ r_m) + F_spring − F_cf)/A_p

5. **Passages and pressure drops.** Darcy–Weisbach for drilled passages and valve-body channels with the fluid at temperature (laminar f = 64/Re at cold, turbulent otherwise); minor losses at bends/orifices; check the lube circuit reaches the far bearings at hot idle with ≥ 0.5–1 bar. *Confidence High.*

6. **Accumulators and damping.** Spring accumulators or orifice damping on the apply circuit shape the torque ramp; the sheet computes the pressure-time profile for an accumulator (piston area, spring rate, preload) and the resulting clutch torque ramp (to S12 energy). *Confidence High.*

7. **Cooler and lubrication split.** The converter/cooler circuit flow at the regulator's secondary stage; cooler Δp; the lube flow distribution by orifice sizes to shafts, planets and clutches (with the heat loads from S19 setting the minimum flow per consumer: Q ≥ P_heat /(ρ c_p ΔT_allow)). The oil temperature rise through a clutch pack is computed from this flow, ΔT_pack = P_fric/(ρ c_p Q_cool), feeding S19 (oil temperature) and S12 (plate temperature). *Confidence High.*

8. **Electric and off-axis pumps.** For hybrids/DCTs with electric auxiliary pumps (stop-start, EV creep): size the e-pump for the idle-stop budget and the leakage; the energy budget per stop-start event. *Confidence Medium.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S15_leak_clutch` | 0.5 L/min per rotating clutch at 10 bar, 100 °C; ×0.2 at 20 °C | typical seal leakage | leakage test on the valve body and rotating seals |
| `CAL_S15_leak_valve` | 0.1 L/min per spool at 10 bar hot | typical | — |
| `CAL_S15_eta_vol` | 0.90 hot idle, 0.95 at 2,000 rpm | pump supplier curves | pump test |
| `CAL_S15_eta_mech` | 0.85 | — | — |
| `CAL_S15_Cd` | 0.65 | orifice literature | flow bench |
| `CAL_S15_C_struct` | from the cylinder geometry, thin cylinder ΔV/Δp = π d³ l/(4 E t); S12 / S16 / user supply d, t, l, E | RULINGS round 7 §161(e); the variator cylinder at 30 bar is ≈ 15 × the oil's (L03-109 eq. 3.31 p. 92, Table A.2) | cylinder compliance test |
| `CAL_S15_beta_eff` | β_eff(p, x_air,0): 1/β_eff = 1/β_oil + x_air,0 (p_0/p)^(1/n_poly)/(p · n_poly), p absolute (the air-at-pressure form is the default); β_oil = 16,760 bar, x_air,0 entrained air fraction at p_0 = 1 bar, n_poly 1.0–1.4 (≈ 33 bar at 3 % air near atmospheric) | L02-057 p. 57 | x_air,0 = 0.6 % expecting 165 bar by L02-057 eq. 4.4 (Olivi's fitted effective modulus 167.6 bar, reduction factor 100, matched to a measured ramp) |
| `CAL_S15_reg_droop` | 0 bar per L/min (ideal regulator, p_line = p_set); optional droop for a mechanical regulator, against Q_ref = hot-idle flow of step 1 | practice | regulator flow–pressure test on the valve body |
| `CAL_S15_p_min` | 4.5 bar per consumer (the variator's from S16) | practice | — |
| `CAL_S15_dT_pack` | computed, ΔT_pack = P_fric/(ρ c_p Q_cool) with the step-7 flow; the mark holds the default Q_cool per pack, 2–5 L/min; feeds S19 (oil temperature) and S12 (plate temperature) | energy balance | pack outlet thermocouple |

## 7 Benchmark case

Fill case: L02-024 Appendix C (02E simulation parameters, pp. 208–210) prints the hydraulic-actuation parameters of the 02E; S15.3 run with them is compared with the thesis' fill simulation within 10 % (lane D maps the printed values to S15.3's inputs on the page image); where a needed parameter is not printed, only that part of the check is structural, and the report says so (round 7 §161(b)). The Appendix C values that are printed close on the spring floor: F_initial/A_N = 6.0 bar (K1, 2,700 N, 4.5 × 10⁻³ m²) and 2.2 bar (K2, 1,330 N, 6 × 10⁻³ m²), the held kiss pressures; the flow areas are not printed in Appendix C and no fill time is printed, so the fill comparison itself stays structural (L01-058 pp. 145–146 neglect fill and are not a fill case). β_eff(p, x_air,0) reproduces the L02-057 p. 57 points: ≈ 33 bar at 3 % air near atmospheric pressure and 165 bar at x_air = 0.6 % by L02-057 eq. 4.4 (167.6 bar is Olivi's fitted effective modulus at that air content). Cold fill at −20 °C is expected 3–8× the hot value: an illustrative band, reported INFO and not a pass/fail (spec owner, Fable 216(d)); the method test is the series-restriction form of S15.3 (§8). B3 (ZF 8HP) and B4: pump checks NOT_RUN until a pack holds displacement or line pressure.

## 8 Acceptance tests

- Flow budget sums; pump sizing inverse consistent.
- Orifice flow equation (series form of S15.3) vs a hand value.
- Fill simulation: with infinite supply and zero compliance, t_fill = V_fill/Q.
- Pump power over a constant-speed, constant-pressure cycle equals p Q t/η.
- Fill-time case from L02-024 Appendix C within 10 % (structural where the parameters are not printed, and the report says so); β_eff(p, x_air,0) at x_air,0 = 0.6 % gives 165 bar by L02-057 eq. 4.4 (p. 57); B3/B4 pump checks NOT_RUN until a pack holds displacement or line pressure.

## 9 Pitfalls and source conflicts

- Pump loss is pressure × *delivered* flow, not × demand: a fixed-displacement pump wastes everything the regulator dumps. This is the main spin-loss lever in ATs and the sheet must show it on the S18 map.
- Hot-idle sizing with a shift in progress is the binding case; sizing at 1,000 rpm hides it.
- Cold viscosity (ν at −20 °C of 2,000–10,000 mm²/s) limits flow through solenoids more than through the pump; fill-time predictions cold are only as good as the solenoid flow curve at that viscosity.
- Entrained air lowers the effective bulk modulus β by ~500× at 3 % air near atmospheric pressure (L02-057 p. 57), the reduction falling with pressure; pressure-rise rate predictions without an air fraction are optimistic.

## 10 Build notes

Module `s15_hydraulics.py`: `flow_budget()`, `size_pump()`, `pump_power_map()`, `line_pressure_schedule()`, `fill_release_sim()` (lumped model, explicit integration), `passage_dp_bar()`, `accumulator_profile()`, `cooler_lube_split()`, `epump_budget()`, `run()`. Workbook: `Cover`, `Inputs`, `FlowBudget`, `Pump` (power map chart), `LinePressure` (schedule chart), `Fill_<element>`, `Passages`, `CoolerLube`, `BetaEff`, `Accumulator`, `Benchmark`, `Calibrations`. The tab list is compared as a set, not in order (Fable 218).
