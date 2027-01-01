# Part IV (chapters 11–14): sources, decisions and open items

Lane B, 2026-11-02. Part IV, "Torque-converter automatics" (charter §5), is rebuilt from Revision A Part II (chapters 4–7) with the June torque-converter study guide merged into chapters 11 and 12. Build: `build/PartIV.pdf`, 76 pages, no undefined references, no `ID?`, no overfull boxes. Whole book 211 pages.

| Rev B | Title | Rev A source | Pages |
| --- | --- | --- | --- |
| 11 `ch:converter` | The torque converter | ch 4 (raw text lines 270–1175) + guide §§2.1–2.7 | 12 |
| 12 `ch:lockup` | Lock-up, dampers and shudder | ch 5 (lines 1178–1681) + guide lock-up, CPA and shudder items | 14 |
| 13 `ch:planetary` | Planetary gearsets | ch 6 (lines 1685–2992) | 14 |
| 14 `ch:hydraulics` | Hydraulic control and the clutch-to-clutch shift | ch 7 (lines 2998–3848) | 18 |

## Round 12 (2026-11-08): pending numbers resolved (audit F1); no `\pend` left

Form, method and totals: CHANGES_PartI.md, Round 12. Part IV: 192 markers; 122 lane C patches (9 on corrected rows), 51 same-sheet rows found by recomputed value, 2 on rows added, 2 tags switched, 1 printed value corrected, 14 valueless tags rewritten.

| Passage | Change |
| --- | --- |
| ch11 | 19 % is `rc` row IV-11.08 (tag S13 → rc); 11 % on IV-11.09; capacity ×1.61 on new row IV-11.82b, 61 % on IV-11.16; S13 sizing and idle rows IV-11.80 to IV-11.84; thermal rows IV-11.87 to IV-11.94, IV-11.48; computed-columns note and the 17.5 %/63 % sentence cite IV-11.69-5 and -7 (was the non-row `\rc{IV-11.69}`) |
| ch12 | 85.0 % on IV-12.80 (the row the sentence names); order rows IV-12.72 to IV-12.76 |
| ch13 | corrected rows: sun held 1.5 (IV-13.01, not the 6HP26 i₃), assembly 18 (IV-13.15), C(5,2) = 10 (IV-13.22), the 10/10 pair counts swapped back (IV-13.185 not single-transition, IV-13.188 five choose three), TCC slip 3 % (IV-13.112, not the UB80E capacity factor); 0.09 % on new row IV-13.195b; loss and ratio rows IV-13.105 to IV-13.107, IV-13.42 to IV-13.44, IV-13.56, IV-13.71, IV-13.110, IV-13.192; tags without numbers become row references |
| ch14 | fill volume and fill flows on Part IV's own rows IV-14.82 to IV-14.84 (lane C had Part V rows and, for 14 L/min, a pressure in bar); hot-idle delivery 40 % → 40.5 % (IV-14.117); pump rows IV-14.85, -14.86, -14.88, -14.81; brake rows IV-14.47, -14.50 to -14.52, -14.94; shift rows IV-14.59, -14.63 |

## Round 7 (2026-11-02): RULINGS round 6 §140, §133 applied

PartIV.pdf 78 pages (the front matter grew), clean; 193 pending, 31 calibration uses; rows IV-11.100–102 new (558 rows).

| Ruling | Passage | Change |
| --- | --- | --- |
| §140/§132 | ch11 §11.6: the "with or without ρD⁵" conflict box | → note: the held values are of two kinds (Chalmers CF = K_T 3.27 × 10⁻³ N m s²; the A4's λ 3.1 × 10⁻³ = K_T 4.3 × 10⁻³); S13 holds K_T, default 4.0 × 10⁻³, band 3.3–4.3 × 10⁻³, λ_stall listed per case; K_stall 146–166, 151 at the default (IV-11.100–102); L01-003 out of the car band. The interim misreading kept as the record (IV-11.98/99). The paragraph before it no longer quotes the interim "3 to 5 × 10⁻³" |
| §140 | ch11 summary 6 | λ_stall = K_T/(ρD⁵) from K_T 3.3–4.3 × 10⁻³, stall K 146–166 |
| §133/§148 | ch14 §14.7 notes | β_eff air term with the local fraction, x_air,0 (p₀/p)^(1/n)/(p n), p absolute, now S15's form; the "for the specification owner" paragraph closed |

## Round 6 (2026-11-02): BACKLOG 111 (A4) and RULINGS §112

ch14 §14.7 note: β_oil 16 760 bar (§112a), air-free 0.020 cm³ (IV-14.126), 3 % air 1.1 cm³ isothermal and 1.0 at n_poly 1.4 (IV-14.121, new IV-14.127); chapter 15's 10.1 cm³ now explained there as a linearisation and corrected in ch15. ch14 §14.3 note: S12.2 with r_f = max(r_i, r_fill) (§112c), both misreadings stated. PartIV.pdf 76 pages, clean; 553 rows.

## Round 5 (2026-11-02): lane D's Part IV review applied (BACKLOG 86) — for the re-read of the changed passages

Part IV is done (README). Build: `build/PartIV.pdf`, 76 pages; whole book built clean (no undefined or multiply-defined references, no overfull boxes, no `ID?`); 190 pending markers, 31 calibration uses, every `\calib` name and `\sheq` label checked against the current specifications by script (0 problems). Aligned to S12 v0.4, S13 v0.3, S14 v0.3, S15 v0.3, S21 v0.4 (later than the review's S12 v0.3 … S21 v0.3, so S12.6 and S15.4 are now real labels and are cited as such). New rows IV-11.95–97, IV-14.120–126 in `tools/recompute_partIV.py` (552 rows, ids unique). Originals in `_superseded/2026-11-02_r5-partsII-IV/`.

| Finding | Passage | Change |
| --- | --- | --- |
| A1 | ch11 §11.6 box "the specification's stall coefficient" | → note "corrected 2026-11-02": the old default and the 1900 rpm/√N m and 0.63 m arithmetic kept as the record (now `\rc{IV-11.85}`, `\rc{IV-11.86}`, not pending); mark printed as `CAL_S13_KT_stall` (v0.3 name), 3–5 × 10⁻³; "until corrected" sentence dropped. New paragraph: v0.3 labels the mark K_T = T_p/ω² (λρD⁵, N m s²) but the three held values are the dimensionless λ that S13.3 takes; they coincide in number only near ρD⁵ = 1 (261 mm at 830 kg/m³, IV-11.95); A4 K_T 4.3 × 10⁻³ (IV-11.96), L01-003 0.045 N m s² (IV-11.97). New spec item (BACKLOG) |
| A2 | ch11 summary 6 | "dimensionless λ_stall of 3 to 5 × 10⁻³ (`CAL_S13_KT_stall`). S13's default was per rpm² until v0.2" |
| A3 | ch12 opening box | → note: proposals adopted in S13 v0.2 (lock-up capacity with rotation bias, shudder screen, secant k_eff also S11, R/r = n², acceptance cases on L01-013/L01-006); `\rc` kept until the step-8 body carries the equations, then `[S13: pending]` (k_eff also S11). June-guide sentence dropped from this paragraph (the merge erratum keeps the fact) |
| A4 | ch12 §12.3.1 box; ch14 §14.3 box | ch12 → short note with the 1.20/1.67/2.92 record and a pointer to §14.3; two-film point kept. ch14 → note printing S12 v0.4's general form (new eq. `eq:hydfcf`, tagged S12.2) with r_f; both old closed forms shown as its r_f = 0 and r_f = r_i cases; the overstatement for r_f < r_i read with the r_f = r_i form stated (lane D's S-3); balance chamber as the difference of two such terms |
| A5 | ch12 §12.7 box | last sentences cite S21's order-½ coincidence check, `CAL_S21_subharmonic` |
| A6 | ch13 §13.3 box, summary 2 | → note: S14 v0.2 adopted signed i_0 (NOTATION row), double-star relations, two Ravigneaux assembly conditions, clearance. S14.3's linear double-star sum not quoted; the triangle closure (book eq. `eq:plnsynth`, L01-035 eq. 8) cited, with the 26 + 38 + 40 = 104 ≠ 80 check and S14 v0.3's correction. Summary 2: "as S14 writes them since v0.2" |
| A7 | ch13 §13.4.1, §13.5 6HP26 WE reading, summary 9 | "S14's acceptance cases (v0.2)", no "proposes"/"logged" |
| A8 | ch13 §13.7.1 box | → note, sentence reversed: S14 v0.2 primary = standing-ratio (basic-efficiency) method (13.14); rolling power the cross-check at 0.002, passed by the 0.0016 maximum. Added: for one loaded set the Willis power-flow result is exact; sixth gear η = η_d(1 + k)/(1 + kη_d) is (13.14), (13.15)'s (k + η_d)/(k + 1) the approximation, 0.0003 higher |
| A9 | ch13 "which mesh efficiency?" box | → note: S14 v0.2 states the basis and that L01-037 Table 7 runs at 0.97 |
| A10 | ch14 eq. (14.4), summary 4 | p_req = (S_T T_req/(n_f μ r_m) + F_spring − F_cf)/A_p, tagged S15.4 (labelled in S15 v0.3); S_T "on the torque term only … at the hot minimum friction coefficient" (S12 v0.4); worked example unchanged (F_spring = F_cf = 0) |
| A11 | ch14 (14.5), (14.9), (14.11); §14.7.1 boxes | (14.5) untagged, introduced as the turbulent first term of S15.3; (14.9) mixed law tagged S15.3; compliance form keeps S15.3 with the spring floor p ≥ (F_spring(s) + F_seal)/A_p. β_eff now the S15 v0.3 function (1/β_eff = 1/β_oil + x_air/(p n_poly), β_oil ≈ 15 000 bar, ≈ 33 bar at 3 % air near 1 bar, L02-057 p.57). Both boxes → notes. Fill-model note recomputed: air-free 0.022 cm³ (pending S15); 3 % air isothermal 1 → 9 bar abs 1.1 cm³, 2.7 % of the stroke (IV-14.121/122): the spring balance still governs the stroke. Ch15's 10.1 cm³ explained (33 bar held over the step). New spec item: with x_air held at its 1 bar value the S15 v0.3 air term overstates the compliance by p/p₀ (integral 2.8 cm³, IV-14.123); the local fraction is x_air p₀/p |
| A12 | ch12 §12.5.2, ch14 | `\sheq{S12.6}` kept: S12 v0.4 labels it |
| D-IV-02 | ch13 §13.1.1 box; Revision A erratum | Davies 1, planar −1, Ravigneaux 2 → `\rc{IV-13.94}`, `\rc{IV-13.95}`, `\rc{IV-13.92/93}`; z_2 = 7, 1.745, 2.632 → `\rc{IV-13.17}`, `\rc{IV-13.80}`, `\rc{IV-13.81}` |
| D-IV-03 | ch14 §14.9.4 | 56 % nominal (p.44), 57 % with ±10 % off-nominal parameters (p.46); LMS quotation now verbatim and attributed ("…sensitive to proper selection of the learning rate", p.41) |
| D-IV-04 | ch11 §11.9 WE | oil 7.47 kg "near the top of" 1.5–9 kg; housing and internals "the low ends of" 10–40 and 20–60 kg; 406 K at 5 L/min, 203 K at 10 L/min |
| D-IV-05 | ch11 §11.8 | "On that unit, slip and not speed drives it." |
| D-IV-06 | ch12 summary 2 | "The earliest published lock-up is about 8 km/h, and S13's default is 20 km/h in second gear and above" |
| D-IV-07 | Figure 11.1 | `05_Evidence/RevA/crop_figures.py` re-renders each crop through pdftocairo (only text inside the box survives) and uses a private temp folder; Figure 11.1 recut; pdftotext of PartIV.pdf no longer returns Revision A's caption or Table 4.1 |
| D-IV-08 | ch14 §14.2.2 WE | delivered 85.5 L/min at η_vol 0.95, 2.85 kW hydraulic, 3.35 kW at the shaft by S15.2 (IV-14.120/124/125); 3.0/3.5 kW called the geometric upper bound |
| D-IV-09 | NOTATION rows for converter, damper, pendulum symbols | not a book change; lane C after the S13 rename (S13 v0.3 symbol table now T_p, n_p per NOTATION) |

### BACKLOG 83 (1)–(2), lane B's items

(1) `tools/build_citations.py` reads `citemap.csv` and never rewrites it, so lane C's three alias rows (Rosbi 2015 → L01-016, Di 2019 → L02-043, EPA 2016 → L01-011) survive regeneration; the same three are in the script's ALIASES with the same IDs. The script now skips an alias already defined by `citemap.csv` and reports any ID mismatch (none); `citations.tex` regenerated, 347 labels, mapping unchanged.

(2) The 99 Part IV rows of `00_Charter/verified_numbers.csv` with status "deviates" (|dev| > 0.5 %) were read against the chapters. None needs a correction in Revision B. In every case the "printed" column holds the Revision A or published-source value, while Revision B prints the recomputed value or names the source value as wrong:

| Class | Rows | Count |
| --- | --- | --- |
| Revision A values that Revision B does not reprint (Rev A sections 4.x–7.x; record of what Revision A got wrong) | IV-11.08, 11.09, 11.14, 11.15, 11.19-STR-T1, 11.20-eta-T1, 11.19-STR-T2, 11.19-STR-I1, 11.20-eta-I1, 11.19-STR-I2, 11.20-eta-I2, 11.19-STR-S1, 11.20-eta-S1, 11.20-eta-S2, 11.25, 11.30-0.3/0.6/0.9, 11.31-0.3/0.6/0.9, 11.33, 11.44, 11.46, 11.48, 11.51, 11.53, 12.39–12.42, 12.51, 12.52, 13.85, 13.90, 13.91, 13.105–13.107, 14.09, 14.55, 14.60, 14.117 | 43 |
| Loose wording in Revision A ("about 20 %", "roughly 250 times", "eightfold"), within 5 %; Revision B prints the recomputed value to its own precision | IV-11.26, 11.32, 11.34, 11.50, 11.59b, 11.60, 12.11, 12.12, 12.13, 12.28–12.30, 12.49, 12.50, 12.62, 12.72, 12.81, 12.90, 12.91, 12.93, 13.170, 13.193, 13.195, 14.07, 14.21, 14.38, 14.41, 14.61, 14.63, 14.76, 14.107, 14.110, 14.116 | 33 |
| Revision A or source values more than 5 % off, which Revision B prints corrected or boxes as errata | IV-11.18 (22.5 %, not "about 20"), 11.54 (2.2 points), 11.59a (Kotwicki coefficient, 157 %), 12.14 (1.5 %), 12.18 (half of c₁), 13.17, 13.80, 13.81, 13.86, 13.94, 13.95, 13.109 (7.5×), 14.02, 14.03 (55.7/75 L/min), 14.39 (20.7), 14.74, 14.75 (12.7/12.5 %), 13.172 (0.0003 = 0.000346 to one figure) | 18 |
| Tolerances or resolutions, not values (pass) | IV-13.35, 13.37, 13.38, 13.125, 13.126 | 5 |

For lane C: the "printed" column of these rows is Revision A's value, but the "source" column says "book RevB Part IV", so a reader takes them for Revision B errors. Rows whose "where" is a Revision A section number (4.x–7.x) are Revision A checks; a status such as "revA, corrected in RevB" would say so (BACKLOG row).

## Note for lane D (2026-11-02, Round 4): Part IV passages that now point at corrected specification text

The round-3 rulings (BACKLOG 76 → S13 v0.2, 77 → S12 v0.3 / S15 v0.2 / S21 v0.3, 78 → S14 v0.2) came after Part IV was drafted and adopted every Part IV specification item. Lane B has not edited the chapters (they are with you for batch 4); the passages below will be brought up to date together with your Part IV findings. Read each against the current text.

| Part IV passage | What it says the spec does | Spec now | Planned change |
| --- | --- | --- | --- |
| ch11 §11.6 conflict "the specification's stall coefficient, and which way is tight"; summary item 6 | `CAL_S13_lambda_stall` 2–4 × 10⁻⁵ per rpm²; "tighter" for high K; "no stall speed or diameter from the default should be quoted" | S13 v0.2: 3–5 × 10⁻³ N m/(rad/s)², the three held values named; K/stall-speed sense corrected | Box → note (the record of what the old default was worth stays); worked example's λ cites the mark; summary item rewritten |
| ch11 §11.4–11.6 (benchmark remarks, WE "converter sized from a stall point") | S13 §7 cannot run on B3/B4; held cases named as alternatives | S13 v0.2 §7: held cases L01-013, L01-006, L01-054 are the benchmark; B3/B4 NOT_RUN | Say the worked examples are the sheet's acceptance cases |
| ch12 opening conflict "what the sheets do not compute yet" | S13 v0.1 has no lock-up, rotation-bias, shudder, damper or pendulum equation; S11 no k_eff | S13 v0.2 step 8: lock-up capacity by the S12 form with the rotation-bias pressure, shudder screen by S12's dμ/dv rule, secant k_eff = T(θ)/θ (also S11), pendulum order with R/r = n² | Box → note; the `\rc` numbers that S13 now produces (secant stiffnesses, pendulum ratios, rotation-bias ratio) retagged `\pend{S13}` |
| ch12 §12.3 conflict "the centrifugal force on a piston: three forms"; ch14 §14.3 conflict "three centrifugal forces for one chamber" | three forms, no ruling, no closed form printed | S12 v0.3: S12.2 = (πρω²/4)(r_o,p² − r_fill²)², the free-surface form at the fill radius; the axis-datum form only for a chamber filled to the axis | Both boxes → notes printing the ruled S12.2; ch14 example may now use it |
| ch12 §12.7 conflict "one damper, two criteria" (no order-½ check) | no sheet runs the subharmonic check | S21 v0.3 step 2: order-½ coincidence check, `CAL_S21_subharmonic` | Note citing S21 v0.3 and the mark |
| ch13 §13.3 conflict "the specification covers single-star sets only"; §13.4 signed forms | S14 step 1 single-star only; no NOTATION row for i_0; one Ravigneaux assembly condition | S14 v0.2 step 1: signed i_0 for both set types with the chapter's Willis and torque forms; S14.3 two conditions; NOTATION i_0 row (lane C) | Box → note; the signed forms now cite S14 v0.2 |
| ch13 §13.7 conflict "two equations for one efficiency" | rolling power is the sheet's method; perturbation suggested as a second route | S14 v0.2 step 7: standing-ratio (η_0) method primary, rolling power the cross-check within 0.002 | Box → note |
| ch13 §13.7 conflict "which mesh efficiency?" | `CAL_S14_eta_mesh` 0.985/0.99 without source; table reproduces only at 0.97 | S14 v0.2 §6: defaults cited to Niemann/Winter; the L01-037 case runs at η_0 ≈ 0.97 | Narrows to a note: the defaults now carry a source; the 0.97 case is the benchmark's |
| ch13 acceptance-case paragraphs (6HP26, Lepelletier 10 − 3 = 7) | proposed to the owner | S14 v0.2 adopts both as acceptance cases | Say so |
| ch14 §14.7 conflicts "two fill models, and a benchmark that is not there" and "turbulent orifice or mixed law?" | S15.3 turbulent only; no spring floor; Watechagit fill example does not exist | S15 v0.2: S15.3 = C_d A√(2Δp/ρ) + K₁Δp with p ≥ spring and seal floor; §7 fill case from L01-056; B3/B4 pump checks NOT_RUN | Both boxes → notes printing the v0.2 S15.3 |
| ch14 §14.3 (S15.4) | not written into the text; logged | S15 v0.2: S_T on the torque term only | One clause where S15.4 is used |
| ch12 §12.5 (`\sheq{S12.6}`); ch14 §14.3 (`\sheq{S15.4}`); ch14 WE slip energy (`\sheq{S12.4}`) | cites equation IDs | S12 prints S12.1–S12.5 only (the friction-slope rule is step 6 text, no ID); S15 prints S15.1–S15.3 (the required-pressure inversion is step 3 text); S12.4 prints the surface and bulk temperature rises, not the slip energy | Cite the step, not a non-existent ID; the slip energy cites S12 step 4 text (found by the Part V wet-clutch evidence brief, checked by lane B against the equation list of every spec) |
| ch14 worked example "sizing the first-gear reaction brake" | Revision A's 1.20 margin fails `CAL_S12_S_T_rule` 1.3 | unchanged (1.3 at p_line hot) | No change |

Other Part IV numbers do not move: the held λ values, the stall and heat examples, the planetary kinematics and the shift examples all reproduce as printed.

## How it was built

- Evidence: four briefs, one per chapter, by agents working read-only on the library PDFs, the specifications S11–S15, S18, S19, S21, S01, NOTATION and the B3/B4 packs (common brief and the four briefs kept in the scratchpad; their check scripts are in `tools/partIV_checks/chNN_recompute.py`). Every number in a brief carries a library ID, a locator and whether it was read on the page. Revision A Appendix C was searched for items on each chapter's topic and each item re-verified.
- Chapter 11 was written by lane B. Chapters 12–14 were drafted by writer agents to a common brief (chapter 11 as the model, the book's marking rules, aliases and rows in separate files) and then reviewed, corrected and built by lane B. Lane B re-read on the page: L01-021 pp.7–9 (lock-up piston pressure balance; this changed chapter 12, below), L01-049 p.14 (55.60 / 47.71 Hz), L01-013 p.5 (stall test gear), L01-001 p.9 Table 5 (61/31 teeth); and the S13, S14, S15, S19, S21 equation lines and calibration tables.
- Every derived number is a row in `tools/PartIV_recompute.csv` (542 rows: IV-11 141, IV-12 99, IV-13 185, IV-14 117), produced by `tools/recompute_partIV.py`, which runs the four agent scripts and the lane-B/writer rows (`chNN_bookrows.py`, ids IV-NN.80 upward, IV-13.120 upward, IV-14.90 upward where the agent scripts already used the lower ids). Pending markers: 198 (S14 106, S13 25, S15 17, S01 15, S12 15, S21 9, S19 8, S18 3), register `tools/PartIV_pending.csv`. Calibration marks: 29 uses, 23 names, all existing in the specifications (`tools/PartIV_calibrate.csv`). `\rc` uses: 174. One `\nosrc`, deliberate: Revision A's GM 6L ratio set, which no held document prints (ch13 worked example, said in the text to be a demonstration set, not GM data).
- Citations by author-year aliases added to `tools/build_citations.py` (42 Part IV keys; "Bond graph 2022" for L01-032 is a placeholder because the manifest names no author). Every Part IV citation resolves.
- Figures: Revision A Part II has one figure (4.1). It is cropped as `figures/revA/RevA-II_fig4-1_p009.pdf` with a hand-set top (Table 4.1 sits above it on the page; `05_Evidence/RevA/crop_figures.py` OVERRIDE, previous script in `05_Evidence/RevA/_superseded_2026-11-02/`). Chapters 12–14 rebuild Revision A's inline tables from the sources.

## Decisions lane B took

- Chapter 11 gains §11.6 "Matching the converter to the engine" (S13.2, S13.3, idle load), which Revision A did not have; worked example from L01-054 (λ = 3.1 × 10⁻³, K 146, D 0.276 m round trip).
- Chapter 14 moves Revision A's clutch-capacity section ahead of line pressure, because S15 inverts S12.1 for the required pressure.
- Notation: T_imp, T_tur, T_sta, n_imp (S13 writes T_p, n_p, which NOTATION reserves for pinion torque and number of planets); α_bl blade angle, σ_cav, C_cap; i_0 signed basic ratio in chapter 13 (S14's −z_r/z_s; Revision A's α); k_eff damper secant stiffness; p for pressures in chapter 14.
- Numbers the sheets cannot produce yet (lock-up, damper and pendulum quantities: S13 v0.1 has no equation for them) carry `\rc`, not `\pend`.
- Chapter 12, lane B correction to the draft and to Revision A: Revision A (and the draft) read Ejiri's rotation-corrected pressure as "a built-in release bias". L01-021 p.9 says the lower cover-side pressure would draw the piston towards the cover (engagement) and through-flow losses hold it off. Text, worked example, key idea, summary and the Revision A erratum box now say so.
- Chapter 13: the draft's published-source erratum about the UB80E stall test "sixth gear in the text, fourth in the table" was withdrawn: "Fourth Gear" on L01-013 p.5 is the axis label of the adjacent Figure 8. Chapter 11's "sixth gear" stands.

## Reasoning supplied without a printed source (reviewer to confirm or cut)

- ch11: §11.6 sensitivity and idle-load reading (700 rpm is S11's placement-example idle); the stall-heat bounds (all S19 nodes vs oil alone) and the cooler bound UA·ΔT with S19's 300 W/K and 30 K; "slip, not speed, drives cavitation" generalised from one unit's criteria.
- ch12 (writer report, 13 items): the two-cavity apply form with area-averaged pressures; the friction-block eigenvalues and the positive-definiteness bound; the Coulomb argument for slip isolation (314 W per 100 N m at 30 rpm); the 30.4 Hz oscillation spanning both damper stages; k_eff and the S11.5 proposal; the reading of the rotation-bias worked example (lane B rewrote it); the engine-speed-freedom argument for early lock-up.
- ch13 (writer report, 10 items): the signed-i_0 forms of Willis, torque split, Ravigneaux and Lepelletier closed forms (identity with Revision A eq 6.20 and Xue Table 3 checked, IV-13.120/121); degrees of freedom from Xue's matrices; the inadmissible-pair enumeration; the sixth-gear efficiency algebra (lane B's instruction "identical for one loaded set" was wrong: the methods differ by 0.0003 in sixth, where one set rolls; the text says "identical in third gear"); series/parallel loss ratio 3.9 to 8.9.
- ch14 (writer report): the slip-energy worked example by turbine-referred energy balance (5080 J at 250 ms, 2910 J at 125 ms; lane B checked the algebra and kept it); the compliance-volume reading of the two fill models; the choice of mixed orifice law for fill passages; p_kiss read as the spring force where the plates touch (not at x_max as the brief had it; lane B agrees); valve functions "by name" from the Sonnax list; lean bias as an observability argument.

## Specification defects found (to the specification owner; the book uses the corrected reading where stated)

| Sheet | Item | Evidence |
| --- | --- | --- |
| S13 §6 | `CAL_S13_lambda_stall` 2–4 × 10⁻⁵ is per rpm², not per (rad/s)² as S13.1 writes ω: it gives K 1260–3260 rpm/√N m against the 100–200 the same spec lists; held data give ≈ 3.1 × 10⁻³ (L01-054), 4.0 × 10⁻³ (L01-006), 5.3 × 10⁻³ (L01-003) | IV-11.61–66, IV-11.85/86; ch11 conflict box |
| S13 §5 step 1 | "tighter (higher stall speed) when K is high": higher K is looser | ch11 conflict box |
| S13 §7, §8 | B3/B4 hold no K, stall torque ratio, diameter or stall speed; the June guide has no converter worked example to reproduce | brief ch11 §5 |
| S13 v0.1 | no lock-up, release/rotation bias, shudder, damper or pendulum equation; S11 has no k_eff formula; no benchmark for any of them | ch12 conflict box |
| S12.2 | three different centrifugal-force forms (garbled integral with units N/m; free-surface form; axis-datum form), ratio 1.20/1.67/2.92 at r_i/r_o 0.3/0.5/0.7 | ch12 and ch14 conflict boxes |
| S21 | no order-½ (subharmonic) check | ch12 conflict box |
| S14 step 1, S14.3, NOTATION | single-star equations only (no double-star Willis/torque); one assembly condition where a Ravigneaux needs two; no planet–planet clearance; no NOTATION row for i_0 | ch13 conflict box |
| S14 step 7 | rolling-power efficiency differs from the perturbation method by up to 0.0016; `CAL_S14_eta_mesh` 0.985/0.99 has no stated source and the published table reproduces only at 0.97 | ch13 conflict boxes |
| S15.3 | orifice law has no laminar term (L01-056: K₁Δp + K₂√Δp); compliance fill model needs the spring forces as a pressure floor | ch14 conflict boxes |
| S15 §7 | the "Watechagit fill-time example" does not exist (the thesis neglects fill, L01-058 pp.145–146); B3/B4 carry no pump displacement or line pressure | ch14 |
| S12 §6 vs Revision A | the Revision A first-gear brake margin 1.20 fails `CAL_S12_S_T_rule` 1.3 | ch14 worked example |
| S15.4 | multiplies the whole required pressure by S_T, spring term included (not written into the text; for the owner) | writer report ch14 |

## Errata in published sources (boxed in the chapters)

ch11: Kotwicki coefficient in L01-058 p.57 (continuity at SR 0.9 favours −3.0135 × 10⁻³), L01-053 cell counts (19.30 vs 19.67 M). ch12: L01-025 Table 1 (986 rpm for 978). ch13: L01-001 Table 5 tooth count, L01-037 p.10 second-row tooth counts (85 vs 84), L01-035 p.9 tooth-count range and "BMW85" caption, L01-013 Table 6 845RE seventh gear 0.893 (0.84 in L01-011). ch14: L01-045 Table 1 rates 15.2 %/16 % (its numbers give 12.7/12.5 %), L01-058 54 psi vs 0.41 MPa, fill 50–180 vs 50–150 ms in one thesis, L01-044 viscosity fit vs its Table 2, L01-041 text flows vs Fig. 14a, L01-032 "plates" vs "surfaces". Revision A Appendix C items refuted and withdrawn: the ASEE "transposed subscript" (L01-002 consistent) and the "garbled Table 3" of L01-037 (a pre-print text layer; the rendered page is correct).

## Revision A errata (boxed per chapter)

ch11: 265→269 mm, 2.5→2.2 points, σ cited to the wrong paper, Table 4.1 not measured, EXEDY model not a production unit, composite blade counts, Hyundai not Mitsubishi, v_ref inversion with the wrong oil, steel c_p, 600 N/0.1 MPa transferred between machines. ch12: retune basis and 593 N m, 0.1 s not 1.1 s, 12 not 13 DOF, fitted growth rate, the 1050 rpm peak case, Table 5.1 a manual-transmission disc damper, Wramner attributions, translated quotations, subharmonic numbers from L01-016, the rotation bias direction. ch13: eq 6.5 torque order, α₁ = 20° is a satellite angle, z₁ = 31 box numbers, idle drag 7.5× and mostly converter stall torque, mobility counts, series/parallel loss ranges, one-way-clutch constants source, double-star description, z₂ label. ch14: pump formula source (L01-044), "six-speed" demand, leakage table row 6 (W5), MIT adaptation misread (Kalman-filter Jacobian, K₁/K₂, RMS as model error), 54/85 psi as assumed bounds, 30 ms as controller-to-hydraulics communication, machine-tool shift numbers, 35.0 kJ the worst strategy, t_delay includes the torque phase, (7.7) without N_f.

## The study guide merge (chapters 11 and 12)

Each chapter has an erratum box "the torque-converter study guide": kept (element roles, torque balance, SR/TR/η/K with units, controlled slip, early lock-up, pendulum principle), corrected (coupling range, K unit), dropped (the guide's characteristic table, the impeller-exit-angle claim, "98 %+" lock-up efficiency, the 1100 rpm lock-up point and "enabling technology" wording without held sources). The guide is frozen and not edited.

## Licensed items

None of the Part IV sources is marked excluded from shared release in the manifest, as far as the briefs record; no figure or table from a licensed item is reproduced.

## Round 9 (2026-11-07): ruling applied

| Ruling | Passage | Change |
| --- | --- | --- |
| Fable §216(a), ERRATA 2026-11-07 on S13.6 | ch12 §Apply is differential, new eq:lubias | F_bias printed as S13 SPEC v0.3.4 has it, with the datum at r_o and the (r_o² − r_i²)² form, stated as an upper bound; the §99(c) axis-datum form named as superseded. The integral from the datum pressure is one line in the text |
| BACKLOG 233 (Fable §216(c)) | ch14 §14.2 worked example, power at part load and at speed | 0.56 → 0.59 kW and 3.35 → 3.53 kW with P = pQ/(600 η_vol η_mech); the geometric-flow sentence now says the two coincide; drive torque unchanged (η_vol cancels). Rows IV-14.125, 128, 129 |

## Open

- Library gaps: no modern 6–10-speed pressure schedule, fill time or shift-quality bands; no held lock-up, damper or pendulum benchmark; GM 6L ratio table and tooth counts not held; B3 has no tooth counts or connection list (the 8HP check is a search, not a reproduction); B3/B4 carry no converter or hydraulic data; the Hrovat–Tobler paper and SAE AE-29 (contents only) are not held.
- Figures: only Revision A Figure 4.1. Candidates once the sheets run: K(SR) on the characteristic (S13), stall parabolas on an engine curve (S13.2), damper torque–angle with the retune (S11), pendulum order line on a Campbell diagram (S21.1), lever/stick diagrams for the Lepelletier (S14), the 1–2 shift trace (S14 + S12), S15 pump power and leakage against temperature.
