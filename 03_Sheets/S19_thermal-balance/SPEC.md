# S19 · Thermal balance — specification

Version 0.2.0 · 2026-11-08 · Stage 7 · Gate G3 · rulings round 8 applied [E] · rulings round 12 applied [E]

v0.2.0 (BACKLOG 278; RULINGS_2026-11-08_round12.md §278; applied by lane E 2026-11-08): (b) the §8 radiation line is replaced: the converged balance radiates ε σ A (T_h⁴ − T_amb⁴) within the solver tolerance (the network relinearises the secant coefficient each iteration), the fixed-linearisation deviation at ±20 K reported as INFO; the '2 % at ±20 K' line is withdrawn. (c)(d) §6 carries the builder-reading marks (basis 'builder reading', confidence Low): h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K, bay area share 0.5, h_bay 12.5 W/m²K, T_engine 90 °C, clutch→oil 150 W/K, motor→oil 100 W/K, motor capacity 9,600 J/K; the thermostat 80 °C (step 3) and the c_p values (Al 900, steel 480, oil about 2,000 J/kg K, §3) carry the spec as basis. (e) The cold-start warm-up time is an upper bound (engine and coolant held at ambient, so engine conduction and the oil–coolant exchanger do not warm the gearbox) and is labelled so; T_engine(t) and T_coolant(t) are optional input series, used when given. (f) The ageing factor is 2^((T − 100)/10) at every T, 100 °C the reference point and not a cut-off. (g) The launch energy is a labelled input; wiring S12's per-event energy and S13's converter heat through `Imports` is v1.1. (h) P_loss,mot+inv from S17's `synthetic_loss` stays labelled SYNTHETIC, and the motor-node temperatures are not design values until a motor map is held (S17 `CAL_S17_motor_loss_map`). (i) The thermostat is on/off in the transient and a duty factor in the steady state. (a) The tab set equals the §10 line with `Imports` ignored (confirmed, no change).

v0.1.1 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183; applied by lane E 2026-11-07): the motor/inverter node takes P_loss,mot+inv from S17; CAL_S19_T_oil_max for e-fluid (110–120 °C) stays CALIBRATE with the basis 'no held source'.

## 1 Purpose

Predicts the oil and component temperatures of the transmission: steady-state balance between heat generation (S18, S12, S13) and dissipation through the housing (convection, radiation, conduction to the engine/mounts) and the cooler; transient temperature on the worst-case missions (grade towing, repeated launches, track use, cold start warm-up); the cooler requirement; and the temperature inputs every other sheet needs (viscosity, bearing ΔT, clutch temperature, housing expansion).

## 2 Position in the chain

Inputs from: S18 (loss map), S12 (clutch heat per event), S13 (converter heat), S15 (cooler and lube flows), S02 (thermal worst-case mission, cycles), S20 (oil properties), S22 (housing geometry: area, material, wall thickness), user (ambient, airflow, engine-bay environment, cooler type).
Outputs to: S18 and S20 (oil temperature per operating point), S07 (bearing ΔT, operating viscosity), S12 (bulk oil temperature at the clutch), S23 (housing temperature for fits/clearance), S25 (thermal test definition), gate G3 (oil temperature limit met), book Part X.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| P_loss(t) or map | heat generation | kW | 0.5–5 (cars), 10+ at towing | S18, S12, S13 |
| P_loss,mot+inv | motor-plus-inverter heat for the motor/inverter node of an e-drive unit (S17 `synthetic_loss`, labelled SYNTHETIC until a motor map is held) | kW | — | S17 |
| A_h, ε, material | housing external area, emissivity, wall thickness | m², –, mm | 0.3–0.8 m²; 0.8 (painted Al); 4–6 mm | S22 |
| h_ext(v_air) | external convection coefficient vs airflow speed | W/m²K | 10 (still, engine bay) – 60 (underbody at 100 km/h) | `CALIBRATE` |
| T_amb, T_bay | ambient and engine-bay air temperature | °C | 40 (hot test), −30 (cold) ; bay +20–40 K | user |
| T_engine(t), T_coolant(t) | optional engine-block and coolant temperature series (default: engine `CAL_S19_T_engine`, coolant at ambient on a cold start) | °C | — | user |
| conduction | contact to engine block/bell-housing (area, gap conductance), mounts | W/K | 5–30 | `CALIBRATE` |
| oil | m_oil (fill), c_p (~2,000 J/kgK), ρ | kg, J/kgK | 1.5–9 kg | S20/S15 |
| m_housing, m_internals, c_p | thermal masses of housing (Al 900 J/kgK) and steel internals (480) | kg | 10–40; 20–60 | S22/S26 |
| cooler | type (oil–water in radiator tank, oil–air, oil–coolant plate), UA or effectiveness, coolant temperature, flow (S15) | W/K, °C | UA 50–300 W/K; coolant 90–105 °C | user |
| T_oil,max | permissible sustained oil temperature | °C | ATF/DCTF 130–140; manual GL-4 130; e-fluid 110–120; peak 150 | S20 `CALIBRATE` |
| missions | from S02: towing on grade, repeated launches, track lap, cold start WLTC | — | — | S02 |

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| T_oil,ss(T_in, n, gear, T_amb, v) | steady-state oil temperature map | °C | S18, S20, S07 |
| T_oil(t), T_housing(t), T_clutch(t) | transient temperatures on the missions | °C | gate G3, S12 |
| Q_cooler,req | cooler heat rejection required at the worst sustained case to hold T_oil,max; UA required | kW, W/K | design |
| warm-up curve | oil temperature vs time on a cold-start cycle; energy penalty of the warm-up (with S18) | °C vs s, kJ | S18, S27 |
| node temperatures | bearing, gear bulk, housing wall | °C | S07, S23 |
| limits | margin to T_oil,max and to the clutch limit per mission | K | gate G3 |

## 5 Method

1. **Lumped thermal network.** Nodes: oil (sump), internals (gears/shafts, lumped), housing wall, (optionally) clutch pack(s), (for e-drive units) a motor/inverter node whose heat input is P_loss,mot+inv from S17, with the heat input to the internals/oil nodes from S18 by source (mesh heat into gears → oil; bearing heat into shafts/housing; clutch heat into the pack; pump heat into oil). Conductances: internals→oil (splash/convection, large, ~200–1,000 W/K — `CALIBRATE`), oil→housing (internal convection: h_int A_int, 100–500 W/K), housing→ambient (h_ext A_h + radiation + conduction to engine/mounts), oil→cooler (flow m_dot c_p ε_cooler). Equations: C_i dT_i/dt = Σ_j G_ij (T_j − T_i) + P_i. Steady state: linear solve; transient: explicit/implicit integration at 1 s. *Source: open thermal-network papers (collections 05/18 — Changenet's thermal network for gearboxes, Durand de Gevigney; theses in collection 11), Naunheimer §11 (cited). Confidence High (method), conductances calibration.*

   (S19.1) C_i dT_i/dt = Σ_j G_ij (T_j − T_i) + P_i(T_oil, operating point)

2. **Housing dissipation.** Convection h_ext from the airflow: forced convection over a bluff body: h ≈ 5–8 v_air^0.6 … (W/m²K with v in m/s) for underbody flow — `CALIBRATE`; the engine-bay portion of the housing sees hot, slow air (T_bay, h ≈ 10–15); radiation q = ε σ A (T_h⁴ − T_amb⁴), carried in the network as a secant coefficient relinearised at each iteration so that the converged balance radiates exactly this law (h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K, `CAL_S19_h_ext`; bay area share 0.5 and h_bay 12.5 W/m²K, `CAL_S19_bay_fraction`, `CAL_S19_h_bay`); conduction to the engine block via the bell-housing flange (a significant sink for transverse manual boxes: the engine (T_engine 90 °C default, `CAL_S19_T_engine`; the lower edge of 90–110 °C) can *heat* the gearbox at light load and cool it at heavy load). *Confidence Medium-high.*

   (S19.2) Q_housing = h_ext A_ext (T_h − T_air) + ε σ A_ext (T_h⁴ − T_amb⁴) + G_cond (T_h − T_engine)

3. **Cooler.** Effectiveness-NTU: Q_cooler = ε_c m_dot_oil c_p (T_oil − T_coolant), ε_c = 1 − exp(−UA/(m_dot c_p)) for the one-fluid-dominant case (coolant side at ~constant T); required UA from the worst sustained mission at T_oil,max; thermostatic bypass logic (cooler active above 80 °C, `CAL_S19_thermostat`; on/off in the transient, a duty factor in the steady state) and the warm-up benefit of an oil–coolant heat exchanger (the coolant warms the oil first). *Confidence High.*

   (S19.3) Q_cooler = [1 − exp(−UA/(m_dot c_p))] m_dot c_p (T_oil − T_coolant)

4. **Steady-state map and coupling.** For each (T_in, n, gear) at the reference ambient, iterate with S18 (loss depends on viscosity, which depends on T_oil) to convergence; produce the T_oil map; the point where T_oil,ss exceeds T_oil,max defines the sustained-load limit (e.g. "continuous 180 km/h at 40 °C needs a cooler of UA ≥ X").

5. **Missions.** (a) Towing on grade from S02: sustained high load at low airflow — the sizing case for the cooler; (b) repeated launches: clutch node temperature with S12's per-event energy (a labelled input in v1.0; wiring S12 and S13 through `Imports` is v1.1) and inter-event cooling; (c) track/racing: full-load cycles; (d) cold start at −7 °C and −30 °C: warm-up time to 60/80 °C, extra loss energy during warm-up (S18 with the viscosity at each step) — a WLTC cold-start penalty quantified; with the engine and coolant held at ambient the warm-up time is an upper bound and is labelled so, T_engine(t) and T_coolant(t) being optional input series used when given; (e) hot soak after shut-down (temperature rise of the oil from the housing's stored heat — relevant to seals and fluid life). *Confidence High (method).*

6. **Component temperatures.** Bearing inner-ring temperature ≈ T_oil + ΔT (S07's input: 5–15 K above oil at speed — from the network's shaft node); gear bulk temperature for scuffing (S04 θ_M approximation from θ_oil + a fraction of the flash: ISO/TS 6336-20's X_S method) — the sheet supplies θ_oil and the housing/shaft node temperatures.

7. **Fluid life (indicative).** Arrhenius-type ageing: relative oxidation rate 2^((T − 100)/10) at every T, 100 °C the reference point and not a cut-off (an hour at 80 °C counts 0.25 h); the time-at-temperature histogram over the duty cycle → an equivalent hours-at-100 °C figure, compared with the fluid's rated life (`CALIBRATE`); drives the service-interval or "filled for life" claim.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S19_h_ext` | h_ext(v) = 15 + 30 (v/27.78)^0.6 W/m²K (15 still, 45 at 100 km/h underbody; forced part 6.12 v^0.6 at 27.78 m/s, inside step 2's 5–8 v^0.6) | builder reading; Low | thermocoupled vehicle test (oil and housing temperatures vs speed) |
| `CAL_S19_G_int` | internals→oil 500 W/K; oil→housing 300 W/K | thermal-network literature | rig warm-up test |
| `CAL_S19_G_cond` | 15 W/K to engine | — | vehicle test |
| `CAL_S19_T_bay` | T_amb + 30 K | typical | vehicle test |
| `CAL_S19_T_oil_max` | 130 °C sustained, 150 peak (ATF/DCTF); e-fluid 110–120 °C | fluid supplier; e-fluid band: no held source | — |
| `CAL_S19_ageing` | factor 2^((T − 100)/10) at every T, 100 °C the reference | oil chemistry rule; Low | fluid analysis |
| `CAL_S19_bay_fraction` | 0.5 (engine-bay share of the housing area) | builder reading; Low | vehicle test |
| `CAL_S19_h_bay` | 12.5 W/m²K (inside step 2's 10–15) | builder reading; Low | vehicle test |
| `CAL_S19_T_engine` | 90 °C (lower edge of step 2's 90–110 °C) | builder reading; Low | vehicle test |
| `CAL_S19_G_clutch` | clutch→oil 150 W/K | builder reading; Low | rig test |
| `CAL_S19_motor_node` | motor→oil 100 W/K; motor capacity 9,600 J/K; motor-node temperatures not design values until a motor map is held (S17 `CAL_S17_motor_loss_map`) | builder reading; Low | motor rig thermal test |
| `CAL_S19_thermostat` | 80 °C | step 3 | — |
| `CAL_S19_c_p` | Al 900, steel 480, oil about 2,000 J/kg K | §3 typicals | — |

## 7 Benchmark case

Argonne D3 vehicle tests log transmission oil temperature on the standard cycles for many vehicles (B7 Jatco/Toyota, B8, B9 when fetched — the D3 site was blocked for agents; a hand download on the user's machine is queued): check (a) steady-state oil temperature on the HWFET at 25 °C ambient within 10 K of measured, (b) the warm-up curve on a cold-start UDDS within 20 % of the measured time to 60 °C. Until those are fetched: (c) a published thesis/rig warm-up curve from collection 11/05 reproduced within 20 % with fitted conductances; (d) sanity: a manual gearbox at 100 km/h steady at 25 °C reaches 70–90 °C; an AT without cooler at towing would exceed 140 °C (so coolers exist) — plausibility bands logged.

## 8 Acceptance tests

- Steady-state linear solve equals the transient's long-time limit.
- Energy conservation: integrated heat in − out = Σ C ΔT over a transient.
- Cooler ε-NTU limits: UA → 0 gives Q → 0; UA → ∞ gives Q → m_dot c_p ΔT.
- Radiation: the converged balance radiates ε σ A (T_h⁴ − T_amb⁴) within the solver tolerance; the deviation of a fixed linearisation over ±20 K is reported as INFO.
- Benchmark (c) within 20 %.

## 9 Pitfalls and source conflicts

- Oil temperature is not uniform: the sump may read 20–30 K below the clutch-pack outlet; the sheet's "oil" node is the sump/bulk, and S12 holds the local clutch temperature.
- Heat to the engine block can be either sign; forgetting it over-predicts gearbox warm-up time on transverse installations.
- Cooler sizing on the hot-idle case vs the towing case: towing governs for ATs/DCTs; for manuals the governing case is track/mountain descent with engine braking? — engine braking loads the gearbox little; mountain *ascent* towing governs.
- Fluid ageing rules are indicative; "filled for life" claims rest on the supplier's oxidation tests, not on the sheet.

## 10 Build notes

Module `s19_thermal.py`: `ThermalNetwork` (nodes, conductances), `steady_state()`, `transient()`, `housing_dissipation()`, `cooler()`, `coupled_map()` (with S18), `missions()`, `component_temperatures()`, `fluid_life()`, `run()`. Workbook: `Cover`, `Inputs`, `Network`, `SteadyMap` (chart), `Missions` (curves), `Cooler`, `WarmUp`, `FluidLife`, `Benchmark`, `Calibrations`.
