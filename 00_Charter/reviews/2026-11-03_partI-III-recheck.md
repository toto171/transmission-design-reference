# Lane D re-check: Book Revision B, Parts III and I, Round 4 passages

Reviewer: lane D (Opus), fresh chat, batch 5 · Read on 2026-11-02 (IST), filed under 2026-11-03 · Object: the passages listed in `CHANGES_PartIII.md` "Round 4" (lane D's Part III review, BACKLOG 71) and `CHANGES_PartI.md` "Round 4" (BACKLOG 74, F1–F12), in `chapters/ch01`–`ch03`, `ch08`–`ch10` and `build/PartIII.pdf`, `build/PartI.pdf`; against the specifications after the round-4 rulings of 2026-11-02 and lane E's first pass. Independence as in the Part V review: no worklog or chat read.

## Verdict

**Part III: closed.** All fourteen alignment items A1–A14 and D-III-02 to D-III-13 are applied as asked, and nothing in chapters 8–10 is contradicted by the 2026-11-02 rulings (S09 v0.5 adds a DCT case only; S11 is unchanged; S03 v0.3 does not touch chapter 8's sentence on S03.1). Part III stays done.

**Part I: F1–F12 closed, but two new items and one pointer arise from the 2026-11-02 rulings and the re-read** (N1–N3). N1 and N2 change what chapter 1 says about the per-gear mass factor; N2 is a transcription error in an equation that has been in Part I since Round 1 and that earlier passes did not catch. Part I stays done once lane B applies N1–N3; I re-read those three passages only.

## Part III, Round 4

| Item | Passage | Result | Note |
| --- | --- | --- | --- |
| A1, D-III-02 | ch8 eq. (knobforce), WE 8.1, summary 4 | CLOSED | S09.6 printed with i_lev(x), F_det at the sleeve and + F_fric; 17.75 / 22.2 / 27.2 / 30.2 N reproduce (1.53× and 1.70×). |
| A2 | ch8 caution box | CLOSED | Detent half replaced by the sleeve-side reading. |
| A3 | ch8 lever-ratio box | CLOSED | Note on i_lev(x); range paragraph stays as the conflict. |
| A4 | ch8 "efficiency or friction?" | CLOSED | L11-090 quoted as whole-shifter targets, not a friction value. |
| A5 | ch9 §9.3 shaft box | CLOSED | Note citing S09.2 and the reference-shaft rule. |
| A6, A7 | ch9 §9.5 chamfer box | CLOSED | Lowest μ_z for blocking, highest for unblocking; 1.18 / 1.29 / 1.35; the design failure at 0.06 stated as S09 v0.4 records it (S09 v0.5.1 §8 now pins it as a test). |
| A8 | ch9 §9.5, WE 9.1 | CLOSED | 0.05 named as the guide's input; 1.055 / 1.181, 117.5°. |
| item 2 | ch9 §9.6 | CLOSED | Drag-free 201 J and 99 J beside 177 J and 115 J. |
| D-III-03 (a)–(d) | WE 9.1 lining line; §9.7 lining box | CLOSED | p_c, v_s, PV as `\pend{S09}` against `CAL_S09_p_perm`; L05-001 attribution split; L06-080 re-read on the page: ≈ 4 N/mm² endurance tests pp.41–42 (pdf 57–58), local peaks 9.6 / 10.4 N/mm² at nominal 4.0 (Bild 8.4, pdf 92), maximum at the large cone diameter with the ring lifting at the small one, as the book says. |
| D-III-04 | WE 9.1 reading | CLOSED | 446–519 N against S09's 150–400 N; 268 N inside. |
| D-III-05 | ch10 WE 10.1, WE 10.4 | CLOSED | `\rc` and `\pend{S21}` as asked. |
| D-III-06 | ch9 §9.1 | CLOSED | 0.1/tan 7.5° = 0.76 mm. |
| D-III-07 | ch8 §8.4 | CLOSED | "consistent with S09.5; the paper does not print the inputs". |
| D-III-08 | ch10 WE 10.2 | CLOSED | Convection bound stated on the book's own basis. |
| D-III-09 to D-III-12 | ch9 | CLOSED | EK73 = EK72, Irfan 2018, "One likely reason", `\std` use column. |
| A9–A14 | ch10 boxes | CLOSED | Uniform-pressure box rewritten as the remaining conflict; launch-energy, judder and DMF boxes → notes; end stop checks both 1.1 T_e,max and the S02 clutch-dump peak; intro unchanged. |

## Part I, Round 4 (BACKLOG 74)

| Item | Passage | Result | Note |
| --- | --- | --- | --- |
| F1 | ch1 §1.7 hysteresis | CLOSED | 6 km/h `CAL_S01_shift_hyst`, "inside the band this source sets"; S01 v0.5.1 step 8 now says the same. |
| F2 | ch1 §1.4 | CLOSED | `CAL_S01_h_cg`, `CAL_S01_lf_L`, `CAL_S01_n_launch`. |
| F3 | ch2 Table 2.1, §2.12 | CLOSED | `CAL_S12_mu_d`, `CAL_S12_dmu_dv_min`. |
| F4 | ch2 §2.11 | CLOSED | `CAL_S20_gamma_lim`, mark only. |
| F5 | ch3 seal erratum | CLOSED | ISO/TR 14179-2 through L04-030; "Revision A's part 2 was right". |
| F6 | ch3 Table 3.4 | CLOSED | `CAL_S21_nvh_bands`. |
| F7 | ch3 §3.4.1 | CLOSED | 0.033 to 0.036. |
| F8 | ch2, ch3 | CLOSED | Range attributed to S09's input table, defaults by `CAL_S09_mu_c`. |
| F9 | ch3 §3.6.1 | CLOSED | `\rc{I-3.35, I-3.36}`. |
| F10 | ch2 §2.9.2 | CLOSED | "which S20 (step 2a) carries". |
| F11 | ch3 §3.6.2 | CLOSED | `\S\ref{sec:rattle}`. |
| F12 | ch3 §3.5.1 | CLOSED | Irfan 2018. |

No empty `\calib{…}{}` remains in chapters 1–3.

## New items in Part I

**N1 · ch1 §1.2.1 (l.89–91) — moderate.** "Sheet S01 carries the same physics as a per-gear mass factor δ_k, adding the wheel inertias and the driveline efficiency on the engine term (S01.7)." S01 v0.5 (2026-11-02, from lane B's Part V finding) removes η_dl from the inertia term; S01.7 now reads δ_k = 1 + ΣJ_w/(m r_dyn²) + J_e i_k² i_fd,k²/(m r_dyn²). Drop "and the driveline efficiency on the engine term"; if a word is wanted, "efficiency acts on the transmitted torque, not on the inertia".

**N2 · ch1 eq. (meq) (l.84–89) — major, transcription.** The book prints m_eq = [(J_e + J_c + J_p) i_k² + J_s i_fd²]/r_dyn² + m, and says J_e, J_c, J_p are seen "through the gear ratio i_k" and J_s "through the final drive". Engine-side inertia turns at wheel speed × i_k i_fd, so its term is (J_e + J_c + J_p)(i_k i_fd)². The source prints it that way: Ngo (L04-064, printed p.30, pdf 41; the book's "p.41" is the pdf page), with r_g the gearbox ratio and r_d the final drive (his eq. 2.20, F_w = η r_g r_d T_e/R_w), writes m_v,eq = [((J_e + J_c + J_p) r_g² + J_s) r_d²]/R_w² + m_v. The extracted text layer drops the outer bracket; a 300-dpi OCR of the page shows the double opening bracket. As printed, the book understates the engine-side term by i_fd², a factor of about 10–16 at final drives of 3.2–4. Correct the equation and the sentence after it; S01.7 (J_e i_k² i_fd,k²) is already right. No printed number in chapter 1 uses eq. (meq) that I could find; check the recompute rows anyway.

**N3 · ch3 conflict box "where is the shuffle mode?" — minor pointer.** S21 v0.4 now carries a shuffle band of 2–10 Hz separate from the 40–80 Hz driveline torsional band, under `CAL_S21_nvh_bands` (practice, no held source). The box's reading stands; add one sentence that the sheet screens 2–10 Hz as a practice band and that the library's 8.5–13 Hz values are EV results. Chapter 17's box (Part V A9) depends on the same sentence.

## Logged

BACKLOG 111 (N1–N3 and the chapter 14 note, to lane B). ERRATA 2026-11-02 [D]: ch1 eq. (meq).
