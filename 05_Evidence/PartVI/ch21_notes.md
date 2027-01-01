# Chapter 21 (The power-split eCVT) — writer notes, lane B, 2026-11-02

Chapter: `01_Book/RevB/chapters/ch21_the-power-split-ecvt.tex` (label `ch:powersplit`, sections `sec:psp*`, equations `eq:psp*`, tables `tab:psp*`). Checks: `01_Book/RevB/tools/partVI_checks/ch21_recompute.py` (VI-21.01–.30, Revision A's printed numbers) and `ch21_bookrows.py` (VI-21.90–.155, Revision B's own numbers). Both import cleanly with `python3 -I`; `--print` lists the rows.

Test build (scratch wrapper outside mnt, pdflatex ×2): 14 pages, no LaTeX errors, no undefined control sequences, no overfull boxes, no `ID?` once the five new labels below are defined. Unresolved refs (expected, other chapters): ch:beltvariator, ch:cvtcontrol, ch:toroidal, ch:planetary, ch:wetclutch, eq:plnwillis, eq:plntorque, eq:plnroll, sec:plnsimple. Marker counts: \pend 19 (20 log lines), \calib 4, \rc 47, \nosrc 14.

## New citation labels (add to build_citations.py ALIASES)

| Label | ID | Document |
| --- | --- | --- |
| Burress 2011 | L10-001 | ORNL/TM-2010/253, Evaluation of the 2010 Toyota Prius HSD System (= pack source B8-S01) |
| Burress 2008 | L10-002 | ORNL, Evaluation of the 2007 Toyota Camry HSD System |
| Burress 2017 | L10-039 | ORNL, DOE VTO AMR 2017 EDT087 slides (= B8-S02); locator p.N = slide N |
| Ayers 2013 | L10-006 | ORNL, Traction Drive and Gearing Design Comparisons |
| Staunton 2006 | L10-005 | ORNL, Evaluation of 2004 Toyota Prius Hybrid Electric Drive System |

Revision A labels used (all in citemap.csv): Springer-OA-Review L03-092, ModeShift-2017 L04-037, JAEV-eCVT-Review L04-009, GaTech-TwoMode L01-014, MDPI-Ravigneaux-Synthesis L01-042, MDPI-CPS L03-091, MDPI-Energies-Architectures L04-027, arXiv-3PG L03-121, TUe-Wei L03-106, MDPI-Vehicles-DHT L04-050, ICCT L04-006, Bonsen L03-097, JSAE-Key-Technologies L03-007, TUe-vanDruten L03-108, TUe-CVT-Hybrid L03-098.

## Sources read (ID, pages) and what each supports

- L10-001 (pdf pp.12, 15, 46–51, 71–72, 86): layout pp.37–38; tooth counts Table 2.6 p.42 (page image checked) and text p.41 (4 planets, 5 reduction planets, 3.27, 2.636); Table 2.1 p.6 (MG2 60 kW/207 N m/13 500 rpm, generator 42 kW, 201.6 V, 200–650 V); engine 73 kW p.3; MG2 96 % p.62, inverter >99 % p.63; Table 4.1 p.77 (205 N m).
- L10-002 Table 2.6 p.42 (Camry power-split 78/23/30 — same as Prius; reduction 57/18/23); spin-loss tests pp.63–64.
- L10-006 p.7: independent count 22/18/58, 2.636; 54/55/24/77, 3.268.
- L10-005 p.10: 2004 generator up to 10 000 rpm.
- L10-039 slides 17 and 19: 2017 Prius layout, −20 % loss claim, −47 mm, 78.4 kg, reducer eliminated; MG2 generations (33/50/60/53 kW; 274/500/650/600 V; 6000/6000/13 000/17 000 rpm; stacks 3.5/3.3/2/2.4 in).
- L03-092 pp.16–18: eq. 30, ADVISOR vehicle data, Table 3 (fuel, emissions, CAE mass, natural frequency), text 2.04 %, 11.8 %, 20.6 %.
- L04-037 p.4 eqs. 1–2. L04-009 pp.1297–1299 eqs. 1–8. L01-014 pp.2, 8, 26, 40–41, 46 (tooth counts, γ matrices, MATLAB code). L01-042 p.13 (both quotations verbatim).
- L03-091 pp.3–10: eqs. 1–29, Tables 1–3, 7360 rpm, 0.9 branch efficiency, 0.88 and 1.357 statements.
- L04-027 pp.13–14, 16–18 incl. Table 5. L03-121 pdf pp.1–2, 5–6, 9–11. L03-106 p.22 (12 configurations).
- L04-050 pp.103–105, 107, 112–118, 121–124; Fig. 10 page image checked (C/D/E totals).
- L04-006 pp.24–25 Table 8 (FEV costs incl. credits).
- L03-097 pp.7–10, 55, 71–75, 81–82, 109; Figs 1.7, 4.1, 4.6, 4.7 and 5.1 page images checked; values read from plots.
- L03-007 Fig. 4 p.2. L03-108 p.62 and table p.72. L03-098 pp.573–574.
- Pack B8 datasheet/pack_report; S14 v0.3.1 header and body; S17, S18, S01, S16, S03 specs; NOTATION v0.5; ch13 (Willis, torque, rolling-power eqs.).

## Reasoning supplied without a printed source (\nosrc items)

1. §21.2: a larger ring-to-sun ratio puts the sun torque on a smaller diameter.
2. §21.3: Wang's P = (ω_e − ω_d)T_e applies to the planetary only with the road speed referred through Ω_MP.
3. §21.3 eq. (21.5): recirculating-branch efficiency form 1 − |χ|(1 − η)/η.
4. WE: the 2.36 cruise ratio as S01's cruise-ratio question.
5. WE: below Ω = 0.588 full engine power needs the battery.
6. WE / §21.4: whether MG1 permits engine-off at MG2's top speed (MG1 rating unpublished; 2004 limit used as illustration).
7. Conflict 76/78: the profile-shift split is one of many feasible sets.
8. §21.5 erratum: 0.88 identified as the point where system efficiency equals the branch's 0.90 (it is computed, row VI-21.130, but the paper does not say so).
9. §21.6: 0.534 as the natural synchronous mode-change point.
10. §21.7: machines/inverters are the expensive part; gears made on existing lines.
11. §21.7: the cost-plus-CO2 comparison as the market's reason for adding gears.
12. §21.8: MG1 assumed equal to MG2 for the 0.903 round trip.
13. §21.8 "which wins where": the whole comparison is the book's reading; no measured belt-vs-eCVT cycle comparison is held.
14. §21.9: eCVT displaced the belt for full hybrids and is acquiring fixed gears.

## Revision A errors found (errata boxes in the chapter)

1. ρ sensitivity table: the mass column is CAE gearset mass, not "required battery mass"; the paper's own "20.6 %" vs table 16.2 % (L03-092 Table 3 p.16, p.18).
2. Eq. 18 of L03-091 called a "no-recirculation criterion"; it separates flows a/n, b/m, c/i (pp.6–7). Recirculation onset by eq. 19 is τ_gl = 0.929.
3. Three-set count: 584 193 are modes of one configuration; 19 085 220 comes from two configuration assumptions, not a feasibility screen (L03-121 pdf p.6).
4. Bonsen numbers: pump ≈1.0–1.3 kW not 0.5 kW "independent of load"; total 3.5 kW not 3 kW at 200 N m (Fig. 4.7 p.74); variator best 0.97/0.93 not 95 %/85–87 % (Fig. 4.1 p.72); 0.62–0.67 at S_f 2.5 not 0.60; "production units run at 1.2 to 1.3" not on p.82; "NEDC" not on Fig. 1.7; transmission losses compared without engine losses.
5. Quotations of Ho and Hwang reworded inside quotation marks.
6. Wang eq. 8 is the gearless double-rotor machine, not the planetary.
7. Two-mode: "deliberately close in ratio … spaced" not in source; computed MPs 0.534 and 1.635.
8. DHT cost: power split emits 3.7–5.9 % more CO2 than P2, not "roughly the same"; ICCT table on p.25 not p.24.
9. 76.4 % presented without saying it is peak values of an older ADVISOR model; "gear pair at 99 %" unsourced.
10. Dropped: "tens of millions of units … quarter of a century"; "DHT currently displacing both"; sun torque per face width.
11. Locators: Revision A used PDF pages for Katariya (11, 17, 49–50 → printed 2, 8, 40–41), Wei (41 → 22), Hofman (3–4 → 573–574), Wang (eq. 3 and eqs. 7–8 on p.1297 → pp.1298, 1299).
12. DHT paper slips: Revision A's list was right in substance; corrected detail: the 170/270 kW slip is the two-set multi-mode DHT's E-segment value; the 338/350 % pair is swapped between C and D segments.

## Spec items (for BACKLOG)

1. S14 step 9 / step 7: no rule for flagging a negative P_el (recirculation through the electrical branch); step 7's |P_mesh| > P_in test does not detect it. No sheet turns P_el into a transmission efficiency; S18 has no electrical-branch loss term; S17's CAL_S17_motor_loss_map is for an EV drive unit. (Chapter conflict box in §21.5.)
2. S14 §7 B8 case: the chapter records the resolution of 30/23/78: same counts in two ORNL teardowns (L10-001, L10-002), so profile shift, x_Σ ≈ +1.13 on sun–planet if the ring mesh is standard; Camry reduction set 23/18/57 also fails closure (59 vs 57). S14 should flag and accept with profile shift permitted.
3. B8 pack: MG2 speed 13 500 rpm (L10-001) vs 13 000 rpm (L10-039 slide 19); 207 vs 205 N m already in the pack.
4. NOTATION: Ω (power-split speed ratio ω_r/ω_c), Ω_MP, χ_el, η_el, η_tr are chapter-local; S14 step 9 names only P_el. Lane C may want rows.

## Library defects

- None found in the files used. Bonsen L03-097 eq. 5.3 dimensional slip is a source erratum (boxed), not a library defect. B8 pack source B8-S06 (Camry spec sheet) is not in the library; the URL resolves and matches the pack MD5 (11fa3975…), but the chapter does not cite it.

## Not verified

- P-code designations (P410/P610/P710) — no held document states them; chapter attributes them to the charter.
- Tooth counts of P610/P710 transaxles (SAE papers not held).
- MG1 torque and speed ratings for 2010; MG1 efficiency map (not published).
- Values read from plots (Bonsen Figs 4.1, 4.7, 5.1; DHT Fig. 10 read from printed labels): plot readings ±0.02 / ±0.1 kW.
- No measured transaxle (gear-train) efficiency for any THS is held; ANL D3 page was not retrievable (pack).

## Housekeeping

- Temporary page images written during the read went to `T/_to_delete/ch21_writer_tmp/` (two were first written by mistake into 05_Evidence/PartVI/ and moved there); delete the folder.
