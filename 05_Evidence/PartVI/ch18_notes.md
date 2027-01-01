# Chapter 18 notes: The pushbelt and chain variator (lane B writer, 2026-11-02)

Chapter: `01_Book/RevB/chapters/ch18_the-pushbelt-and-chain-variator.tex` (label ch:beltvariator, sections sec:cvbgeom, cvbbelt, cvbclamp, cvbslip, cvbloss, cvbshift, cvbbend, cvbchain, cvbfluid, cvbbench).
Checks: `tools/partVI_checks/ch18_recompute.py` (VI-18.01-.73, Rev A numbers), `ch18_bookrows.py` (VI-18.90-.150, new numbers). Both import cleanly with `python3 -I`.
Test build (scratch wrapper, revb.sty + citations.tex + the new labels below): 20 pages, no LaTeX errors, no undefined control sequences, no overfull boxes; only cross-chapter \ref undefined (expected).
Markers: \pend 36, \calib 10 (one is an empty request mark for r_p,min), \rc 73 uses, \nosrc 7.

## Sources read (ID, pages) and what each supports

| ID | Label | Pages read | Supports |
| --- | --- | --- | --- |
| L03-097 | Bonsen | pdf 16-21, 29-38, 52-58, 60-65, 80-88, 91-93, 102, 132 (printed = pdf - 11) | r_g/r_omega definitions, belt length eqs 2.1-2.4, local equations 2.24-2.31, active/inactive arc, Ide/Shafai/CMM and Taylor link, creep/slip mode, traction curves Fig 3.1-3.3, slip from play eq 3.7, efficiency factorisation eqs 4.1-4.4, T_loss Fig 4.4, CK2 losses Fig 4.7, S_f vs eta Fig 5.1, safety eqs 5.1-5.5, rig (a 155, L 650, areas 259.8/124.0 cm2, 1-50 bar), 69/82/87 %, summary p.121 |
| L03-109 | van der Meulen | pdf 12, 20, 27, 30, 76-82, 150-154, 180-181, 193, 233-234 (printed = pdf - 9) | P811 Table A.1 (L 649.68, areas 197.92/97.19, Eb 173 GPa, bands 9 x 0.185 x 9.8, element 1.5 mm), WFC280 Table A.2, safety strategies eqs 5.7-5.8 and 6.13 (155 N m capacity, alpha_abs 0.3), slip-optimal vs efficiency-optimal table pp.144-145, dr_g/dF_s eq 2.84 + Fig 2.20, CMM/Ide/Shafai eqs 2.85-2.93, Subaru 1.2 / Suzuki 1.3, production 1.2-1.3 |
| L03-096 | Aladagli 2016 | pdf 35, 43, 73, 100, 106, 112, 115 (printed = pdf - 10) | sigma_Ide fits Table 2.1, CMM Delta eq 3.20 (with 1e-3) vs eq 4.18 (without), Shafai standstill, 10 mm/s requirement, GCI 500 N m SUV chain, Vroemen 0.1-0.5 s^-1 statement |
| L03-010 | Nakazawa 2023 | pp.1-16 (printed = pdf) | chain Table 1 (24 mm, 90 pins, 7.14 mm, 11 deg, 156 mm centre distance, involute Rb 52, 30-72 mm), loss model eqs 21-24, slip-length Figs 6-7, a(gamma)/b(gamma) Figs 9-12, t = 0.26 mm, test matrix, font fault p.10 |
| L03-011 | Nakazawa 2018 | pp.1, 4-6, 16-17 | 50 N m 700-2500 rpm, f1st eq (1), 1150 Hz at 1450 rpm, chordal motion vs whole number of pitches |
| L03-007 | van der Sluis 2013 | pp.1-6 | clamping eq (1), mu_est 0.09 -> 0.10 (10 %), CVT and variator loss distributions (Figs 4, 8), mu 0.16 / 96.2 %, rocking-edge 1.8 %, rings 0.45 %, polygon eq (3) and 0.07 % limit, element 1.5/1.8 mm, Durimphy/Phytime x5, flank angle |
| L03-006 | van der Sluis 2017 | pp.22-29 | TCF, eq (3), five-term loss law eq (1)/Table 1, rig values not comparable, -4 mm radius, Table 3 (147 mm, 4/7.3 -> 4.8/8.7, 2.2/0.458, TCF > 0.10, 175 N m), 11 deg kept, spiral running |
| L03-048 | Behrendt 2009 | pdf 28, 35, 41, 92-104, 113-120, 128-131, 143-153, 156, 162 (printed = pdf - 22) | tribometer envelope, specimens, cost factor 40, traction values and wear masses pp.106-108, 0.018/17 %, transient +9/6 %, crown sweep, contact time, bore slip 0.03, 20 % vs pin-on-disc, error budget, Sladek 70 %/50 %, Stuffer 0.8 % |
| L03-002 | Ichijo 2014 | pp.33-39 (Japanese with English abstract) | torque ratio 0.45 -> 0.70, thrust -40 %, mu +18.1/10.8 %, +0.4 %, +3.2 %, boundary film shear |
| L03-009 | Okuda 2017 | p.1 | ~33 % of slip from pulley tilt |
| L03-119 / L03-118 | van Drogen 2004 / van der Laan 2004 | pp.1, 13-15 | ~400 elements, adhesive-wear F/v failure line, 13 % and 386 % allowed slip, Low more critical |
| L03-104 | de Metsenaere 2004 | p.17 | 79.01 -> 82.71 % "5 percentage relative"; CK2 30 N m + 30 % safety |
| L03-090 | Ruan 2018 | p.272-273 | Tables 5-6 (16.4/9.6 % two-speed, 31/24 % CVT), text uses them correctly |
| L03-053 | Narita 2014 | pp.11-13 | mixed/boundary regime, ~400 elements, JASO M358, SN +10 % vs PAO |
| L03-113 | Narita 2012 | pp.152-157 | P/Ca/dispersant formulation, FM for anti-shudder, 0.182/0.105 vs 0.183/0.107 |
| L03-112 | Iwai 2017 | pp.147-150 | chain "about 5 % higher" (cites Schaeffler symposium), LFW-1, FALEX, LVFA/JASO M349, +10 % torque capacity |
| L03-111 | Iwai 2023 | p.313 | -6 dB chain noise from oleylamine + TCP + Ca sulfonate |
| L03-116 | Omura 2019 | p.208 | TCP/Ca sulfonate pad-like tribofilms |
| L03-114 | Ono 2019 | p.18 | film thinner than roughness on running pulley |
| L03-110 | Uchidate 2024 | p.130 | areal texture vs friction |
| B7 pack | datasheet.md, sources.csv, pack_report.md | all | CVT8 ratios, 250 N m, 173 mm, finals; Toyota 7.5, +15 %, 11 -> 9 deg, -40 % inertia, +20 % shift, +6 % FE |
| S16, S20, S18, S07 SPEC.md | | all / relevant steps | equations S16.1-S16.3, CAL_S16_*; CAL_S20_gamma_lim; S18 step 5 |

## New citation labels (for build_citations.py ALIASES)

"Nakazawa 2023": L03-010; "Nakazawa 2018": L03-011; "van der Sluis 2013": L03-007; "van der Sluis 2017": L03-006; "Behrendt 2009": L03-048; "Aladagli 2016": L03-096; "Ichijo 2014": L03-002; "Okuda 2017": L03-009; "Narita 2012": L03-113; "Narita 2014": L03-053; "Iwai 2017": L03-112; "Iwai 2023": L03-111; "Omura 2019": L03-116; "Ono 2019": L03-114; "Uchidate 2024": L03-110; "van Drogen 2004": L03-119; "van der Laan 2004": L03-118; "de Metsenaere 2004": L03-104; "Ruan 2018": L03-090.
Existing labels used: Bonsen (L03-097), van der Meulen (L03-109).
Revision A's unresolved labels: "Van Doorne P811" -> replaced by van der Meulen Table A.1 p.224 and Bonsen p.91 (no separate held P811 document); "LuK chain" -> the data Rev A used are the Toyota CRDL/JTEKT chain (Nakazawa 2023, L03-010); LuK is described only qualitatively (Bonsen p.5-6, van der Meulen p.3); "GCI" (500 N m) -> Aladagli 2016 p.90. No \nosrc needed for these.

## Reasoning supplied without a printed source (\nosrc)

1. cvbgeom, conflict on 9 deg: a 9 deg belt flank needs a 9 deg sheave (argued from Bosch's flank-angle matching, L03-007 p.6, and the shift-speed arithmetic).
2. cvbgeom, after Table: WFC280's two minima are probably not reached at one belt length.
3. cvbclamp: the V-groove capstan illustration (amplification 5.24, exp factors 4.40/1.33) is derivation, not a cited page.
4. cvbclamp WE: the dry clutch comparison (mu 0.30, 90 mm, 2 faces) is an illustrative clutch.
5. cvbshift: the production rule that a car CVT must return to Low before stopping.
6. cvbchain conflict: direction of the chain-vs-belt efficiency claim.
7. cvbbench: reading Toyota's "+15 %" as the gear adding to the belt range (belt about 6.5).
Also book reasoning without \nosrc but stated as such: the interpretation of the van der Meulen 1.3/0.3 (now settled from eq 6.13, so it is sourced).

## Revision A errors found (erratum boxes and in-text corrections)

- 11 deg "in every production variator" (Toyota 9 deg). - "5.4-5.55 quoted band" not on any held page. - "350-400 elements not stated in primary sources" (Van Doorne prints ~400). - E = 200 GPa assumed (Eb 173 GPa is printed). - Table 11.1: chain "link length 156 mm" is the centre distance; "500 N m" is GCI's SUV chain, not this chain; chain not LuK. - Traction peak at 1-2 % for all ratios (Low peaks near 3 % at ~0.09). - "Gross sliding destroys the belt almost immediately" (Van Doorne F/v failure line, 13 % / 386 % allowed). - P811 efficiencies "0.85-0.88 at both ends" (measured peaks 0.93-0.94; Fig 4.1). - "3.5 kW variator loss on CK2" is the whole transmission. - S_f table 0.60-0.65 and factor 2.5 (Fig 5.1 reads ~0.62-0.68, loss ~x2). - 69/82/87 % placed "on the chain variator" (pushbelt CVT). - van der Meulen table labels swapped/merged. - NEDC split 40/36 % unsourced (Bosch prints 42/29 % by component). - "0.93-0.97 at high ratio" (van der Meulen) not found. - alpha_abs 1.3/0.3 left as inference (settled by eq 6.13). - "Every one of these models carries r_dot ~ omega_p" (Shafai does not). - Aladagli "+-0.1 to +-0.5/s saturation" misread (it is Vroemen's underestimated shift-speed range). - Sheave bending: 30 kN swing at High outside measured 1-6 kN. - Chain excitation "6 pins at 210 rpm = 21 Hz" (210 rpm is the tribometer). - Chain loss model: ratio axis read as slip per event; types as entry/exit; t as pin thickness; invented mechanism. - JSME "operating point conflict" is two tests. - Tribology: CrC-NiCr 0.098 at 8 h not 30 h; WC-C 0.088 is a start value; "coatings lose five times faster"; FMs "tuned upward" (they serve the clutch); 0.182/0.105 paper is the belt paper (L03-113), not chain. - "One point of mu is 11 %": 10 % off (Bosch), 11 % on. - Second survey erratum (16.4/9.6 %) cannot be attributed; Ruan's own text is correct. - Bonsen eq 5.3 erratum and Aladagli 1e-3 erratum kept (verified on the pages).

## Spec items (route to BACKLOG)

| Sheet | Step | Defect | Evidence |
| --- | --- | --- | --- |
| S16 | 1 (S16.1) | i_var = r_s/r_p called the speed ratio; geometric and speed ratio not separated; slip needs both | L03-097 eqs 2.5-2.6, 3.3 |
| S16 | 9 | "Toyota's 9 deg belt is a different belt, not a different pulley" unsourced and contradicted by flank-angle matching | B7-S01; L03-007 p.6 |
| S16 | 2 | "usually the secondary at low ratio?" open question; required force is one number, check is min(F_p, F_s) | L03-097 pp.50-51; L03-109 Table 2.4 |
| S16 | 2 / §6 | only a relative S_clamp; needs absolute form with 30-50 N m minimum safety torque; slip-control default 1.08 and 1.05-1.15 unsourced | L03-097 p.81; L03-109 pp.11, 141-145, 184; L03-104 p.17; L03-007 p.5 |
| S16 | 5 | peak "at 1-2 %" ratio-independent; "damage" beyond peak; needs peak vs ratio and an adhesive-wear F/v failure-line calibration; CAL_S16_mu_eff 0.09 above measured Low peak | L03-097 Fig 3.1; L03-119 pp.13-14 |
| S16 | 6 | efficiency model not the validated factorisation; benchmark (c) relies on unretrieved Argonne data | L03-097 eq 4.4 p.70; L03-006 eq 1; B7-S09 |
| S18 | 5 | takes variator as an input map only; pump power at S16's clamping pressure should be linked so over-clamping shows in both | L03-007 Fig 4 |
| S16 | 3 | no shift-rate model (Ide/CMM), no omega_p dependence; add sigma_Ide map (Aladagli Table 2.1 default) and Delta(F_s) | L03-109 eqs 2.85-2.89; L03-096 Table 2.1 |
| S16 | 1/8 | no sheave/shaft deflection term; add dr_g/dF_s by ratio | L03-109 eq 2.84 |
| S16 | 4/8 outputs | "element/pin passing frequencies" and chain link tension have no formula; add f1st = 2 pi r N/(60 p), polygon eq (3) with 0.07 % criterion; chain gamma convention | L03-011 eq 1; L03-007 eq 3 |
| S16 | §7(b) | "20-60 bar" and "typical cylinder area" unsourced; result depends on assumed r_p,min and area; add CAL mark for r_p,min | worked example: 64.6 bar on WFC280 As; L03-097 p.91 (1-50 bar rig) |
| S20 | 5/7 | no CVTF friction record; CAL_S20_gamma_lim is EHL traction (toroidal), not belt boundary friction; add JASO M358 metal friction (fresh and aged), JASO M349 LVFA, base stock; rule that CAL_S16_mu_eff is belt-level TCF | L03-053, L03-112, L03-113, L03-006 p.27 |

## Library defects

- L03-094 (Kraemer, saddle grinding) and L03-095 (van den Meiracker) are manifest rows with status "timeout": not on disk. Rev A's saddle arc height conflict cannot be checked.
- L03-010 (Nakazawa 2023): font maps "=" to "1" in extracted text (p.10: "1100 Nm", "11000 rpm").
- L03-104 (de Metsenaere 2004): scanned/OCR text, pdftoppm reports xref errors; p.17 readable on the rendered page (82.71 %).
- No other title mismatches found among the 28 L03 files opened.

## Not verified / open

- K120 radii, torque, cylinder areas, sheave angle: not public (pack B7). The 9 deg sheave is the book's inference.
- CVT8 belt, minimum radius, cylinder areas: not public; worked example assumes r_p,min 30.3 mm and the WFC280 area.
- Values read from plots (Bonsen Fig 3.1, 4.1, 4.4, 5.1; Nakazawa Figs 6-7, 9-11; van der Meulen Fig 2.20 force ranges) are read at screen resolution, about +-0.005 in mu/eta and +-0.2 N m.
- Stuffer 2007 (0.8 %) and Sladek 2001 (70 %/50 %) are secondary citations through Behrendt; originals not held.
- Ruan's misquoting survey (Rev A erratum 2) not identified in the library.
- Pitch randomisation: no held scheme or dB figure; Tsutsumi 2017 and Neumann 2006 (cited in L03-010) not held.
- Scratch images left in `T/_to_delete/ch18_writer_tmp/` (deletion not permitted in the connected folder); safe to delete.
