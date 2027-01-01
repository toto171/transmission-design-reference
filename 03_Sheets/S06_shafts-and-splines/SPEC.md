# S06 · Shafts and splines — specification

Version 0.4.3 · 2026-11-07 · Stage 5 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 9 applied [E]

v0.4.3 (BACKLOG 218, 194 (Fable 218, RULINGS_2026-11-07_fable.md; RULINGS_2026-11-07_round9.md 'Lane E, per spec'; applied by lane E 2026-11-07)): the §10 tab line lists the built workbook (`Inputs`, `DIN743`, `CriticalSpeed`, `Prelim` added); tab lists compare as sets; local-use line (§166, §194(c)).

v0.4.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §109, §93; applied by lane E): §109 (a) press-fit smoothing 0.4 (R_z,shaft + R_z,hub), DIN 7190:2017 as reproduced in L07-014 p. 624; (b) DIN 743-2 G'_σ applied without a d/D cut-off (as C07-028 does); (c) hub stiffening off, CAL_S06_hub_stiffening = 0, until a source is held; (d) K_2F and γ_F = 1.0 (no credit), as CAL marks; (e) the 0.5 × 10⁶ taper-roller limit of L05-075 quoted in the v0.2 line below is DN on the bore, not n·d_m. §93 the symbols of the method text are in the symbol tables.

v0.4 (ruling 2026-11-02 round 3, DECISION_LOG): BACKLOG 79b: one spline-pressure mark (CAL_S06_p_spline, defaults 100 MPa sliding / 180 MPa fixed inside the 60–100 / 150–200 bands).

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 57/60: k_φ in step 8 prose; CAL_S06_ncrit_margin and CAL_S06_p_spline listed in §6.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): symbols per NOTATION v0.2 (φ_tw twist, φ_sh(x) slope, k_φ spline load share, S_st, n_sh,max); the 0.7 n_c margin and the spline allowables are marked practice/cited; bearing speed limits (n·d_m) take the held values (L10-084/L10-074: 1.8 × 10⁶ conventional, 2.1 × 10⁶ EV ball bearings; L05-075: 0.5 × 10⁶ taper) wherever the sheet quotes them.

## 1 Purpose

Sizes and checks every shaft of the gearbox: static and fatigue strength under combined bending and torsion with the DIN 743 method, deflection and slope at each mesh (the input S05 needs), critical speeds for high-speed shafts, press-fit and spline joints, and keyways. Works gear by gear, since each engaged gear changes the load positions.

## 2 Position in the chain

Inputs from: S03 (mesh forces and positions along each shaft, per gear), S02 (torque spectrum and overload events per gear), S07 (bearing positions and radial stiffness), S24 (shaft steel and surface condition), user (shaft geometry: stepped diameters, lengths, fillets, grooves, bores).
Outputs to: S05 (slope and deflection at each mesh per torque), S07 (bearing reaction loads per gear and torque, for the spectrum), S23 (shaft axial stack), S21 (shaft bending modes), S22 (bearing loads into the housing).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| shaft model | segments (d_outer, d_inner, L), bearing positions and stiffness, gear positions | mm, N/mm | — | user / S07 |
| F_t, F_r, F_a, d_w | mesh forces and working diameters per gear | N, mm | — | S03 |
| T(k), spectrum | torque per gear with bins | Nm | — | S02 |
| material | R_m, R_p0.2, σ_bW, τ_tW (DIN 743-3 values or steel data sheet), surface hardness | MPa | 20MnCr5 case-hardened core: R_m 1,000–1,300 | S24 |
| notches | fillet radii r/d, grooves, cross holes, spline run-outs, press-fit seats | — | — | user |
| E, G | moduli | MPa | 210,000; 81,000 | const |
| n_max | maximum shaft speed | rpm | — | S01 |
| press fits | hub/shaft diameters, lengths, interference, friction | mm, µm, – | — | user, S23 |
| splines | DIN 5480 designation (d, m, z), length, fit | — | — | user |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes n_max (global n_sh,max), θ(x) (global φ_sh(x)) and S_S (global S_st).

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes k (global k_SN), L (L_j), m (m_sp), Δ and Δ_eff (Δ_pf, Δ_pf,eff).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| M_b(x), T(x), F_a(x) | bending moment (two planes), torque and axial force diagrams per gear | Nm, N | report |
| y(x), θ(x) | deflection and slope in two planes; values at each mesh | µm, µrad | S05 |
| R_A, R_B | bearing reactions per gear and torque (radial two components, axial) | N | S07 |
| S_D, S_S | DIN 743 fatigue and static safety at each critical section per gear (spectrum-based via equivalent amplitudes) | – | gate G3 |
| n_crit | first bending critical speed per shaft | rpm | gate G3 (EV shafts) |
| p_fit, T_fit, S_fit | press-fit pressure, transmissible torque, safety; hub stress | MPa, Nm, – | S23 |
| p_spline, S_spline | spline flank pressure and safety; shear | MPa, – | gate G3 |
| d_min,prelim | preliminary diameters from torsion rule | mm | layout |

Symbols used in the method text (§5) and not listed above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| T_max | maximum torque at the shaft | Nm | S02 |
| τ_allow | allowable torsional stress for the preliminary diameter | MPa | 100–150 (case-hardened) |
| d_o, d_i | outer and inner diameter of a hollow shaft | mm | user |
| d | shaft diameter at the section or fit | mm | user |
| q(x) | distributed load on the beam | N/mm | S03 |
| I, EI | second moment of area and bending stiffness | mm⁴, Nmm² | — |
| k_r | bearing radial stiffness | N/µm | S07 |
| M_H, M_V, M_b | bending moment in the horizontal and vertical plane and resultant | Nm | — |
| L_i, J_p,i | length and polar moment of area of segment i | mm, mm⁴ | user |
| b | pinion face width | mm | S03 |
| f_tors | torsional wind-up over the face width, (T b /(G J_p)) · d_w/2, reported to S05 | µm over b | S05 |
| W_b, W_t, A | section moduli (bending, torsion) and area | mm³, mm² | — |
| σ_b, τ_t, σ_zd | nominal bending, torsion and tension/compression stress | MPa | — |
| σ_ba, σ_bm, τ_ta, τ_tm, σ_zda | amplitude and mean stress components | MPa | — |
| σ_mv, τ_mv | equivalent mean stresses | MPa | — |
| σ_bW(d_B), σ_bWK | alternating bending strength of the material and of the component | MPa | S24 |
| σ_bADK, σ_zdADK, τ_tADK | component fatigue strengths (amplitude) | MPa | — |
| σ_bFK, σ_zdFK, τ_tFK | component static strengths | MPa | — |
| ψ_bσK, ψ_τK | mean-stress sensitivity factors of the component | – | — |
| K_1, K_2, K_2F | size factors (fatigue, static) | – | DIN 743-2 |
| K_σ | total influence factor | – | — |
| β_σ, β_τ | notch factors | – | see `CAL_S06_beta_pressfit`, `CAL_S06_beta_spline_runout` |
| G'_σ | relative stress gradient | 1/mm | DIN 743-2 |
| K_Fσ | surface-roughness factor | – | from R_z and R_m |
| K_V | surface-treatment factor | – | 1.1–1.3 (`CAL_S06_KV`) |
| γ_F | static support factor | – | 1.0 (`CAL_S06_gamma_F`) |
| S, S_min | safety factor and its minimum | – | 1.2 |
| k | S-N slope for the Miner sum | – | 5 (`CAL_S06_k_slope`) |
| n_c, n_c1 | critical speed, first bending mode | rpm | — |
| m_i, y_i | mass and static deflection at station i (Rayleigh) | kg, m | — |
| g | gravitational acceleration | m/s² | 9.81 |
| Δ, Δ_eff | press-fit interference and effective interference after smoothing | µm | S23 |
| R_z,shaft, R_z,hub | mean roughness depth of shaft and hub surfaces | µm | user |
| Q_A, Q_I | diameter ratios of outer (hub) and inner (shaft) part | – | — |
| ν_A, ν_I | Poisson ratios of outer and inner part | – | — |
| E_A, E_I | moduli of outer and inner part | MPa | 210,000 |
| p | joint pressure | MPa | — |
| L, L_eff | joint (spline, key) length | mm | user |
| μ | friction coefficient of the press fit | – | 0.12–0.20 (`CAL_S06_mu_pressfit`) |
| d_m | mean (pitch) diameter of the spline | mm | DIN 5480 |
| h_w, h' | effective flank height of the spline, effective key height | mm | ≈ 0.8 m for DIN 5480 |
| m | spline module | mm | DIN 5480 |
| z | number of spline teeth | – | DIN 5480 |
| k_φ | spline load-share factor | – | 0.5–0.75 (`CAL_S06_spline_phi`) |
| p_allow | allowable flank (or key) pressure | MPa | `CAL_S06_p_spline` |

## 5 Method

1. **Preliminary diameter.** From allowable torsional stress at T_max: d ≥ (16 T_max /(π τ_allow))^{1/3} with τ_allow 100–150 MPa for case-hardened shafts (a sizing rule, not a check), hollow shafts via d_o³(1 − (d_i/d_o)⁴). *Source: Niemann Band I; Naunheimer §7. Confidence High (rule).*

   (S06.1) d_min = [16 T_max /(π τ_allow (1 − (d_i/d_o)⁴))]^{1/3}

2. **Loads and diagrams.** Per engaged gear: forces from S03 applied at the gear's axial position in the two bearing planes (tangential plane and radial plane, rotated to shaft-fixed horizontal/vertical using the gear's angular position around the shaft — layshaft gearboxes have gears on different sides); axial force creates a bending moment F_a d_w/2 at the gear plus a thrust reaction at the locating bearing. Reactions by statics for two-bearing shafts, by the beam model for three-bearing (statically indeterminate) shafts. Resultant moment M_b = √(M_H² + M_V²). *Confidence High.*

3. **Deflection and slope.** Stepped-shaft Euler–Bernoulli beam solved by the transfer-matrix or finite-element (2-node beam, 4 DOF per plane) method with bearings as linear springs (radial stiffness from S07; tilt stiffness optional); include shear deformation (Timoshenko correction) for short stiff shafts where L/d < 10. Output deflection and slope at each mesh in the plane of action (projection done in S05 — here both planes are given). Deflection limits as rules: at the mesh ≤ 0.01 m_n … 0.02 m_n (Niemann: 0.01–0.03 m_n); slope at the mesh ≤ 0.5·10⁻³ rad before crowning (S05 decides what crowning absorbs). *Source: Niemann Band I §13; open FE-beam theses. Confidence High.*

   (S06.2) EI y'''' = q(x); y, θ = y' at mesh positions; bearings: F = k_r y

4. **Torsional wind-up.** φ_tw = Σ T L_i /(G J_p,i); the twist over a pinion face width b at T_design adds to misalignment: f_tors = (T b /(G J_p)) · d_w/2 (converted to µm over b), reported to S05.

5. **Fatigue strength (DIN 743).** At each section with a notch: nominal stresses σ_b = M_b /W_b, τ_t = T/W_t, σ_zd = F_a /A. Since gears rotate, bending is fully reversed (σ_bm = 0, σ_ba = σ_b) while torque is pulsating (τ_tm = τ_ta = T/2 /W_t for the engaged gear's torque, or from the rainflow pairs of S02). Component fatigue strengths: σ_bADK = σ_bWK − ψ_bσK σ_mv, τ_tADK = τ_tWK − ψ_τK τ_mv, with σ_bWK = σ_bW(d_B) K_1(d_eff) /K_σ, K_σ = (β_σ /K_2(d) + 1/K_Fσ − 1)/K_V; notch factors β_σ, β_τ for shoulders, grooves, cross holes, splines, press fits from the DIN 743-2 charts (fitted equations implemented from open reproductions; press-fit seat β ≈ 2.0–3.0, spline run-out β_τ ≈ 1.4–1.8 — hold as `CALIBRATE` where the standard's chart is not reproduced openly); the relative stress gradient G'_σ of DIN 743-2 is applied at every d/D, without a d/D cut-off (as C07-028 does); size factors K_1, K_2; surface factor K_Fσ from R_z and R_m; surface-treatment factor K_V (1.1–1.3 for case hardening/shot peening). Safety: S = 1/√[(σ_zda/σ_zdADK + σ_ba/σ_bADK)² + (τ_ta/τ_tADK)²] ≥ S_min (1.2 fatigue). Static: S = 1/√[(σ_zd,max/σ_zdFK + σ_b,max/σ_bFK)² + (τ_t,max/τ_tFK)²] ≥ 1.2 at overload events, with σ_bFK = K_1 K_2F γ_F R_p0.2, with K_2F = `CAL_S06_K2F` and γ_F = `CAL_S06_gamma_F`, both 1.0 (no credit). Spectrum: use the S02 rainflow pairs and a Miner sum on the component S-N curve (slope k = 5 bending steel shafts as default — `CALIBRATE`), or the conservative route of rating at the spectrum's damage-equivalent amplitude. *Source: DIN 743-1/-2/-3 as reproduced in open theses and software documentation (collection 07); Niemann. Confidence High (method); the notch-chart fits are Medium-high.*

   (S06.3) S_D = 1/√[(σ_ba/σ_bADK + σ_zda/σ_zdADK)² + (τ_ta/τ_tADK)²] ≥ S_min

6. **Critical speed.** First bending mode from the beam model (eigenvalue of the FE model with gear masses and inertias, bearings as springs) or Rayleigh: n_c = (60/2π) √(g Σ m_i y_i /Σ m_i y_i²). Rule (programme practice, `CAL_S06_ncrit_margin`, no held source gives the margin): n_sh,max ≤ 0.7 n_c1 for sub-critical shafts (EV input shafts at 15–20 krpm are the case that matters; conventional layshafts pass trivially). Gyroscopic stiffening ignored at this stage. *Confidence High.*

7. **Press fits (DIN 7190 / Lamé).** Effective interference after smoothing: Δ_eff = Δ − 0.4 (R_z,shaft + R_z,hub) (DIN 7190:2017 as reproduced in L07-014 p. 624); pressure p = Δ_eff /[d (( (1+Q_A²)/(1−Q_A²) + ν_A)/E_A + ((1+Q_I²)/(1−Q_I²) − ν_I)/E_I)] with Q = diameter ratios; transmissible torque T_fit = p π d² L μ/2 (μ 0.12–0.20 dry steel/steel, `CALIBRATE`; oil-pressed joints lower); safety against slip ≥ 1.5–2 at T_max, including the reduction of p by centrifugal growth and by the gear's own bending; hub stress check σ_t,hub ≤ R_p0.2/1.2 at the bore; assembly: shrink temperature or press force. *Source: DIN 7190 as reproduced in Niemann and open design guides. Confidence High.*

   (S06.4) p = Δ_eff /{ d [ (1/E_A)((1+Q_A²)/(1−Q_A²) + ν_A) + (1/E_I)((1+Q_I²)/(1−Q_I²) − ν_I) ] }; T_fit = ½ p π d² L μ

8. **Splines (DIN 5466 / DIN 5480).** Flank pressure p = 2 T /(d_m h_w L k_φ z) with d_m the mean (pitch) diameter, h_w the effective flank height (≈ 0.8 m for DIN 5480 involute splines), k_φ the load-share factor (0.5–0.75 for z teeth, `CALIBRATE`; DIN 5466 gives it from accuracy and misalignment); allowable p_allow = `CAL_S06_p_spline`: band 60–100 MPa for case-hardened flanks with sliding (e.g. synchroniser hubs, slip joints), default 100 MPa, and band 150–200 MPa for fixed joints, default 180 MPa (Niemann/Winter guide values — cited, not held; basis 'practice'); shear of the tooth root; fretting warning when the joint carries bending and is unlubricated; recommended L/d 0.6–1.2. *Confidence Medium-high.*

   (S06.5) p_spline = 2 T /(d_m h_w L k_φ z) ≤ p_allow

9. **Keys (DIN 6892)** if used (rare in gearboxes): p = 2 T /(d h' L_eff k_φ) ≤ p_allow.

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S06_ncrit_margin` | 0.7 (n_sh,max ≤ 0.7 n_c1) | practice | shaft modal test |
| `CAL_S06_p_spline` | 100 MPa sliding (band 60–100), 180 MPa fixed (band 150–200) | Niemann/Winter guide values (cited); practice | spline wear test |
| `CAL_S06_beta_pressfit` | 2.5 (bending), 1.6 (torsion) | DIN 743-2 guidance as reproduced | rotating-bending test of the joint |
| `CAL_S06_beta_spline_runout` | 1.6 | open reproductions | — |
| `CAL_S06_KV` | 1.2 (case-hardened) | DIN 743-2 range 1.1–1.3 | shaft fatigue test |
| `CAL_S06_mu_pressfit` | 0.15 | DIN 7190 range | push-out test |
| `CAL_S06_spline_phi` | 0.75 | DIN 5466 | — |
| `CAL_S06_k_slope` | 5 | typical steel-shaft S-N slope | — |
| `CAL_S06_hub_stiffening` | 0 (off) | no source for the stiffening factor held | a held source for the factor (Niemann), or a deflection test on a shaft with hub |
| `CAL_S06_K2F` | 1.0 (no credit) | DIN 743-1 static factor not held | DIN 743-1 table, or a static overload test |
| `CAL_S06_gamma_F` | 1.0 (no credit) | DIN 743-1 static factor not held | DIN 743-1 table, or a static overload test |

## 7 Benchmark case

(a) A published DIN 743 worked example from collection 07 (a thesis or software verification case): every intermediate factor and the safety factor within 2 %. (b) Plausibility on B2 or B1: with shaft diameters measured from a published cutaway/teardown (if the pack holds a scaled image or service-manual dimensions) and the rated torque, S_D for the input and output shafts falls in 1.2–2.5 and the slope at the most-loaded mesh is < 1 mrad before crowning. (c) Press fit: reproduce a DIN 7190 example from an open guide to 1 %.

## 8 Acceptance tests

- Simply supported beam with a centre load reproduces the closed-form deflection to 0.1 %.
- Statically indeterminate three-bearing shaft reactions sum to the applied loads.
- DIN 743 worked example (a) within 2 %.
- Rayleigh critical speed for a uniform shaft within 3 % of the analytical value.
- Press-fit example (c) within 1 %.

## 9 Pitfalls and source conflicts

- Bending on a rotating shaft is fully reversed even when the load is steady — treat σ_b as amplitude, not mean.
- Hollow shafts: with d_i/d_o = 0.5 the torsional capacity drops only 6 %, the mass 25 %; most automotive main shafts are bored. Keep the bore in every section property.
- Bearing stiffness matters for slope: a rigid-support model over-predicts mesh slope sign and magnitude by 20–50 % on short shafts; always include bearing springs from S07.
- DIN 743 notch-factor charts are copyrighted; the sheet uses fitted equations from open reproductions and reports the fit source. Flag any section where β differs by > 10 % between two open sources.
- The gear's own hub stiffens the shaft over the width of the hub (effective diameter ≈ shaft + part of hub): the sheet offers a "hub stiffening" option, off by default (`CAL_S06_hub_stiffening` = 0) until a source for the factor is held (a bare-shaft model over-predicts deflection under wide gears).

## 10 Build notes

Module `s06_shafts_splines.py`: `ShaftModel` (segments, supports, loads), `beam_solve()` (2-plane FE beam), `diagrams()`, `deflections()`, `din743_section()`, `din743_safety()`, `critical_speed()`, `press_fit()`, `spline()`, `run_all_gears()`. Keep the notch-factor fits in `din743_fits.py` with their source per function. Workbook: `Cover`, `Inputs`, `Shaft_<name>` with geometry table, per-gear load cases, diagrams charts, sections and safeties; `Reactions` (export to S07), `DIN743`, `PressFits`, `Splines`, `CriticalSpeed`, `Prelim`, `Benchmark`, `Calibrations`.
