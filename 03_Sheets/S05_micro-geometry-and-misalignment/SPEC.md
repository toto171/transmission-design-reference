# S05 · Micro-geometry and misalignment — specification

Version 0.3.4 · 2026-11-07 · Stage 4 · Gate G3 · bodies aligned 2026-11-02 [E] · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E]

v0.3.4 (BACKLOG 218 (Fable 218, RULINGS_2026-11-07_fable.md; RULINGS_2026-11-07_round9.md 'Lane E, per spec'; applied by lane E 2026-11-07)): the §10 tab line lists the built workbook in its built order (the tab set is unchanged); tab lists compare as sets.

v0.3.3 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §128(a), (c), (d), (e); applied by lane E): §128(a) CAL_S05_f_hd replaces CAL_S05_f_housing; §128(d) S05.2 sizes the crown on F_βx,rss at T_design, the worst case at T_max serves only the edge-load check; §128(c) the §7 30 % band is kept with the L07-036 miss reported beside it, and the measured-TE check is NOT_RUN until a complete case is held; §128(e) S04 receives f_ma,rss for the rating and f_ma,wc for the static/overload check (S04 §3; §2 and §4 here).

v0.3.2 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §95, §120, §93; applied by lane E): §95 f_bearing (bearing tilt from clearance, S07) leaves S05's inputs and is an input to S23, where it enters f_ma; S05 keeps only the deterministic terms f_sh, f_tors, f_hd, f_th; S23 supplies f_ma,rss and f_ma,wc, and S05.1 reports F_βx with each (RSS for crowning design at T_design, worst case for the edge-load check at T_max). §120 S05.4 stays an estimate; the benchmark reports the miss against L07-036 (44–68 %) and its cause (ε_β ≈ 1, TE set by end effects); optional face-end stiffness correction CAL_S05_end_effect (default off). §93 the symbols of the method text are in the symbol tables.

v0.3 (ruling 2026-11-01 round 2, DECISION_LOG): BACKLOG 57: S05.1 takes the whole tolerance term from S23's f_ma (bearing tilt no longer added separately).

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): S05.1 takes f_ma from S23 instead of adding f_Hβ again; S05.3 adds the pitch deviation f_pt; S05.5 strip stiffness is c_γβ.

## 1 Purpose

Builds the misalignment budget of every mesh from its sources (shaft bending and torsion, bearing clearance and tilt, housing bore position and deflection, manufacturing lead error, thermal distortion), then chooses lead crown and tip/root relief so that the contact pattern stays inside the face and the loaded transmission error is small at the loads where the car spends its time. Supplies K_Hβ-relevant inputs to S04 and the transmission-error estimate to S21.

## 2 Position in the chain

Inputs from: S03 (geometry, forces), S06 (shaft slopes at each mesh per gear and torque), S07 (bearing clearance and stiffness; the bearing tilt from clearance, f_bearing, enters only through S23's f_ma), S22 (housing bore misalignment and stiffness), S23 (the manufacturing tolerance term in two forms, f_ma,rss and f_ma,wc, built from f_Hβ of both gears, bore position/parallelism tolerances and bearing tilt from clearance), S02 (which torques matter: time-weighted spectrum), S24 (quality grade).
Outputs to: S04 (f_ma,rss for the rating, f_ma,wc for the static/overload check, f_sh, C_β, C_a, B_1, B_2), S21 (TE_pp at several loads, mesh stiffness variation), S23 (what crowning absorbs vs what tolerances must hold), drawings (micro-geometry specification per gear).

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| geometry | pair geometry | — | — | S03 |
| θ_sh,1, θ_sh,2 | shaft slope at mesh in the plane of action, per torque | µrad or µm/b | — | S06 |
| δ_tors (= f_tors) | pinion torsional wind-up over the face width (for b/d_1 > 0.8); the deterministic term f_tors | µm | 0–15 | S06 |
| f_hd | housing deflection at load (deterministic term; the bore position/parallelism tolerance is inside f_ma) | µm over b | 5–20 (die-cast Al) | S22 |
| f_Hβ | helix slope deviation per ISO 1328 grade (each gear) | µm | Q6: ≈ 7–9 at b 20–40 mm | S24/S23 |
| f_ma,rss, f_ma,wc | whole tolerance term of the mesh misalignment in two forms: f_Hβ of both gears, bore parallelism and bearing tilt from clearance (f_bearing, S07) combined by RSS (f_ma,rss) and summed worst case (f_ma,wc) | µm over b | — | S23 |
| f_pt | pitch deviation per ISO 1328 grade | µm | — | S24/S23 |
| ΔT_housing, α_Al − α_steel | thermal misalignment inputs | K, 1/K | 60–100 K; 12e-6 | S19 |
| f_th | thermal misalignment term (`CAL_S05_thermal_parallel`, step 7) | µm over b | 0 (default) | computed |
| T_design | torque for micro-geometry optimisation (not the max) | Nm | 50–80 % of T_max, or the spectrum's damage-weighted torque | S02 |
| c', c_γ | single and mean mesh stiffness | N/(mm·µm) | ≈ 14; ≈ 20 (ISO 6336-1 for steel) | computed |
| c_γβ | mesh stiffness for face-load distribution (strip model) | N/(mm·µm) | — | computed |

Local use (NOTATION.md v0.3, BACKLOG 27/53): this sheet writes θ_sh,1 (global φ_sh,1) and θ_sh,2 (global φ_sh,2).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| F_βx,rss(T), F_βx,wc(T) | effective mesh misalignment per torque with f_ma,rss and with f_ma,wc | µm | S04 |
| C_β | lead crown amount (per gear or split) | µm | drawing, S04 |
| C_a, L_a (profile), C_f | tip relief amount and length (long/short), root relief | µm, mm | drawing, S04 (B_k) |
| f_ma,rss, f_ma,wc, f_sh, B_1, B_2 | S04 inputs: f_ma,rss for the rating, f_ma,wc for the static/overload check | µm, – | S04 (f_ma,rss rating; f_ma,wc static/overload check) |
| K_Hβ(T) | estimated face load factor curve | – | S04 cross-check |
| TE_pp(T) | peak-to-peak loaded transmission error at 25, 50, 75, 100 % torque | µm | S21 |
| contact pattern | position and extent of the load across the face at T_min…T_max | — | drawing/report |
| helix correction | helix angle modification to centre the pattern at T_design | µm (over b) | drawing |

Symbols used in the method text (§5) and not listed above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| b | face width | mm | S03 |
| F_t | tangential force at the working pitch circle | N | S03 |
| T_max, T_min | maximum and minimum torque of the range | Nm | S02 |
| f_sh | shaft-bending misalignment, f_sh = θ_sh · b projected into the plane of action | µm over b | S06 |
| f_hd | housing deflection under load (see f_hd in §3) | µm over b | S22 |
| F_βx,residual | F_βx,rss left after the helix correction at T_design | µm | — |
| c_th' | theoretical single-pair stiffness | N/(mm·µm) | ISO 6336-1 |
| C_M, C_R, C_B | correction factors for module/rim/basic rack in c' | – | ISO 6336-1 |
| β | helix angle | ° | S03 |
| ε_α, ε_γ | transverse and total contact ratio | – | S03 |
| a | centre distance | mm | S03 |
| δ | mesh deflection at the design load, (F_t /b)/c' | µm | — |
| φ | roll position within one mesh cycle | rad | — |
| c_γ(φ) | mesh stiffness variation over one pitch | N/(mm·µm) | computed |
| e_mod(φ) | applied relief as a geometric deviation | µm | — |
| TE(φ) | loaded transmission error over the cycle | µm | — |
| p_i | line load on strip i | N/mm | computed |
| Δ | rigid-body approach of the strip model | µm | computed |
| g_i | local gap of strip i (misalignment line plus crown parabola) | µm | computed |
| Δb | strip width | mm | b / number of strips |
| K_Hβ,strip | face load factor from the strip model, p_max / p_mean | – | computed |

## 5 Method

1. **Misalignment budget.** In the plane of action (the plane tangent to both base cylinders), sum the lead-direction components over the face width b. Deterministic terms (shaft bending slope under load f_sh, torsion f_tors, housing deflection under load f_hd, thermal f_th) add algebraically with sign. The tolerance term is not formed in this sheet: S23 supplies it in two forms, f_ma,rss (f_Hβ of each gear, bore parallelism and bearing tilt from clearance combined by RSS) and f_ma,wc (the same terms summed worst case). S05.1 reports F_βx with each; the sheet designs crowning for F_βx,rss at T_design, then checks edge loading with F_βx,wc at T_max. Convert shaft slopes θ to µm over the face: f = θ · b (with θ in rad, b in mm → µm × 10³ handled in code). *Source: ISO 6336-1 Annex (mesh misalignment f_sh, f_ma, f_ca); Niemann/Winter Band II §21; Ohio State GearLab load-distribution theses (collection 07). Confidence High.*

   (S05.1) F_βx,rss(T) = |f_sh(T) + f_tors(T) + f_hd(T) + f_th| + f_ma,rss; F_βx,wc(T) = |f_sh(T) + f_tors(T) + f_hd(T) + f_th| + f_ma,wc, with f_ma,rss and f_ma,wc from S23 (f_Hβ1, f_Hβ2, the bore-parallelism tolerance and the bearing tilt from clearance combined by RSS and by worst-case sum)

2. **Helix correction.** The deterministic part at T_design is removed by a helix-angle modification (a linear lead correction on the pinion) so that the pattern is centred at that torque; crowning then absorbs the remaining tolerance band plus the variation of the deterministic term across the torque range. *Confidence High (common practice).*

3. **Lead crown.** C_β ≈ 0.5 × F_βx,residual, the F_βx,rss left after the helix correction at T_design (the worst case F_βx,wc at T_max is used only for the edge-load check), with a lower bound C_β ≥ 0.5 f_Hβ and an upper bound where crowning itself concentrates load: C_β ≤ 25–40 µm for automotive face widths. ISO 6336-1 states that with C_β ≈ 0.5 F_βx the factors B_1 = B_2 = 0.5 apply in the K_Hβ equation (appropriately crowned). Report the load-distribution factor via the standard's formula and via a strip model (step 6) for comparison. *Confidence High.*

   (S05.2) C_β = 0.5 F_βx,residual, F_βx,residual = F_βx,rss(T_design) after the helix correction (bounded 5 µm ≤ C_β ≤ 40 µm)

4. **Tip relief amount.** The mesh deflection at the design load: δ = (F_t /b)/c' with c' ≈ 14 N/(mm·µm) (ISO 6336-1 for steel, corrected by the standard's C_M, C_R, C_B for rim and basic rack; the sheet computes c' from ISO's c_th' formula). Set C_a ≈ δ(T_design) + f_pt (the deflection plus the pitch deviation the relief must also cover, L07-032 eq. 2; the load-only value is reported too; both gears sharing, or all on one) so that the incoming tooth pair enters contact without impact at T_design; use C_a from S04's K_v (B_k) accordingly. Length: *short* relief ending at the highest point of single tooth contact (HPSTC) for ε_α < 2 spur-like behaviour; *long* relief for helical gears with ε_γ > 2, typically from the HPSTC-equivalent of the virtual spur gear; the sheet offers both and reports TE for each. *Source: Niemann/Winter; ISO 6336-1 Annex on tip relief; Ohio State LDP literature. Confidence Medium-high.*

   (S05.3) C_a = (F_t /b)/c' + f_pt at T_design; c' = c_th' C_M C_R C_B cos β

5. **Loaded transmission error (estimate).** Simple model: TE(φ) = F_t /(b · c(φ)) where c(φ) is the mesh stiffness variation over one pitch, built from the sum of single-tooth-pair stiffness curves (parabolic approximation per pair, peak c' at the pitch point, falling to the standard's values at the ends of the path) with the applied relief subtracted as a geometric deviation; TE_pp = max − min over the cycle, at 25/50/75/100 % T_max. Targets: TE_pp ≤ 1 µm at T_design for quiet pairs, ≤ 2–3 µm elsewhere. Validated against published LDP/Romax/KISSsoft curves from collection 07 (the step is an estimate; the book says so). An optional face-end stiffness correction, `CAL_S05_end_effect` (default off), is applied only when a held model fills it. *Confidence Medium.*

   (S05.4) TE(φ) = F_t /[b c_γ(φ)] − e_mod(φ); TE_pp = max TE − min TE

6. **Strip-model load distribution (K_Hβ cross-check).** Divide the face into 20–40 strips; the load per strip follows from compatibility: each strip deflects δ_i = (p_i /c_γβ) (the mesh stiffness for face-load distribution, not the single-pair c') and the total deflection equals the rigid-body approach plus the local gap g_i (misalignment line + crown parabola): p_i = c_γβ (Δ − g_i)⁺, Σ p_i Δb = F_t. Solve Δ, get K_Hβ,strip = max p_i /mean p_i; compare with the ISO formula. *Source: Niemann/Winter; Ohio State; standard practice. Confidence Medium-high.*

   (S05.5) p_i = c_γβ ⟨Δ − g_i⟩, Σ_i p_i Δb = F_t, K_Hβ = p_max/p_mean

7. **Thermal term.** Aluminium housing vs steel shafts: the bore centre-distance grows by (α_Al − α_st) a ΔT (affects backlash, S23) and bore parallelism can change with asymmetric wall temperatures — a `CALIBRATE` term, default 0.

8. **Micro-geometry specification.** Output per gear: lead crown (amount, centred or offset), helix modification, tip relief (amount, start diameter or roll angle, form: linear/parabolic), root relief, end relief if any, with tolerances per ISO 1328 grade, in the form a gear drawing uses (K-chart). *Confidence High.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S05_f_hd` | 10 µm over 25 mm face (die-cast Al, under load) | typical from open housing-deflection studies | housing FE (S22) or contact-pattern test at load |
| `CAL_S05_T_design` | 0.6 T_max | NVH-driven practice | measured customer torque distribution (S02) |
| `CAL_S05_cprime` | ISO formula | ISO 6336-1 | measured mesh stiffness (TE test) |
| `CAL_S05_thermal_parallel` | 0 µm | — | thermal test with pattern check |
| `CAL_S05_end_effect` | off | none held: optional face-end stiffness correction to S05.4 | a held face-end stiffness model fitted to a loaded-TE case with complete gear data |

## 7 Benchmark case

A published loaded-TE and contact-pattern case from collection 07 (an Ohio State thesis or an open Romax/KISSsoft/LDP validation paper with gear data, loads, applied modifications and measured TE). Checks: with the published geometry and relief, the sheet's TE_pp at the published load within 30 % of the measured value (the simple model's limit; this measured-TE check is NOT_RUN until a complete case is held), and the strip-model K_Hβ within 10 % of the published load-distribution factor. The L07-036 GATES prediction (a computed value, not a measurement) is the comparison available; the 30 % band is kept and the sheet reports the miss against L07-036 (44–68 %) beside it and its cause (ε_β ≈ 1, TE set by end effects) and does not tune S05.4 to it. Plus the ISO formula K_Hβ at B_1 = B_2 = 0.5 agreeing with the strip model within 15 % for an appropriately crowned pair.

## 8 Acceptance tests

- Zero misalignment and zero crown → strip model gives K_Hβ = 1.00 ± 0.01 and TE_pp equals the pure stiffness-variation value.
- Pure misalignment with no crown → K_Hβ matches the ISO partial-contact branch within 5 %.
- Benchmark case within the tolerances above.
- The K-chart output is well-formed (monotone relief, amounts within bounds).

## 9 Pitfalls and source conflicts

- Misalignment must be projected into the plane of action; adding bending slopes in the radial plane directly overstates it by up to cos α_wt factors and misses the tangential plane. The sheet takes the two shaft-slope components and projects.
- Crowning sized for T_max concentrates load at low torque and raises TE where the car is quiet; size it at T_design and check edge contact at T_max — the standard's K_Hβ formula is for the rating load, the crown is for the customer load. Both are reported.
- ISO 6336-1's c' = 14 N/(mm·µm) is a reference value for standard proportions; with high profile shifts and thin rims it changes by 20 %; the sheet uses the standard's parametric formula.
- Published TE values from different codes differ by their definitions (loaded TE vs loaded minus unloaded); the benchmark case must state which it uses.

## 10 Build notes

Module `s05_micro_geometry.py`: `misalignment_budget()`, `helix_correction()`, `lead_crown()`, `tip_relief()`, `te_estimate()`, `strip_model()`, `k_chart()`, `run()`. The strip model is a 1-D contact solver (nonnegative least squares on the strip pressures). Workbook: `Cover`, `Inputs`, `Budget`, `Crown_Relief`, `StripModel`, `TE` (chart), `KChart`, `Benchmark`, `Calibrations`.
