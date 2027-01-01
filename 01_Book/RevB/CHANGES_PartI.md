# Part I (chapters 1–3): changes from Revision A

Lane B, 2026-10-31. Source text: `05_Evidence/RevA/text/Automotive_Transmissions_Part_I_Foundations.*.txt`. Figures: `05_Evidence/RevA/figures/` (page renders and vector crops; crop script and boxes in `crop_figures.py`, `figures_index_I.tsv`). Every derived number was recomputed in `tools/recompute_partI.py`, which writes `tools/PartI_recompute.csv` (212 rows after Round 2).

## Round 12 release pass (2026-11-08): one locator

- ch01 erratum 'an arithmetic slip in ratio-spread reporting': L04-060 locator p.86 → p.84. The four-speed spread 9.2 (steps 2.1, gears 2.1, 4.4, 9.2) is on printed p. 84 (pdf 86); printed p. 86 is the light-duty BYD e6 case (found while checking ERRATA 2026-11-08). No value changes.

## Round 12 (2026-11-08): pending numbers resolved (audit F1); Parts I–V carry no `\pend` marker

This section covers Parts I–V; CHANGES_PartII–V point here and list only their own passages. Input: lane C's `tools/pending_resolution_I-V.md`/`.csv` (`09_Tools/resolve_pending.py`, 507 markers: 282 to patch, 225 left). Every marker and what was done with it: `tools/pending_resolution_I-V_applied.csv`. Recompute scripts I–V rerun; no existing row value changed.

**Form.** A resolved marker keeps its printed value and takes the grey mark: `\pend{S01}{3.74}` becomes `3.74\,\rc{I-1.04}`, as lane C proposed. Until now `\rc` meant arithmetic on literature values only (rows with sheet `rc`, D-I-21, D-III-05). On a row whose `sheet` column names a sheet it now means that sheet's form recomputed on the book's inputs, and the row carries the sheet. Neither the sheet modules nor the results files were run on the book's inputs: the results files hold the benchmark vehicles. The `\rc` comment in revb.sty and the Appendix E legend still state the old meaning (BACKLOG 317(b)).

**Lane C's list.** 12 patches pointed at a row of a different quantity that happened to print the same digits; they now cite the right row. One more had no row of its own. The resolver matched against the register's Revision A column instead of `recomputed`, so 166 of the 225 left had a same-sheet row all along (BACKLOG 317(a)).

| Outcome, Parts I–V | Markers |
| --- | ---: |
| Patch applied as lane C gave it | 269 |
| Patch applied to a corrected row | 12 |
| Lane C patch pulled, row added (ch05 1/a₁) | 1 |
| Left by lane C, same-sheet row found by its recomputed value | 166 |
| Left by lane C, on a row added this round (24 rows added in all; the rest serve the rewritten sentences) | 14 |
| Left by lane C, tag switched (2 to an `rc` row, 2 from S11 to S12, 1 to the S12/S14 row) | 5 |
| Left by lane C, printed value corrected | 4 |
| Valueless tag, sentence rewritten | 36 |
| Still pending | 0 |

Corrections (printed value moved, no ERRATA: the book's own rounding): ch07 f_eff 0.63 → 0.635 (II-7.29, 0.6351; summary line too), ch07 "5 % short" → 5.5 % (II-7.29e), ch14 hot-idle delivery 40 % → 40.5 % (IV-14.117), ch16 hard-launch specific energy 28 % → 27.5 % of the limit (V-16.121).

Part I passages:

| Passage | Change |
| --- | --- |
| ch1 WE 1.4 | 15 patches; `T_w` 1403 N m on I-1.14 (lane C had the HD step ratio I-T1.1-HD-7); 30 % gradient rows I-1.12 to I-1.16 cited (the resolver found no Revision A value for them) |
| ch1 Fig. 1.2 text | 71 km/h on I-1.03 |
| ch2 | 24 patches; 1.03 µm, Λ 2.43, 8 % (I-2.53, I-2.54, I-2.55), 95 % (I-2.39), 10^10.6 (I-2.05b), 2 × 10^10 Pa s (I-2.47b), meniscus rows I-2.44 to I-2.46; Tables 2.2 and 2.6 captions name their rows |
| ch3 WE 3.4 | H_V1, H_V2 now computed by eq. (hv) (rows I-3.05a/b, 0.1257 and 0.1324; Revision A's values had been carried); countershaft and output bearing losses 188 W and 58 W (rows I-3.17b/c) |
| ch3 synchroniser WE | 77 ms on I-3.31 |

## Round 6 (2026-11-02): lane D's re-check items N1–N3 applied (BACKLOG 111); Part I stays done

PartI.pdf 70 pages, clean. Lane D re-reads these three passages.

| Item | Passage | Change |
| --- | --- | --- |
| N2 | ch1 eq. (meq) and the sentence after it | m_eq = [(J_e + J_c + J_p) i_k² + J_s] i_fd²/r_dyn² + m, as Ngo prints it (L04-064 p.30, pdf p.41; locator corrected); engine-side inertias enter with (i_k i_fd)². No printed number used the old form (checked: no recompute row or chapter number uses eq. (meq)) |
| N1 | ch1 §1.2.1 | "adding the wheel inertias (S01.7); the driveline efficiency acts on the transmitted torque, not on the inertia" |
| N3 | ch3 "where is the shuffle mode?" | One sentence: S21 screens a 2–10 Hz shuffle band separately from 40–80 Hz (`CAL_S21_nvh_bands`), practice, no held source |

## Round 4 (2026-11-02): lane D's re-check follow-ups applied (BACKLOG 74, F1–F12)

| # | Passage | Change |
| --- | --- | --- |
| F1 | ch1 §1.7 hysteresis bullet | Default 6 km/h `CAL_S01_shift_hyst`, "inside the band this source sets"; "twice the top" gone |
| F2 | ch1 §1.4 after eq. (tractionceiling); worked example | `CAL_S01_h_cg`, `CAL_S01_lf_L` named; `CAL_S01_n_launch` (1500 rpm) added where T_e(n_launch) is discussed |
| F3 | ch2 Table 2.1, §2.12 | `CAL_S12_mu_d`, `CAL_S12_dmu_dv_min` |
| F4 | ch2 §2.11 γ | `CAL_S20_gamma_lim` (mark only, no default values) |
| F5 | ch3 seal erratum | ISO/TR 14179-2 through the held reproduction (L04-030 eq. 10, which takes it from Martins and colleagues); "Revision A's part 2 was right" |
| F6 | ch3 Table 3.4 caption | `CAL_S21_nvh_bands` |
| F7 | ch3 §3.4.1 | polyglycols 0.033 to 0.036 |
| F8 | ch2 Table 2.1, ch3 §3.5.1 | μ_c 0.08–0.13 attributed to the S09 input table, defaults by `CAL_S09_mu_c` |
| F9 | ch3 §3.6.1 WE | 540.0 and 538.0 Hz → `\rc{I-3.35, I-3.36}` (rows retagged rc) |
| F10 | ch2 §2.9.2 | S20 step 2a pointer added to (22-29)/(22-30) |
| F11 | ch3 §3.6.2 | "\S\ref{sec:rattle} uses them" |
| F12 | ch3 §3.5.1 | "Irfan 2018" |

PartI.pdf rebuilt: 68 pages, 0 undefined references, 0 `ID?`, 85 pending, 21 calibration uses, no requested (empty) marks left. Part I stays done.

## Note for lane D (2026-11-02, Round 3): Part I passages that now point at changed specification text

S01 v0.4, S12 v0.2, S18 v0.2, S20 v0.3 and S21 v0.2 (BACKLOG 66) came after Part I's Round 2 edit. Part I is done and was not in this round's instruction, so lane B has not edited it. Lane D's re-check (00_Charter/reviews/2026-11-02_book-partI-recheck.md, all 25 findings closed) arrived during this round and lists these follow-ups and four more as F1–F12 (BACKLOG 74); BACKLOG 74 is the list lane B will apply, and this table is kept as lane B's own reading of the same rulings.

| Part I passage | What it says now | Spec now | Change to make |
| --- | --- | --- | --- |
| ch1 §1.7 shift-map hysteresis | "a default of 15 km/h \calib{S01}{CAL_S01_shift_hyst}, twice the top of the band this source sets" | S01 v0.4: default 6 km/h, from L04-042 (5–8 km/h) | Say the default is inside the held band; drop "twice the top" |
| ch1 §1.4 traction ceiling | h and l_f/L carry `\calib{S01}{}` (mark requested) | S01 v0.4: `CAL_S01_h_cg` (0.5 m), `CAL_S01_lf_L` (0.5) | Fill the mark names |
| ch1 §1.4 launch speed | n_launch without a mark | S01 v0.4: `CAL_S01_n_launch`, default 1500 rpm (not n_idle); static ceiling at T_e(n_launch) | Add the mark; check the gradeability example uses T_e(n_launch) |
| ch1 §1.4 performance first gear | v_1 target one value | S01 v0.4: `CAL_S01_v1_target` 65/95/105 km/h by sub-class | One clause on the sub-classes (Part II §4.1 now uses 95 km/h for the ZL1) |
| ch2 Table 2.1 and §2.12 judder | `\calib{S12}{}` on the wet-clutch friction and on the friction slope; "the sheet applies the stricter sign condition" | S12 v0.2: `CAL_S12_dmu_dv_min`, default 0 s/m, −0.005 withdrawn as unsourced; friction values `CAL_S12_mu_d` | Fill the mark names; the text already matches the ruling |
| ch2 §2.11 limiting shear stress | `\calib{S20}{}` | S20 v0.3: `CAL_S20_gamma_lim` in the fluid record; starved-film eqs. 22-29/22-30 beside m* | Fill the mark name; the starvation paragraph can cite the S20 step |
| ch3 §3.4 seal loss | "S18 attributes it to ISO/TR 14179-1 and Revision A to part 2; neither part is held" | S18 v0.2: ISO/TR 14179-2 via the held reproduction L04-030 eq. 10 (Martins et al. 2005) | Resolve the sentence: part 2, through L04-030 |
| ch3 §3.6 NVH targets | `\calib{S21}{}` | S21 v0.2: `CAL_S21_nvh_bands` | Fill the mark name |

## Round 2, 2026-11-01: lane D review applied (BACKLOG 48–53)

Lane D's review (`00_Charter/reviews/2026-10-31_book-partI.md`) failed Part I on six major findings. All 25 findings are applied below, with the S09.5 energy ruling (BACKLOG 49), the numbers rule (50), the pending-marker retagging (51), the S20.2 evidence (52) and the notation rulings (27, 29, 53). These are the passages to re-review; everything else in Part I is unchanged since the reviewed build.

New house marks (`revb.sty`, explained in the front matter): `\calib{Snn}{CAL_name}` prints a violet CALIBRATE mark (empty name = mark requested from the spec owner) and logs to `PartI.cal` → `tools/PartI_calibrate.csv` (19 uses); `\rc{row}` prints a grey "recomputed" mark for arithmetic on printed literature values that no sheet will produce, row ids in `PartI_recompute.csv` with sheet column `rc`. `\std` no longer carries a number anywhere in Part I; the remaining 19 uses are non-numeric practice statements; five `[source?]` marks remain on Revision A statements (aerospace film, racing-gear film sweep, ATF tribofilms and the λ series, Table 2.8). The front matter's description of `\std` now says so.

| Finding | Where | What changed | Rows |
| --- | --- | --- | --- |
| D-I-01 major | §3.6.3 shuffle conflict box; Table 3.4 shuffle row; summary item 12 | Box rewritten: the library's 8.5–13 Hz is an EV result (L04-001, with the thesis's own "below 10 Hz for electric powertrains", p.1); L04-045's 9.63 Hz identified as a construction-vehicle eigenvalue (p.15), no longer used as corroboration; mode falls in low gears of an engine-driven car; source requested (BACKLOG 54). "Self-contradiction" claim, the 4–8 Hz sensitivity sentence (D-I-16) and the 5 Hz sentence removed; summary item 12 withdrawn | — |
| D-I-02 major | §2.9.2 starvation; summary item 7; Revision A erratum box ch2 | 1 − ζ^1.08 replaced by RP-1255 eqs. (22-29)/(22-30), p.490 (Table 22-6, p.489): halved meniscus distance keeps 0.84 of h_min, a 16 % loss. m* locator corrected to p.488 | I-2.43 |
| D-I-03 major | Table 2.7; §3.4.1 μ_mz paragraph; τ_L erratum; Revision A erratum box ch2 | Table relabelled as mean shear stress at the onset of friction drop (40 °C, 1 GPa max, smooth) with friction = τ/p_mean, p_mean = ⅔ p_max (L05-011 pp.166, 174; read on the page by lane B): 0.064, 0.048–0.054, 0.033–0.036. μ_mz now stated as the span 0.014–0.064 of the two data sets, S18.2 for the design value; the "0.035 default" is now only the worked example's input. τ_L erratum compares order only | I-T2.7-* |
| D-I-04 major | §1.5 text, key idea, mean-step paragraph, summary item 6; Revision A erratum box ch1 | 2.553–3.161 stated as one example operating point's 1 % window (L04-005 p.7); the gear-count conclusion presented as indicative; ICCT and Eaton evidence kept and said to stand on its own | I-1.25 to I-1.29 |
| D-I-05 major | §2.1 text after Fig 2.1, key idea, Table 2.1; §2.10 γ text and key idea; Table 2.11 (new traction-fluid row); §2.13 CVT paragraphs; summary item 9 | Toroidal (full-film EHL, γ, α) split from belt/chain (mixed regime, μ_eff 0.08–0.11 = S16 `CAL_S16_mu_eff`, additive-set). "30 to 50 % clamping force" and "in minutes" removed. γ range 0.03–0.09 removed; γ is a fluid property (CALIBRATE, S20 mark requested; LLTCA's 0.029 quoted) | I-2.51 |
| D-I-06 / BACKLOG 49 major | §3.5.3 eq. (S09.5) and text; summary item 10 | E_s = ½ J Δω² T_c/(T_c ± T_drag) ≈ ½ J Δω²(1 ∓ T_drag/T_c), upper sign upshift, with the reason and E_up < ½ J Δω² < E_down | — |
| D-I-07 | §1.4.2 eq. (adhesion) | l_b defined as CG to rear tyre (Ngo p.30); printed form identified as front-drive; S01.5a both layouts added as eq. (1.6), with h, l_f/L defaults (CALIBRATE) and μ_max `CAL_S01_mu_max`; S01.5b performance-class paragraph added (WORKLOG item) | — |
| D-I-08 | §2.2.2; Revision A erratum box ch2 | "40 °C halves η0" replaced by Walther for a named library oil, NREL Case 3 M-068-EP (68.2/8.5 mm²/s, L05-096 slide 23): ×4.7 from 40 to 80 °C, ×2.6 from 80 to 120 °C; film cut 65 % and 48 % via U^0.68 | I-2.06b, I-2.06c |
| D-I-09 | §1.4 gradeability conflict box; WE 1.4 | S01's targets cited (30–35 % passenger laden, 40–50 % SUV, 12 % with trailer; S01.5); the "implausible" judgement on 42.4 % dropped (it is an SUV-band target). WE first gear now at 30 % (bottom of the S01 band): θ_g 16.70°, 4383 N, 1403 N m, i₁ ≥ 2.33 | I-1.12 to I-1.16, I-1.12b |
| D-I-10 | WE 3.4 bearings and total | Axial loads stated as omitted (2.19 kN on the input balls); the no-load sentence restricted to the seal and the S18.4 no-load bearing term | — |
| D-I-11 | §2.4 | "six times the yield strength" replaced by a non-numeric statement | — |
| D-I-12 | §2.7 Λ conflict box; §2.8 wind-turbine case | λ_GF denominator "effective arithmetic mean roughness" (slide 6); AGMA 925 breakpoints removed (not held, no open reproduction); the 3.0 m/s vs 8–60 m/s range and Case 1's 88 m/s added (slide 16) | I-2.52 |
| D-I-13 | §1.6 erratum; Revision A erratum box ch1 | OSTI 5529813 item withdrawn and explained (4-speed in series with a CVT of range 1.8, pp.14–15); Eaton item kept | I-1.30, I-1.31 |
| D-I-14 / BACKLOG 52 | §2.5 S20.2 conflict box; summary item 3 | Krantz L05-074 p.11 eq. 3 and ISO/TS 6336-22's h_Y (slide 7) added as the reason S20 makes Dowson–Higginson primary (BACKLOG 43 ruling) | — |
| D-I-15 | §3.6 intro and Table 3.4 | "five families"; whine band replaced by "an EV input mesh reaches several kilohertz" with the 23-tooth pinion at 3.07 kHz (8000 rpm) and 6.1 kHz (16 000 rpm); signatures marked indicative, S21 bands CALIBRATE (mark requested) | I-3.35b |
| D-I-16 | §3.6.3 | 4–8 Hz sentence removed | — |
| D-I-17 | §2.12 judder | −0.005 s/m no longer the book's threshold: S12 step 6 requires dμ/dv ≥ 0 against the measured μ(v) table (CALIBRATE); Revision A's value reported as unsourced | — |
| D-I-18 | §3.4.2 churning conflict box; summary item 6 | ω^0.76, cubic and windage 2.8–3.0 withheld as unsourced (BACKLOG 54); S18 `CAL_S18_churn_geometry`, `CAL_S18_windage` cited | — |
| D-I-19 / BACKLOG 50 | throughout | Every numeric `\std` resolved: Table 2.1 rebuilt from sheet calibration defaults and cited measurements; clamping 30–50 % removed; η0 halving (D-I-08); 0.74 constriction and "half" horseshoe removed; starvation (D-I-02); Hertz line formulas cite RP-1255 eq. (19-37) and §19.5; L* cites eq. (23-22) and the unsupported "L* ≈ 0.7" is removed; γ range removed; "150 °C for 150 000 km" removed; cone 10–60 MPa removed (BACKLOG 54); K-product 1.6–2.5 removed; C₂ = 1.5 removed; H_V band replaced by the worked example's values; churning 500 W tied to `CAL_S18_churn_geometry`; cone angles cite the S09 input table, tan α 0.105–0.141 against `CAL_S09_mu_c`; gradeability (D-I-09); BMEP 22–25 bar removed; ch1 speed bands replaced by the Table 1.1 spreads; hysteresis percentages removed and S01's 15 km/h default (`CAL_S01_shift_hyst`) set against the source's 5–8 km/h (BACKLOG row raised); ε_α 1.4–1.7 replaced by the definition; z_min cites S03 step 7. Also removed as unsourced numbers outside D's list: window glass / bitumen viscosities, "99 % for 200 000 km" and "six months", "a hundred thousand cycles" | — |
| D-I-20 / BACKLOG 27, 29, 53 | throughout | θ → θ_g (road gradient); f_R → f_0 (+ f_1 v); A/B/C → A_rl/B_rl/C_rl; φ_k,k+1 introduced for the step between gears, φ_1/φ_2 kept as S01.6 parameters; β → β_ch for the chamfer roof angle; E → E_s; α stays local in ch2 with its global name α_p stated; U, G, W bare as inside S20. p_H stays Hertzian pressure. No Wöhler exponent appears in Part I | — |
| D-I-21 / BACKLOG 51 | throughout | Markers that could never clear retagged `\rc`: S01 on 7.6 %, 82.5 %, 78/86 %, 2.1³, 1.238 and the mean steps; S07 on the corrected roller films; S09 on the 87–95 % shift share and the tan/sin/μ_lock arithmetic; S21 on 6.02 dB and the Houser–Oswald conversions and the 30–100 Hz band; S20/S18 on the 46 %, 78 %, 38 %, 3.3, 2.4, 31 MPa, 0.80 literature ratios. Pending markers: 125 → 87 | see `sheet = rc` |
| D-I-22 | §2.5 box; §3.3.1 | Internal-process wording removed; §3.3.1 now cites the S04 specification (Z_NT held at 1.0 beyond 5·10⁷) | — |
| D-I-23 | §3.4.3 Palmgren | "depending on lubrication"; hysteresis = about 1 % of the elastic energy of compression; f referenced to the load giving a 10⁹-revolution life; locator §24.7.2, p.562 | — |
| D-I-24 | §2.11 four-regime formulas; §2.2.1 α | φ_IR² added (eq. 18-64, p.503); (23-15) stated as a separate 34-case fit, 3.42 U^0.68 G^0.49 W^−0.077, coefficient 5.8 % below 3.63, film 3.3 % below at the gear example's load; 2.2e-8 cited to §25.1 | I-2.56 |
| D-I-25 | ch1 WE, eq. (topgear), 78 % key idea, l.53 `\std`, eq. roadload tag; ch2 DCT claim; ch3 self-locking, WE 3.5, seal standard, RP-1152 Table 12, Townsend | T_e(n_launch) paragraph in the WE; i₁ bound recomputed (now 2.33 at 30 %); "necessary, not sufficient" paragraph citing S01.3; headroom "3.3 and 5.8 points"; `\std` dropped; eq. tag "S01.2 + S01.7" with text; DCT two-point claim removed; self-locking leaves the ring stuck (drag, notchy reselection); 0.43 s planetary shift excluded, share now 87–95 % against the AMT; the seal estimator: L04-030 eq. 10 cites an FZG study (Martins et al. 2005), neither ISO/TR 14179 part is held, the book now names neither and the open question is a BACKLOG row; RP-1152 1.0–0.8 row printed; Townsend's two cases quoted as such | I-1.16, I-1.34b, I-3.34b |
| WORKLOG (queued before the review) | §1.4.2, §1.4.1, §3.2 erratum, §3.3.2 erratum, §3.3/§3.4 | S01.5a/b (above); overdrive steps exempt from the S01 progression check; RP-1152 axial-contact-ratio box qualified (base vs reference helix angle); CR-174958: "maximum calculated Hertz stress" (p.14), not an allowable; forward references to ch. 4 and 5 | — |
| Part III evidence brief, ch09 (lane B) | §3.5.1–3.5.2; Pareto erratum | Multi-cone capacity ratios identified as Σd ratios from Stockinger L05-009 Table 1 (1.935, 2.788), μ_lock 0.083/0.069/0.049 as Stockinger's eq. 3 estimates (p.249), both now cited (were `[source?]`); cone torque cites L05-009 eq. 1; release condition is on the static coefficient (p.246); Pareto box softened: 0.17 is a dynamic simulation coefficient, so the set violates the dynamic-μ form and is not proven to seize | I-3.26b |
| BACKLOG 62 (lane C's citation resolution) | §1.2.2; §2.8.1 and Table 2.5; Table 2.7; §3.3.2 Table 3.2; §3.4.1 | "TC model" → Diachuk & Easa 2022 (L01-054) p.20; "FZG twin-disc data/2023" → Cihak-Bayr et al. 2023 (L05-097), not an FZG paper: friction p.10, roughness p.3 Table 2; the film values marked as the source's simulation and λ as computed here (composite R_q of two equal discs); the unsourced "smoother surfaces entrain less oil" removed. Part I now has no `ID?` | I-2.40b |
| Other | §2.4 | "aspect ratio 400:1" was width over film inconsistently: 0.83 mm over 0.93 µm is about 900 | I-2.13b |

Build: `build/PartI.pdf`, 64 pages, no undefined references, no overfull boxes over 3 pt, and no `ID?` (BACKLOG 62 adopted). Pending 87 (S01 20, S03 8, S09 5, S18 13, S20 39, S21 2); calibration marks 19; recomputed marks 44.


## Corrections to Revision A's own text (each is in a red "Erratum in Revision A" box)

| Where | Revision A | Revision B | Check row |
| --- | --- | --- | --- |
| §1.3, Fig 1.2 | drag–rolling crossover "near 75 km/h" | 71 km/h for the stated inputs | I-1.03 |
| §1.6 | mean steps of a 6.139 spread: 1.435 / 1.311 / 1.229 | 1.438 / 1.296 / 1.223; nine-gear value 1.255 added to show where the 1.24 wall is crossed | I-1.26 to I-1.28b |
| Fig 2.2 caption | Barus over-predicts by "nine orders" at 2.3 GPa | 10.6 orders | I-2.05b |
| §2.2.2 | 40 °C rise "cuts the EHL film by about 30 %" | Round 1: 38 % (0.5^0.68); Round 2: the halving premise replaced, 65 % (40→80 °C) and 48 % (80→120 °C) for M-068-EP | I-2.06 to I-2.06c |
| §2.9.2 | starvation boundary: b "transverse to rolling", m* ≈ 1.3 | b is the semi-width in the rolling direction (RP-1255 eq. 22-27, p.488); m* ≈ 1.66, meniscus ≈ 0.27 mm ahead of the edge. Line-contact half-width renamed a → b to match | I-2.44 to I-2.46 |
| §2.11 | η "at 2.3 GPa" = 1.1e5 Pa s | that is the 1 GPa Roelands value; 2.3 GPa gives 2e10 Pa s | I-2.47b |
| §3.3.1 | "life factor K_l = 4.6 at 10^8 cycles" | RP-1152 Table 12, p.32: 4.6 is case-carburised bevel gears up to 1000 cycles; spur/helical 2.7; both relative to 1.0 at 10^7 | (source read 2026-10-31) |
| WE 3.5 | t_s = 76 ms; "the other 95 % of the time" | 77 ms (76.6); 87–95 % of the measured AMT shifts | I-3.31, I-3.34b |
| §2.9.2, Table 2.7, §1.5, §3.6.3 and others | see the Round 2 table above | | |

Checked and found correct: the progression law (1.6) is algebraically identical to S01.6 (both give i2 = 2.632, i3 = 1.759); all of Table 1.1, Table 2.2, Table 2.6, both worked examples of chapter 2, the roller-bearing erratum (Revision A compares the outer race), the loss budget, the blocking example and the gear-order arithmetic.

## Structural and notation changes

- Front matter rewritten for Revision B: eleven parts (charter §5), self-description as a transmission design reference (charter §7), library-ID citations, sheet equation IDs, pending markers. Dedication removed (ERRATA 2026-10-30). The "Part V Synthesis" promise now points to Part X.
- Notation follows the sheet specifications: S01 (r_dyn, i_k, i_fd, η_dl, θ_g for grade, δ_k, f_0 + f_1 v, C_d; Round 2); S03/S18 (ε_α, ε_β, ε_γ replace m_p, m_F, m_t); S09 (F_s sleeve force, T_c, d_c, α cone half-angle, β_ch full chamfer angle (Round 2), E_s slip energy (Round 2), μ_c, μ_z, d_z replace F_a, T_s, R_c, μ_D, d_D, "µα"). Pressure angle written α_n. Chapter 2 keeps α as the pressure–viscosity coefficient and says so.
- Equations a sheet implements carry their ID: S01.2, .4, .5, .6, .7; S03.3, .4, .5; S04.1, .2; S05.4, .5; S09.3, .4, .5; S18.1–.5; S20.1, .2; S21.1; S24.1.
- Synchroniser time now uses S09.5 with the drag term and its sign (helps upshifts, hinders downshifts; cold-downshift failure), from the S09 specification. The blocking criterion is derived from S09.4 and shown to equal Revision A's μ_lock.
- §1.9 widened from four architectures to all of Parts III–IX.
- Cross-references to Revision A chapter numbers (5, 9, 12, 13) replaced by Part references until those parts exist.
- Figures: the 11 Revision A figures are carried as vector crops, captioned "carried from Revision A"; the S01/S20 ones to be regenerated when the sheets exist.

## Citations

- All Revision A labels resolved to library IDs through `tools/citemap.csv` (subagent map, 138 documents for Parts I–V) and `tools/build_citations.py`. Still unresolved in Part I: "FZG twin-disc data" / "FZG twin-disc 2023" (L05-097 checked: does not contain 0.0137/0.0222) and "TC model". They print as red "ID?".
- Six statements Revision A printed without any source now carry a red "[source? none given in Rev A]": aerospace h_min = 0.099 µm; racing-gear film sweep; ATF tribofilm 41.5/33.5 nm and the λ < 0.1 / λ = 5–10 series; Table 2.8 (dμ/dv); windage exponents; multi-cone capacity ratios and μ_lock values.
- Sources added in Revision B, each checked in the library PDF: NREL L05-096 for the wind-turbine micropitting case and the AGMA test-gear λ_GF range (14,170 h, 1.589, 6.635, 0.331 found in the text); RP-1255 eq. (22-27) p.487; RP-1152 Table 12 p.32. Attributed by inference, for the reviewer to confirm: Table 2.7 fluid traction values to the VG320 paper (L05-011, which Revision A cites for the same range in §3.4.1); λ-definition reproduction to NREL L05-096.

## Numbers waiting for sheets

Round 1: 125 numbers carried `[S<nn>: pending]`. Round 2: 87 (S01 20, S03 8, S09 5, S18 13, S20 39, S21 2) after the BACKLOG 51 retagging; register in `tools/PartI_pending.csv`, regenerated by every build from `PartI.pnd`. Several S20 numbers (Roelands viscosity, thermal factor C_t, starvation m*, pressure spike) are not in the S20 v0.1 specification; see the backlog rows.

## Conflict raised, not decided

S20.2 specifies the Dowson–Higginson line-contact film (2.65 U^0.7 G^0.54 W'^-0.13); Revision A and this chapter use Hamrock's rectangular fit (1.714 ...). Different equations. For the gear example: 1.03 µm vs 0.956 µm (+8 %). Stated in a conflict box. Ruled 2026-11-01 (BACKLOG 43): Dowson–Higginson primary in S20.2, Hamrock–Jacobson reported; the box now says so and gives the reason (BACKLOG 52).
