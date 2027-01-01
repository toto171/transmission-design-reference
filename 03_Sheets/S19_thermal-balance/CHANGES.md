# S19 Thermal balance — build changes

## v0.1.1 · 2026-11-08 · [A] round 12 stage 3, to SPEC v0.2.0 (RULINGS_2026-11-08_round12.md §278)

No output value changes; the §8 radiation test, the mark bases, the labels and the Benchmark tab change.
- (b) §8 radiation: the acceptance row is now the converged-balance identity, network radiation against ε σ A (T_h⁴ − T_amb⁴) at the converged housing temperature, worst 8.9e-16 over the base and the two towing balances (tolerance 1e-9, the solver stops at |ΔT_h| < 1e-12 K); `steady()` returns it as `radiation`, and the Network tab carries it live. The 4 ε σ T_m³ against secant row (0.18 %) and `h_rad_mean()` are removed with the withdrawn '2 % at ±20 K' line; the fixed linearisation about 85 °C over ±20 K stays INFO (10.2 %, `fixed_linearisation_deviation()`).
- (c)(d) §6 marks under the names already in the code: h_ext, bay share, h_bay, T_engine, clutch→oil, motor node carry 'builder reading; Low' and are spec marks now (`added_by_builder` false); thermostat basis 'step 3', c_p '§3 typicals'. h_ext keeps 27.78 m/s as 100/3.6 exactly. Found while testing: §6 and §278(c) call 6.12 v^0.6 the forced part; 6.12 is the whole h at 27.78 m/s and the forced part is 4.08 v^0.6, below step 2's 5–8 (ERRATA 2026-11-08, BACKLOG 299(b)); the ruled form is unchanged.
- (e) Cold start: the warm-up times are labelled upper bounds (module `label`/`upper_bound`, WarmUp tab, Benchmark INFO rows); `transient()` takes optional `T_engine_fun` and `T_coolant_fun`, `series_fun()` turns a (t, T) series into one, and `run_case()['cold_series']` carries optional per-ambient series (none in the case).
- (f) Ageing 2^((T − 100)/10) at every T, 100 °C the reference (test: 1 h at 80 °C = 0.25 h). (g) Launch energy labelled an input; S12/S13 through Imports is v1.1. (h) P_loss,mot+inv and the motor-node temperature labelled SYNTHETIC on Imports, Network and in `component_temperatures()`. (i) Thermostat on/off in the transient, duty factor in the steady state, as built and now stated.
- Benchmark tab: deviation and status cells live (Fable-2 §236(e), the S16/S18 pattern), with a recalculation test. Tab-set test reads the first 'Workbook:' line inside §10. §7(d) manual box 68.1 °C against 70–90 °C stays FAIL as logged (ERRATA 2026-11-07, test expectedFailure); inputs not changed.
- Open: BACKLOG 299 (bearing-heat split between shafts and housing; the h_ext forced coefficient).

## v0.1.0 · 2026-11-07 · [A] first build from SPEC v0.1.1

Built from SPEC.md v0.1.1 with RULINGS round 8 §183 (motor/inverter node takes P_loss,mot+inv from S17; CAL_S19_T_oil_max e-fluid band stays CALIBRATE, basis 'no held source') and the Imports rule (SPEC_CONVENTIONS 'Built means', RULINGS_2026-11-07_fable-3.md section B).

Files: `s19_thermal.py`, `benchmark_cases.py`, `run_benchmark.py`, `export_workbook.py`, `make_schema.py`, `schema.json`, `tests/test_s19.py`, `S19_thermal-balance.xlsx`.

Workbook: the SPEC §10 tabs (Cover, Inputs, Network, SteadyMap with chart, Missions, Cooler, WarmUp, FluidLife, Benchmark, Calibrations) plus `Imports` (allowed beyond the SPEC list). Live formulas on Inputs, Network (steady balance by the hand reduction of the topology, 24 radiation iterations), SteadyMap (same block per grid point), Cooler (ε-NTU, sizing at T_oil,max), Missions/WarmUp/FluidLife (figures read from the value traces). Simulation traces (Missions, WarmUp) are value tables. The LibreOffice agreement test passes cell by cell on the figures it covers.

Imports (no other sheet's engine is re-implemented): S18 `point_loss()` at each balance's converged T_oil (viscosity from S20 `walther_fit()`/`viscosity()`), S15 `pump_power_kW()`/`eta_vol()`, S17 `synthetic_loss()` for P_loss,mot+inv. S17 holds no motor map; `synthetic_loss` is its labelled TEST FIXTURE, so the motor/inverter heat of the illustrative case is SYNTHETIC. Run ids by `sheetkit.run_id`.

Built as written, with these readings (BACKLOG row of this date holds each open point):
- Network nodes: oil, internals, housing, clutch, motor/inverter; sinks: underbody convection, linearised radiation, bay convection, engine conduction, cooler. Source split: S18 mesh and bearing heat into the internals node, churning and seal heat and S15 pump heat into the oil.
- Radiation uses the secant coefficient ε σ (a + b)(a² + b²), relinearised each iteration, so the converged balance radiates exactly ε σ A (T_h⁴ − T_a⁴). The SPEC §8 "within 2 % at ±20 K" is read as the 4 ε σ T_m³ form against the secant at |T_h − T_amb| = 20 K (0.18 %); the other reading (a fixed linear flux about T_op against T⁴ at T_op ± 20 K, 10 %) is logged INFO.
- h_ext(v) = 15 + (45 − 15)(v/27.78)^0.6 joins the §6 anchors with the step-2 exponent (builder rule).
- Builder CALIBRATE marks (no source in the SPEC): bay area share 0.5, h_bay 12.5, T_engine 90 °C (the lower edge of the SPEC's 90–110), clutch→oil 150 W/K, motor→oil 100 W/K and motor capacity 9,600 J/K, thermostat 80 °C as a steady-state duty factor, c_p of steel/Al/oil.
- Thermostat: on/off above 80 °C in the transient; in the steady state the duty that holds T_oil at 80 °C (the time-average of the on/off chatter).
- Cold start: engine and coolant held at the ambient temperature (no warm-up trajectory in the SPEC). The 60 °C time is not reached in 3,600 s for the illustrative load, so the figure is 'not reached'.
- Fluid life: 2^((T − 100)/10) applied at every T (Arrhenius form), not only above 100 °C.
- S12 (clutch heat per event) and S13 (converter heat) are not called; the launch energy is an illustrative input labelled as such.

Benchmark (results/S19.json): method/acceptance checks PASS (steady = transient limit 5e-8 K; energy closure 2e-15; cooler limits; hand reduction = matrix solve 2e-13 K; UA round trip). §7(d) plausibility: manual-box band 70–90 °C FAIL at 68.1 °C (low-loss S18 stand-in; ERRATA row, test expectedFailure); AT without cooler at towing 390 °C PASS. §7(a)(b)(c) NOT_RUN (no D3 record, no held thesis curve).
