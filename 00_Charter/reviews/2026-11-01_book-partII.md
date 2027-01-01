# Lane D review: Book Revision B, Part II (chapters 4–7)

Reviewer: lane D (Opus), fresh chat, batch 2 · Review date 2026-11-01 · Object: `01_Book/RevB/build/PartII.pdf` (44 pp., built 2026-10-31 18:36 UTC) and its source `chapters/ch04`–`ch07`, `parts/p02.tex`, `tools/PartII_recompute.csv`, read against the sheet specifications as they stand on 2026-11-01: S01 v0.3, S02 v0.2, S03 v0.1, S04–S07 v0.2, S22–S24 v0.2, NOTATION.md v0.3.

## Verdict

**Part II fails review and should not be marked done.** Its arithmetic is clean: every worked example I reran reproduces from its printed inputs, and the strongest claim in the part, the Townsend and Zaretsky erratum, survives an independent rederivation. The failures are of two kinds.

First, Part II was written against the v0.1 specifications, and the 2026-11-01 correction batch adopted almost every change it asked for. Seven conflict boxes and eleven other passages now print a superseded specification equation as the sheet's, or flag a defect that has since been fixed (D-II-02, with the full list). This is mechanical work, but until it is done the book prints S05.1, S05.3, S22.2 and S24.1 in forms the sheets will not implement.

Second, two findings change a number an engineer would use:

1. §4.1 tells the reader that the steady rating torque of first gear is the S01.5a traction ceiling, about half the engine torque in the ZL1. No specification says this, the S01 v0.3 ruling says the opposite for the performance class, and the paragraph's 65 km/h example is superseded by the v0.3 sub-class target (D-II-01).
2. The bolt-thread endurance conflict box concludes that the two σ_ASV forms "agree near 50 MPa". S22 v0.2 now states its form at N_D = 2 × 10⁶; at that cycle basis the held source's form gives 75 MPa for an M12, 54 % above the specification (D-II-03).

Lane B fixes; lane D re-reviews only the changed passages. Independence: I did not open `WORKLOG_B.md`, `LOG_ROWS_lane-B_2026-10-31.md` or any lane B chat. I read `REVIEW_REQUEST_PartII.md`, `CHANGES_PartII.md` (the deliverable change list), the charter, LANE_PROMPTS.md, the four logs, the specifications named above, NOTATION.md v0.3, and the library pages cited under each finding (L07-022 pp. 4, 8–9 on the page image; L07-057 p. 139 on the page image; L08-038 p. 57 on the page image; L07-068 pp. 12, 28; L05-048 eq. 19).

## Results against the review request

| # | Item | Result | Note |
| --- | --- | --- | --- |
| 1 | Townsend & Zaretsky erratum (ch 7, L07-022 A7–A11a) | PASS, refine | Rederived from the appendix: (A5) with Λ of (A7) is exactly 0.30025 p_H, and (A8)–(A11a) assume each roller's radius R. The report evaluates (A11a) with R = 7.62 mm, which is the pitch-point reduced radius (pitch radius 44.45 mm × sin 20° = 15.20 mm per gear, half of it 7.60). It also uses the tangential load 578 375 N/m where the derivation needs the normal load. The report's own 1.71 GPa is what Hertz gives for R_eq 7.62 mm and the normal load (1.710 GPa recomputed), which pins the reading. With R = 15.24 mm and the normal load, (A11a) gives 0.513 GPa = 0.30 × 1.71, and the life ratio is 2.29; the printed first term 0.965 GPa is 2 cos 20° = 1.88 times too large, not exactly twice. See D-II-06. |
| 2 | S04 equation corrections (ch 4 conflict box) | PASS; now adopted | N_F = (b/h)²/[1 + b/h + (b/h)²] at b/h = 12.79 gives 0.92225 and K_Fβ = 1.0962^0.92225 = 1.08840, the printed value to five digits; the v0.1 form gives 1.00052. √(2x) meets 1 + x/2 at x = 2 (both 2.000); 2√x gives 2.828 there. S04 v0.2 adopts both, so the box must be rewritten as a resolved correction (D-II-02). |
| 3 | Worked examples, one end to end | PASS | Shoberg VDI 2230 end to end: Φ_K 0.1154, Φ_n 0.0346, F_Z 1479 N, F_M,max 42.43 kN, F_SA 862 N, 0.1 R_p0.2 A_S 7924 N, head pressure 691.4 MPa, M_A 108.1 N m at D_Km 15.37 mm, and D_Km 13.90 mm for the printed 104 N m. Also rerun: Rinaldo (x 0.19236, K_Hβ 1.09618, Z_β 1.02541, c_γα 18.7466, c_γβ 15.9346, ISO/AGMA power 1.1774; the literal-label erratum gives 109.86 N/(mm µm), 15.69 µm, x 3.369, K_Hβ 2.596); NTN (K_t 9.549 kN, K_r 10.162 kN, reactions 5.978/4.184 kN, system life 1601.8 h); Abrahamsson (P 56 007.6 N, L_10 14 338.3 Mrev, 165 953 h, a_1 0.24833, L_nm 1068.2 Mrev; 899/1068.2 = 0.842 against 0.21/0.2483 = 0.846); NASA case depth (p_H 1712 MPa, b_H 0.2288 mm, y_τmax 0.178 mm, every rule in the table). |
| 4a | §4.1 first-gear rating torque = traction ceiling | FAIL | D-II-01. |
| 4b | §6.1 housing misalignment × b / L_span | PASS | Adopted as S22.1 in S22 v0.2. |
| 4c | §6.4 aluminium growth into backlash (64 µm) and axial span (132 µm) | PASS | 2 × 88 µm × tan 20° = 64.06 µm; (23 − 12) × 10⁻⁶ × 150 × 80 = 132 µm. S23 v0.2 and S07 v0.2 now carry both. The Timken loss-of-endplay extension to aluminium is lane B's derivation; say so in one clause. |
| 4d | §5 key idea: move the bearing to the shaft's reliability with a_1 | PASS, add the number | By the L07-066 eq. 2.53 form, a_1 at 97.5 % is 0.417. Printing it makes the key idea usable (D-II-10). |
| 4e | §7.2 Tobie's ρ_C as the reduced radius 7.60 mm | PASS | ρ_C in ISO 6336 is the relative radius of curvature at the pitch point, which for the NASA pair is 7.60 mm; (7.60 + 10)/25 = 0.704 mm. Cite the line of Tobie 2007 that defines ρ_C. |
| 5 | Notation against NOTATION.md and BACKLOG 15 | FAIL (moderate) | D-II-04: φ for shaft slope (global φ_sh), p for Wöhler exponents (global k_F, k_H, k_B), and two other uses of φ in the same part. |
| 6 | L08-038 erratum (ch 5) | PASS | Read on the page image (printed p. 57, PDF p. 75): eqs. 7.11 and 7.12 both read F_a/F_r ≥ e; eq. 7.13 has F_r if ≤ e. The erratum is correct as written. |

## Findings

### Major

**D-II-01. §4.1 rates first gear at the traction ceiling, which the specifications do not support.** The section says "the steady rating torque of first gear in that car is the ceiling; the launch shocks above it are overload events", and summary item 1 repeats "about half the engine's torque in the benchmark ZL1's first gear". Three problems:

- No specification makes the ceiling a rating torque. S01 step 10 sets T_in,max = T_e,max × the architecture's overload factor. S04 rates the S02 spectrum and checks S02's overload events statically. The spectrum is already traction-limited where it should be: S02 caps the full-throttle events at μ ξ m g.
- S01 v0.3 (BACKLOG 31b) rules that for the performance class the dynamic ceiling is "reported, never a cap", because production performance cars launch above it (part torque with clutch slip, torque management, tyres with μ > 1). The ZL1 is that class. Using it to set a rating torque reads the ruling backwards.
- The numbers do not match the sheet's own run. The book's 400/454/569 N m use the S01 defaults l_f/L = 0.5 and h = 0.5 m; the S01 v0.3 benchmark uses the pack's l_f/L = 0.46 (B1-S07) and reports a ceiling of 3.56 overall at 1836 kg, which is 368/417/523 N m at μ 0.9/1.0/1.2 (0.42/0.47/0.59 of 881 N m). The pending markers would clear to different values.

The second paragraph is superseded as well. S01 v0.3 replaced the 65 km/h default with a sub-class table; the ZL1 is muscle/GT (T_max ≥ 600 N m, rear-driven), v_1 = 95 km/h, and S01.5b gives 8.80 overall, i_1 = 2.36 against the production 2.29 (+3.0 %, reported INFO because no v_1 is published). "The target ... for a performance car is far higher than the default" is no longer true.

What to print instead: the ceiling as S01 reports it (a flag for this class, with the pack inputs), the statement that the spectrum carries the traction limit through S02's full-throttle events, and T_in,max per S01 step 10 for the static check. If lane B wants "rate first gear at the ceiling" as a rule, it is a BACKLOG row to the specification owner, not a book statement.

**D-II-02. Part II prints the v0.1 specifications the correction batch has replaced.** Each item below is a passage that must change to the v0.2 text (or v0.3 for S01). Where the book's own correction was adopted, the conflict box becomes a short note that the specification was corrected on 2026-11-01 (ERRATA row of that date), keeping the evidence that settled it.

| Where | Prints | v0.2/v0.3 says | Change |
| --- | --- | --- | --- |
| §4.1 | "Sheet S01 v0.2 sizes"; CAL_S01_v1_target 65 km/h; 3.45 | v0.3; sub-class table 65/95/105 km/h; ZL1 → 2.36 | D-II-01 |
| §4.4 box "two equations in the face-load factor", §4.4 lead-in "both … are written wrongly in the S04 specification", summary item 4 | S04 has 2√x and N_F without the numerator; S05.5 uses c′ | S04 v0.2 has √(2x) and the numerator; S05 v0.2 S05.5 uses c_γβ | Rewrite as resolved |
| §4.5 S05.3 and box "how much tip relief" | C_a = (F_t/b)/c′, "the specification is flagged" | S05.3 = (F_t/b)/c′ + f_pt | Print the v0.2 equation; box becomes a note |
| §4.7 flank fracture | "The S04 specification omits both the offset and the material factor and is flagged" | S04 step 10: A_FF = τ_eff/τ_per + 0.04, τ_per = K_τ,per K_material HV | Delete the flag sentence |
| ch 5 notation paragraph | "S06 … uses θ for slope, S_S … and φ for the spline load-share factor" | S06 v0.2 writes k_φ in S06.5; θ(x) and S_S stay with a local-use line to φ_sh(x) and S_st | Update |
| §5.5 critical speed | "the 0.7 is practice, and no held document states it" | CAL_S06_ncrit_margin (step 6) | Cite the mark (rule of BACKLOG 50) |
| §5.9 speed limits | "The S06 and S07 specifications quote speed bands that no held document states" | S06 v0.2 adopts the held values (L10-084, L10-074, L05-075); S07 step 8 still prints 0.5–0.8 × 10⁶ and 1.5–2.0 × 10⁶ | Say S06 is corrected; S07 still to be (ERRATA row of this review) |
| §6.1 S05.1 and its paragraph; §6.8 "One overlap is unresolved"; summary item 1 "four of the eight terms" | F_βx with f_Hβ1, f_Hβ2, f_br, f_bp in the root sum | S05.1 = \|f_sh + f_tors + f_hd + f_th\| + √(f_ma² + f_br²), f_ma from S23 | Reprint S05.1; delete the overlap paragraph; recount the terms |
| §6.3 S22.2 and box "the minimum preload, with or without the thermal term" | F_M,min without ΔF_Vth; "the S22 specification is flagged" | S22.2 carries ΔF_Vth inside F_M,min | Reprint; box becomes a note |
| §6.3 tightening factor | "S22 defaults to α_A = 1.7 … at the bottom of the 2015 band" | S22 v0.2 step 4: default 2.0 (`CAL_S22_alphaA`); §6 table still 1.7 (`CAL_S22_alpha_A`) | Hold until the specification owner settles its own default (ERRATA row of this review) |
| §6.3 box "endurance amplitude of a bolt thread" | S22 labels 0.85(150/d + 45) for rolled-after-HT, no cycle basis | S22 v0.2: before HT, N_D = 2 × 10⁶ | D-II-03 |
| §6.4 thermal | "The S23 specification estimates … 10 µm per 100 K … flagged"; "the S07 specification quotes a smaller figure … flagged" | S23 v0.2: 64 µm; S07 v0.2: ≈ 130 µm | Delete both flags |
| §6.7 shims | "The S23 specification quotes a narrower normal-class width tolerance and is flagged" | S23 v0.2 §9: T ±200 (K), +100/0 (N), rings 0/−200 | Delete the flag |
| §7.2 S24.1, the table row "S24, 1.2 y_τmax", box "how far below the Hertzian shear peak", summary item 3 | CHD ≥ 1.2 y_τmax; "0.3 to 0.4 times the half-width" | CHD_550 ≥ 2.1 y_τmax (MQ/ME), 3.2 (ML); 0.78 b_H only | Reprint S24.1; drop the 1.2 row; box becomes a note |
| §7.2 time law | "CAL_S24_k_carb should be read as a total-depth coefficient" | S24 v0.2: CHD_550 = f_eff k √t, CAL_S24_f_eff 0.6 | Print the v0.2 form; with f_eff 0.6 the NASA cycle gives 0.92 mm against the measured 0.97 (−5 %). Do not repeat the specification's "NASA 9310 data ≈ 0.54" (D-II-11) |
| §7.4 retained austenite | "class limits that no held source confirms" | CAL_S24_class_limits, blank until C07-001 | Cite the mark |

**D-II-03. The bolt-thread endurance box no longer holds at a common cycle basis.** The box argues that the specification's 0.85(150/d + 45) and the thesis's 0.75(180/d + 52) "agree near 50 MPa, so the disagreement is not the number". That was true while the specification had no cycle basis. S22 v0.2 now states its form at N_D = 2 × 10⁶ "per VDI 2230:2015", for threads rolled before heat treatment, and names L07-068 as reproducing it. L07-068 (pp. 12, 28) prints 0.75(180/d + 52) at 10⁷ cycles and rescales to 2 × 10⁶ with a slope of 4 (× 5^0.25 = 1.495). For d = 12 mm that is 75.1 MPa at 2 × 10⁶, against the specification's 48.9 MPa at the same basis, 54 % apart. L07-068 does not print the 0.85 form, and neither does the KISSsoft manual (L07-014, searched). The only held support for the 0.85 form is Shoberg's ±51 MPa, which matches it only with the minor diameter (51.2 MPa).

The book cannot settle this; the specification owner must (BACKLOG row of this review). Until then the box should state both forms at 2 × 10⁶ (48.9 and 75.1 MPa for M12), say that the specification's citation of L07-068 does not hold, and not call the difference a label question.

### Moderate

**D-II-04. Notation.** Against NOTATION.md v0.3 and the rulings of BACKLOG 15, 27 and 53:
- Shaft slope is φ_sh (NOTATION §1 row "Shaft slope"; BACKLOG 27b). Ch 5 writes φ (S06.2 line, §5.2 text, notation paragraph).
- Wöhler exponents are k_F, k_H, k_B (BACKLOG 53). Ch 4 writes T_eq(p) and "p about 8.7 … 6.6" and Haibach's "2p − 1"; ch 5 writes S07.2 with p = 3, 10/3. S02.2 itself still writes p with a local-use line, so the book should print k and say once that S02 writes p.
- §4.5 writes TE(φ) with φ the mesh angle. φ is now gear step, shaft slope and the S01 progression parameters; use a local symbol and say so.
- p_H for Hertzian pressure (ch 7) and k_φ, C_bore, α_A, S_st, n_sh,max are correct.

**D-II-05. Unrecorded numbers in the S03 paragraph.** §4.2 says the TR-6060's 85 mm "is within 2 % of the presizing at a constant-mesh ratio of 1.2 with 880 N m", and that ±0.3 on the ratio moves the answer by about 8 %. Neither number has a recompute row in `tools/PartII_recompute.csv` or a `[S03: pending]` marker, against the 31 October convention. Add both, with the S03.1 inputs used (K = 1.6, ψ_d = 0.8, the σ_HP taken).

**D-II-06. Townsend and Zaretsky erratum: confirmed, three edits.** The erratum stands (item 1 above). Edit it to say:
- the first term is 1.88 times the Hertz-consistent value (2 cos 20°), because the report used both the reduced radius and the tangential load; "doubled" overstates it slightly, and the heading "a doubled shear stress" can stay only as "nearly doubled";
- the report's own 1.71 GPa reproduces from R_eq = 7.62 mm and the normal load (1.710 GPa), which is the evidence that 7.62 mm is the reduced radius, stronger than the definition argument alone;
- the locator: the equations are on printed p. 9 (PDF p. 10) and the evaluation with R = 7.62 mm on p. 8; cite "pp. 8–9".
The run-in stress check is right: 248 000 psi × √(700/3305) = 114 100 psi = 0.787 GPa, and 111 000 psi = 0.765 GPa against the printed 0.756.

**D-II-07. §6.3 tightening factor.** Beyond the D-II-02 row: the book says the 1.7 default "sits at the bottom of the 2015 band, which is the right place only if the friction class is known". S22 v0.2 now quotes Table A8 bands by method (torque wrench with supplier friction data 1.7–2.5, default 2.0). Rewrite once the specification owner settles 2.0 against 1.7.

### Minor

**D-II-08.** §6.1 "scaled to 25 mm, the study's housing term is about 4 to 5 µm" has no recompute row; add one with the Kim 2018 face width used.

**D-II-09.** §4.1 summary item 1 and §4.7 "the launch shocks above the traction ceiling of §4.1": follow D-II-01.

**D-II-10.** §5 key idea: print a_1(97.5 %) = 0.417 from eq. 2.53 so the reader can apply the rule; ISO 281's a_1 formula covers 90 to 99.95 %.

**D-II-11.** §7.2 time law: if the book cites the f_eff default, give the NASA gear's own value. The report's carburising step is 1172 K (1650 °F, about 899 °C) for 8 h (Table III), so the 900 °C coefficient 0.54 mm/√h applies, the total depth is 1.53 mm and f_eff = 0.97/1.53 = 0.63. The specification's "NASA 9310 data ≈ 0.54" comes from applying the 925 °C coefficient (0.635 × √8 = 1.80 mm; 0.97/1.80 = 0.54) and is logged against S24.

**D-II-12.** §7.2 worked example: S24 §7(b) expects the NASA gear to "pass" the 0.15–0.3 m_n rule; the book's table shows it 2 % over. The book is right; the specification's expectation is logged (ERRATA row of this review).

### Known items not re-raised

The 101 pending numbers, the missing figures, the library gaps (DIN 743 example, ISO 6336-5 table, casting rules, shim ranges, process costs), and the Part I findings queued in `CHANGES_PartII.md`.

## Checked and correct

Every printed-input reproduction in the four worked examples (item 3); the Rinaldo literal-unit erratum (factor 6.894 on the stiffness, 25.4 on the misalignment); the NTN unit and Y erratum arithmetic; the Abrahamsson a_1 erratum and its 16 % explanation; the Marsh 40.375 erratum (2.695 mm; 2.320 mm with 40.75); the Errichello 100.00 mm centre distance; Cowper's shear coefficient (0.886 solid, 0.620 at d_i/d_o = 0.5); the half-bore torsion and mass figures (6.25 %, 25 %); C/C_90 = 90^0.3 = 3.857 and the factor-90 life error; ν_1 = 9.0 mm²/s at 1440 rpm and d_m 175 mm; the bore-stiffness example (21.9 N/µm, 228 µm, 2.86 mm, +56 % for magnesium); the Kim housing shares (15.7 % and 25.7 %); the thermal fits (88, 90, 44 µm); IT5/6/7 for the 30–50 mm step (10.9, 15.6, 25.0 µm); σ_ASV at d = 12 (48.9 and 50.3 MPa) and at d_3 (51.2 MPa); L07-068's 48.6 → 72.7 MPa for M14; every case-depth rule in the §7.2 table; the Harris figures (1.53 mm, 0.34); Tobie's 0.78/0.80 mm against the module rule's 0.45/0.75 mm; the 25 % pitting-safety swing (1.20/0.803 = 1.494); the shaft-steel yield loss (750 → 550 MPa, 27 %). No `\std` remains in Part II, and no number rests on [standard practice].

## Rows raised

ERRATA (2026-11-01, tagged [D]): Part II §4.1 rating torque (D-II-01); Part II superseded specification text (D-II-02); Part II/S22 v0.2 σ_ASV cycle basis and citation (D-II-03); L07-022 erratum confirmed with the 2 cos 20° factor (D-II-06); S07 v0.2 §8 roller a_ISO point; S07 v0.2 step 8 speed limits; S22 v0.2 α_A default and step-4 text; S24 v0.2 f_eff basis and §7(b); S05.1/S23 bearing tilt counted twice; S06 v0.2 step 8 symbol and missing calibration row.

BACKLOG: one row to lane B (apply this review), two rows to the specification owner (S22 σ_ASV and α_A; the v0.2 residues in S05/S06/S07/S23/S24). Numbers in the BACKLOG file.

### Specification items found while checking Part II against v0.2

These are not Part II defects, but the review request asked for the v0.2 text, and BACKLOG 38 asked lane D to check the S07 roller point.

- **S07 v0.2 §8, roller a_ISO at κ = 1, e_C C_u/P = 0.1.** L07-057 eq. 5.13 as printed (p. 139, read on the page image): a_ISO = 0.1[1 − (1.5859 − 1.2348/κ^0.071739)(e_C C_u/P)^0.4]^−9.185. At the acceptance point this is 0.1 × (1 − 0.3511 × 0.3981)^−9.185 = **0.399**, which is lane B's 0.40. The specification's "reasoning model computes 2.84" does not reproduce from the printed equation; raising the bracket to 0.4 as well (the ball-bearing pattern) gives 1.63, not 2.84 either. The ball value 2.43 (L05-048 eq. 19) is confirmed (2.4305).
- **S07 v0.2 step 8** still quotes 0.5–0.8 × 10⁶ and 1.5–2.0 × 10⁶ mm/min, although the BACKLOG 39 ruling says the held n·d_m values apply "wherever quoted (S06/S07)".
- **S22 v0.2** gives two tightening-factor defaults (step 4: 2.0, `CAL_S22_alphaA`; §6 and §7(b): 1.7, `CAL_S22_alpha_A`), and step 4's text writes F_M,min without ΔF_Vth while S22.2 includes it.
- **S05.1 and S23 step 5** count bearing tilt from clearance twice: S23's f_ma includes "bearing tilt from clearance", and S05.1 adds f_br beside f_ma. S05's own note says S23 combines only f_Hβ1, f_Hβ2 and bore parallelism.
- **S24 v0.2** `CAL_S24_f_eff` basis "NASA 9310 data ≈ 0.54" should read 0.63 (D-II-11); §7(b) expects "pass" for a gear that is 2 % over the 0.3 m_n bound (D-II-12).
- **S06 v0.2** step 8 writes p = 2T/(d_m h_w L φ z) while S06.5 writes k_φ; `CAL_S06_ncrit_margin` is named in step 6 but missing from the §6 table.
