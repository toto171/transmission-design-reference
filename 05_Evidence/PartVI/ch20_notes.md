# Chapter 20 notes: The traction drive and the toroidal variator

Lane B writer, 2026-11-02. Chapter file `01_Book/RevB/chapters/ch20_the-traction-drive-and-toroidal-variator.tex`
(label `ch:toroidal`, section prefix `sec:tor`). Rebuilt from Revision A Part IV ch. 13 (raw text lines ~2085-3140).
Checks: `01_Book/RevB/tools/partVI_checks/ch20_recompute.py` (VI-20.01-.64, Revision A's printed numbers) and
`ch20_bookrows.py` (VI-20.90-.141, Revision B's new numbers). Test build: 21 pages, no LaTeX errors, unresolved `??` only
for cross-chapter references.

## Sources read (on the page)

| ID | Label | Pages read | Supports |
| --- | --- | --- | --- |
| L03-082 | RP-1154 | all 48 (scanned; OCR, figures and tables viewed) | history pp.3-8; life eqs. (27), (33) pp.13-16, Table I p.20; brinell ~4 GPa p.19; scuffing screens pp.21-22; traction curve, creep, 20-30 % margin, 240 % pp.22-24; spin eqs. (35)-(36) p.26; 70-80 % p.32; idling/bearing losses pp.32-33; fluids p.33; Table II, Fig. 33 p.34; worked example pp.36-38, Table IV p.38; cam eqs. (54)-(56) pp.39-40. PDF page = printed + 3. |
| L03-059 | TN D-8362 | all 34 | 0.06 and 0.03-0.08 p.10; overload 1.2-1.8, ratio 0.647, 2.3:1 p.14; 8.4 power, AFBMA 517 000 N/cm2 p.15; summary pdf p.3; film 0.56 p.18; Table IV p.25 |
| L03-077 | TM-83397 | pdf pp.4, 6, 9 (OCR) | 1600 units, Lundberg-Palmgren applies, not mandatory, 58 %/22 %, 68 %/300 % |
| L03-076 | TP-2154 | Table I p.4 | TDF-88 flash 408 K, fire 428 K, pour 236 K, k 0.11 |
| L03-075 | NASA19830011866 | pp.300, 306, 308 | e = 10/9 and 3/2; "with discretion"; torque ~ size^2.8 |
| L03-040 | Ohno | pp.61-65 (Japanese; figures viewed) | envelope p.61; 5e4 N / 20 mm2, 0.4 um, 1e-4 s p.62; eq. (2), bulk modulus p.63; Fig. 8 peak ~0.105 near 0.75 %, "no 0.12" p.64; Fig. 9, 0.105 plateau at T_VE-T > 70, 206/55/111 p.65 |
| L03-027 | Tanaka-95 | pp.772-777 (scanned; OCR, pages viewed) | test contact p.773; fluid durability p.773; Fig. 6, 3.43/2.39 kJ/mol, Daphne 7074, 2.7 GPa p.774; Table 1, Fig. 10, losses p.775; Fig. 12-13, Table 2, fixed wall p.776; conclusions p.777 |
| L03-034 | Tanaka-99 | pp.1985-1990 (Japanese, scanned; viewed) | spec p.1985; Table 1 p.1986; spin, Fig. 5-6, mu 0.0913, J4R 0.49, cam lead p.1987; eqs. (1)-(4) p.1988; 98 %, 82-86 %, 51.5 m/s, 0.0935 p.1989; 92-94 % p.1990 |
| L03-017 | Miyata-07 | pp.346-357 | Nov 1999, 91 %, 96 % p.346; four issues p.347; Table 1-3, eq. (1), 10 %, 97 % p.349; eqs. (3)-(6) pp.351-352; test p.352; effects p.353; eq. (9) p.354; Fig. 12 p.355; ratio vs torque p.356 |
| L03-013 | Honda-17 | pp.35-36, Fig. 20 (Japanese) | 9.823 (9AT), 8.7 (belt + aux), 20 mm vs 1 mm; IVT layout |
| L03-043 | Itagaki-16 | pp.665-668 | Table 3 (KTF-1 alpha); Fig. 11-14 |
| L03-047 | JTEKT | p.25 | ratio vs torque control; castor; two sets of three rollers |
| L04-031 | MDPI-IVT | pp.8322, 8323, 8325 | FT 4-5 % below HT (simulation model); Types I-III; efficiency statements |
| L03-015 | JAMDSM-Luo | pp.1-2 | 91 %, adaptive loading; HT superior; contact angle |
| L03-102, L03-105 | TUe-Serrarens, TUe-Vroemen | Serrarens p.71 eqs. (6.29)-(6.31); Vroemen pp.203, 205 | r_gn = 0.577, z 2.82, r_a 2.94, r_c 2.30 |
| L05-080 | Hamrock RP-1255 | pp.56-58, 601-607 | Tables 4-8, 4-10; Z1 exceptions p.58; Perbury example |
| L05-011 | VG320 | pp.167, 170, 173 | Table 1 alpha; alpha/VI friction; 8 K, 20-30 % SRR |
| L05-014 | Frontiers-FZG-PAG | pdf pp.1, 9 | alpha 3.0/GPa, mu 0.004 |
| L05-041 | LLTCA 2020 | pdf p.13 | gamma 0.026-0.14 |

## New citation labels

None. Every label used is already in `citations.tex` (Revision A labels mapped in citemap.csv).

## Reasoning supplied without a printed source (\nosrc and book readings)

1. Fig. 20.1 caption: the decay of Revision A's fitted traction-drive curve to ~0.08 at 8 % is Revision A's assumption.
2. 20.3 worked example: mu_t = 0.09 for the scuffing screen is the book's choice near the hot peak.
3. 20.5: contact radius = Miyata's 40 mm disc radius and four rollers for the 340 N m estimate.
4. 20.5 erratum: a symmetric belt variator's required clamp also scales with the inverse primary radius (book's statement).
5. 20.12: "did not stay in production" and "the belt was cheaper to industrialise" (no held source documents the withdrawal of the Nissan Extroid or the cost comparison).
6. 20.4 worked example: the roller rolling radius r2 = r0 sin(theta0) is the book's reading of Tanaka-99 Fig. 3; it reproduces zero spin at phi ~ 28 and 72 deg as Tanaka states.

## Revision A errors (errata boxes in the chapter)

1. Table 13.1: Ohno peak 0.12 (source ~0.105, "no 0.12 reported"); Santotrac-70 0.11-0.12 at 1.09 GPa (that is panel b, 1.86 GPa); KTF-1 0.12->0.04 over 0-80 C (axis labels; data 0.08-0.10 at 50-140 C); Tanaka-99 0.093 "at i = 1 where spin peaks" (0.0913 is the input mu_max for all ratios); Tanaka-95 Fig. 6 sweep starts at 40 C, ends ~0.056/~0.031.
2. Traction curve: "four regions" (source: three); Wi/Li/Ti limits not in VG320; TP-2154 "0.005" not found; 0.6 % at 51 m/s mixes two operating points; slopes 0.788/0.299 were fit properties.
3. AFBMA brinell limit 3.57 GPa: source gives 517 000 N/cm2 = 5.17 GPa (TN D-8362 p.15). Conclusion that production contacts exceed brinelling withdrawn.
4. "Clamping demand does not swing": confused roller radius with input contact radius; required load swings ~2:1 over a 4:1 cavity. "N m/N" units should be N per N m.
5. 50 kN / 30.36 kN "overload 1.65": Miyata Fig. 12 is a deformation calibration, curve ends ~44 kN.
6. TDF-88 flash/fire box: difference 74 K not 70; conductivities both 0.11 (Rev A said 0.14 vs 0.11).
7. "Two NASA surveys" conflict: TM-83397 says 1600 units and 58 %/22 %, same as RP-1154 (misread of a garbled text layer). Removed.
8. Honda 9.823 / 8.7 are a 9AT and a belt CVT with auxiliary gearbox, not the IVT's coverage.
9. Locators: Serrarens p.83 -> p.71; Vroemen p.214 -> pp.203, 205; Hamrock "only exceptions" p.59 -> p.58; RP-1154 section numbers -> printed pages.
10. Rev A's 3-roller life factor 2.343 (own Weibull estimate) replaced by TN D-8362 Table IV +129 % (x2.29).

## Spec items (for BACKLOG)

1. **S16 (or new sheet), scope.** S16 v0.1 covers belts and chains only; no step computes a toroidal variator. Needed:
   cavity geometry (r0, k0, theta0, phi -> r1, r3, i_v), spin ratio (RP-1154 eq. 36; Tanaka-99 p.1987), contact load
   Q = T/(n mu_app r1), Hertz (eq. 20.2) and film (S20.2 point contact), Lundberg-Palmgren contact life RP-1154 eq. (27)
   with Weibull system rule eq. (33) over the S02 spectrum, loading-cam relation RP-1154 eq. (56) and overload factor,
   power-split share (Miyata eq. 1, which S14 could own). Calibration marks: mu_max(p, U, T, spin) of the fluid (S20
   gamma_lim is the ceiling only), applied fraction 0.70-0.80 (RP-1154 p.32), K4 life constant for the roller steel.
   Benchmark: Tanaka-95/99 published units (no B-pack covers a toroidal variator).
2. **S20, CAL_S20_gamma_lim default.** Default "0.07-0.10 traction fluids" is consistent with Ohno 0.105 plateau and
   hot data 0.08-0.10, but the mark has no temperature/spin dependence; a traction drive needs mu_max vs film margin
   (Ohno Fig. 9) or the RP-1154 eq. (52) correlation (Table III coefficients, Santotrac-50/TDF-88). Note only.
3. **S20 step 2a, Roelands Z.** Temperature-independent Z fails for the synthetic traction fluid (Hamrock p.58);
   the sheet should flag traction fluids.
4. **S07.** The static check uses C0 only; the toroidal disc needs a brinell/Hertz check (AFBMA 5.17 GPa, RP-1154 ~4 GPa
   for case-hardened rollers). Only relevant if S07 is the home of traction-contact life.

## Library defects

- L03-082 (RP-1154) and L03-027/L03-034 (Tanaka) are image-only scans: no text layer. OCR was needed.
- L03-077 (TM-83397) has a garbled OCR text layer (digits wrong), which produced Revision A's false conflict.
- L03-084 (NASA-EV-Toroidal, CR-159803) and L03-085 (historical perspective) are not on disk (manifest status dead_link / missing). Revision A's NASA-EV-Toroidal statements (tension shaft, 0.05 mm offset, 2 s sweep, F_AX = 4piT/(N L) + F_I) are dropped.
- Gaggermeier is unresolved in citemap (secondary via RP-1154); cited only through RP-1154 here.

## Could not verify

- The Revision A statement that TP-2154 places peak traction at 0.005 creep (not in its text; figures not inspected one by one).
- Extroid production data, Torotrak data (not held).
- The roller rolling radius in Tanaka-99 (inferred from Fig. 3).
- Contact radius and applied coefficient of the 2nd-generation NSK variator (not printed by Miyata).
- Belt numbers 180 and 75.19 N per N m from Revision A ch. 12 (VI-20.33 recomputes only their ratio; ch18/19 own them).
