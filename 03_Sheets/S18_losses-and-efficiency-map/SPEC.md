# S18 · Losses and efficiency map — specification

Version 0.3.4 · 2026-11-08 · Stage 7 · Gate G3 · rulings round 6 applied [E] · rulings round 8 applied [E] · rulings round 9 applied [E] · rulings fable-3 applied [E] · rulings fable-4 applied [E]

v0.3.4 (BACKLOG 274(b); RULINGS_2026-11-07_fable-4.md §274; applied by lane E 2026-11-08): the four churning regimes are L09-105 pp. 59–60 (eqs. 34–43), as S18 follows; the name L04-030 in fable-3 §258 ('as L04-030 prints them') was the wrong ID and is recorded in ERRATA, not against S18. `CAL_S18_churn_transition` is still the builder mark, unruled. No body change.

v0.3.3 (BACKLOG 258; RULINGS_2026-11-07_fable-3.md §258; applied by lane E 2026-11-07): (a) the seal loss keeps d²: a lip seal's torque scales with the lip length (∝ d) times the contact radius (∝ d), so P ∝ d² n, the ISO/TR 14179-2 form; L04-030 eq. 10 prints d¹ (P_s = 7.69 × 10⁻⁶ d_a n_a), recorded in ERRATA as a probable print error with that dimensional argument; (b) churning takes the four regimes of the held source in place of the two Changenet–Velex 2007 regimes; the held page that prints them is L09-105 pp. 59–60 eqs. 34–43 (regimes in γ = ω²(R_p b m)^(1/3), below 750 and above 1,250 m²/s, and in Re_c, 4,000), not L04-030, whose pages print the seal estimator and the windage form only (the ruling's name L04-030 for the source was the wrong ID, v0.3.4); (c) `CAL_S18_churn_transition` (builder mark, C_m linear in γ between 750 and 1,250, continuous) is kept as built and listed in §6, not ruled. (b)–(g) of BACKLOG 258 other than the seal and the regimes stand as built.

v0.3.2 (BACKLOG 257; SPEC_CONVENTIONS 'Built means', 'Imported results'; RULINGS_2026-11-07_fable.md §218; applied by lane E 2026-11-07): §10 workbook tab line gains the Imports tab (S18 imports S03 geometry() and S15 eta_vol()/eta_pump() results); no method change.

v0.3.1 (BACKLOG 216(c) (RULINGS_2026-11-07_fable.md §216(c); RULINGS_2026-11-02_round7.md §161(c); applied by lane E 2026-11-07)): step 5 reads η_pump = η_vol η_mech from S15 (S15.2 now divides by η_vol η_mech and outputs η_pump).

v0.3 (rulings 2026-11-07 round 8, RULINGS_2026-11-07_round8.md §183, round 7 §161(c); applied by lane E 2026-11-07): electrical-branch loss P_loss,el = P_el (1 − η_el) with η_el from S17, two maps for a DHT (motor and generator); CAL_S18_reaction_loss, zero-speed reaction torque loss, an empty cell (L10-018 pp. 8, 12 say the loss exists and give no number); mode-change swing check by reference to S14 step 10.

v0.2.1 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §153(b); applied by lane E): 153(b) step 5: the variator pump power is the S16 clamping pressure times the flow over the pump efficiency, P = p_clamp Q/η_pump, replacing the bare S16 map entry for the pump part; an electrical-branch loss term, from the branch efficiency η_el (S17), is added for DHT/CVT hybrids.

v0.2 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 66d: seal-loss formula attributed to ISO/TR 14179-2 via the held reproduction L04-030 eq. 10 (Martins et al. 2005).

## 1 Purpose

Computes the power loss of the whole transmission as a map over input torque, speed and gear, from physical sub-models: gear mesh (load-dependent), gear churning/windage (no-load), rolling-bearing friction, seals, open-clutch drag, pump and hydraulic losses, converter slip, CVT variator losses; integrates them over the duty cycle to the energy or fuel impact, and ranks the levers. Supplies the heat input to S19 and the driveline efficiency S01 assumes.

## 2 Position in the chain

Inputs from: S03 (geometry), S02 (time at (T, n, gear)), S07 (bearings, loads), S12 (drag maps), S13 (converter), S15 (pump map), S16 (variator map), S17 (EV motor map, for the unit-level map), S20 (viscosity vs temperature), S19 (oil temperature; iteration), user (seals, housing geometry, oil level).
Outputs to: S19 (heat generation per node), S01 (η_dl per gear), S17 (gearbox loss map), S26 (efficiency benchmark), gate G3, book Part X (architectures compared), benchmark checks against ANL/ORNL maps.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| pairs | per mesh: z, m_n, β, b, ε_α, ε_1, ε_2 (approach/recess), R_a, d, u | — | — | S03 |
| T_in, n_in, gear | operating point or map grid | Nm, rpm | — | S02 |
| oil | ν(T), ρ, type (mineral/synthetic), level/immersion depth per gear h_i, sump volume | mm²/s, kg/m³, mm | — | S20 |
| bearings | type, d_m, loads per point (S07), SKF model constants | — | — | S07 |
| seals | number, shaft diameter, type (PTFE/elastomer), pressure | — | — | user |
| drag | open-element drag maps | Nm vs rpm | — | S12 |
| pump | P_pump(n, p) map | kW | — | S15 |
| converter | η(SR), lock-up schedule | — | — | S13 |
| variator | η_var map; clamping pressure p_clamp and clamping flow Q_CVT | —; bar, L/min | — | S16 |
| X_L | lubricant factor for mesh friction (additive effect) | – | 1.0 mineral, 0.8–0.9 synthetic with friction modifiers | `CALIBRATE` |
| electrical branch | η_el(T, n), motor-plus-inverter efficiency of a DHT/CVT hybrid (electrical-branch loss term of step 5; two maps for a DHT, motor and generator) | – | — | S17 |
| housing | approximate internal geometry for churning (gear immersion, clearance to walls, oil guides) | — | — | user `CALIBRATE` |

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| P_loss,total(T, n, gear) and the breakdown by source | loss map | kW | S19, report |
| η(T, n, gear) | efficiency map | – | S01 (η_dl), S17 |
| E_cycle, share by source | cycle energy loss and the pie by source | kJ, % | gate G3, S26 |
| ΔFC, ΔCO₂ | fuel/energy impact: Wh/km or g CO₂/km per cycle | — | gate G3, S27 |
| no-load drag T_0(n, T_oil) | spin-loss torque at the input (measurable on a rig) | Nm | S19, S25 (test target) |
| lever ranking | sensitivity of E_cycle to oil level, viscosity grade, bearing type, clutch gap, pump type | % | design |

## 5 Method

1. **Mesh (load-dependent) loss — Ohlendorf/Niemann.** P_VZP = P_in μ_mz H_V with the gear loss factor H_V = π (u+1)/(z_1 u cos β_b) (1 − ε_α + ε_1² + ε_2²) and the mean coefficient of friction μ_mz by the Schlenk equation (ISO/TR 14179-2 form): μ_mz = 0.048 (F_bt/b /(v_ΣC ρ_redC))^0.2 ν_oil^(−0.05) R_a^0.25 X_L, with F_bt the tangential load on the base cylinder, v_ΣC the sum velocity at the pitch point, ρ_redC the reduced radius of curvature at the pitch point, ν in mm²/s, R_a in µm (arithmetic mean of both flanks). The FZG review L05-098 (now held) compares the calculation approaches for μ_mz; adopt Schlenk as the default and keep Michaelis/Doleschel options. *Source: ISO/TR 14179-2 as reproduced in Niemann/Winter and open sources; L05-098. Confidence High.*

   (S18.1) P_VZP = P_in μ_mz H_V; H_V = π (u+1)/(z_1 u cos β_b) (1 − ε_α + ε_1² + ε_2²)
   (S18.2) μ_mz = 0.048 [F_bt/(b v_ΣC ρ_redC)]^{0.2} ν^{−0.05} R_a^{0.25} X_L

2. **Gear churning (no-load) — Changenet & Velex.** Dimensionless drag torque C_m = T_ch /(½ ρ ω² S_m r_p³) with the regime-dependent correlations: for Re (based on the pitch radius) and the Froude number Fr = ω² r_p /g, immersion h/d_p, the volume ratio V_0/d_p³ — the sheet implements the four regimes the held source prints (L09-105 pp. 59–60 eqs. 34–43: γ = ω²(R_p b m)^(1/3) below 750 and above 1,250 m²/s, and Re_c about 4,000; fable-3 §258), replacing the two Changenet–Velex 2007 regimes, with their coefficients, and the FZG (Mauz) alternative; splash-lubricated layshaft boxes at 2,000–6,000 rpm: churning + windage can be 30–60 % of the no-load loss. Air–oil mist/windage at high speed (EV) by the Diab/Townsend windage correlations as an option. *Source: Changenet & Velex, Changenet et al. (open versions in collection 05/07/18 where held — otherwise cited), Mauz (cited). Confidence Medium-high (the correlations are empirical; housing geometry effect is `CALIBRATE`).*

   (S18.3) T_ch = ½ ρ ω² S_m r_p³ C_m(Re, Fr, h/d_p, V_0/d_p³)

3. **Bearings — SKF four-term model.** M = φ_ish φ_rs M_rr + M_sl + M_seal + M_drag, with rolling friction M_rr = G_rr (ν n)^0.6, sliding M_sl = G_sl μ_sl, the inlet-shear and kinematic-replenishment reduction factors φ_ish, φ_rs, and the oil-bath drag M_drag (for bearings immersed); G_rr and G_sl from the bearing type/size and loads (SKF catalogue formulas and constants R1…, S1…, public). Alternative: Palmgren simple model M = M_0 + M_1 for cross-check. *Source: SKF catalogue (free from rightsholder; collection 07 — held as L07 row or cited), Schaeffler BEARINX documentation. Confidence High.*

   (S18.4) M_bearing = φ_ish φ_rs M_rr + M_sl + M_seal + M_drag

4. **Seals.** Empirical: P_seal = f(d) n with a per-seal torque from supplier correlations (Simrit/Freudenberg: T_seal ≈ 0.0035 d² × … or the lip-seal formula P = 7.69 × 10⁻⁶ d² n (W, d in mm, n in rpm), which is the ISO/TR 14179-2 seal term: the torque of a lip seal scales with the lip length (∝ d) times the contact radius (∝ d), so P ∝ d² n; L04-030 eq. 10 reproduces it from Martins et al. 2005 with d¹, a probable print error recorded in ERRATA; the TR itself is cited, not held) — `CALIBRATE` per seal type (PTFE seals ~50 % lower). *Confidence Medium-high.*

   (S18.5) P_seal ≈ 7.69 × 10⁻⁶ d_shaft² n per elastomer lip seal (ISO/TR 14179-2 form; L04-030 eq. 10 prints d¹, ERRATA)

5. **Clutch drag, pump, converter, variator.** From S12 (open elements at their relative speeds per gear), S15 (pump power at the line pressure schedule for the point), S13 (converter slip loss when unlocked), S16 (variator efficiency map). The variator pump power is the S16 clamping pressure times the flow over the pump efficiency, P_pump,var = p_clamp Q_CVT/(600 η_pump) (kW with bar and L/min). For DHT/CVT hybrids an electrical-branch loss term P_loss,el = P_el (1 − η_el), with η_el from S17 (one map per machine, two for a DHT), joins the sum. Zero-speed reaction torque loss: `CAL_S18_reaction_loss` (empty; L10-018 pp. 8, 12). For a mode change the machine speed swing is taken from S14 step 10. The sheet sums them by gear with the applied-element table from S14.

   (S18.6) P_pump,var = p_clamp Q_CVT/(600 η_pump), η_pump = η_vol η_mech read from S15

6. **Total and map.** P_loss = Σ sources at each (T_in, n_in, gear, T_oil); η = (P_in − P_loss)/P_in; the grid: T 0–T_max in 10–20 steps, n idle–n_max in 10–20 steps, per gear; oil temperature from S19 (iterate: S18 → S19 → S18 until the oil temperature converges within 2 K for a steady point; for cycles, use the S19 transient). No-load torque T_0(n) at T_in = 0 is the rig-measurable quantity (spin loss) and is reported separately with its breakdown.

7. **Cycle energy and fuel impact.** E_cycle = Σ_bins P_loss(bin) t(bin) from S02's time-at-point table; fuel: for an ICE, the marginal fuel per unit of transmission loss is BSFC(T, n)/(1 − …) — approximate with the engine's marginal BSFC at the operating point (user map) or a rule (1 % transmission efficiency ≈ 0.6–1.0 % fuel on WLTC, `CALIBRATE`); for EVs, Wh/km directly. Report also the share of each source over the cycle and at the three dominant points (urban crawl, 50 km/h, highway). *Confidence High (arithmetic), fuel sensitivity Medium.*

8. **Lever ranking.** One-at-a-time sensitivities: oil level ±10 mm, viscosity grade (75W vs 70W), bearing type (taper → ball/needle), clutch gap +0.1 mm, pump fixed → variable, lock-up earlier, X_L (friction-modified oil) — the table a programme uses to decide efficiency measures.

### Symbols used in the method text

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| p_clamp | variator clamping pressure | bar | — (S16) |
| Q_CVT | clamping flow of the variator | L/min | — (S16/S15) |
| η_pump | pump efficiency (overall), η_vol η_mech, read from S15 (S15.2 output) | – | — (S15 map) |
| P_pump,var | variator pump power | kW | — (computed, S18.6) |
| η_el | efficiency of the electrical branch of a DHT/CVT hybrid | – | — (S17) |

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S18_XL` | 1.0 mineral GL-4; 0.85 synthetic ATF/DCTF with FM | FZG data (L05-098, L05-011) | FZG efficiency test with the programme oil |
| `CAL_S18_churn_transition` | C_m linear in γ between 750 and 1,250 m²/s, continuous (builder mark, BACKLOG 258(c), not ruled) | L09-105 pp. 59–60 | spin-loss rig |
| `CAL_S18_churn_geometry` | Changenet default (free gear in a bath) | correlation basis | spin-loss rig at 3 oil levels and temperatures |
| `CAL_S18_seal` | ISO/TR 14179-2 seal formula via L04-030 | — | seal supplier data / rig |
| `CAL_S18_fuel_sens` | 0.8 % fuel per 1 % efficiency | typical | vehicle test/sim |
| `CAL_S18_windage` | off below 30 m/s | — | high-speed rig |
| `CAL_S18_reaction_loss` | none (visible empty cell) | zero-speed reaction torque loss exists (L10-018 pp. 8, 12), no number given | DHT rig at standstill under reaction torque |

## 7 Benchmark case

Where ANL/ORNL measured maps exist in the packs: B8 (2010 Prius transaxle efficiency map from ORNL, held in collection 10 as the 2010 Prius evaluation), B7 (Argonne vehicle-level CVT data if fetched), B9 (Model 3 when the ORNL report is fetched). Checks: the sheet's gearbox loss at three measured points (low/mid/high speed at mid torque) within 25 % of the measured gearbox-only loss (where the measurement separates it) or the whole-unit efficiency within 3 points when combined with S17's motor map. Also: (a) a published FZG no-load spin-loss measurement (collection 05/07) reproduced within 30 % by the churning + bearing + seal sum with default coefficients; (b) H_V and μ_mz for the Niemann worked example reproduced to 1 %; (c) SKF catalogue friction example to 1 %. Manual gearbox plausibility: B1/B2 full-load efficiency in 4th/direct 96–98 %, in 1st 94–96 %, no-load drag at 2,000 rpm hot 0.5–2 Nm.

## 8 Acceptance tests

- H_V for a spur pair with ε_1 = ε_2 = ε_α/2 reproduces the textbook value.
- μ_mz scaling exponents reproduced (double the load → ×1.15).
- Changenet C_m continuous across the regime boundary (or the transition rule documented).
- SKF model example to 1 %.
- Map integrates to the cycle energy of a constant-loss case exactly.
- Lever table sums are consistent with the map.

## 9 Pitfalls and source conflicts

- Mesh loss uses the base-cylinder tangential load and the *sum* velocity at the pitch point; using the pitch-line velocity instead changes μ_mz by (2 sin α)^0.2.
- Churning correlations are for a single gear in a bath; a gearbox with oil guides, baffles or dry-sump behaves differently by 2×. Treat churning as a calibration-heavy term and measure spin loss early (the first rig test in any programme).
- Bearing friction at low temperature is dominated by M_rr ∝ ν^0.6: cold-start losses (−10 °C) are 5–10× hot; the cycle must include the cold start phase (WLTC is cold-start).
- No-load losses are speed-dependent, load losses are torque-dependent: an 8-speed AT's efficiency curve is flat in torque but falls at low torque where no-load dominates — exactly the region where cars drive. The map must be presented over the customer region, not just at full load.
- ISO/TR 14179-1 (AGMA) and -2 (DIN) differ in several terms; the sheet uses -2's mesh model and -2's seal formula and states so.

## 10 Build notes

Module `s18_losses.py`: `mesh_loss()`, `churning()`, `windage()`, `bearing_friction_skf()`, `seal_loss()`, `sum_losses()`, `loss_map()`, `no_load_torque()`, `cycle_energy()`, `fuel_impact()`, `lever_ranking()`, `run()`; iteration with S19 via a `thermal_coupling()` helper. Workbook: `Cover`, `Inputs`, `Mesh`, `Churning`, `Bearings`, `Seals`, `Elements_Pump`, `Map_<gear>` (charts), `NoLoad`, `Cycle` (pie), `Levers`, `Imports`, `Benchmark`, `Calibrations`.
