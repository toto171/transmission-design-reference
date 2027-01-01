# Lane D review: Book Revision B, Part III (chapters 8–10)

Reviewer: lane D (Opus), fresh chat, batch 3 · Review date 2026-11-02 · Object: `01_Book/RevB/build/PartIII.pdf` (35 pp., built 2026-11-01 17:43) and its source `chapters/ch08–ch10`, `tools/PartIII_{recompute,pending,calibrate}.csv`, `tools/build_citations.py`, `CHANGES_PartIII.md`, `REVIEW_REQUEST_PartIII.md`.
Against: S09 **v0.3** and S11 **v0.2** (both changed 2026-11-01 18:24, after Part III was built), S01 v0.4, S02 v0.3, S03 v0.1, NOTATION v0.3, ERRATA rows of 2026-11-01, and the library pages named below (text by pdftotext on the device).

Independence: I did not open `WORKLOG_A.md`, `WORKLOG_B.md`, `LOG_ROWS_lane-B_2026-10-31.md` or any lane chat.

## Verdict

**Part III passes on physics and arithmetic and fails "done" on currency.** Every derived number I recomputed reproduces (list at the end), both specification departures rederive the book's way, and the guide merge keeps unheld supplier numbers out. But Part III was written against S09 v0.2 and S11 v0.1. The 2026-11-01 rulings adopted every one of lane B's spec findings, so six conflict boxes and one caution box now argue against text that no longer exists, two more conflict boxes narrow, the knob-force equation S09.6 is printed in its old form, and one acceptance-band remark is now wrong. The alignment table (D-III-01) lists each change. Nothing in it moves a design number the book recommends; it moves what the book says the sheet does.

The two new spec texts carry residues of their own (S09 step 4 still says "highest μ_z"; S09 §3 still puts the detent "at the knob"; the S09 F_fric range does not match the source it cites; S11's typical DMF stiffness still straddles its own placement rule). These go to the spec owner (BACKLOG 72, 73); the book should cite the ruled reading and not re-argue them.

L06-080 (Stockinger 2023): no cone pressure in chapter 9 is marked pending or CALIBRATE. The worked example's 2.19 N/mm² is printed with no mark at all, and S09 has no pressure output or limit. L06-080 does not give a permissible pressure; it gives test levels and a deformation factor that place the book's numbers (D-III-03).

## Results against the review request

| # | Item | Result | Note |
| --- | --- | --- | --- |
| 1a | Worst-case chamfer friction (ch9 §9.5; the request says §9.6) | PASS, now ruled | Rederived: in S09.4, ∂T_z/∂μ_z < 0 for β_ch/2 < 90°, so S_b rises with μ_z; S_b 1.1764 / 1.2885 / 1.3504 at μ_z 0.06 / 0.10 / 0.12 for the §7(c) design. S09 v0.3 adopts it (change line, §3, §6); step 4's body text still says "highest" (residue, ERRATA). Box → note (D-III-01, A6). |
| 1b | Launch energy closed form (ch10 §10.4) | PASS, now ruled | Linear slip speed ω_e(1 − t/t_slip) integrated against constant T_c gives ½ T_c ω_e t_slip. 334.06 kJ closed form, 334.29 kJ at 0.01 s; two-term form 1.786×. S11.4 v0.2 adopts it. Box → note (A10). |
| 2 | S09.5 energy with drag, 177 J / 115 J, 30 % / 26 % | PASS | 176.8 J and 114.6 J; old form 229.4 J (+29.8 %) and 85.0 J (−25.9 %). The two shifts have different Δω (112.2 vs 78.5 rad/s), so the reader cannot see E_up < ½JΔω² < E_down from 177 vs 115; print the drag-free 201 J and 99 J beside them (minor). |
| 3 | DMF conflict box (ch10 §10.7) | PASS, partly ruled | 14.75–25.56 Hz, 19.49 Hz, TR 2.31 / 2.08, k ≤ 358.2 N m/rad = 6.25 N m/° all reproduce. S11 v0.2 now asserts the 19.5 Hz example FAILS placement; §3 still lists 5–15 N m/° as typical and step 7 says "typically 8–15 Hz". Box narrows to the typical range (A12). |
| 4 | Worked examples | PASS | All rerun end to end (list below). Source spot-checks: L05-009 Table 2 (4.0 N/mm², 0.7–1.1 J/mm²) and p.251 (×4 at 80→95 °C; 14 785 → 7285); L05-001 pp.5–6; L06-065 Table 2 and the ≤ 6 / ≤ 7.5 lever-ratio limits; L11-090 Tables 2.4–2.5; L05-016 352 mm, 47 kg, > 175 N m, 14 %; L06-080 Table 4.1 (72.3 mm, 8.0 mm, 7.5°). |
| 5 | Guide merge | PASS | No number sourced only to Hoerbiger, Schaeffler API 06, Li 2017, Naunheimer or the Sinterstahl patent is printed as sourced; the patent's 0.3–0.45 J/mm² is printed as "not held". One non-numeric carry-over: the "Use" column of Table 9.1 (D-III-12). |
| 6 | Licensed items L06-075, -076, -077 | PASS | Statements only; no figure or table reproduced (Part III has no figures). L06-077 is quoted for one phrase and its stability inequality, which is ordinary citation. BACKLOG 68 ruling (citations stay) is consistent. |
| 7 | Notation, BACKLOG 50 | PASS | β_ch, E_s, θ_g, φ_k,k+1, μ_c, μ_z as NOTATION v0.3. Six `\std` uses, all non-numeric. One unmarked number: 2.19 N/mm² (D-III-03). |

## D-III-01 · What must change for S09 v0.3 and S11 v0.2 (required)

| # | Where | Book now says | Spec now says | Change |
| --- | --- | --- | --- | --- |
| A1 | ch8 §8.4 eq. (knobforce), text "one lever ratio and one efficiency", summary item 4 | F_knob = (F_s + F_det)/(i_lev η_link) | S09.6 v0.3: F_knob(x) = [F_s(x) + F_det(x)]/(i_lev(x) η_link) + F_fric, detent given at the sleeve | Reprint S09.6 v0.3; "a lever ratio that may vary with travel, an efficiency and a fixed friction". |
| A2 | ch8 caution box "Say which way the lever ratio runs…" | spec gives the detent at the knob; asked to say which | S09.6: detent at the sleeve, converted when supplied at the knob. (§3 detent row still "15–40 N peak at the knob": residue) | Keep the direction-of-ratio half; replace the detent half with the ruled reading. Do not quote the §3 typical value until the residue is fixed (BACKLOG 72). |
| A3 | ch8 conflict "how large is the lever ratio?", 2nd paragraph | a constant i_lev cannot represent Honda's two-radius arm; S09 needs i_lev(x) | i_lev(x) in §3 and S09.6 | Second paragraph becomes a note: the sheet now takes i_lev(x). First paragraph (range unmeasured) stands. |
| A4 | ch8 conflict "efficiency or friction?", summary item 5 | no single efficiency covers the range; carry friction separately | F_fric in S09.6; §3 typical "5–15 N (L11-090 Tables 2.4–2.5)" | Box → note: the sheet now carries both. Quote L11-090 as it prints it (targets ≤ 8 N shift, ≤ 7 N select for shifter + cables), not the spec's 5–15 N (ERRATA; BACKLOG 72). |
| A5 | ch9 §9.3 conflict "at which shaft is the speed difference?" | S09.2 is at the input shaft; "the request is logged" | S09.2 v0.3 states the reference shaft; Δω_gear = ω_out(i_k − i_k+1)/i_k+1 for an output-shaft synchroniser | Box → note citing S09.2 v0.3 and the ERRATA row of 2026-11-01. 112.2 rad/s is the v0.3 gear-referred value: keep. |
| A6 | ch9 §9.5 conflict "which chamfer friction is the worst case?" | spec says highest μ_z, "0.10 with 0.12 max" | change line, §3 and §6: 0.06 min for blocking, 0.12 max for unblocking. Step 4 body text still says "highest" (residue) | Box → note: S09 v0.3 evaluates blocking at the lowest μ_z (default 0.06) and unblocking at the highest (0.12). Keep the 1.18/1.29/1.35 demonstration as the reason. |
| A7 | ch9 §9.5 box, last sentence | 1.29 "sits just under the 1.3–1.6 band … needs a stated tolerance" | §7(c): band 1.25–1.65, pass if S_b ≥ 1.25 | Delete. 1.29 now passes. Add instead: at the v0.3 blocking default μ_z 0.06 the same design gives 1.18, below the 1.25 pass line, so §7(c) is a formula check at fixed μ_z, not a design pass (ERRATA; BACKLOG 72). |
| A8 | ch9 WE 9.1 blocking line | worst case μ_z 0.05 (guide) | CAL_S09_mu_z min 0.06 | Say 0.05 is the guide's input, below the sheet default. At 0.06 the margins are 1.055 (120°) and 1.181 (125°), and margin 1.0 needs β_ch ≥ 117.5° (recomputed here). Either value may stay; name it. |
| A9 | ch10 §10.1 conflict "how much does uniform pressure overstate?" | spec says 3–5 % | S11 v0.2 pitfalls: 1.5 % at 0.65, 3.7 % at 0.5 | Box → note. Summary item 1 stands. |
| A10 | ch10 §10.4 conflict "what goes into the launch energy?" | spec adds T_load ω_e t_slip/2; "owner has been asked" | S11.4 v0.2: ½ T_c ω_e t_slip, load enters through t_slip | Box → note citing S11 v0.2 and the ERRATA row. |
| A11 | ch10 §10.6 conflict "is there a safe negative slope for a dry clutch?" | spec flags sign only | S11 step 5 v0.2: threshold ≈ 0 (no disc damping), parametric judder noted (L09-063) | Box → note: the sheet now says what the box argues. "Sheet S11 flags the sign … and nothing finer" stays true. |
| A12 | ch10 §10.7 conflict "the flywheel's own numbers break its placement rule" | typical range and example referred back | v0.2 §8: the 19.5 Hz example is a documented placement FAIL; §3 typical k 5–15 N m/° and step 7 "typically 8–15 Hz" unchanged | Narrow the box: the example is now a deliberate fail; the input table's typical stiffness still spans 14.8–25.6 Hz at the §8 inertias (residue, BACKLOG 73). |
| A13 | ch10 §10.7 end-stop paragraph | "S11 sizes the travel … 1.1 times the engine's peak. That margin is static." | step 7: spring torque ≥ max(1.1 T_e,max, T_e,max × CAL_S02_impact_factor) | Rewrite: the sheet checks both. The 1.5–2.5 and 1.8 default (S02 step 7, §6) stay. |
| A14 | ch10 intro "cited in the specification but not held" | | v0.2 ties S11 confidence to L09-073, L06-051, L06-013/014/008 | No change needed; optionally say the sheet's tags now point at the same held reproductions. |

## Findings beyond the alignment

Severity as before: **major** moves a number or rule a designer would use; **moderate** is a wrong or incomplete statement that does not; **minor** is wording, locator or convention. No major finding.

**D-III-02 · ch8 WE 8.1 and eq. (knobforce) · moderate.** Under S09.6 v0.3 the knob force carries + F_fric. With the supplier's shifter-plus-cables target of 8 N in the shift direction (L11-090 Table 2.4, p.21) the example's 22.2 N becomes 30.2 N, and the "quarter more than loss-free" becomes 70 % more. S09 has no CAL mark or default for F_fric (§6 lists none), so the book can show the term with the held source value and say the sheet takes it as a user input. η_link 0.8 is the supplier's ≥ 80 % shift-direction target (Table 2.5); the sheet default is 0.75 (CAL_S09_eta_link): say which the example uses (it says 0.8, correctly attributed).

**D-III-03 · ch9 §9.7 lining box, WE 9.1 cone pressure, against L06-080 · moderate.**
(a) The WE prints "mean cone pressure 2.19 N/mm²" with no mark; row III-9.17 tags it S09, but S09 v0.3 has no pressure output or limit. Retag `\rc{III-9.17}` until S09 outputs it (BACKLOG 72 asks for the output).
(b) L05-001 pp.5–6 (Zhang 2022) attributes the 3 N/mm² pressure and 5000 mm/s sliding-speed limits, with PV ≤ 15 000 N/(mm·s), to ZF's recommendation via Naunheimer, and the 0.09 J/mm² and 0.45 W/mm² to Naunheimer [27] alone. The box bundles all four as "a gearbox maker's recommendation". Split them as the source does (ERRATA).
(c) Against those, the example's 2.19 N/mm² is 73 % of 3 N/mm², the 4.11 m/s peak sliding speed 82 % of 5 m/s, and PV 2.19 × 4115 ≈ 9.0 × 10³ N/(mm·s), 60 % of 15 000 (recomputed here). Add one sentence; it shows the single cone is energy-limited, not pressure-limited.
(d) L06-080 adds, all for carbon linings and none of it a permissible value: Acuner's damage-test levels, run-in 3 N/mm² at 0.1–0.2 J/mm², L-I/L-Ib/L-II at 5 N/mm² and 0.9/1.2/0.5 J/mm² (Table 2.1, p.19); FZG's own endurance tests at about 4 N/mm² mean pressure, with friction work "above the levels usually checked in release tests, to provoke damage deliberately" (pp.41–42), which confirms the book's reading of L05-009's load stages from a second document; local pressure under ring deformation of 9.6 N/mm² isothermal and 10.4 N/mm² with heat input at a nominal 4.0 N/mm² (EK72, FE, p.76), a factor of 2.4–2.6; mean pressures above 30 N/mm² without lining fracture for dual-layer linings, "far above the practical range" (p.17, after Merken). Add the first three to the box with L06-080; they bracket the ZF 3 N/mm² as a design level below the test levels, and the local factor explains why FZG units fail by friction loss at a nominal 4 N/mm².

**D-III-04 · ch9 WE 9.1 "Reading the result" · minor.** The single cone needs 446–519 N; S09 §3 gives 150–400 N as the car sleeve-force range. One clause makes the double-cone conclusion stronger (268 N is inside it).

**D-III-05 · Pending markers that S11 will not produce · minor (D-I-21 class).** (a) The Bourgois in-gear eigenvalues 9.33 and 38.74 Hz (rows III-10.12, -10.13) carry [S11: pending], but S11.5 is the two-inertia neutral mode and the chapter itself says the multi-inertia solution belongs to S21: retag S21 or `\rc`. (b) Gopinath's inner radius 87.08 mm and clamp load (III-10.01, -10.02) are an inverse sizing from a permissible pressure; S11 computes capacity and p_f from given diameters and has no p_perm input. Retag `\rc`, or say S11 checks rather than sizes.

**D-III-06 · ch9 §9.1 wear reserve · minor.** "Each 0.1 mm of radial wear moves the ring 0.77 mm axially": row III-9.33 computes 0.1/sin 7.5° = 0.766, which is wear normal to the cone face. Radial wear Δr gives Δr/tan α = 0.760 mm (S09 step 8 uses tan α). Say "0.1 mm of wear normal to the cone face" or print 0.76 (ERRATA).

**D-III-07 · ch8 §8.4 Arslan downshifts · minor (lane B reasoning).** "The downshifts into first and second are the heaviest, as S09.5 predicts: drag works against a downshift." The paper prints no drag, no shift speeds and no reflected inertia, and a 2–1 downshift and a 1–2 upshift differ in Δω and pre-shift speed as well as in the drag sign. Reword to "consistent with S09.5; the paper does not print the inputs to test it".

**D-III-08 · ch10 WE 10.2 temperature line · minor.** "Convection over the 14 s removes under 1 % of the energy" has no recompute row and no area. With CAL_S11_h_conv 40 W/m²K it holds for an exposed area up to about 0.06 m² (my estimate, mean rise half of 139 K). Add a row with the area used.

**D-III-09 · ch9 cone naming · minor.** The book follows L05-009 in calling the single cone EK73; L06-080 Table 4.1 (p.34) calls the same unit EK72 (72.3 mm, 8.0 mm face, 7.5°) and uses that name throughout. Note once, so a reader moving to L06-080 finds it.

**D-III-10 · Citation label for L05-003 · minor.** Part III cites it as "Irfan 2018", Part I as "Pareto 2018". The first author is Irfan; harmonise (both parts).

**D-III-11 · ch9 §9.8 L06-063 shortfall · minor (lane B reasoning).** "The closed form has no pre-synchronisation phase and assumes full cone friction from the first instant" is a plausible reason for 0.595 s vs 0.69 s, but the cone angle had to be inferred (5.96°) and μ 0.06 is a model input; say "one likely reason".

**D-III-12 · ch9 Table 9.1 "Use and trade-off" column · minor.** The uses (pin type for medium-duty trucks, self-energising for high-effort gearboxes, multi-plate for large inertias) come from the guide, which takes them from supplier literature not held; Wazir pp.424–427 is cited for mechanisms only. Mark the column `\std` (non-numeric) or cite Wazir for any use it states.

**D-III-13 · CHANGES_PartIII.md · minor, process.** LANE_PROMPTS Round 3 asked lane B to note in CHANGES_PartIII.md that the ch 8–10 boxes point at S09 v0.3 / S11 v0.2; the file has no such note. Add it when applying A1–A13.

## Lane B's own reasoning (CHANGES_PartIII.md list), confirmed or cut

Confirmed: Dylla's offset hyperbola as S09.5 solved for F_s (§8.5); the 0.26 N m order of magnitude, labelled as scale (§8.6); first and second gear dominate through J i² (§9.3); the unblocking cost of a larger roof angle and the highest μ_z for unblocking (§9.5, now the spec's reading); "a hot clutch bites earlier" from Pica Table 1 (§10.2); the operating point near the spring curve's peak, marked practice (§10.3); WE 10.2's reading (energy set by T_c − T_load: t_slip ∝ 1/(T_c − T_load)); the in-gear low mode as a driveline mode (9.33 Hz in gear vs 33.55 Hz neutral, §10.7); the end-stop check against the S02 peak (now in the spec); the AMT key idea. Hedge: Arslan's downshifts (D-III-07) and the L06-063 shortfall (D-III-11). The knob-referred detent caution is overtaken by S09.6 v0.3 (A2).

## Checked and correct

Recomputed on the device: Table 8.1 steps, spreads and overall ratios (Honda, B2, B1 SS); Arslan steps 0.898, swapped 1.766/1.723/1.319/1.114/1.141, −35.68 rad/s; Arslan means 0.868/0.821; the Singh chain 16.875, 299.53, 412.09 N and 22.19 N at η 0.8; 8 N as 27 % and 8 % of 30 and 100 N; Novak 57.8 %, Stockmeier 43.2 %; 4.26 × 10⁻⁴ × 600 = 0.256 N m. Chapter 9: 1071.4 rpm and 112.2 rad/s; J_red 0.032; T_c 14.36 N m; 518.6 N, 3973 N, 268.0 N; S_b 1.461; μ_lock 0.0777/0.0696/0.0402 and margins 1.029/1.150/1.992; β_ch 118.65°/123.03°/126.81°; A 1817.1 mm²; 201.4 J, 0.1108 J/mm², 0.443 W/mm², 2.186 N/mm², 4.115 m/s; 738.5 J; t_s 0.2193 / 0.2031 s; 446.3 / 435.2 N; 1.077 N m crossover; cold 1.059 s and 796 N; 1/sin α and tan α table; Σd ratios 1.935/2.788; III-9.35 S_b set; 0.231 and 0.985 against L05-001; Bedmar 147 N; L06-063 5.96° and 13.8 %. Chapter 10: Gopinath r_i 87.08 mm, 10 386 N at 87 mm, 550.5 N m, 1/√3; uniform-pressure ratios 3.70/2.08/1.50/0.22 %; K_1 0.3134 at δ 1.2208; Rupnar 535.9 kg; Faidh-Allah 608 N m / 946 N m / 0.352 MPa; hill start 174.8 N m, 222.4 N m, 3.259 kg m², 14.35 s, 334.1 kJ, 139.2 K, 36 % and 21 %; Bergqvist 4.444 kJ, 12 308 mm³, 2.250/2.150 mm, 36 mm³/kWh; Bourgois 33.55 Hz neutral, 9.331/38.744 Hz; DMF 14.75–25.56 Hz, 19.49 Hz, 23.33 Hz, 16.50 Hz, 358.2 N m/rad, TR 2.308/2.078.

Not verified: L06-051's table (OCR'd by the agent, not viewed by lane B either); Dylla's Tables 6-2 and 6-9; Reinholds' and Jacobson's AMT times; Kawai's patent table; Honda's 5 mm, 4 mm and 30 % figures (352 mm, 47 kg, > 175 N m and 14 % found).

## Rows raised

ERRATA (2026-11-02, [D]): S09 v0.3 step 4 vs §3/§6; S09 v0.3 F_fric range vs L11-090; S09 v0.3 detent location; S09 §7(c) at the v0.3 blocking default; S11 v0.2 DMF typical stiffness vs placement; L05-001 attribution in ch9; ch9 wear-to-axial factor.
BACKLOG: 71 (lane B applies this review), 72 (S09 v0.3 residues and a cone-pressure output), 73 (S11 v0.2 residues).

Re-review: lane D reads only the passages lane B changes for row 71. Part III is done when that pass is clean.
