# S23 · Tolerance stacks and fits — specification

Version 0.2.5 · 2026-11-08 · Stage 5 · Gate G3 · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E] · rulings fable-4 applied [E] · rulings round 12 applied [E]

v0.2.5 (BACKLOG 289; RULINGS_2026-11-08_round12.md §289; applied by lane E 2026-11-08): S23.3 confirmed as written in v0.2.4 (the centre-distance term enters j_n through j_bn = j_n cos α_n; the reading is the spec owner's, L07-014 p. 392 projected onto the line of action gives S03.9). Step 4 names the transverse quantity j_t,w = j_bn/(cos α_wt cos β_b), the L07-014 p. 392 operating-circle backlash; the §4 symbol row for j_t reads 'transverse backlash on the operating pitch circle'. No other change.

v0.2.4 (BACKLOG 279; RULINGS_2026-11-07_fable-4.md §279; applied by lane E 2026-11-08): S23.3 is aligned with S03.9 (DIN 3967): the thickness allowances give j_n = Σ|E_sn| in the normal section and j_bn = Σ|E_sn| cos α_n along the line of action, with no division by cos α_n; the centre-distance term is that of S03.9, 2 Δa sin α_wt cos β_b on j_bn, and enters j_n through j_bn = j_n cos α_n; the runout adds a periodic term ± F_r per gear to j_n; capability flags as built. The v0.2.3 form j_t = 2 Δa tan α_wt + (|E_sn1| + |E_sn2|)/cos α_n is withdrawn.

v0.2.3 (BACKLOG 194 (RULINGS_2026-11-07_round9.md §194(c), 'Lane E, per spec'; applied by lane E 2026-11-07)): local-use line (§166, §194(c)); no body change.

v0.2.2 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §128(b), (e); applied by lane E): §128(b) CAL_S23_f_bearing, 5 µm until S07 supplies it, is a §6 row; §128(e) S04 receives f_ma,rss for the rating and f_ma,wc for the static/overload check (§2, §4 and step 5 here; S04 §3).

v0.2.1 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §95, §93; applied by lane E): §95 f_bearing (bearing tilt from clearance, from S07) is an input to S23 and enters f_ma; S23 supplies f_ma in two forms, f_ma,rss and f_ma,wc, to S05, whose S05.1 reports F_βx with each (RSS for crowning design at T_design, worst case for the edge-load check at T_max). §93 the symbols of the method text are in the symbol tables.

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): thermal backlash example recomputed (64 µm); taper-roller width tolerances per L07-051; S23 owns f_ma (S05.1 no longer adds f_Hβ).

## 1 Purpose

Closes the dimensional loops of the gearbox: ISO 286 fits for bearing seats and gear/hub joints (with the operating-temperature correction), the axial stacks that set bearing clearance/preload and the shim classes that absorb them, the backlash stack of every gear pair from centre-distance and tooth-thickness tolerances, the synchroniser and clutch-pack axial stacks (kiss-point tolerance), and the worst-case vs statistical (RSS, Monte Carlo) evaluation with the process capability the plant can hold. Produces the tolerance table for the drawings and the shim/selective-assembly plan.

## 2 Position in the chain

Inputs from: S03 (nominal geometry, backlash target), S07 (preload/clearance targets, bearing widths and their tolerances, bearing tilt from clearance f_bearing), S22 (housing bore positions, fits, thermal), S09 (synchroniser pack stacks), S12 (plate stacks), S24 (process capability per feature class), S19 (temperatures), user (chosen tolerance grades).
Outputs to: S05, and through S05 to S04 (f_ma,rss for the rating, f_ma,wc for the static/overload check; manufacturing misalignment: bore parallelism/position, helix tolerances, bearing tilt), S07 (shim range, operating clearance band), S03 (backlash band), S12 (gap/kiss-point band), drawings (tolerance table), S25 (assembly checks), S26 (cost of tight tolerances via S24), gate G3.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| loop definitions | each stack as an ordered list of contributors (nominal, +tol, −tol, distribution, sign) | mm | — | user/S07 |
| ISO 286 grades | tolerance grades for shafts (k5, m5, n6, j6, h6) and housings (H7, J6, K6, M6, N6, P6) | — | — | user |
| bearing tolerances | width, bore, OD (ISO 492 normal/P6) | µm | — | S07 catalogue |
| f_bearing | bearing tilt from clearance, as a misalignment over the face width b (enters f_ma) | µm over b | 0–20 (`CAL_S23_f_bearing`, 5 µm until S07 supplies it) | S07 |
| gear tolerances | ISO 1328 grade: f_pt, F_p, f_Hβ, F_β, runout; tooth-thickness allowances; centre-distance tolerance (ISO 1328-type a-tolerance per quality) | µm | Q6: a-tol ±15–25 µm on 70–90 mm | S03/S24 |
| thermal | ΔT per part at operating/assembly conditions | K | — | S19 |
| capability | C_p/C_pk per process (grinding ±, turning, die-casting as-cast, machined bores) | – | 1.33 target | S24 `CALIBRATE` |
| shim | available thickness classes and step | mm | 0.05 or 0.025 steps | user |
| targets | clearance/preload band (S07), backlash band (S03), kiss-point band (S12), end-float | µm, mm | — | S07/S03/S12 |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes D (global D_gm), T (T_asm), t_i (tol_i), ΔT (ΔT_br).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| fit table | per joint: fit, interference/clearance min/max at 20 °C and at operating T, mounting method | µm | drawings, S07 |
| stack results | per loop: nominal, worst-case ±, RSS ±, Monte Carlo P1/P99, vs target band | µm | gate G3 |
| shim plan | shim range, number of classes, selection rule (measure A, pick shim = f(A)) | mm | assembly |
| backlash band | per pair min/max backlash cold/hot | mm | S03, S21 |
| f_ma,rss, f_ma,wc | manufacturing misalignment contribution per mesh (bore parallelism, helix tolerances f_Hβ of both gears and bearing tilt f_bearing), RSS form and worst-case form | µm over b | S05 → S04 (f_ma,rss rating; f_ma,wc static/overload check) |
| tolerance table | all toleranced features with grade and the loop they belong to | — | drawings |
| capability demand | features whose tolerance needs C_pk ≥ 1.33 at a tighter process than S24's default (cost flags) | — | S24/S26 |

Symbols used in the method text (§5) and not listed above:

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| D | geometric mean of the ISO 286 size range | mm | — |
| i | ISO 286 standard tolerance unit | µm | — |
| IT5, IT6, IT7 | standard tolerance grades (7 i, 10 i, 16 i) | µm | ISO 286 |
| s_i | sign of contributor i in a loop | – | ±1 |
| t_i (tol_i) | tolerance of contributor i | µm | — |
| σ_i | standard deviation of contributor i, t_i /(3 C_p,i) | µm | — |
| C_p, C_pk | process capability indices | – | 1.33 target (S24) |
| X_i | random value of contributor i in the Monte Carlo | µm | — |
| WC, RSS | worst-case and root-sum-square loop result | µm | — |
| P1, P99 | 1st and 99th percentile of the Monte Carlo loop | µm | — |
| n_f | number of friction plates in a clutch-pack stack | – | S12 |
| T | assembled width of a taper-roller bearing | mm | S07 catalogue, ISO 492 |
| a | centre distance | mm | S03 (e.g. 80 mm) |
| Δa | centre-distance deviation from the position tolerances of both bores | µm | — |
| Δa_th | thermal growth of the centre distance, (α_Al − α_st) a ΔT | µm | 88 at a = 80 mm, ΔT = 100 K |
| α_Al, α_st | linear expansion coefficients of aluminium and steel | 1/K | 23e-6; 12e-6 |
| ΔT | temperature difference to the assembly condition | K | S19 |
| α_wt, α_t, α_n | working transverse, transverse and normal pressure angle | ° | S03 |
| β | helix angle | ° | S03 |
| E_sn1, E_sn2 | tooth-thickness allowances (normal section) of the two gears | µm | ISO 1328/DIN 3967, e.g. cd25 |
| F_r1, F_r2 | radial runout of gear 1 and gear 2 | µm | ISO 1328 |
| β_b | base helix angle | ° | S03 |
| j_t (j_t,w), j_n, j_bn | transverse backlash on the operating pitch circle (thermal example j_t = 2 Δa_th tan α_wt is its centre-distance term), normal backlash in the normal section, normal backlash along the line of action | µm | S03 band |
| f_Hβ1, f_Hβ2 | helix slope deviation of gear 1 and gear 2 | µm | Q6: ≈ 7–9 at b 20–40 mm |

## 5 Method

1. **ISO 286 fits.** Tolerance zones from the ISO 286-1/2 tables (standard tolerance grades IT5–IT9 and fundamental deviations for the letters used) — implemented as the standard's formulas: IT grade unit i = 0.45 ∛D + 0.001 D (µm, D = geometric mean of the size range), IT6 = 10 i, IT7 = 16 i, IT5 = 7 i…, and the fundamental deviations by their published formulas/tables for the common letters (h, j/js, k, m, n, p, H, J, K, M, N, P). Bearing seats: inner ring on a rotating-load shaft k5/m5 (balls) m5/n6 (rollers); outer ring in Al housings with stationary load H7/J6 (K6 if the load rotates relative to the ring); the sheet prints the rationale per bearing from the load case (rotating vs stationary ring load, S07). Interference → clearance reduction in the bearing (≈ 0.8 × fit on the inner ring, 0.7 on the outer for thin rings) and the thermal correction (S22.4). *Source: ISO 286 as reproduced in every bearing-maker catalogue (collection 07: Timken/NSK/NTN rows hold the fit tables); Niemann. Confidence High.*

   (S23.1) i = 0.45 D^{1/3} + 0.001 D (µm); IT6 = 10 i, IT7 = 16 i (ISO 286 tolerance units)

2. **Stack evaluation.** For a loop Σ s_i x_i with signs s_i: worst case WC = Σ |tol_i|; RSS = √Σ tol_i² (for symmetric, normal, independent, centred contributions at the same σ-level); with capability: each contributor's σ_i = tol_i /(3 C_p,i); Monte Carlo (10⁴ samples) with the actual distributions (normal with C_pk shift ±1.5σ as the "long-term" option; uniform for as-cast features; bearing widths per ISO 492 as uniform within the tolerance) → P1/P99 of the loop; the design band must contain the chosen percentile result. Rule: use RSS/Monte Carlo for loops with ≥ 4 contributors and a shim or selective assembly; worst case for safety-critical loops (no contact between rotating parts: ≥ 0 clearance at worst case). *Source: tolerance-analysis texts (open summaries), standard practice. Confidence High.*

   (S23.2) WC = Σ|t_i|; RSS = √(Σ t_i²); MC: percentiles of Σ s_i X_i

3. **Axial stacks and shim selection.** Taper-roller pair (S07): loop = housing bore-to-bore length (die-cast + machined faces, ±) − shaft stack (gear hubs, spacers, bearing widths ±) − shim → operating clearance after fits and thermal (S07.4); the shim thickness range = nominal ± (WC or P1/P99 of the rest of the loop); number of shim classes = range/step; the selection rule measured at assembly ("measure the gap with a master shim, select"); report the residual scatter after selection (± step/2 + measurement error). Same for the differential carrier bearings, the pinion mounting distance (S08: pinion head shim, from the measured housing/bearing dimension against the marked pinion correction), end-float of floating gears/idlers (0.1–0.3 mm with thrust washers), synchroniser hub position vs blocker-ring gap (S09.8 wear reserve), clutch-pack total clearance (S12: plate thickness tolerances × n_f + snap-ring/shim → kiss-point band for the calibration). *Confidence High (practice).*

4. **Backlash stack.** normal j_n = Σ|E_sn| + (2 Δa sin α_wt cos β_b)/cos α_n ± (F_r1 + F_r2) and along the line of action j_bn = Σ|E_sn| cos α_n + 2 Δa sin α_wt cos β_b (as S03.9, DIN 3967; no division of the thickness allowances by cos α_n), with Δa from the centre-distance tolerance (bore position tolerances of both bores combined — RSS of the two positional tolerances plus bearing clearance/fit effects) and the tooth-thickness allowances (ISO 1328/DIN 3967 series — e.g. "cd25" class as the common automotive choice); thermal: Δa_th = (α_Al − α_st) a ΔT adds backlash hot (e.g. a = 80 mm, ΔT = 100 K: Δa_th = 88 µm, j_t = 2 Δa_th tan 20° ≈ 64 µm); runout adds the periodic term ± F_r per gear to j_n (fable-4 §279); the transverse backlash on the operating pitch circle is j_t,w = j_bn/(cos α_wt cos β_b) (DIN 3967 as printed in L07-014 p. 392, j_t,w = (−A_s/cos β)(cos α_t/cos α_wt) + 2 A_a tan α_wt, with Σ|E_sn| = −A_s and Δa = A_a). Targets from S03 (min backlash > 0 at the tightest cold condition incl. runout; max for rattle/clunk S21). *Source: DIN 3967 as reproduced openly; ISO 1328. Confidence High.*

   (S23.3) j_n = Σ|E_sn| + (2 Δa sin α_wt cos β_b)/cos α_n ± (F_r1 + F_r2); j_bn = Σ|E_sn| cos α_n + 2 Δa sin α_wt cos β_b = j_n cos α_n; Σ|E_sn| = |E_sn1| + |E_sn2|

5. **Manufacturing misalignment f_ma for S05.** The terms are the bore-parallelism tolerance over the bore span (converted to µm over the face width), the helix slope deviations f_Hβ of both gears (ISO 1328 grade) and the bearing tilt from clearance f_bearing (from S07). They are combined in two forms by the rules of S23.2: f_ma,rss = √Σ t_i² and f_ma,wc = Σ|t_i|. S05 uses both as the tolerance part of its budget (S05.1: RSS for crowning design at T_design, worst case for the edge-load check at T_max); S05 passes f_ma,rss to S04 for the rating and f_ma,wc for the static/overload check. *Confidence High.*

6. **Capability and cost flags.** For each feature, the required tolerance vs the process's typical capability (S24 table: grinding ±5–10 µm, hard turning ±10–15, bore machining ±10–20 and position ±20–30, as-cast ±100–300 µm): where the stack needs a tighter tolerance than the process holds at C_pk 1.33, flag for a shim/selective step, a process change (cost in S26) or a design change (re-partition the loop).

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S23_Cp_process` | grinding 1.67, machining 1.33, casting 1.0 at the stated tolerances | typical | plant SPC data |
| `CAL_S23_fit_reduction` | 0.8 inner, 0.7 outer | catalogue guidance | measurement |
| `CAL_S23_shim_step` | 0.05 mm | typical | — |
| `CAL_S23_meas_error` | ±10 µm at assembly | typical | gauge R&R |
| `CAL_S23_bore_position` | ±25 µm (machined in one setup) | typical | plant data |
| `CAL_S23_f_bearing` | 5 µm over b until S07 supplies it | placeholder for the bearing tilt from clearance | S07 bearing tilt from clearance (loaded bearing model) |

## 7 Benchmark case

Service manuals in the packs (B1, B3, B5/B6 where fluid/service data are public; the GM/Ford manuals for B1/B4 list shim ranges and preload specs for axles): check that the sheet's shim range for the differential-carrier taper pair of a passenger axle (with typical die-cast tolerances) comes out as a 1–2 mm range in 0.05 mm steps (20–40 classes), matching the order of the published service shim kits; backlash spec 0.10–0.20 mm reproduced as the band from a cd25-type allowance with Q6 position tolerances. ISO 286 fit tables: reproduce the catalogue values for H7/k5 at 50 mm exactly (tolerance units formula vs table within 1 µm).

## 8 Acceptance tests

- IT grade formulas reproduce ISO 286 table values at three sizes.
- WC ≥ RSS ≥ (MC P99 − P1)/2 ordering for symmetric tolerances.
- Backlash stack with zero tolerances returns the nominal from the tooth-thickness allowances only.
- Shim class count equals range/step rounded up.
- Thermal fit sign: Al housing grows → outer fit loosens hot.

## 9 Pitfalls and source conflicts

- RSS assumes centred processes; a 1.5σ mean shift (long-term) makes RSS optimistic — the Monte Carlo with the shift is the honest number for shim-less loops.
- Bearing width tolerances are large (ISO 492 / Timken, d 80–120 mm: assembled width T ±200 µm in the normal class K, +100/0 in class N, ring widths 0/−200 µm — L07-051 Tables 22–26): they dominate axial stacks and force a shim.
- The "minimum backlash" check must include runout and the hot/cold extremes; a zero-backlash cold condition seizes the pair.
- Fits in aluminium: a bore tolerance that is right at 20 °C can be wrong at both −30 °C (too tight on the outer ring → clearance loss, noise) and +120 °C (ring creep). Always print three temperatures.

## 10 Build notes

Module `s23_tolerances.py`: `iso286_fit()`, `bearing_fit_effects()`, `Stack` class (`worst_case()`, `rss()`, `monte_carlo()`), `shim_plan()`, `backlash_stack()`, `f_ma()`, `capability_flags()`, `tolerance_table()`, `run()`. Workbook: `Cover`, `Inputs`, `Fits`, one `Stack_<name>` sheet, `Shims`, `Backlash`, `f_ma`, `Capability`, `ToleranceTable`, `Benchmark`, `Calibrations`.
