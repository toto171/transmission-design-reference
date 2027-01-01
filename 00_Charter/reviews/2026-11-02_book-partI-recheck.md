# Lane D re-check: Book Revision B, Part I, Round 2 passages

Reviewer: lane D (Opus), fresh chat, batch 3 · 2026-11-02 · Object: the passages listed in `01_Book/RevB/CHANGES_PartI.md`, Round 2 table, in `chapters/ch01–ch03` (source of `build/PartI.pdf`, built 2026-11-01 17:43), with `tools/PartI_{recompute,pending,calibrate}.csv`. Against my review `2026-10-31_book-partI.md` (findings D-I-01 to D-I-25), the specs as they stand after the 2026-11-01 round-2 rulings (S01 v0.4, S09 v0.3, S12 v0.2, S18 v0.2, S20 v0.3, S21 v0.2), and the library pages named.

Independence: no worklog or lane chat opened.

## Verdict

**All 25 findings are closed. Part I stays done.** The round-2 spec rulings, made after lane B's Round 2 edit, leave eight Part I passages pointing at superseded spec text or at calibration marks that now have names; one of them (the shift-hysteresis default) now prints a number the spec no longer holds. These are listed under "Follow-ups" for lane B (BACKLOG 74). None reopens a finding.

## Findings

| Finding | Severity (2026-10-31) | Status | What I checked |
| --- | --- | --- | --- |
| D-I-01 shuffle band | major | CLOSED | §3.6.2 box: 8.5–13 Hz stated as an EV result (L04-001 p.35, thesis p.1 quoted correctly); L04-045 identified as a construction-vehicle eigenvalue and not used; fall in low gears stated (non-numeric `\std`); 5 Hz sentence and summary item 12 gone; Table 3.4 shuffle row "low single to low double figures, depends on powertrain and gear". |
| D-I-02 starvation law | major | CLOSED | §2.9.2 prints RP-1255 (22-29)/(22-30), p.490, Table 22-6 p.489; 0.5^0.25 = 0.841, 16 % loss; m* locator p.488. |
| D-I-03 Table 2.7 | major | CLOSED | Relabelled as mean shear stress at onset of drop; friction = τ/(⅔ p_max): 0.064, 0.048–0.054, 0.033–0.036; p.166 and p.174 cited; μ_mz now the 0.014–0.064 span with S18.2 for design; τ_L erratum compares order only. Residual wording in §3.4.1 (F7). |
| D-I-04 1.24 wall | major | CLOSED | §1.6 says one example operating point (L04-005 p.7); 1.238 row I-1.25; conclusion "indicative"; erratum box explains Rev A's reading; summary item 6 reworded. |
| D-I-05 CVT fluid | major | CLOSED | Table 2.1 splits push-belt/chain (mixed, μ_eff 0.08–0.11, CAL_S16_mu_eff) from toroidal (full film, γ); key ideas in §2.1 and §2.11 rewritten; γ range removed; Table 2.11 traction-fluid row added. |
| D-I-06 S09.5 energy | major | CLOSED | §3.5.3 prints T_c/(T_c ± T_drag) and the ∓ approximation with E_up < ½JΔω² < E_down; matches S09 v0.2/v0.3. |
| D-I-07 l_b definition | moderate | CLOSED | CG to rear tyre (Ngo p.30), front-drive form named; S01.5a both layouts added. |
| D-I-08 η0 halving | moderate | CLOSED | Walther on M-068-EP (68.2 / 8.5 mm²/s, L05-096 slide 23): I get ×4.72 (40→80 °C) and ×2.61 (80→120 °C), film cuts 65.2 % and 47.9 % via U^0.68. Printed 4.7, 2.6, 65 %, 48 %. |
| D-I-09 gradeability | moderate | CLOSED | Box cites S01's 30–35 % / 40–50 % / 12 %; WE at 30 %: θ_g 16.70°, 4383 N, 1403 N m, 7.54, i_1 ≥ 2.33 all reproduce; 42.4 % = tan 23°. |
| D-I-10 loss budget | moderate | CLOSED | Axial loads stated as omitted (2.19 kN); no-load sentence limited to the seal and S18.4's no-load term. |
| D-I-11 "six times yield" | moderate | CLOSED | Non-numeric statement. |
| D-I-12 Λ denominator | moderate | CLOSED | "effective arithmetic mean roughness" (slide 6); AGMA 925 breakpoints removed; 3.0 m/s vs 8–60 m/s and Case 1 at 88 m/s added (slide 16). |
| D-I-13 OSTI 1.8⁴ | moderate | CLOSED | Item withdrawn and explained (pp.14–15). |
| D-I-14 S20.2 box | moderate | CLOSED | Krantz L05-074 p.11 eq. 3 and h_Y "modified Dowson/Higginson" (slide 7) given as the reason for the BACKLOG 43 ruling. |
| D-I-15 NVH families | moderate | CLOSED | "five families"; whine band replaced by 3.07 kHz / 6.13 kHz (23 teeth, I-3.35b); signatures marked indicative; S21 mark requested (now named, F6). |
| D-I-16 4–8 Hz sensitivity | moderate | CLOSED | Sentence removed. |
| D-I-17 judder −0.005 s/m | moderate | CLOSED | §2.12 cites S12 step 6, dμ/dv ≥ 0 against the measured μ(v) table; −0.005 reported as unsourced; S12 v0.2 agrees (CAL_S12_dmu_dv_min 0). |
| D-I-18 churning exponents | moderate | CLOSED | ω^0.76, cubic and windage 2.8–3.0 withheld; S18 marks cited; 30 m/s matches CAL_S18_windage. |
| D-I-19 numbers on `\std` | minor | CLOSED | 19 `\std` uses in ch1–3, all non-numeric (each read). Every number on my list is removed, cited, or carries a CAL mark; the 24 bar BMEP line is now cited to EPA SAE 2016-01-0910 p.6 as a study assumption. |
| D-I-20 notation | minor | CLOSED | θ_g, f_0/f_1, A_rl/B_rl/C_rl, φ_k,k+1 with φ_1/φ_2 as S01.6 parameters, β_ch, E_s, p_H as Hertzian pressure; α local in ch2 with α_p named. |
| D-I-21 pending that cannot clear | minor | CLOSED | Every marker on my list retagged `\rc` (I-3.38/-3.39, I-3.34b and the S01/S07/S20/S18 items). One marker of the same kind I did not list remains (F9). |
| D-I-22 self-description | minor | CLOSED | No "reasoning model", "logged for" or decision-date wording left in ch1–3. |
| D-I-23 RP-1255 §24.7.2 | minor | CLOSED | "depending on lubrication"; 1 % of the elastic energy of compression; f referenced to the 10⁹-revolution load; p.562. |
| D-I-24 four-regime formulas | minor | CLOSED | φ_IR² with (18-64), p.503; (23-15) as a 34-case fit, 3.42 U^0.68 G^0.49 W^−0.077, −5.8 % / −3.3 %; 2.2 × 10⁻⁸ attributed to Hamrock's gear example. |
| D-I-25 smaller points | minor | CLOSED | T_e(n_launch) paragraph; "necessary and not sufficient"; 3.3 and 5.8 points; l.53 claim removed; eq. tag S01.2 + S01.7; DCT two-point claim removed; self-locking leaves the ring stuck; 0.43 s excluded, 87–95 % (I-3.34b); RP-1152 1.0–0.8 row printed; Townsend's two cases quoted as such. Seal-standard item: overtaken by S18 v0.2 (F5). |

## Follow-ups from the 2026-11-01 round-2 rulings (lane B, BACKLOG 74)

| # | Where | Now | Should be | Severity |
| --- | --- | --- | --- | --- |
| F1 | ch1 §1.7.3 hysteresis bullet | S01 default 15 km/h, "twice the top of the band this source sets" | S01 v0.4: CAL_S01_shift_hyst 6 km/h, inside L04-042's 5–8 km/h (pp.7, 12); drop "twice the top of the band" | moderate (book prints a superseded default) |
| F2 | ch1 §1.4.2 after eq. (tractionceiling) | `\calib{S01}{}` (name requested), defaults h 0.5 m, l_f/L 0.5 | `\calib{S01}{CAL_S01_h_cg}`, `\calib{S01}{CAL_S01_lf_L}` (v0.4 §6, same defaults); optionally CAL_S01_n_launch (1500 rpm) where T_e(n_launch) is introduced | minor |
| F3 | ch2 Table 2.1 wet-clutch row; §2.12 sign condition | `\calib{S12}{}` twice | CAL_S12_mu_d (row) and CAL_S12_dmu_dv_min (§2.12), S12 v0.2 §6 | minor |
| F4 | ch2 §2.11 γ | `\calib{S20}{}` | CAL_S20_gamma_lim (S20 v0.3 §6). Its defaults (0.05 mineral, 0.07–0.10 traction) carry no page, so cite the mark, not the default values | minor |
| F5 | ch3 §3.4.4 seal erratum | "S18 attributes it to ISO/TR 14179-1 and Revision A to part 2; neither part is held, so which part carries it is not settled here" | S18 v0.2: ISO/TR 14179-2 via the held reproduction L04-030 eq. 10 (Martins et al. 2005); Revision A's part 2 was right (ERRATA 2026-11-01) | minor |
| F6 | ch3 Table 3.4 caption; §3.6 | `\calib{S21}{}` | CAL_S21_nvh_bands (S21 v0.2) | minor |
| F7 | ch3 §3.4.1 μ_mz paragraph | "0.033 for polyglycols" | 0.033 to 0.036, as Table 2.7 | minor |
| F8 | ch2 Table 2.1 synchroniser row; ch3 §3.5.1 | μ_c "0.08–0.13" with CAL_S09_mu_c | that is S09's §3 typical range; the CAL defaults are 0.09/0.10/0.11 with minima 0.07/0.08/0.09. Cite "(S09 input table)" for the range, or give the defaults with their minima | minor |
| F9 | ch3 §3.6.1 WE (order reading) | 540.0 Hz and 538.0 Hz as [S21: pending] | order × rpm on the printed values of a paper; S21 will not produce them: `\rc` (same class as D-I-21) | minor |
| F10 | ch2 §2.9.2 starvation | (22-29)/(22-30) cited to RP-1255 only | S20 v0.3 step 2a now carries them; add the sheet pointer | minor |
| F11 | ch3 §3.6.2 rattle | "Part III will use them" | Part III §8.6 does; cross-reference `\S\ref{sec:rattle}` | minor |
| F12 | ch3 §3.5.1 Pareto erratum, label "Pareto 2018" | L05-003 labelled by its title word | "Irfan 2018", as Part III cites it (D-III-10) | minor |

Not re-checked: the 8.616 Hz Chalmers recomputation (inputs not extracted); Krantz group 14's 4.42.

## Rows raised

BACKLOG 74 (lane B: follow-ups F1–F12). No ERRATA row: every source reading above was already logged.
