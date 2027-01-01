# Lane D finding: K_τ,per and K_material for the S04 flank-fracture screen (ruling §119(b))

Reviewer: lane D (Opus), batch 6 · Read on 2026-11-02 (IST), filed under 2026-11-03 · Task: ruling §119(b) set `CAL_S04_Ktau_per` = 0.4 and `CAL_S04_Kmaterial` = 1.0 as unsourced defaults ("ISO/TS 6336-4 values as remembered by the spec owner — unverified") and asked lane D to read L05-017 eqs. 4–9 and L07-079 from the page images and confirm or correct them.

## Result

**Not confirmed. Neither held document prints K_τ,per or K_material as numbers; the one numerical trace in the held set, L05-017 Fig. 5 with its Table 1, puts the product K_τ,per · K_material at 0.45, not 0.40.**

| Item | Result |
| --- | --- |
| K_τ,per = 0.4 printed in L05-017 or L07-079 | FAIL — not printed. Both define τ_per(y) = K_τ,per · K_material · HV(y) (L05-017 eq. 3, p. 5; L07-079 eq. 7, journal p. 63) and name the two factors, with no value. |
| K_material = 1.0 printed | FAIL — not printed (same pages). |
| Product implied by a held figure | 0.45 (± 0.005, digitised): L05-017 Fig. 5 (p. 7) plots τ_per for the example of Table 1 (p. 6: 18CrNiMo7-6, surface 700 HV, core 440 HV, CHD 0.50 mm). The τ_per plateau in the core reads 199.0 N/mm² → 199.0/440 = 0.452; at the surface (y/b_H 0.13) 314.6 N/mm² → 314.6/700 = 0.449. With 0.4 × 1.0 the curve would sit at 176 and 280. |
| Split between the two factors | Not printed anywhere in the held set. |
| Does the "0.4" come from eq. 4? | Possibly: eq. 4's denominator carries 0.4 (0.4 · yE_r/(4ρ_red p_H) + 1.54). That 0.4 is a fit constant of τ_eff,L, not a strength factor. |
| Eqs. 4–9 read | Eq. 4 above; eq. 5 Δτ_eff,L,RS = K_1 (|σ_RS(y)|/100) · 32 · tanh(9 y^1.1) − K_2; eq. 6 K_1 = (1 − K_pH,σRS,max) tanh(K_CHD y^4.58) + K_pH,σRS,max; eq. 7 K_CHD = 11.25 e^(−5.151 CHD) + 0.115 e^(−1.834 CHD); eq. 8 K_2 = (−tanh(0.1(ρ_red − 10)) + 1) · (CHD²/16) · (y · (|σ_RS,max|/10) · tanh((−2(p_H/100 − 200))/100) + |σ_RS,max|/10); eq. 9 τ_eff,RS = √(2/15) |σ_RS(y)|. K_pH,σRS,max (eq. 6) is used but not defined in the paper. |
| Eq. 4 check | With E_r = E/(1 − ν²), τ_eff,L/p_H = (0.1488 + u − u²/√(1 + u²))/(0.4u + 1.54), u = y/b_H; reproduces Fig. 4 (p_H 1,475 N/mm², b_H 0.37 mm) within the line width: 365 N/mm² at the peak (u ≈ 0.6), 336 at u = 1, 163 at u = 3, 102–104 at u = 5. |
| Eq. 2 sign | τ_eff = τ_eff,L − Δτ_eff,L,RS − τ_eff,RS (both residual terms subtract); Fig. 4 at u ≈ 0.6: 364 − 84 − 108 = 172 = plotted τ_eff. |
| A_FF offset | L05-017 eq. 1: A_FF = τ_eff/τ_per + 0.04. L07-079 eq. 8 prints the quotient without the + 0.04. The S04 v0.2 ruling keeps + 0.04; Fig. 5 is consistent with it (peak A_FF 1.1 from τ_eff ≈ 213, τ_per ≈ 203). |

## What it means for S04

The A_FF limits the sheet uses come from the same model as Fig. 5: L07-079 p. 63 correlates the 50 % fatigue limit of the test gears with A_FF,max ≈ 0.8 (`CAL_S04_AFF_perm`), and L05-017's Table 1 example failed at A_FF,max ≈ 1.1. Those limits were calibrated with the model's own strength constant, which Fig. 5 shows to be 0.45. Using 0.40 against them raises every A_FF by 0.45/0.40 = 1.125, i.e. the screen is 12.5 % conservative relative to the model it borrows its limit from. That is not unsafe, but it is not "confirmed" either, and it should be a stated choice rather than a remembered value.

L07-079 p. 63 also says Witzig's approach went into ISO/TS 6336-4 "with some minor changes", so the Technical Specification's own constants may differ from the 2012/2017 figures. ISO/TS 6336-4 is cited, not held.

## Recommendation (for the spec owner, BACKLOG 137)

Either (a) set the product to the held evidence: `CAL_S04_Ktau_per` 0.45 and `CAL_S04_Kmaterial` 1.0 for case-carburised steel, basis "L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 at 440 HV; product 0.45; split not printed", confidence Medium; or (b) keep 0.4 × 1.0 and change the basis to "conservative choice: 12.5 % above the held model's A_FF (L05-017 Fig. 5 implies 0.45)". In both cases the fill-test text becomes "ISO/TS 6336-4 consulted (not held), or an open reproduction of its factor table". I recommend (a): an unsourced number that disagrees with the only held evidence should not be the default. Library: an open reproduction of ISO/TS 6336-4's K_τ,per/K_material table and of K_pH,σRS,max (FVA 556 or Witzig 2012 summaries are the likely places).

## Page images (rendered at 200–220 dpi, read on screen)

- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L05-017_p3-03.png` — §3 FZG model (no K values)
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L05-017_p4-04.png` — Fig. 3, §4 Witzig approach (no K values)
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L05-017_p5-05.png` — eqs. 1–6, definition of K_τ,per and K_material
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L05-017_p6-06.png` — eqs. 7–9, Table 1 (example 1)
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L05-017_p7-07.png` — Figs. 4 and 5 (τ_eff components; τ_per, A_FF), digitised
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L07-079_p5-05.png` — journal p. 62, eqs. 3–5 (no K values)
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L07-079_p6-06.png` — journal p. 63, eqs. 6–8, K factors named, A_FF,max ≈ 0.8
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L07-079_p7-07.png` — journal p. 64, residual-stress profile eqs. 9–12 (no K values)
- `00_Charter/reviews/2026-11-03_Ktau-check_pages/L07-008_p7-07.png` — Fig. 5 Y_β 2006/2019, used for the S04 Y_β check (sheets report D-S04-4)

L05-017 = `02_Library/05_gears_bearings_and_tribology/JSTAGE_JAMDSM_FZG_Parameter_Study_Calculated_Risk_Tooth_Flank_Fracture_Case_Hardened_Gears_2017.pdf` (Hein, Tobie, Stahl 2017); L07-079 = `02_Library/07_gear-shaft-bearing_design-and-rating/L07-079_mueller-tooth-flank-fracture-residual-stress-gt.pdf` (Mueller, Tobie, Stahl 2023). Digitising: the axes were located from the gridlines (Fig. 5: 50 N/mm² per 91.9 px, 0.5 b_H per 64.2 px) and the solid τ_per curve read column by column.

## Logged

ERRATA 2026-11-02 [D] against the ruling §119(b) defaults. BACKLOG 137 (spec owner, item a; library request inside it).
