# Part II (chapters 4–7): sources, decisions and open items

Lane B, 2026-11-01. Part II is new in Revision B (charter §5: gear rating and micro-geometry; shafts, splines and bearings; housings, fits and tolerance stacks; materials and heat treatment). No Revision A text exists for it; Revision A Part I chapter 3 is the overview it builds on.

## How it was built

- Evidence: four evidence briefs, one per chapter, by agents working read-only on the library PDFs (`02_Library`), the sheet specifications S01–S07, S22–S24 and NOTATION.md. Every number in a brief carries a library ID, a locator and whether it was read on the page. Their check scripts are kept in `tools/partII_checks/`.
- Lane B re-read on the page, before writing, the claims each chapter leans on: L09-030 p.63 (Marsh, 40.75/40.375), L05-025 Table 4 (bearing ≈ 80 % of misalignment), L07-081 (F_M,max 42.4 kN, M_A 104 Nm), L07-066 p.25 and Table 4.6 (a_1 0.62/0.21; L_nm 1068.2 vs 899), L07-054 p.A-44 ("4.18N"), L07-022 pp.5, 8 (R = 7.62 mm, two equal rollers; 0.756 GPa at 700 lb/in), L07-027 Table 3 (98 mm vs 51.02/148.98).
- Every derived number in the text was recomputed in `tools/recompute_partII.py` → `tools/PartII_recompute.csv` (rows II-4.*, II-5.*, II-6.*, II-7.*), and carries `[S<nn>: pending]` until its sheet produces it: 101 numbers (S22 24, S24 22, S07 21, S04 16, S23 8, S01 6, S06 3, S03 1), register `tools/PartII_pending.csv`.
- Citations by short author/year aliases added to `tools/build_citations.py`; every Part II citation resolves to a library ID. No `[source?]` markers: a thin-wall casting claim drafted for §6.2 was removed after lane B read L12-023, which does not support it (its 40 % is a design-optimisation weight figure and its thin-wall section concerns ductile iron).
- Notation per NOTATION.md and the BACKLOG 15 ruling: β helix, E modulus, C bearing load rating, S_S scuffing; S_st shaft static safety, φ shaft slope, C_bore bore geometry factor, k_φ spline load share (S06 writes φ), α_A tightening factor, α_Al/α_st expansion. Equation IDs cited: S01.5a, S01.5b, S02.2, S03.1–.5, S04.1–.3, S05.1–.5, S06.1–.5, S07.1–.4, S22.1–.4, S23.1–.3, S24.1.

## Reasoning lane B supplied (not printed in a source — reviewer to confirm or cut)

- §4.1: the steady rating torque of first gear in the ZL1 is the S01.5a traction ceiling, with launch shocks as overload events. The ceiling numbers use the S01 defaults for h and l_f/L, a 75 kg driver and η_dl 0.95 on the B1 pack values.
- §6.1: the housing misalignment is the relative bore displacement divided by the bearing span and multiplied by b (S22.1 as written divides by b only).
- §6.4: aluminium thermal growth carried into the backlash stack (64 µm) and into the axial span (132 µm); Timken's loss-of-endplay formula is printed for steel only.
- §5 key idea: compare shaft and bearing ratings at one reliability by moving the bearing with a_1.
- §7.2: Tobie's optimum computed for the NASA gear with ρ_C taken as the reduced radius 7.60 mm.

## Round 12 (2026-11-08): pending numbers resolved (audit F1); no `\pend` left

Form, method and totals: CHANGES_PartI.md, Round 12. Part II: 125 markers; 44 lane C patches (2 on corrected rows), 69 same-sheet rows found by recomputed value, 8 resolved on rows added, 1 compound split, 2 printed values corrected, 1 tag switched.

| Passage | Change |
| --- | --- |
| ch4 §4.1 | S01.5a/b numbers on II-4.01 to II-4.04; rows added: ceiling/T_e at μ 0.9 and 1.2 (II-4.02a/b), overall first-gear ratio 8.80 (II-4.04b), +3 % over the production 2.29 (II-4.04c) |
| ch4 §4.4 partial branch | 2√x at x = 3 now on its own row II-4.14-3s (the matcher had found √12 under x = 6, the same number); 19 % on II-4.14b (lane C had c_γα) |
| ch4 erratum box | labels-as-printed rows II-4.19 to II-4.22; 1.49 on II-4.23; ISO/AGMA 18 % on II-4.24 |
| ch5 | 2.4 = 1/a₁(97.5 %) on new row II-5.16b (lane C had a_ISO 2.43); e_C C_u/P 0.893 on new row II-5.27a; a₁ rows II-5.10, -5.11, -5.16 |
| ch6 | bore stiffness and Mg/Al rows II-6.01 to II-6.05; Kim housing shares II-6.04-70/140; bolt WE II-6.14 to II-6.24; +54 % on new row II-6.24b; IT5/6/7 marker split into three new rows II-6.40-30-IT5/6/7; thermal rows II-6.30-50, II-6.31 to II-6.33; stack rows II-6.41 to II-6.43, II-6.52 |
| ch7 | CHD table rows II-7.1-*; 0.38 on II-7.1-2.1 (lane C had a root-strength gain); f_eff 0.63 → 0.635 (II-7.29) and "5 % short" → 5.5 % (new row II-7.29e); 1.88 is `rc` row II-7.23b (tag S24 → rc); Loethman shares on II-7.5-duplex-peened 50 %/1 % (the ids carry `\%` in the source) |

## Round 7 (2026-11-02): RULINGS round 6 §122(b)

ch4 §4.2: Z_β = 1/√cos β is called the ISO form of both the 2006 and 2019 editions (DIN 3990 writes √cos β), not a 2019 form. No other Part II passage depends on the round-6 rulings: the Rinaldo worked example prints no Y_β, so §137(b) does not touch it; flank fracture (§4.6) names the offset and material factor without values, consistent with §137(a)(c).

## Round 6 (2026-11-02): roller a_ISO per ruling §116; Z_NT per ruling §106; Part II stays done

PartII.pdf 48 pages, clean; 125 pending, 40 calibration uses. Rows II-5.90–94 new; II-5.27b/c kept as the record of the withdrawn form (no printed value).

| Ruling | Passage | Change |
| --- | --- | --- |
| §116 | ch5 WE 5.7 (the a_ISO "two cautions") | The printed roller form (L07-057 eq. 5.13) is the sheet's: a_ISO 12.8 at κ 2.5, e_C C_u/P 0.893, the thesis's 0.3 understates by about 43 (II-5.90/91). New paragraph in the box: at κ = 1, e_C C_u/P = 0.1 roller 0.40 (NTN Fig. 3.4 reads 0.406) against ball 2.43 (L05-048), a factor of six (II-5.92–94); the earlier S07 rearrangement (2.84, capping this example at 50) was argued from the ball chart and is withdrawn (ERRATA); "never carry a ball a_ISO over to a roller bearing" |
| §106 | ch4 §4.2 | Z_NT = (5 × 10⁷/N)^(1/13.2), 1.344 at 10⁶, cited to L07-014 §15.2.6.7; the built module (S03 v0.3.1) now gives 79.7–87.1 mm, −6.2 to +2.4 % on 85 mm, all pass (II-4.40–45; the rows import the module) |

## Round 5 (2026-11-02): BACKLOG 88 follow-ups applied (F-II-1 to F-II-4); Part II stays done

Build: `build/PartII.pdf`, 48 pages, clean; 123 pending markers, 40 calibration uses, all names and `\sheq` labels checked by script. New rows II-4.40–4.50 in `tools/recompute_partII.py`; the S03 rows import the built module (`03_Sheets/S03_gear-macro-geometry/s03_gear_macro_geometry.py`, peak and spectrum bases), so they move with it.

| Follow-up | Passage | Change |
| --- | --- | --- |
| F-II-1 | §4.2 (eq. S03.1 and the paragraph after it) | S03.1 printed with Z_β in the bracket. Paragraph rewritten to the S03 v0.3 ruling: spectrum → T_eq against the endurance σ_HP; peak rating only → T_peak against Z_NT σ_HP with Z_NT 1.378 at `CAL_S03_peak_cycles` 10⁶. Z_β adds 3.3 % to d_1 at 25°. The sheet picks i_cm 1.88–2.09 and finds the first pair governing; over the six B1 applications (583–880 N m) 78.5–85.7 mm, −7.7 to +0.8 % on 85 mm, pass; endurance basis 97–106 mm. "Passes and discriminates nothing" replaced: the check discriminates between the two bases; the old 83.5 mm kept as the record (`\rc{II-4.30-1.2}`). Tooth-count and tip-envelope checks named as not run |
| F-II-2 | §5.4 | `CAL_S06_p_spline` |
| F-II-3 | §6.3 | S22 takes α_A 2.0 in method and table, bands as L07-014 prints them; the "not settled" and "1.2 to 1.4 not in the table" sentences removed |
| F-II-4 | §7.2 | k(T) = 0.635 exp[−9000(1/T − 1/1198)] printed with the mark; 0.54 at 900 °C (II-4.50, 0.538 at 899 °C) |

## Note for lane D (2026-11-02, Round 4): three Part II passages behind the round-3 rulings

Part II is done and was not edited this round. Three passages now lag the specifications ruled on BACKLOG 79; they will change with any finding from your re-read of the Round 3 passages:

| Passage | Book says | Spec now | Planned change |
| --- | --- | --- | --- |
| ch6 §6.3 tightening factor | S22 gives 2.0 in its method and 1.7 in §6; "1.2–1.4 yield/angle" not in the reproduced table | S22 v0.4: default 2.0 in both; bands as L07-014 prints them | One sentence: the sheet's default is 2.0, the middle of class A |
| ch5 §5.4 spline allowable (`CAL_S06_p_allow_spline`, `CAL_S06_spline_phi`) | two marks | S06 v0.4 header: one mark, `CAL_S06_p_spline`, 100 MPa sliding / 180 MPa fixed (its §6 table still lists `CAL_S06_p_allow_spline` too) | Re-point to `CAL_S06_p_spline` once the table drops the second name |
| ch7 §7.2 time law | Harris coefficient at 925 °C in the sheet, 0.54 at 900 °C "by the same relation" (`\pend{S24}{0.54}`) | S24 v0.4: k(T) | Cite k(T); the 0.54 becomes the sheet's own output |

## Round 3 (2026-11-02): lane D's review applied — for the re-read of the changed passages

Lane D's review (`00_Charter/reviews/2026-11-01_book-partII.md`, BACKLOG 55) and lane C's items (BACKLOG 62, 3–7) are applied against the specifications as they stand: S01 v0.4, S02, S03 v0.1, S04 v0.2, S05 v0.3, S06 v0.3, S07 v0.3, S22 v0.3, S23 v0.2, S24 v0.3. Build: `build/PartII.pdf`, 44 pages, no undefined or multiply-defined references, no overfull boxes, no `ID?`; 118 pending markers (`tools/PartII_pending.csv`: S01 9, S03 6, S04 16, S06 3, S07 25, S22 25, S23 8, S24 26) and 39 calibration marks, every one an existing CAL name (`tools/PartII_calibrate.csv`, new). New arithmetic is in `tools/recompute_partII.py`, rows named below.

| Finding | Passage | Change |
| --- | --- | --- |
| D-II-01 | §4.1 rating torque | The equation is no longer reprinted: §4.1 refers to eq. (1.6) of Chapter 1 [S01.5a], which also removes the duplicate label `eq:tractionceiling`. Ceiling at the pack's 54/46 split (the European 6.2 V8 coupé, the nearest published figure), h 0.5 m `CAL_S01_h_cg`, η_dl 0.95 `CAL_S01_eta_dl`: 368/417/523 N m at μ 0.9/1.0/1.2, 0.42–0.59 of 881 N m (II-4.01, II-4.02). New paragraph: the ceiling is a cap for passenger/commercial and only a flag for the performance class (S01 v0.3); life torque from the S02 spectrum with `CAL_S02_wot_share`; static torque from S01 step 10 and the S02 overload events, `CAL_S02_impact_factor` 1.8. S01.5b with the sub-class targets of `CAL_S01_v1_target`: muscle/GT 95 km/h → 8.80 overall, i_1 2.36, +3 % on 2.29, reported INFO (II-4.04). Summary item 1 rewritten. The S02 text does not state a traction cap on full-throttle events, so the book does not claim one. |
| D-II-02 | ch4 intro, §4.4 box and lead-in, summary 4 | Rewritten as resolved in S04 v0.2: √(2x) printed as the second branch, N_F with (b/h)²; the box keeps what the old forms were worth (19 % on contact stress at x = 3; bending effect removed) and now says S05.5 uses c_γβ. |
| D-II-02 | §4.5 tip relief | S05.3 printed with + f_pt; the conflict box "how much tip relief" became prose (Palmer and Fish as the support). |
| D-II-02 | §4.7 flank fracture | Flag sentence replaced by "S04 carries both (step 10)". |
| D-II-02/09 | §4.7 static strength | "launch shocks above the traction ceiling" → the clutch-dump peak of §4.1, `CAL_S02_impact_factor`. |
| D-II-02 | ch5 notation paragraph | Now NOTATION v0.3 as adopted by S06 v0.2 (φ_sh, S_st, n_sh,max, k_φ; k_B for the life exponent, which S07 and S02 write p). |
| D-II-02 | §5.5 critical speed | 0.7 now `CAL_S06_ncrit_margin`, to be replaced by a modal test. |
| D-II-02 | §5.9 speed limits | "specifications quote bands no held document states" → S06 and S07 step 8 carry the held values. |
| D-II-02 | §6.1 S05.1 | Reprinted in the v0.3 form, F_βx = \|f_sh + f_tors + f_hd + f_th\| + f_ma with f_ma = RSS(f_Hβ1, f_Hβ2, f_bp, f_br) from S23; the term count is now "two of the four signed terms and two of the four inside f_ma" (text and summary 1); the §6.8 "one overlap is unresolved" paragraph is replaced by one sentence saying f_ma is computed once. |
| D-II-02 | §6.3 S22.2 | Printed with ΔF_Vth; the conflict box "minimum preload, with or without the thermal term" became prose under the equation. |
| D-II-02/07 | §6.3 tightening factor | Rewritten without a verdict on the default: the VDI 2230:2015 bands as KISSsoft reproduces them (L07-014 pp.799–800, re-read by lane B: 1.4–1.6 experimental, 1.6–2.0 class B, 1.7–2.5 class A, 1.6–1.8 in 1988, 1.0 dimensioning value for yield/angle control), and the fact that S22 v0.3 gives 2.0 in step 4 and 1.7 in §6 (`CAL_S22_alpha_A`). Step 4's "1.2–1.4 yield/angle controlled" is not in the reproduced table — new BACKLOG row to the specification owner. |
| D-II-03 | §6.3 σ_ASV box | Rewritten: S22 designs on 0.85(150/d + 45) (before HT, 2×10⁶, cited not held); L07-068's 0.75(180/d + 52) at 10⁷ rescaled to 2×10⁶ is 75.1 MPa for M12 against 48.9, +54 % (II-6.24); Shoberg's ±51 matches only with the minor diameter; neither L07-068 nor L07-014 prints the 0.85 form. No "label" language left. Summary item 4 updated. |
| D-II-02 | §6.4, §6.7 | The three spec flags (S23 10 µm/100 K, S07 smaller span figure, S23 width tolerance) deleted; the text says the specs carry the book's values. |
| 4c | §6.4 | One clause: the 132 µm is this book's extension of Timken's loss-of-endplay formula to aluminium, (α_Al − α_st) L ΔT. |
| D-II-08 | §6.1 Kim conflict | "about 4 to 5 µm" → 4.2 to 5.4 µm, scaled from b = 13 mm (L05-025 Table 4) to 25 mm, `\rc{II-6.06}`. |
| D-II-02 | §7.2 S24.1 | Reprinted in the v0.2/v0.3 form (2.1 y_τmax MQ/ME, 3.2 ML; f_eff k √t); the table row "S24, 1.2 y_τmax" dropped; the box became prose, and the remaining practical disagreements (optimum by module or by curvature; cap at mid-flank or tip) are now the chapter's conflict box. Summary item 3 rewritten. |
| D-II-02/11 | §7.2 time law | The v0.2 form with `CAL_S24_k_carb` (0.635 at 925 °C; 0.54 at 900 °C by the same Harris relation, II-7.29c/d) and `CAL_S24_f_eff` 0.6: NASA cycle total 1.53 mm, f_eff 0.63 (II-7.29), predicted 0.92 mm against 0.97 measured, −5 % (II-7.29b). The spec's "≈ 0.54" basis is not repeated. |
| 4e | §7.2 WE table and note | ρ_C = 7.60 mm printed in the Tobie row; ρ_C defined from Tobie 2007 (L07-026) nomenclature, printed p.41 (the optimum itself is eq. 4, p.47, and also eq. 1, p.44). |
| D-II-02 | §7.4 retained austenite | Now cites `CAL_S24_class_limits` (blank until C07-001). |
| D-II-06 | §7.5 Townsend erratum | Heading "nearly doubled"; 1.71 GPa reproduces from R_eq 7.62 mm and the normal load (II-7.23c, 1709 MPa); tangential load named; printed term 1.88 = 2 cos 20° times the Hertz value (II-7.23b); locator pp.8–9; summary item 6 says 1.88. Life ratio 2.29 and the run-in check unchanged. |
| D-II-04 | ch4 §4.1, §4.6; ch5 §5.6, WE 5.7 | T_eq(k) with k_F 8.738, k_H 6.610 (`CAL_S02_exponents`), one sentence that S02 writes p; Haibach slope 2k − 1; S07.2 with k_B. |
| D-II-04 | §4.5 | TE(ϑ) with ϑ the mesh angle, and the sentence that S05 writes φ. |
| D-II-05 | §4.2 S03 presizing | Inputs stated (K 1.6 `CAL_S03_K_prelim`, ψ_d 0.8 `CAL_S03_psi_d`, σ_HP 1400 inside the S03 band, Z_E 189.8, Z_H 2.4, Z_ε 0.8 example values); a = 83.5 mm at u 1.2 (85 mm is +1.8 %), 75.6 at 0.9 and 91.9 at 1.5, "about 10 %" (II-4.30). |
| D-II-10 | ch5 key idea | a_1(97.5 %) = 0.417 printed, eq. 2.53 of L07-066 (II-5.16), and the 2.4 it implies. |
| a_ISO | WE 5.7 | S07 v0.3 form: e_C C_u/P 0.893, a_ISO capped at 50, understatement about 170 (II-5.27b); the printed L07-057 form (12.8, about 43) kept as the reading S07 v0.3 calls a misprint. The S07 v0.3 acceptance value 2.84 reproduces (II-5.27c). |
| minor | ch4 K_A key idea and knee box | "(decision of 31 October 2026)" → S04 specification §9. |
| minor | ch4–7 | Every `\texttt{CAL\_…}` converted to `\calib{Snn}{CAL_…}` (27 uses). |
| build | ch6 | Label `eq:thermal` renamed `eq:thermalfit` (it clashed with ch2's label added in Round 2). |
| BACKLOG 62 item 4 | `recompute_partII.py` | The MAAG curve-B row is now `II-7.1-MAAGb`; ids are unique. |

### BACKLOG 62 item 5: the Part II rows over 0.5 % in `00_Charter/verified_numbers.csv`

None is an error in the book's arithmetic. They fall into three groups.

- **Errata evidence**: the "printed" column is the source's or the old specification's value and the recomputation is what shows it wrong. II-5.10, II-5.11 (L07-066's a_1 0.62/0.21 against the formula), II-5.14, II-5.15 (S07 v0.1 acceptance point a_ISO = 1), II-7.23 to II-7.26 (Townsend and Zaretsky first term, life ratio, run-in stress), II-7.40 (Errichello 98 mm), II-4.12 (S04 v0.1 N_F), II-4.22 (Rinaldo labels read literally), II-6.18 (Shoberg's 104 N m with a D_Km he does not print; the book says so).
- **Sensitivities, not reproductions**: II-4.23 (S_H if Z_NT were held at 1.0) — the "printed" 1.2 is the base case.
- **Rounding of a printed ratio or input**: II-6.11 and II-6.15 (Shoberg rounds Φ_n to 0.035, and F_SA follows), II-5.41 (6 µm against 6.125), II-7.21 and II-7.22 (ratios printed to one decimal), II-7.5-duplex-peened 1 % (0.31 against 0.3126), II-7.60 (3.8 against 3.833).

II-5.15 is now superseded by S07 v0.3 (2.84, II-5.27c).

### BACKLOG 62 item 3

The architecture-comparison efficiencies of L02-038 are 3D-simulation values. They are used in Revision A Part III, which becomes Revision B Part V; noted in WORKLOG_B.md for that part. Nothing in Part II uses them.

## Note for lane D (2026-11-01, Round 2) — superseded by Round 3 above, kept for the record: the specifications have moved since Part II was drafted

Specifications S04–S07, S09, S20 and S22–S24 are now v0.2, and S01 is v0.3. The v0.2 rulings adopted most of the defects in the table below, so several Part II conflict boxes and spec-defect sentences now point at text that has since been corrected. Lane B has not edited the Part II chapters (they are with you); the boxes will be brought up to date together with your Part II findings. When you read a box below, read it against the v0.2 text:

| Part II passage | What it says the spec does | Spec now (v0.2 header) |
| --- | --- | --- |
| ch4 conflict box, K_Hβ partial branch | S04 writes 2√x | S04 v0.2: √(2x) |
| ch4 conflict box, N_F | S04 has (b/h)² missing from the numerator | S04 v0.2: N_F = (b/h)²/[1 + b/h + (b/h)²] |
| ch4 text on flank fracture | S04 omits +0.04 and K_material | S04 v0.2: both carried |
| ch4/ch5, σ_FP, σ_HP | NOTATION lists them as an S24 class | S04 v0.2: permissible stresses in MPa, not an S24 class |
| ch4 conflict box, tip relief | S05.3 omits f_p | S05 v0.2: S05.3 adds f_pt |
| ch4/ch5, strip stiffness | S05.5 uses c′ | S05 v0.2: c_γβ |
| ch6 tolerance stack, f_Hβ | counted in f_ma and again in S05.1 | S05/S23 v0.2: S23 owns f_ma, S05.1 no longer adds f_Hβ |
| ch5 notation and spline box | S06's φ for three quantities; spline allowables and the 0.7 n_c rule unsourced; n·d_m bands | S06 v0.2: φ_tw, φ(x), k_φ, S_st, n_sh,max; allowables and 0.7 n_c marked practice/cited; n·d_m from L10-084/L10-074/L05-075 |
| ch5 erratum/conflict on a_ISO | S07 §8 acceptance point a_ISO = 1 | S07 v0.2: corrected to the formula values (2.43 ball) |
| ch6, thermal clearance | S07 "20–60 µm" | S07 v0.2: ≈ 130 µm at 150 mm / 80 K (book: 132 µm) |
| ch6 housing misalignment | S22.1 divides by b | S22 v0.2: × b/L_span, C_bore |
| ch6 conflict box, minimum preload | S22.2 lacks ΔF_Vth | S22 v0.2: carries ΔF_Vth; α_A bands per VDI 2230:2015 |
| ch6 conflict box, bolt endurance | σ_ASV label and cycle basis | S22 v0.2: labels and cycle basis corrected |
| ch6 backlash stack | S23 "10 µm per 100 K" | S23 v0.2: 64 µm (book: 64 µm) |
| ch6, taper-roller width tolerance | S23 −120/0 µm | S23 v0.2: per L07-051 |
| ch7 conflict box, Hertzian depth multiple | S24.1 1.2 y_τmax | S24 v0.2: 2.1 y_τmax lower bound (ISO 6336-5 via L07-027) |
| ch7, k√t coefficient | S24 treats it as effective depth | S24 v0.2: Harris k is a total-depth coefficient with f_eff for CHD_550 |
| ch4 §4.1 traction ceiling | S01.5a at the S01 defaults | S01 v0.3: ceiling evaluated at kerb + driver for all classes (the book already uses kerb + 75 kg) |

Still open in v0.2 as far as lane B can see: S07 step 6 thermal-clearance wording beyond the example, the ISO 6336-5 class table (C07-001, not held), and the DIN 743 example. S09 and S20 changed for Part I (S09.5 energy sign, S20.2 Dowson–Higginson primary and step 2a); Part II does not use either.

## Specification defects found while writing (to the specification owner; the book uses the corrected forms where stated)

Status 2026-11-02: every row below is adopted in the current specification versions except the ISO 6336-5 class table (C07-001 not held). New in Round 3: S22 v0.3 α_A default (2.0 in step 4, 1.7 in §6) and its 1.2–1.4 yield/angle band; S06 v0.3 lists two spline-pressure marks (`CAL_S06_p_spline`, `CAL_S06_p_allow_spline`) with different values; S24 v0.3 gives k only at 925 °C (the book uses the Harris relation for 900 °C).

| Sheet | Item | Evidence |
| --- | --- | --- |
| S04 step 4 | K_Fβ exponent written 1/[1+b/h+(b/h)²]; ISO form has (b/h)² in the numerator | L07-009 closes only with the ISO form (N_F 0.922, K_Fβ 1.0884); II-4.10–12 |
| S04 step 4 | partial-contact K_Hβ written 2√x; ISO/strip/continuity give √(2x) | II-4.14; strip model in tools/partII_checks/ch04_recompute.py |
| S05.5 | strip stiffness c' where AGMA 927 (L07-010 p.52) and ISO use c_γβ | L07-010 |
| S05.3 | tip relief omits the pitch-error term f_p | L07-032 eq. 2 |
| S04 step 10 | flank fracture omits the +0.04 offset and K_material | L05-017 eqs. 1–3 |
| NOTATION | σ_FP, σ_HP listed as an S24 class; S04 uses them in MPa | NOTATION.md vs S04 §5.2 |
| S07 §8 | acceptance "a_ISO = 1 at κ = 1, e_C C_u/P = 0.1": standard formulas give 2.43 (ball), 0.40 (roller) | L05-048 eq. 19, L07-057 eq. 5.13; II-5.14–15 |
| S07 step 6 | "20–60 µm on a 150 mm span at 80 K": 132 µm | II-6.33 |
| S06 | φ used for slope, twist and spline share; S_S static; θ slope in NOTATION | BACKLOG 15 ruling |
| S06 | spline allowables 60–100/150–200 MPa, 0.7 n_c rule, n·d_m bands not in any held source | brief ch05 §10 |
| S22.1 | divides by b; NOTATION wants µm over b; bare C clashes with bearing C | brief ch06 §2 |
| S22.2 | VDI 2230:2015 puts ΔF_Vth inside F_M,max (L07-014 eq. 42.2) | L07-014 p.783 |
| S22 §5.4 | σ_ASV label "rolled after HT" and no cycle basis; L07-068 gives the before-HT form at 1e7 | L07-068 pp.12, 28 |
| S23 §5.4 | backlash growth "≈10 µm per 100 K at a = 80": 64 µm | II-6.32 |
| S23 §9 | taper-roller width tolerance "−120/0 µm": Timken ±200 (K), +100/0 (N) | L07-051 Tables 22–26 |
| S23 §5.5 / S05.1 | f_Hβ counted in f_ma and again in S05.1 | both specs |
| S24.1 | 1.2 y_τmax vs ISO 2.1/3.2 y_τmax and KISSsoft 2 h_max (different equations); text also says "0.3–0.4 × half-width" | L07-027 p.60; L07-014 p.550 |
| S24.1 | k√t coefficient behaves as total, not effective depth (9310: k_eff 0.34 vs 0.54) | L07-022 Table III; L07-027 p.60 |
| S24 §5.1, §7(a) | ISO 6336-5 class table not held; benchmark (a) cannot run | brief ch07 §8 |

## Errata in published sources (boxed in the chapters)

L07-009 Rinaldo unit labels (ch4); L07-054 NTN "4.18N" and Y (ch5); L07-066 a_1 0.62/0.21 and the Inventor gap (ch5); L08-038 inequality (ch5; read on the page image by the evidence agent, not re-read by lane B); L09-030 Marsh 40.75 (ch6); L07-027 Errichello 98 mm (ch7); L07-022 Townsend & Zaretsky doubled shear stress and run-in stress (ch7).

## Conflicts (boxed)

ch4: housing/bearing share is in ch6; K_Hβ partial branch and N_F; tip relief f_p; life factors beyond the knee and Miner vs Haibach. ch5: press-fit friction and slip margin; spline allowable; induced thrust and C vs C90. ch6: housing as largest misalignment source; minimum preload with ΔF_Vth; bolt endurance amplitude and cycle basis. ch7: σ_FE vs σ_F,lim; Hertzian depth multiple; peening credit.

## Findings that change Part I (queued; Part I is frozen until its review)

- NASA CR-174958 (Part I §3.3.2 erratum): the page calls 165×10⁸ N/m² the maximum calculated Hertz stress of the test, not an allowable; the missing decade stands (L05-062 p.14).
- NASA RP-1152 axial contact ratio (Part I §3.2 erratum): an erratum only if the source's Ψ is the reference helix angle; with a base-helix reading 2.71 is consistent. Qualify the box.
- S01 v0.2: cite S01.5a/b in §1.4.2; β_ch for the chamfer angle in §3.5 (BACKLOG 15).

## Open

- No held DIN 743 worked example, no ISO 6336 automotive example printing all factors, no scuffing or flank-fracture example, no die-casting rules, no service-manual shim ranges, no ISO 6336-5 class table, no shaft fatigue allowables, no process-cost table. Each is a calibration mark or a library gap, stated in the text.
- Figures: Part II has none yet. Candidates once the sheets run: K_Hβ against x (both branches), a misalignment budget bar chart, the case-depth rules for the NASA gear, the thermal-fit curves.
