# Lane D review: Book Revision B, Part IV (chapters 11–14)

Reviewer: lane D (Opus), fresh chat, batch 4 · Review date 2026-11-02 · Object: `01_Book/RevB/build/PartIV.pdf` (76 pp.) and its sources `chapters/ch11`–`ch14`, `parts/p04.tex`, `tools/recompute_partIV.py`, `tools/PartIV_recompute.csv`, `tools/partIV_checks/`, read against the specifications as they stand on 2026-11-02: S11 v0.3, S12 v0.3, S13 v0.2, S14 v0.2, S15 v0.2, S18 v0.2, S19, S21 v0.3, S01 v0.4, NOTATION v0.5, and the library pages cited under each finding.

Independence: I did not open `WORKLOG_B.md`, `LOG_ROWS_lane-B_*` or any lane B or writer-agent chat. I read `REVIEW_REQUEST_PartIV.md`, `CHANGES_PartIV.md` (the deliverable change list), CHARTER.md, LANE_PROMPTS.md, the four logs, the specifications above and the library pages named below.

## Verdict

**Part IV passes on physics, sources and arithmetic, and is not done until the alignment in D-IV-01 is applied.** No source misreading of the kind the request feared turned up in chapters 12–14. I re-read the pages behind the riskiest attributions (L01-021 pp.137–139, L01-018 pp.2 and 5–8, L01-049 pp.8, 14–15, L01-056 pp.20–25, 39–46, L01-050 p.21, L01-058 pdf pp.220 and 227, L01-009 pp.2, 5–6, 9, L01-011 pp.5–6, L01-043 p.8, L01-026 p.435, L01-029 p.4, L01-025 p.9) and each supports the sentence that cites it. Lane B's correction of the lock-up piston bias stands: L01-021 p.139 says the lower cover-side pressure "would push the lock-up piston to the right" (towards the cover) and that through-flow losses hold it off.

The arithmetic is clean. `recompute_partIV.py` reruns to a file identical to `PartIV_recompute.csv` (542 rows, no duplicate ids). I recomputed about 130 printed values by hand or in a separate script, every worked example end to end among them; all reproduce. The 99 rows over 0.5 % are Revision A or published-source values that the recomputation shows wrong, or loose wording the text already corrects (BACKLOG 83 asks lane B to sort them; I found none that is a Revision B error).

What fails is timing. Five specifications were corrected on 2026-11-02 after Part IV was written, largely on lane B's own findings. Eight conflict boxes, two summary items and one equation now report as open a defect the specification has fixed, and three equation tags point at labels that do not exist or no longer mean what the book prints. This is mechanical, like D-II-02 in Part II. Separately, the corrected specifications carry the new ruling in their header and equation lines but not in their method bodies, and S14.3's new double-star condition is wrong; those go to the specification owner (spec items S-1 to S-4), and the book should cite the ruling, not the stale body.

Lane B applies D-IV-01 to D-IV-09; I re-read the changed passages only.

## Results against the review request

| # | Item | Result | Note |
| --- | --- | --- | --- |
| 1 | Ch 12–14 read for source misreadings | PASS, two minor | D-IV-03 (Thornton's 56 % and 57 % are two different cases; one quotation not verbatim). Everything else checked on the page holds; list under "Checked and correct". |
| 2 | S13 stall coefficient (ch11 §11.6) | PASS; now adopted, box stale | The default 2–4 × 10⁻⁵ is per rpm²: ×(30/π)² = 91.2 gives 3.1 × 10⁻³. Held values reproduce: L01-054 3.1 × 10⁻³ as printed; Chalmers CF 3.272 × 10⁻³ / (ρD⁵) at 250 mm is 3.9–4.1 × 10⁻³ for ρ 820–850; L01-003 C_cap 4.43 / 830 = 5.3 × 10⁻³. K 1913 rpm/√N m at λ 3 × 10⁻⁵, D 0.25 m and 0.636 m for K 185.1 reproduce. S13 v0.2 adopted both items, so the box becomes a note (D-IV-01 A1, A2). |
| 3 | Signed basic-ratio forms (ch13) | PASS | Derived (13.4) and the Lepelletier i_4, i_5 from (13.1) independently; they match the printed forms. Numerically: M85 0.677 and 1.450; GM fit 2.3637/1.1522/0.8521/0.6667; 6HP26 from tooth counts 4.1708 to −3.4025; Cazangi 4.2937 and −3.1267. |
| 4 | New worked examples | PASS | Converter sizing: K 146.0, D 0.276 m, 0.251 m for K 185.1, idle 23.0/14.3 N m. Slip energy: the turbine-referred balance is exact for one slipping element (dissipation = ∫(T_t + J\|ω̇\|)(ω_t − i_2 ω_out) dt), 5080 J and 2910 J reproduce. `eq:plnreaction` (13.13): carrier reaction (i_0,3 − 1) i_fr T_t, 1058.4 / 1059.9 N m reproduce, and so does L01-037's 208.3 N m on the front sun. |
| 5 | Revision A misreadings boxed (ch14, ch12) | PASS, one refinement | MIT adaptation: Kalman-filter Jacobian, K₁, K₂, F₀ adapted, LMS not used (L01-056 pp.40–46) — confirmed; see D-IV-03. Observer 54/85 psi are "maximum estimation error" bounds used to set the gains (L01-058 pdf pp.220, 227) — confirmed. Ejiri, Rosbi and Wramner attributions in ch12 — confirmed on the pages listed. |
| 6 | Notation; BACKLOG 50 | PASS | Chapter-local symbols are declared in each notation paragraph and avoid NOTATION's reserved T_p, n_p, α, σ, C, R. i_0 is in NOTATION v0.5. One `\std` without a number (ch14 §14.9.3) and one deliberate `\nosrc` (ch13 GM set, said in the text to be a demonstration set). All 23 calibration names exist. S13 v0.2 still writes T_p, n_p (spec item S-1). |

## Findings

### Major

**D-IV-01. Part IV prints as open what the 2026-11-02 corrections have ruled.** Each row is a passage to bring to the current specification. Where the correction followed the book, the box becomes a short note that the specification was corrected on 2026-11-02 (ERRATA row of that date), keeping the evidence that settled it.

| Row | Passage | Book says | Specification now | Change |
| --- | --- | --- | --- | --- |
| A1 | ch11 §11.6 box "the specification's stall coefficient, and which way is tight" | S13's λ_stall is 2.0 to 4 × 10⁻⁵ and per rpm²; "until the default is corrected, no stall speed or diameter from the sheet's default should be quoted"; the printed `CAL_S13_lambda_stall` mark carries the old range | S13 v0.2 §6: 3–5 × 10⁻³ per (rad/s)² with the three held values; step 1: high K is looser | Note, not conflict. Print the mark with the v0.2 default. Keep the 1900 rpm/√N m and 0.63 m arithmetic as the record. Drop the "until corrected" sentence. |
| A2 | ch11 summary item 6 | "the specification's default is per rpm² and off by (30/π)²" | corrected | "S13's default was per rpm² until v0.2." |
| A3 | ch12 opening box "what the sheets do not compute yet" | S13 "is at version 0.1", no lock-up, rotation-bias, shudder, damper or pendulum relation; three additions proposed | S13 v0.2 header: lock-up capacity by the S12 form with the rotation-bias pressure, shudder screen by S12's dμ/dv rule, secant k_eff = T(θ)/θ (also S11), pendulum R/r = n² (S21 references it), acceptance cases on L01-013/L01-006 | Rewrite as a note that the proposals were adopted. Keep `\rc` on these numbers until the S13 step 8 body carries the equations (S-1), then retag them `[S13: pending]` (k_eff also `[S11: pending]`). Also drop "the June study guide that the section asks to reproduce has no lock-up worked example" once S13 §7 is rewritten. |
| A4 | ch12 §12.3.1 box "three forms in one specification" and ch14 §14.3 box "three centrifugal forces for one chamber" | S12.2 prints three forms; book waits for a ruling | S12 v0.3: free-surface form at the fill radius, (πρω²/4)(r_o,p² − r_fill²)² | One note in ch14, a cross-reference in ch12. Keep ch12's point that a converter clutch has two films at different speeds and uses (12.4) region by region; S13 v0.2 takes the same route. The 1.20/1.67/2.92 ratios stay as the record. See S-3 on the general form. |
| A5 | ch12 §12.7 box, last sentences | "No sheet has that check yet; it is logged for the S21 owner" | S21 v0.3 §6: `CAL_S21_subharmonic`, order-½ coincidence flag | Cite the mark; "run the order-one-half case" now has a sheet behind it. |
| A6 | ch13 §13.3 box "the specification covers single-star sets only"; summary item 2 "S14 has only the first kind so far" | single-star only; one assembly condition; no clearance; no NOTATION row | S14 v0.2 header: signed i_0, double-star relations (L01-037 eq. 6), two Ravigneaux assembly conditions, planet–planet clearance; NOTATION v0.5 has i_0 | Note. Do not quote S14.3's new double-star coaxiality line: it is wrong, and the chapter's own worked example shows it (S-2). Cite (13.5)–(13.6) from L01-035 instead. |
| A7 | ch13 §13.4.1 "logged for the specification owner"; §13.5 6HP26 box "this book proposes it as S14's Lepelletier acceptance case"; summary item 9 | proposals | S14 v0.2 header adopts the 6HP26 kinematics/statics/efficiency case and the 10 − 3 = 7 enumeration | Say they are S14's acceptance cases. |
| A8 | ch13 §13.7.1 box "two equations for one efficiency" | "S14 adopts (13.15)", with (13.14) as a second route for the acceptance case | S14 v0.2: standing-ratio (basic-efficiency) method primary, rolling power the cross-check at 0.002 | Reverse the sentence. The 0.0016 maximum difference passes the 0.002 cross-check. Add one line the book can now state: for one loaded set the Willis power-flow result is exact, and in sixth gear (sun held, carrier in, k = \|i_0,2\|) it is η = η_0(1 + k)/(1 + kη_0), which is (13.14); (13.15)'s (k + η_0)/(k + 1) is the approximation there, and both coincide in third. |
| A9 | ch13 box "which mesh efficiency?" | the default "should say where it comes from" | S14 v0.2 §6 states the basis and that L01-037 Table 7 runs at 0.97 | Note. |
| A10 | ch14 §14.3 eq. (14.4), tagged [S15.4]; summary item 4 | p_req = S_T × (T_req/(n_f μ r_m) + F_spring − F_cf)/A_p | S15 v0.2 step 3: S_T multiplies the torque term only, p_req = (S_T T_req/(n_f μ r_m) + F_spring − F_cf)/A_p; there is no (S15.4) label in S15 v0.1 or v0.2 | Print the v0.2 form. Cite "S15 step 3" until the owner labels it (S-4). The worked example is unchanged (F_spring = F_cf = 0). |
| A11 | ch14 (14.5) tagged [S15.3]; §14.7.1 boxes "two fill models, and a benchmark that is not there" and "turbulent orifice or mixed law?"; (14.11) [S15.3] | S15's law is purely turbulent; no spring floor; §7 cites a Watechagit example that does not exist | S15 v0.2 S15.3: Q = C_d A √(2Δp/ρ) + K₁Δp, compliance model with the spring force as a pressure floor; header: §7 fill case from L01-056, B3/B4 pump checks NOT_RUN | Tag (14.9) as the S15.3 law and (14.5) as its turbulent term. Both boxes become notes. The §7 body has not been rewritten yet (S-1); cite the header ruling. |
| A12 | ch12 §12.5.2 (two uses) and ch14 cite [S12.6] | | S12 step 6 is prose with no (S12.6) line | Cite "S12 step 6" until the owner labels it (S-4). |

I checked every `\sheq` tag in ch11–14 against the specifications: S12.6 and S15.4 do not exist; the other 19 do.

### Moderate

**D-IV-02. Pending markers on numbers no sheet will produce.** In ch13 §13.1.1 the Davies count 1, the planar count −1 and the Ravigneaux 2 for both counts carry `[S14: pending]`; S14 step 3 computes the rank only. In the ch13 Revision A erratum, z_2 = 7 at 20°, the small-sun ratio 1.745 and the first gear 2.632 are evidence against Revision A's arithmetic, not S14 outputs. Retag them `\rc` (rows IV-13.92 to IV-13.95, IV-13.17, IV-13.80, IV-13.81 already exist).

### Minor

**D-IV-03.** ch14 §14.9.4: "The test perturbed the piston travel …, the free travel and the two spring rates by ±10 % and started from 25 initial conditions; the scheme converged in 56 % and 57 % of the runs in the two cases reported." L01-056 p.44 gives 56 % with nominal transmission parameters and p.46 gives 57 % under the ±10 % off-nominal conditions. Say so; the Revision A erratum's "Only the 56 and 57 % stand" is fine. The LMS quotation is not verbatim: the source reads "the convergence of the Jacobian is sensitive to proper selection of the learning rate α" (p.41).

**D-IV-04.** ch11 §11.9 worked example: "thermal masses at the low end of S19's typical ranges" holds for the 10 kg housing and 20 kg internals (S19: 10–40, 20–60 kg) but not for 7.47 kg of oil, near the top of 1.5–9 kg. "At S15's 5 to 10 L/min … would raise the through-flow by 203 to 406 K" pairs the numbers in reverse (406 K at 5 L/min, 203 K at 10).

**D-IV-05.** ch11 §11.8: "Slip, not speed, drives it." follows from one unit's CFD (L01-051); write "On that unit, slip and not speed …", which the next sentence already implies. Lane B listed this for confirmation; the rest of its ch11 list holds (below).

**D-IV-06.** ch12 summary item 2, "car schedules … lock from about 8 to 20 km/h in second gear and above": L01-011 p.6 gives Mazda's 5 mph without a gear; only S13's default is "2nd+". Drop "in second gear and above" or attach it to the 20 km/h.

**D-IV-07.** Figure 11.1 (p.115). The figure looks right, but the crop keeps the Revision A page's whole text layer: pdftotext of PartIV.pdf returns Revision A's caption "Figure 4.1: …" and rows of its Table 4.1, interleaved with the Revision B caption and the box below. A model reading the PDF or a markdown export gets duplicated, scrambled text. Flatten the crop (rasterise it, or strip text outside the clip) in `05_Evidence/RevA/crop_figures.py`.

**D-IV-08.** ch14 §14.2.2 "power at speed": the 3.0 kW uses the geometric 90 L/min, while S15.2 charges the delivered flow V_d n η_vol; at η_vol 0.95 it is 2.85 kW hydraulic, 3.35 kW at the shaft. Either apply η_vol or call 3.0 kW the upper bound.

**D-IV-09.** NOTATION has no rows for the converter, damper and pendulum symbols the chapters introduce (T_imp, T_tur, T_sta, n_imp, α_bl, σ_cav, C_cap, R_pd, r_pd, n_ord). They are declared locally, so nothing is wrong in the book; they need rows once S13 renames its T_p, n_p (S-1). For lane C after the spec owner.

## Reasoning lane B listed as supplied without a printed source

All confirmed, with the two edits above (D-IV-05, A8):
- ch11: §11.6 sensitivity (K ∝ D^−5/2) and idle load; stall-heat bounds; the cooler bound UA·ΔT is a true upper bound of S19.3 because 1 − e^−NTU ≤ NTU.
- ch12: two-cavity apply law (12.3); friction-block eigenvalues 0 and −2μ₁F_n r_m² and the positive-definiteness bound μ₁F_n r_m² < a₁c₁/(a₁ + c₁); Coulomb slip isolation (holds for a constant μ, which the text says); 30.4 Hz spanning both stages (stated as an inference); k_eff, now adopted in S13 v0.2; the rotation-bias worked example (consistent with L01-021 p.139); the engine-speed-freedom argument (labelled the book's reading).
- ch13: signed forms (derived independently); rank-based mobility; the three inadmissible pairs; sixth-gear algebra; series/parallel loss ratios 3.9 to 8.9.
- ch14: slip-energy balance; compliance reading (42 cm³ × 8/7000 = 0.048 cm³); mixed law for passages (now S15.3); p_kiss at plate contact (consistent with L01-056 eq. 2.4 and its sign convention as printed); valve functions "by name"; lean bias as an observability argument (labelled so).

## Specification items found while checking Part IV (to the specification owner)

**S-1. The round-3 rulings reached the headers and equation lines but not the method bodies.** Lane A builds from the body.
- S13 v0.2: step 8 body still has only the CPA order check, none of the four equations in the header; §7 still asks for B3/B4 converter data and "the June guide's worked example"; §8 still has "June guide example exact"; §6 labels λ in "Nm/(rad/s)²", but λ = T/(ρω²D⁵) is dimensionless (CF = T/ω² carries N m s²); the symbol table still writes T_p, n_p, which NOTATION reserves.
- S14 v0.2: step 1 and the S14.1 line are single-star only; step 7 body makes rolling power the method; §7 and §8 carry neither the 6HP26 case nor the Lepelletier enumeration.
- S15 v0.2: §7 body still cites the Watechagit fill-time example and the B3/B4 pump checks.
- S12 v0.3: step 2 body still prints the garbled integral and says "the sheet implements … (π ρ ω²/4)(r_o,p⁴ − r_i,p⁴)", against its own S12.2 line.
- S21 v0.3: step 2 body has no order-½ check; only §6 carries `CAL_S21_subharmonic`.
- S03 v0.2: see `2026-11-02_sheet-S03.md`.

**S-2. S14.3 v0.2 double-star coaxiality is wrong.** "z_r = z_s + 2 z_p1 + 2 z_p2" holds only if the sun, both planets and the ring are collinear, which a double-star set never is. The first row of L01-035 Table 3, the chapter's worked example, has z_1 26, z_2 19, z_3 20 and z_5 80: 26 + 38 + 40 = 104, not 80. The geometric condition is the triangle closure of the three centre distances at the satellite angle (L01-035 eq. 8, book (13.6)). Replace the line with that condition; keep z_r = z_s + 2z_p for the single-star path.

**S-3. S12.2 v0.3's free-surface form is exact only when the oil surface sits at the piston's inner radius.** With p(r) = ½ρω²(r² − r_f²) the force on a piston from r_i to r_o is (πρω²/4)[(r_o² − r_f²)² − (r_i² − r_f²)²], which reduces to the printed form at r_f = r_i. When the oil stands inward of the piston (r_f < r_i), the printed form evaluated at r_fill overstates the force by (πρω²/4)(r_i² − r_f²)². Print the general form, or restrict the line to r_fill = r_i,p.

**S-4. Missing equation labels.** S15 has no (S15.4) line for p_req (step 3 prose) and S12 has no (S12.6) line for the slope requirement (step 6 prose); the book cites both.

## Checked and correct

Recomputed and in agreement with the text (selection): ch11 K 166.9/185.1/184.9, 19 % and 11 %, Table 11.1 K column and the 17.5 %/63 % loosening, Kotwicki 7.1315 vs 7.002 × 10⁻³, 0.973 and 269 mm, 12.2 %/2.3 %, 28.7 %, σ 1.56×, stall heat 56.2 kW, 33.5 kJ/K, 36 s/16 s, 9 kW; ch12 0.254 s, 8.8 cycles, 5.9 %, 26.8×/58.7×, Table 12.1 conversions, secant columns and ratios, 593 N m, 618.5/338.5 N m, 42.28 %, 54.33/58.27 Hz, 1.165, δ_k 5.2/6.9/7.2, R/r 4/2.25/9/16, 291/978/2454/7200 rpm, 1304/1956 rpm, 75.9 %, 1.474/1.149/0.49, 314 W; ch13 η_3 0.9864, η_6 0.9874/0.9877, η_d 0.9603/0.93149, Ravigneaux synthesis (z_3 20, z_2 19, n_p < 6.47/8.37), shift-matrix DTS pairs (1–5, 1–6, 2–5, 3–6; 7 with reverse), idle 10.5/13.7/3.2 N m, spreads 4.33/6.035/7.07/7.80, the 38 + 46 = 84 erratum; ch14 42 cm³ and 14–50 L/min, 13.5 cm³/rev, 8.5 L/min, 36.7 cm³/rev, 0.56 kW, 0.28 N m/bar and the 70 % share, 17.1 cm³, r_m 94.7 mm, 1273 N m, 1.203, 0.865 MPa, 0.083, 1.17 MPa, 1.46, 1.05 L/min at 1 mm, leakage 1.95/2.5/1.25 and exponents 3.4/5.5, viscosity-fit 31 vs 20.7 and 813 mm²/s, torque hole 41 %, bump 158.5 N m/16.8 % and 181 N m/19.1 %, 54 psi = 0.372 MPa.

Pages read on the device and found to support the text: L01-021 pp.137–139 (ω* definitions, piston pull and through-flow balance, 0.20/0.14 mm, 1.00 mm in 0.3–1.5 mm, 2.0 mm stopper); L01-018 pp.2, 5–8 (32.7 Hz, 60–100 rpm, 4.0 s⁻¹, μ₁ 0.011, c₁ tuned to 4.0, 3 % analysis and 10 % hardware absorber, ζ 0.1, external damping without effect on mode 2, the 1050 rpm forced case); L01-049 pp.8, 14–15 (1630 rpm/54.33 Hz, 159.15 → 91.86 rpm, 1668 rpm/55.60 Hz against 47.71 Hz, 1748 rpm/58.27 Hz); L01-056 pp.20–25, 39–46; L01-050 p.21 Table 3 and the 80 % choice; L01-058 pdf pp.220, 227; L01-009 pp.2, 5–6, 9; L01-011 pp.5–6; L01-043 p.8; L01-026 p.435; L01-029 p.4; L01-025 p.9.

## Rows raised

ERRATA (2026-11-02, [D]): S14 v0.2 S14.3 double-star coaxiality (S-2); S12 v0.3 S12.2 general free-surface form (S-3); S13 v0.2 §6 λ unit (S-1); Book RevB ch14 §14.9.4 Thornton convergence cases (D-IV-03).
BACKLOG 86 (lane B: apply this review), 87 (spec owner: S-1 to S-4).
