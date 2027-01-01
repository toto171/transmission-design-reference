# Chapter 25 notes: High-speed bearings, lubrication and NVH of electric drives

Writer, lane B, Round 7, 2026-11-02. File `01_Book/RevB/chapters/ch25_high-speed-bearings-and-nvh.tex`, label `ch:evbearnvh`, sections `sec:ebn*`. Checks `01_Book/RevB/tools/partVII_checks/ch25_bookrows.py` (47 rows, VII-25.01 to VII-25.47). No Revision A text; no figures.

Test build (scratch wrapper, revb.sty, chapter numbered 25): 15 pages, no LaTeX errors, no overfull boxes; unresolved `\ref` only to other chapters (ch:evreducer, ch:friction/sec:ehl, ch:hardware/sec:nvhorders, ch:gearrating/sec:tipreliefte, ch:planetary). The build was run in the cloud container with a copy of revb.sty transcribed from the device file (the user's computer went offline mid-session); lane B should rebuild on the device after copying from `scratchpad/partVII_hold/`.

Counts in the chapter: `\pend` 11 (S07 x2, S17 x1, S21 x8; 10 distinct values, 9352 printed twice), `\calib` 12 (9 named, 3 requested empty: S07, S20, S21), `\rc` 40 uses / 37 ids, `\nosrc` 5. Boxes: 2 worked examples, 9 conflict, 1 erratum, 1 key idea; 4 tables. Summary 15 items.

## Sources read (ID, pages) and what each supports

| ID | Label | Pages read | Supports |
| --- | --- | --- | --- |
| L10-006 | Ayers 2013 (exists) | pp.1, 3, 5, 6, 8, 10, 19, 23 | motor speeds 6000/13 500/14 000/10 400 rpm; LEAF 6207-like bearing 11 000 rpm oil; Camry bearing ~12 000 rpm vs 14 000; planet needles 17 900 vs 17 000; "10 % speed increase" quote; 3:1 planetaries; 125 %/79 % |
| L10-039 | Burress 2017 (exists) | slide 19 (pdf p.19) | Prius motor 6000 (2004), 13 000 (2010), 17 000 rpm (2017) |
| L10-084 | NSK EV bearing 2026 (exists) | pp.2, 4 | 1.8e6 conventional, 2.14e6 test; crown cage failure mode |
| L10-074 | NSK Motion and Control 34 (exists) | pp.2-7, 42-43 | electrical corrosion mechanism, ridge marks, Λ finding, coating (several tens µm, Ic = 2πfCV, 50 Vpp/100 kHz 20 h vs 3 Vpp/1 kHz), creep 60 µm at 20 000 rpm, 30 000 rpm creep test; Gen 2/3/4 dmN 1.4/1.8/2.1 million, test 0.1 Cr, 120 °C, 1 h; units >30 000 rpm |
| L10-075 | NSK Motion and Control 32 (new) | pp.1-5, 31 | EV tapered roller: low-viscosity oil; 60 vs 2 ml/min; ~7x seizure resistance; churning "almost zero"; alumina-coated ring 100 Ω at 1 MHz (IEC TS 60034-25) |
| L10-098 | NTN Technical Review 89 (new) | pp.67-70 | resin-cage EV ball bearing 160-180e4, 220e4 with optimised lubrication; creepless outer ring; ceramic-ball 6203 at 0.5 A: 19.6 h vs >200 h; low-torque TRB −66 %, ~10x time to 100 °C |
| L07-053 | NSK technical report (exists) | pp.212-213, 248-251 | Si3N4 properties (density, resistivity); cage slip Ve = Ke' Dpw n, Ke' 0.23-0.245e-4; 6210 example 7.5 m/s; Fc = KB n², KB(6207) = 25.5e-8 N |
| L07-054 | NTN catalogue (exists) | p.B-24 (pdf p.111) | 6207 limiting speeds 9800 grease / 11 000 oil |
| L05-075 | Parker 1983 (exists) | p.1 | TRB ~0.5 million DN, 36 m/s rib; 2.4 million DN with cone-rib oil; 3.5 million thrust-only |
| L10-052 | Tawfiq 2023 (new) | pp.8, 9, 17, 18 | BVR 3-10 %, 30 V, 0.1-1.4 µm films, 15 V/µm, 1.5-21 V; EDM 0.2-1.4 A; capacitive 5-10 mA, <100 rpm; hybrid bearings eliminate currents, dearer than insulated; brushes, microfibres |
| L10-028 | Puchtler 2024 (new) | pp.1, 3, 5, 6, 7, 9 | 6008 test at 4500 rpm; 2/2.5/3 V steps; 14 722 /s; 3.85 A; 0.45 A/mm² on 8.5 mm²; fluting/frosting after 250 min; stochastic conclusion |
| L10-029 | Yang 2024 (new) | pp.2, 9, 10, 15, 17 | SiC; ceramic bearings + brush; insulated bearing leaves path through reducer bearings/gears; Vb* 6.3 V, 29.6-136.1 kHz; Udc/2 → Udc/6; ~1/4 with filter; grease below ~300 rpm |
| L10-019 | Lokhande 2025 (new) | pp.9, 20, 21 | capacitive 5-200 mA; insulated bearing raises shaft voltage; conductive grease stability |
| L10-053 | Barglik 2025 (new) | pp.1, 3, 4, 5, 7 | e-fluid requirement list; no dielectric specification; ASTM D5704 163 °C 50 h; Table 1 viscosities, conductivities, changes |
| L05-036 | Garcia Tuero 2022 (new) | p.2 | patent window 10-20 000 pS/m, 2-20 cSt at 100 °C (second-hand) |
| L10-054 | Narita 2026 (new) | pp.1, 3, 5, 7, 8 | 150 kW/300 Nm/15 000 rpm oil-cooled e-axle; 32 m/s vs FZG 16.6 m/s; 11.8 mm²/s fluids; 92.22/92.78/92.94 %; 85/91/98 s; −60 % traction; −15 % friction; 10 m/s and 5 m/s statements |
| L05-015 | Lee 2023b (new) | p.2 | MERCON ULV 4.5 cSt at 100 °C |
| L10-031 | Montonen 2019 (new) | p.69115 | 1.2 kW, 0.2 m², 20 K, 300 W/(m²K) |
| L10-043 | Bennion 2015 (new) | pp.3, 7 | ATF jets 0.5-10 m/s, 50-90 °C, splatter plateau |
| L05-095 | Townsend 1985 (new) | pdf pp.2, 9, 10, 12 | >50 m/s high speed; into-mesh optimum at equal velocity; bulk of oil out of mesh; radial jet; Δp = V²/22.8; 1014 N/cm² printed; 5-10 µm filtration |
| L05-087 | Delgado 2017 (new) | p.1 | windage significant >51 m/s; shrouding effective >76 m/s, −10 % at 127 m/s |
| L10-026 | Senatore 2026 (new) | p.17 | churning 40-60 % of no-load loss at high speed |
| L10-012 | Yan 2024 (new) | p.2 | e-axle input 12 000-18 000 rpm → higher churning |
| L04-012 | MATEC BulTrans 2018 (exists) | p.4 | 820 g vs 500 g: −1.2 % mean, −3.4 % worst |
| L04-051 | MDPI Vehicles 2023 (exists) | pp.1174, 1180, 1184 | 20 000/30 000 rpm; churning eq.(10); 99 %/97 %; Taycan Table 4: 16 000 rpm, 0.368 m rear radius, 15.5/8.05 |
| L10-017 | Robinette 2026 (new) | p.17 | Taycan machines 16 000 rpm (Porsche documentation); 14 000 rpm shift in RWD test |
| L10-073 | DOE APR 2022 (new) | p.45 | 20 000 rpm research motor, 6 kHz slot passing |
| L12-019 | Crecelius 2021 (new) | slide 18 (pdf p.18) | "low-cost bearings for high-speed motor design at 30k RPM" barrier |
| L10-020 | Hwang 2026 (new) | pp.4, 13 | wave-washer preload MBD, 14 000 rpm, trends, saturation, preload values withheld |
| L10-024 | Ueberbacher 2026 (new) | pp.6-9, 11, 13, 14, 16, 18 | hybrid angular-contact rotor bearings; 16.03 ratio, 29/46/−121, 29/90; 0.4 µm TE target at 17 points; εα > 2, εβ = 3, εγ > 5, DIN 5; sidebands Table 4; order splitting at 5.6 vs 6; vibration follows power not TE |
| L09-026 | Marano 2021 (new) | pp.60, 61 | radial/tangential force; PMSM order table; 6-pole 36-slot; mesh orders 23.00, 9.98; 3 % rule; bearing orders Table 4 |
| L11-083 | Sonnad 2023 (new) | pp.1, 11, 29, 35 | 1-10 kHz; 8-pole 48-slot; 27-tooth pinion; order table 4.1; ripple 24, 48; order 32 coincidence |
| L10-065 | Bahuguna 2021 (new) | p.40 | order table 5.1: 13.3, 24, 32.8, 40, 48 |
| L12-044 | Mueller and Gorgels 2023 (new) | pp.58, 61 | masking vanishes; perfect gear high tonality; ghost orders; dressing modulation < 1 µm |
| L10-016 | Horvath 2026a (new) | pp.2, 6 | 3-8 kHz band; review of Mueller and Gorgels |
| L11-085 | Brecher 2011 (new) | pp.50-51 | ear canal 2-4 kHz; psychoacoustic measures |
| B9 pack | datasheet.md, data.json | — | 18 100 rpm (Medium); 31/81/24/83 (Low); 3 pole pairs, 54 slots (Medium, model); 2.1/2.3/1.3 L, fluids, pump, filter, exchanger (High) |
| B10 pack | datasheet.md | — | 260 km/h, ~8:1 second gear (used in VII-25.37); no bearing, fluid or noise data |

Also read and not cited: L10-070 (SKF eDrive leaflet, no numbers usable), L10-038, L10-001, L10-008, L10-009, L10-071, L12-016, L10-032, L10-014, L10-095, L05-049, L04-056, L10-033, L11-052, L11-054 (scanned, no numbers needed), L10-076.

## New citation labels (for tools/build_citations.py)

| Label | ID |
| --- | --- |
| NSK Motion and Control 32 | L10-075 |
| NTN Technical Review 89 | L10-098 |
| Tawfiq 2023 | L10-052 |
| Puchtler 2024 | L10-028 |
| Yang 2024 | L10-029 |
| Lokhande 2025 | L10-019 |
| Barglik 2025 | L10-053 |
| Garcia Tuero 2022 | L05-036 |
| Narita 2026 | L10-054 |
| Lee 2023b | L05-015 |
| Montonen 2019 | L10-031 |
| Bennion 2015 | L10-043 |
| Townsend 1985 | L05-095 |
| Delgado 2017 | L05-087 |
| Senatore 2026 | L10-026 |
| Yan 2024 | L10-012 |
| Robinette 2026 | L10-017 |
| DOE APR 2022 | L10-073 |
| Crecelius 2021 | L12-019 |
| Hwang 2026 | L10-020 |
| Ueberbacher 2026 | L10-024 |
| Marano 2021 | L09-026 |
| Sonnad 2023 | L11-083 |
| Bahuguna 2021 | L10-065 |
| Mueller and Gorgels 2023 | L12-044 |
| Horvath 2026a | L10-016 |
| Brecher 2011 | L11-085 |

Existing labels used: Ayers 2013, Burress 2017, NSK EV bearing 2026, NSK Motion and Control 34, NSK technical report, NTN catalogue, Parker 1983, MDPI Vehicles 2023, MATEC BulTrans 2018. "Narita 2026" is distinct from the existing Narita 2012/2014 (L03-113, L03-053). "Lee 2023b" and "Horvath 2026a" carry suffixes in case other writers use Lee 2023 / Horvath 2026 for other IDs (L04-055, L04-056 are also Horvath 2026); lane B may rename.

## Reasoning supplied with no printed source (`\nosrc` and unsourced readings)

1. §25.2 centrifugal load: run S07's ISO/TS 16281 step with the centrifugal ball load for motor bearings above ~1e6 mm/min.
2. §25.2 preload: S07.4 has no spring-preload case for a motor's ball pair.
3. §25.3 S07 electrical-check conflict: the screening step (Ub = BVR Ucm vs film withstand) is assembled by the book from L10-052 and L10-074; the decision is made at G3 until S07 has it.
4. §25.6 design-torque conflict: take S17's 0.3 T_pk and check both flanks at S02's most-used points.
5. §25.6 tonality: ask S21 step 7's test matrix to include a tonality assessment for e-drive pairs.
6. §25.3 key idea (current path decided for the whole shaft line) rests on L10-029 p.2 plus the book's reading of integrated e-axles (rotor and first pinion on one shaft) — no held source states the e-axle shaft-line rule directly.
7. §25.7 B9 worked example: "even harmonics are weaker than the fundamental" and the "place to look on a run-up" verdict are the book's reading; the 3 % rule is Marano's.
8. §25.1 the Taycan cross-check (VII-25.37) assumes the rear gear 2 ratio ~8 (B10, Porsche approximate) with L04-051's 0.368 m rear radius.

## Errata in published sources

| Source | Printed | Correct | Where |
| --- | --- | --- | --- |
| L10-054 Narita 2026 | thermal conductivity 109-146 "W/m·K" | mW/(m·K) (0.109-0.146 W/(m·K)) | p.7 Table 4 (chapter erratum box) |
| L10-053 Barglik 2025 | kinematic viscosity "mm/s2" | mm²/s | p.7 Table 1 (chapter erratum box) |
| L05-095 Townsend 1985 | ~1014 N/cm² at 150 m/s | eq.(9) metric gives 987, English gives 1480 psi = 1020 N/cm²; printed figure is a rounded conversion, not an error of substance | pdf p.12 (noted in text, not an erratum box) |
| L10-024 Ueberbacher 2026 | sideband orders 22.63/23.21/23.79/24.37 | 22.62/23.20/23.78/24.36 from 29/150 exactly; printed values scale the rounded 23.4 | p.9 Table 4 (noted in text; within 0.05 %) |

## Spec items (sheet, step, defect, evidence)

1. S17 §6 `CAL_S17_ndm_limit` (1.0e6 steel, 1.8e6 hybrid) and step 3 ("hybrid above ~1.5e6") contradict S07 step 8 (1.8e6 conventional, 2.1e6 EV steel-ball, from L10-084/L10-074); neither S17 figure is in a held source; no held source gives a hybrid-ball figure. Proposal: S17 defers to S07 step 8.
2. S07 step 8 refers to a hybrid/oil-jet raise as "maker data, CALIBRATE" but §6 names no mark; the module has `CAL_S07_ndm_hybrid` (s07_bearings.py line 49), the spec table does not. Book requests `\calib{S07}{}`.
3. S07 has no electrical-bearing step (bearing voltage vs film withstand, insulated/hybrid/grounded choice, reducer bearings in the current path), although S20 step 6 points to it. Evidence L10-052 p.9, L10-074 pp.3-5, L10-029 p.2.
4. S07 omits centrifugal ball load except for planets (step 9); at 18 100 rpm a 6207 ball carries 84 N (L07-053 pp.250-251).
5. S07.4 preload step covers taper/angular pairs only; no wave-spring preload of a motor's deep-groove pair (L10-020).
6. S20 §3 e-fluid band ν40 20-25, ν100 4.5-5.5 mm²/s is unsourced; held e-axle fluids are 11.8-12.0 (L10-054), commercial EV oils 32-36 (L10-053), MERCON ULV 4.5 at 100 °C (L05-015). S20 step 6 has no default or mark for conductivity; held window 10-20 000 pS/m (L05-036 p.2, patent). Book requests `\calib{S20}{}`.
7. S20 step 4 jet rule "≥ 1.5× pitch-line velocity" has no held source; L05-095 gives equal velocities (pdf pp.9, 12) and Δp = V²/22.8.
8. S20 step 4 EV-reducer fill 0.8-1.5 L excludes B9's rear 3DU (2.1 L) and 4DU (2.3 L); only the front 3DU (1.3 L) fits. Needs an e-axle (pump-fed, motor-cooling) case.
9. S19 (v0.1) has no motor/inverter node and no S17 loss-map input; for oil-cooled e-axles it omits the largest heat source in the oil. `CAL_S19_T_oil_max` e-fluid 110-120 °C has no held basis.
10. S21 has no order-separation criterion between two excitation orders (gear vs motor); its ±10 % band is order vs mode. Held: 3 % (L09-026 p.61); coupling observed at 7.1 % (L10-024 p.14). Book requests `\calib{S21}{}` (order-separation mark).
11. S05 `CAL_S05_T_design` 0.6 T_max vs S17 `CAL_S17_T_design_NVH` 0.3 T_pk for EV pairs; S05's chain does not say it takes S17's value. Held EDU optimised all 17 points, both flanks (L10-024 p.13).
12. S21 §5 step 2: no tonality metric; held evidence that a TE-perfect gear can be tonal (L12-044 p.61). Suggest the S21 step 7 test matrix carry a tonality assessment for e-drive pairs (not a sheet method change).
13. S21 inputs: "6k × pole pairs for PMSM torque ripple" is unsourced in the spec; held order tables (L09-026 p.60 Table 2; L11-083 p.29; L10-065 p.40) show ripple at 24 and 48 for an 8-pole machine (3rd and 6th harmonics of the electrical frequency = 6k·N_pp for k = 1, 2), consistent; no change needed, source could be added.

## Library defects

- L05-095 (Townsend 1985) is a poor-quality scan with a garbled text layer; page numbers printed only on some pages; cited as pdf pages. Text read by OCR at 200-400 dpi.
- L11-054 (Bihr 2015) and L10-076 text layers partly garbled (not used).
- L10-070 (SKF eDrive) is a one-page marketing sheet with no technical values.
- L10-007 and L10-072 (FY2016 / FY2015 EDT annual progress reports) have manifest rows but no file on disk at the expected path.
- L10-073 page 45 is the printed page of the DOE 2022 APR chapter (pdf p.81).

## Could not verify

- The device link dropped after the evidence pass; the final chapter, check script and notes were drafted in the cloud scratchpad and the test build was run there against a transcription of revb.sty (identical macros). If the device-side copy shows any difference, rerun the device build.
- No held source gives bearing sizes, bearing types, fluid properties or noise data for B9 or B10. The B9 order-map example rests on low-confidence tooth counts and a medium-confidence pole/slot model that may be of the front motor.
- No held measurement of bearing voltage or current in a production EV drive unit; no held hybrid-ball speed index; no held source for S17's 35/50 m/s pitch-line limits (`CAL_S17_vt_limit`, cited as a mark only).
- Ayers 2013's "about 1600 rpm" axle speed is for the Camry (p.6); 125 %/79 % are on p.23; the 3:1 planetary statement is on p.19.
- Narita 2026's Group IV vs Group II "15 %" is quoted from the abstract (p.1); the body figure was not read.
- The ORNL/ANL Model 3 evaluations named in the brief are not in the library (pack B9 records them as not retrieved); the chapter uses the earlier ORNL Prius/Camry/LEAF/i3 reports instead.
