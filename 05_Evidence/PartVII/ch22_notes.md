# Chapter 22 notes — The EV reducer and the e-axle (lane B writer, 2026-11-02)

Files (written to the cloud hold folder because the device went offline; lane B copies them to T):
- `01_Book/RevB/chapters/ch22_the-ev-reducer-and-e-axle.tex` (label ch:evreducer, sections sec:evr*)
- `01_Book/RevB/tools/partVII_checks/ch22_bookrows.py` (rows VII-22.01 to VII-22.138, 138 rows, unique; imports cleanly with `python3 -I`)
- `05_Evidence/PartVII/ch22_notes.md` (this file)

Test build: scratch wrapper (book class, revb.sty, citations stub with the five existing labels used, new labels by `\defsrc`), pdflatex twice: 14 pages, no errors, no overfull boxes, no `ID?`. Unresolved refs only to ch:twospeed, ch:dht, ch:evbearnvh, ch:planetary, ch:gearrating (expected). revb.sty for that build was retyped from the device copy read earlier this session, because the device was offline; rebuild once on the device copy.

Counts (from the test build's .pnd/.cal and the source): `\pend` 42 (S17 39, S01 1, S26 2; one is `\pend{S26}{}` in the note under Table 22.4 standing for four table values, rows VII-22.100/104/108/112), `\calib` 13 (12 named marks; one requested, `\calib{S17}{}` for the park ratcheting speed), `\rc` 90, `\nosrc` 9.

## Sources read (ID, pages) and what each supports

| ID | Pages read | Supports |
| --- | --- | --- |
| L12-019 Crecelius 2021 (AAM AMR deck) | slides 9–11, 23 (slide 11 table read from a 400 dpi render) | Model 3 EDU 211 kW, 3669 Nm axle, 91 kg, 37.8 L, 18.8 L motor-inverter, 11.2 kW/L; I-PACE, Gen 5, DOE target columns; $6.50/kW target; donor spec: 5400 lb GVWR, >30 % grade incl. park, 22.93, 30 000 rpm, 785 rev/mi, 0.326 m, 160.9 km/h, design A/B torques |
| L10-006 Ayers 2013 (ORNL/TM-2013/482) | pp.4–11, 19–20 (Table 1 by OCR) | LEAF 7.93, 10 400 rpm, 6207 bearing 11 000 rpm; Camry planet 17 900 rpm vs 17 000 rpm needle; "10 % speed increase" quote; Table 1 "Tesla 15000 rpm, 8.275" |
| L04-051 Robinette 2023 | pp.1171–1174, 1177–1178, 1189 | sizing case (1628 kg, 0.3234 m, 200 km/h, 12 %, 206 kW, 375 Nm, 5250/13 500 rpm, 8.0); layout ratio ranges; EM speeds 20 000 rpm common; best ETDU ~20 kW/L, 8 kW/kg; Tesla rear PMSRM / front IM |
| L09-026 Marano 2021 (Gear Technology) | pp.58–61 (Table 3, Table 5, 3 % rule) | two-stage e-axle 23/53, 23/89, mn 2.5/2.6, β 30/15, εβ 1.46/1.20; orders 23, 9.98; 6-pole 36-slot motor orders; 3 % separation rule |
| L10-024 Ueberbacher 2026 | pp.5–7, 12–13 | planetary 29/46/−121 + 29/90, 5.17, 3.1, 16.03 printed; mn 1.3/2.23, β 19.5/23.5, αn 17.5; 16 000 rpm; TE < 0.4 µm; spectrum 17 points, 31 % recuperation |
| L10-015 Amine 2026 | p.19 (also pp.2, 12 scanned) | parallel-axis vs planetary design implications |
| L10-026 Senatore 2026 | p.3 | "Tesla's gear drive … i = 9.73" (conflict box) |
| L10-054 Narita 2026 | pp.2–9 (Table 4 re-read by OCR of the page render) | production oil-cooled e-axle 150 kW/300 Nm/15 000 rpm, 3-shaft; oil spray cooling; 32 m/s counter gear vs FZG 16.6 m/s; WLTC 92.22/92.78/92.94 %; 85/91/98 s; 60 % lower traction; 12.2 mm²/s fluid ≥1 % HEV; Table 4 conductivity printed 109–146 "W/m·K" |
| L10-031 Montonen 2019 | pp.69111–69113 (Table 5, 6 by OCR) | pump and cooling unit cost 2.5 points; gear oil 169 mm²/s at 40 °C; copper losses dominate |
| L10-008 DOE Electrification 2018 | p.102 (pdf 128), Table I.11.2 | EC-140 0.16 W/(m K) (comparison for the Narita erratum) |
| L10-073 DOE Electrification 2022 | pp.253–255 (pdf 289–291), Table I.2.7.1 | AAM lamination cycle efficiencies on Model 3 donor, 22.93:1 (M15 94.70, Hyperco 95.65, M800-50A 90.68 avg) |
| L10-009 Ozpineci 2015 (ORNL FY2015 APR) | pp.19–20, 23 | EV drive-system map 70 % at 500 rpm to 96 % at 6400–8600 rpm, 80–100 Nm; UDDS/HWFET point locations |
| L10-001 Burress 2011 | pp.62, 63, 67 | 2010 Prius motor 96 %, inverter >99 %, combined 95 % |
| L04-058 Rosenberger 2025 | pp.11–12 | Taycan power-unit map 39 % (465 rpm, 5 Nm) to 97 % (9375 rpm, 240 Nm), first gear |
| L04-012 Břoušek and Zvolský 2018 (label MATEC BulTrans 2018) | pp.1–4 | EV gearbox 5.857; >99 % at 40–86 Nm; 85.6–95.4 % near 20 Nm; oil fill 1.2/3.4 points |
| L02-038 Hengst 2022 | pp.394–398, Tables 1–3 | SST 11.12, 1750 kg; η_tm 95.64/92.08; η_EM 86.71/81.00; C3 TST 95.39 / 89.76 |
| L10-080 Swami Narayan 2020 | pp.1, 3, 11 | FMVSS 114: 10 % gradient, ≤150 mm roll-back; park gear position and teeth set roll-back; engagement-speed limits |
| L10-082 Ongaro 2019 | pp.14, 21 | release load highest at start; 500 N disengage, 200 N engage, 12.5 mm, 700 ms, 30 % slope worst case |
| L10-061 Blomqvist 2020 | pp.11, 14, 27–31 | dog clutch Δn 0–30 rpm; ASC; disconnect torque eqs. 3.1–3.4; Table 3.3 (80, 5.6, 0.6 Nm); Table 3.4 (100/100/500 ms); 300 ms competitors; speed formula (erratum) |
| L12-070 Lutsey 2019 (ICCT) | p.5 Table 3 | UBS drive module $1200/$1080, inverter $697/$523, 150 kW |
| Pack B9 (data.json, datasheet, sources.csv) | all | ratios, EPA rows, tyres, oil system, motor model; B9-S12 and B9-S13 PDFs re-downloaded to the cloud scratchpad and checked (md5 of S13 matches the pack): 18 100 rpm, 217/176 kW (S12 Sec. V); 3 pole pairs, 54 slots, Table 7.1 p.53 (S13) |
| Tesla service manual pages (B9-S14, S15, S16, S18, S21) | web, re-read | 2100/2300/1300 mL; 2.1 L minimum refill; pump 5 Nm + 20°; inverter-to-gearbox bolts x12 12.5 Nm; tyre sizes NA only |
| InsideEVs (B9-S19), Polito ICEM 2022 (B9-S11) | web, re-read | tooth counts, 262 km/h at 18 447 rpm, "published gear ratio is incorrect"; Table I Tmax > 430 Nm, nbase > 4200 rpm, front-axle motor |

## New citation labels (add to tools/build_citations.py)

| Label | ID |
| --- | --- |
| Crecelius 2021 | L12-019 |
| Marano 2021 | L09-026 |
| Ueberbacher 2026 | L10-024 |
| Amine 2026 | L10-015 |
| Senatore 2026 | L10-026 |
| Narita 2026 | L10-054 |
| Montonen 2019 | L10-031 |
| Swami Narayan 2020 | L10-080 |
| Ongaro 2019 | L10-082 |
| Blomqvist 2020 | L10-061 |
| Ozpineci 2015 | L10-009 |
| Rosenberger 2025 | L04-058 |
| DOE Electrification 2018 | L10-008 |
| DOE Electrification 2022 | L10-073 |
| Lutsey 2019 | L12-070 |

Existing labels used: Ayers 2013 (L10-006), Burress 2011 (L10-001), Hengst 2022 (L02-038), MDPI Vehicles 2023 (L04-051), MATEC BulTrans 2018 (L04-012). Pack sources are cited in text as "pack B9, B9-Snn", as ch18/19 do for B7.

Locator note: L12-019 is a slide deck; locators are slide numbers (= PDF page). L10-009 and L10-073 locators are the report's printed page numbers. L09-026 pages are the magazine's (pp.58–70).

## Reasoning supplied with no printed source (`\nosrc`, 9)

1. §22.1 WE (traction): the car is traction-limited from rest and torque control keeps the tyres at the limit.
2. §22.2: the second stage can take the larger ratio on a coarser module because it runs slower (why both parallel designs put the small ratio first).
3. §22.3 WE (reading): harmonics carry less energy and the motor data are a model, so the coincidence is a screening flag.
4. §22.5: one free tooth pitch as the worst-case roll-back (park-gear tooth counts 14/4/2).
5. §22.5: a park gear on the intermediate shaft narrows the engagement window by the shaft ratio.
6. §22.5 (disconnect): a dragged PM motor still has iron loss, so a boost/recuperation axle gains from disconnecting.
7. §22.5 (disconnect): a clutch near the motor releases the least torque and spins the fewest parts when open.
8. §22.7: for a single-speed unit the motor choice, not the ratio, must place the efficient region on the cruise points.
9. §22.9: steps 5 and 9 (orders; unit efficiency and heat) decide single-speed units.

## Errata in published sources

1. Ueberbacher et al. 2026 (L10-024) p.6 and Table 1: overall ratio printed 16.03; the tooth counts give 16.05 (16.03 is 5.17 × 3.10). Rows VII-22.51, 52.
2. Blomqvist and Schneider 2020 (L10-061) p.28: V_max = (20 000/60)·25·1.95·3.6 ≈ 90 km/h; as printed it gives 58 500 km/h; correct form divides by the ratio, 93.6 km/h; 1.95 m is a circumference used as "D_tire". Rows VII-22.86, 87.
3. Narita et al. 2026 (L10-054) Table 4 p.7: thermal conductivity 108–146 printed in W/(m·K); must be mW/(m·K) (0.146 W/(m K) for Sample C). Rows VII-22.91, 92.
4. (Not an erratum, a conflict) Senatore and Csobán 2026 (L10-026) p.3: "Tesla … i = 9.73", unsourced, model unnamed; matches no Tesla ratio held.

## Spec items (sheet, step, defect, evidence)

1. S17 step 1, §7, §9 — Model 3 ratio still "9.0 per pack, Low until ORNL"; pack B9 v0.2 holds EPA 9.0/9.04 (High) and 9.0363 from teeth. Update text and benchmark target (9.04, RWD 2019).
2. S17 step 1 — traction as a cap `i ≤ r μ ξ m g/(T η)` (static form); B9 exceeds it by design (1.46×). S01 v0.3/v0.5.2 report traction as a flag and use the dynamic F_z,drive (S01.5a, RULINGS r5 §105(d)). Make S17 consistent.
3. S17.1 — mass state (kerb+driver / ETW / GVW) and grade target not stated for the lower bound; S01 uses GVW.
4. S17 step 1 — no check of motor power at n_m,max against road load at v_max (speed only).
5. S17 inputs — T_m,pk basis (motor vs axle) not stated; B9 has only Low 416 Nm at the motor and 3669 Nm at the axle (L12-019).
6. S17.2 — no planetary form (n_s − n_c); step 3 names planet relative speeds only in prose.
7. S17 step 4 — helix band 20–30° and εβ near integer conflict with NVH-optimised held designs (Marano stage 2 15°, εβ 1.46/1.20; Ueberbacher 19.5°); state that the band applies to the first stage.
8. S21 / CAL_S21_nvh_bands — e-drive order-separation band has no number; the only held value is Marano's 3 % (L09-026 p.61).
9. S17 step 8 — states the regulatory park requirement as "hold on 30 %" (CMVR/AIS/FMVSS 114); held reading of FMVSS 114 is 10 % with ≤150 mm roll-back (L10-080 pp.1, 11); 30 % is a programme figure (L12-019, L10-082). No CMVR/AIS park clause found in collection 13. Park grade and roll-back should be programme inputs; ratcheting band 3–5 km/h has no source → requested mark `\calib{S17}{}` (suggest CAL_S17_park_ratchet_speed).
10. S17 step 6 — no equation number for η_unit; DC-link vs AC-side basis of P_loss,mot+inv not stated; B9 cycle-energy check NOT_RUN (no Model 3 map held). Same for S18 §7 B9 check.
11. S19 — no motor/inverter heat input for oil-cooled e-axles; CAL_S19_T_oil_max has only the ATF/DCTF default though §3 lists e-fluid 110–120 °C. S17 lists S19 as a consumer but no step produces heat output.
12. S20 fluid record — no thermal conductivity field (L10-054 ties it to motor cooling and efficiency).
13. S26 — no torque basis rule for drive units (motor vs axle torque differ by 8.8 for B9); no power-density metric; no drive-unit cost benchmark; no rule for 3-in-1 mass incl. inverter. S17 output "torque density of the unit" has no basis.

## Library defects

1. No Model 3 ORNL/ANL document is held in collection 10 (checked by text search of all 98 files): the B9 primary sources (B9-S03 ANL D3, B9-S04 ORNL AMR EDT087 2019–2022) are listed as C10-015 in TO_SOURCE_2026-11-02 and still missing. The brief's "ORNL/ANL evaluations in collection 10" for B9 does not exist; worked example built on EPA, AAM (L12-019) and the Polito sources.
2. OSTI 2499794 (DOE Electrification 2021 APR, B9-S10, Table I.2.5.1 p.231) is not in the library; the same AAM table is held as L12-019 slide 11 (values identical), which the chapter cites.
3. L10-089 and L10-090 (park-lock patents, Toyota and EAAM) have no text layer (pdftotext gives 25 and 12 bytes): image-only scans; not used.
4. L10-006 (Ayers 2013): Table 1/2 and Fig. 10 (LEAF tooth counts) are images; Table 1 read by OCR. LEAF tooth counts not legible at 300 dpi.
5. B9-S13 (Acquaviva thesis) and B9-S12 (Binder WEMDCD) are pack sources, not library rows; consider adding them to collection 10 (re-downloaded in this session: S13 md5 edf9a7ff… matches the pack; S12 md5 8b164e6d… differs from the pack's 648adae8… — repository re-render, size 969 249 vs 969 243 bytes; text checked).

## Not verified (because the device went offline mid-task) or not verifiable

- Not re-checked on the page after the device dropped: none of the numbers already in the chapter were taken after the disconnect; all page readings above were done before it. Not read at all: L10-007, L10-072 (FY2016/FY2015 APRs; text extraction failed earlier), and the page-number mapping for L10-008 p.102 / L10-073 p.255 / L10-009 pp.19–23 (printed numbers read from the footers, OK).
- The Model 3 rear unit's top speed, motor base speed, gear module, helix, centre distances, bearings, gearbox-only mass and efficiency map: not public in held sources.
- 416 Nm (Low) and 3669 Nm (AAM, variant unstated) cannot be reconciled with a primary Tesla figure.
- Tooth counts 31/81/24/83 rest on a video summary (Low); the unit (3DU rear) is assumed from the ratio.
- Motor pole/slot data are a university model of "the Model 3 motor" (the ICEM paper calls its model the front-axle motor; the rear is a PMSRM per L04-051): the order screen in §22.3 is a screening flag only.
- The automobilemag.com article (B9-S01) could not be re-fetched (INVALID_URL); 307 lb-ft taken from the pack.
- EPA road-load coefficients extrapolated to 245 km/h (coast-down fitted at lower speeds).
- Inadvertent write: a page crop `w22_L12-019_p11.png` was written into T/_tmp_e6 and then moved to T/_to_delete/ (deletion not permitted). Lane B may delete it.

## Round 12, release pass (2026-11-08)

- The two \pend{S26} markers (Table tab:evrmass note; sec:evrmass 4.57 N m/kg) switched to the F1 form, printed value kept with grey \rc on rows VII-22.100, .104, .108, .112, .116 (sheet S26, S26.1): 40.3187, 33.6831, 43.75, 51.8889, 4.57143; printed 40.3, 33.7, 43.8, 51.9, 4.57 agree at the digits shown. S26 v0.1.0 computes the Model 3 motor-basis value as 4.571 (X-35.13, review 2026-11-08_synthesis.md item 3 and lane B's supplied reasoning 4).
- Not fixed (Part VII deferred): the conflict box 'S26 has no drive-unit basis' describes the S26 SPEC before the build; S26 v0.1.0 groups by class, torque basis and mass basis (BACKLOG 301(e)). Listed in the v1.0 release notes.
