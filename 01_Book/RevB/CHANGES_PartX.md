# Changes and open items: Part X (chapters 34–36)

New in Revision B; no Revision A text. Lane B, 2026-11-07, round 10 stage 3. Not reviewed: reviews of Parts VI–XI are deferred to v1.1 (RULINGS_2026-11-07_fable.md §219(b)), so the part is drafted, not done. Pages 413–426 of the whole book (453 pp).

## Round 12 release pass (2026-11-08, lane B): synthesis review applied (BACKLOG 318)

From `00_Charter/reviews/2026-11-08_synthesis.md` (12 pass, 5 fail). All of 318 (a)–(j) applied; ERRATA 2026-11-08 (L04-060 p. 86) is lane D's row and is cited, not duplicated. Evidence: `05_Evidence/PartX/ch36_notes.md`, round-12 release-pass section. Whole book 556 pp from a private outdir, 0 errors, 0 undefined references.

| Id | Where | Change | Evidence |
| --- | --- | --- | --- |
| R12-X-12 | ch36 conflict box, 'Downsized motor' and reconciliation (318(c)(d)) | L04-060 pp. 85–86 is the light-duty BYD e6 simulation (2380 kg, 90 kW, 450 → 225 N m, two-speed, FD 3.5, first 2.2), acceleration worse than baseline; 'Eaton's bus' and 'pay for itself in machine cost' removed. The reconciliation now says the ratio buys machine size (80 for 190 kW, L04-050) or energy at half the torque with slower acceleration (L04-060), and that no held source prices the machine | L04-060 pdf pp. 87–88 |
| R12-X-13 | ch36 worked example step 2, Reading, §36.4 last paragraph (318(e)) | P2 hybrid named beside the multi-speed DHT: equal installed machine power in C and D (80, 100 kW), lower in E (140 against 170 kW), quote from L04-050 p. 114; neither is benchmarked; 'truck or bus' → 'heavy-duty truck or bus' | ch24 tab:dhtpower; L04-050 pdf p. 15 |
| R12-X-14 | ch36 §36.3 (318(a)) | 137 rows, 93 standards pairs (S27 at 48f8f54); the BACKLOG 309 sentence replaced: the rows now include JASO M349, MIL-HDBK-338B, MIL-STD-1629A, AIAG-VDA, API GL-4/GL-5; JASO M349 and the API categories still have no held text and no edition (BACKLOG 315) | roadmap.json |
| R12-X-15 | ch36 §36.4, summary 4 and 5 (318(b)(f)(j)) | S02 v0.4.6; review file path and lane name out of §36.4 and summary 5; summary 4 restated: at equal motor −1.0 % (WLTC) to +1.8 % (HWFET) by cycle (VII-23.66, VII-23.95), with the motor allowed to shrink the ratio buys machine size, which no held source prices | s02 VERSION |
| R12-X-16 | ch36 line 12, §36.2, erratum box, line 57 (318(g)(i)) | 'or comes from S27's register' added; TRD-010 carries two statements (CAFE 2027 credit, ICCT note naming AMT and CVT, L13-029 p. 7, pdf 9), in §36.2 and the erratum box; hybrid-CVT quote p. 76 alone | L13-029 pdf p. 9 |
| R12-X-17 | ch35 §35.2 (318(h)) | 'A part the carmaker makes itself carries no supplier mark-up' now cites L12-001 p. 3-22 (glossary: OEM-made parts carry manufacturing and packaging cost; mark-ups via the indirect cost multiplier) | L12-001 pdf p. 29 |
| R12-X-18 | ch35 erratum box (318(i)) | 881 N m is 650 lb ft converted (X-35.24); the pack's figure, used in tab:bbdens, is 880. S26 tests still 37 OK (the Book test reads ch35) | B1 data.json |

## Round 12 (2026-11-08, lane B): sheet numbers in, synthesis brought to the built sheets

Per RULINGS_2026-11-07_fable-3.md §C and fable-4 §A (round-12 order), BACKLOG 295 and 303. Part X now carries no `\pend` (PartX.pnd empty).

| Id | Where | Change | Evidence |
| --- | --- | --- | --- |
| R12-X-01 | ch34 throughout | 19 `\pend{S02}` and 18 `\pend{S25}` cleared; the value and its `\rc` row stay (Part X keeps the rc-before-value order of Parts VI–IX). S02 v0.4.5: `recompute_partX.py` rerun on the live module gives X-34.01–15 unchanged (CSV identical before the new rows). S25 v0.1.0 reproduces X-34.17–34 (block_programme cases A/B: AF 229.04/2267.53, other-mode share 0.8994/0.5146; success_run_n; b_life with and without t_0 = 0.041 η) | 03_Sheets/S25_reliability-and-dvp/CHANGES.md; module run 2026-11-08 |
| R12-X-02 | ch34 conflict box | Supplied reasoning item 2 settled: L11-015 eq. [3] p. 7 writes S = exp[−(L/η − C)^β], so t_0 = C η and the scale stays η (the book's form). S25 reproduces Table V p. 22 within 0.6 % on that reading. The box now says so; 'the location does not appear in the sheet' replaced by 'printed on Targets as INFO, t_0 = 0 kept' | L11-015 p. 7 (eq. [3], text layer garbled, form confirmed by the Table V match); results/S25.json run 'L11-015' |
| R12-X-03 | ch34 §34.3, §34.4, §34.5, summary 4 | Beyer–Lauster option as S25 builds it (L11-001 pp. 7–8, checked in the PDF); S25's own DVP illustration fails G4 by design (three lines without acceptance values, a severity-9 mode without a line); §34.5 rewritten: S25 built, §7(a) examples (L11-010 p. 22 29 parts; L11-001 p. 5 L_v 1.20), §7(b) 796 h pitting inside, 258 h bending below the band (new rows X-34.39, 40; ERRATA 2026-11-08 is lane A's), proving ground not run, knee/yield not checked | results/S25.json; S25 CHANGES |
| R12-X-04 | ch35 throughout | 20 `\pend{S26}` cleared (16 row ids: X-35.01–13, 18, 19, 23; X-35.20 is produced but not printed). S26 v0.1.0 tests 'Book' pass (7 tests run here, OK) | tests/test_s26.py |
| R12-X-05 | ch35 §35.2 | US increment added from L12-001 (EPA-420-R-13-007, case 1005): +74.81 USD = gear train +74.40, internal clutches −12.56, electrical controls +12.97 (text pp. 2-12 to 2-13, Table 2-2 p. 2-14); 2009/2010 production-year rates, 450,000 units a year, North American plants (Table 1-1 items 5–8, p. 1-7). New Table tab:bbincr beside the ICCT 52 EUR; no currency conversion. L12-001 is the 8HP70/6HP28 case, not an 8HP45 teardown (S26 §7's wording; BACKLOG 301(a)). S26.2 identity to the cent; default class 71.04 USD, −5.0 % (rows X-35.26, 27) | L12-001 pdftotext; results/S26.json run B3 |
| R12-X-06 | ch35 §35.2 first paragraph | S26.2 described as built (FEV placements: burden in the machine rate, scrap/SG&A/profit/ED&T per supplier class, L12-005 pp. 7-26 to 7-28; spec terms as zero inputs; BACKLOG 301(b)); CAL_S26_rates default = L12-005 MAQS rates at 2009/2010 (was 'reports' US rates of 2010–2016') | S26 CHANGES; schema x-calibrations |
| R12-X-07 | ch35 §35.3, erratum, §35.4, summary 4 | Trend: one dated pack row (7DT45 2008, Low), no line. Erratum (BACKLOG 264) kept, with S26 reading the six B1 ratings, band 8.79–13.27. 'S26 not built' and 'this chapter has not read that report' replaced: identity PASS, unit mass NOT_RUN (no part masses), CVT NOT_RUN, only S22 exports a mass, bands per class/torque basis/mass basis with Low rows out | S26 CHANGES; results/S26.json |
| R12-X-08 | ch36 | No `\pend` existed in ch36 (fable-3 §C's 'replaces them' has nothing to replace). 'provisional' is not in the chapter title, nor anywhere in Part X or its git history: nothing to remove. S27 row ids cited per S27 CHANGES (BACKLOG 295): TRD-001 (EPA p. 76 shares, checked in L12-012: 6-speed 60 % MY2013 → 8 % MY2024, 8-speed 33 %), TRD-002, 003, 006 (pairings, manuals, EVs), TRD-004/GAP-01 (DCT), TRD-009 and OQ-001 (DHT), TRD-010/GAP-04 (India) | S27 roadmap.json |
| R12-X-09 | ch36 erratum box | Closed for the register: S27 v0.1.0 writes TRD-001–004 from sources; DCT share GAP-01. Correction to my own round-10 text: it said the India example 'points at the SIAM data held in collection 13'; S27 found it not held (L13-027 has no transmission table, C13-013 cited-not-held), so TRD-010 and GAP-04. Box kept (Appendix C row 'example rows without sources' stays valid) | S27 CHANGES method choice 1 |
| R12-X-10 | ch36 §36.3, §36.4, summary 5 | Register size (127 rows by register, 16 gaps), regulation rows never overwritten, edition_current blank (catalogues not reachable). 'S25, S26, S27 not built' lines replaced; each open question now names what the built sheet shows | S27 CHANGES |
| R12-X-11 | ch34 §34.5, ch35 §35.4, ch36 §36.3, §36.4, summary 5 | Lane D's batch 12c (commit dc36c4b, landed during this pass) passes S25, S26, S27: 'not yet reviewed' replaced by 'passed in batch 12c'; §36.3 notes the standards matrix gap it found (JASO M349, MIL-STD-1629A, AIAG-VDA; BACKLOG 309). Its item 4 confirms the L11-015 eq. [3] reading of R12-X-02 on the rendered page | 00_Charter/reviews/2026-11-08_batch12c.md |

Citations without a `\defsrc` key, printed with `\srcs` so no shared file is touched: `EPA FEV 2013, L12-001`; `Romer 2014, L11-010`; `FEV pilot study, L12-005`. Appendix D (generated from citations.tex) will not list L12-001, L11-010 or L12-005 until aliases are added to tools/build_citations.py ALIASES and citations.tex is regenerated (lane B, after the parallel Parts I–V pass).

## Charter topics to chapters

The charter's Part X entry lists "duty cycle to DVP, reliability, testing, cost and weight benchmarks; the architectures compared and what electrification does to each"; p10.tex named S02, S25, S26, S27. Three chapters, chosen for the usage budget of round 10:

| Charter topic | Chapter and sections |
| --- | --- |
| Duty cycle to DVP | ch34 From duty cycle to validation plan, §34.1–34.2 (S02 hand-over, compression, S25.3 block programme) |
| Reliability | ch34 §34.3 (S25.1 Weibull, S25.2 success run, t_0 conflict on L11-015) |
| Testing | ch34 §34.4 (DVP&R, coverage rule, FMEA form MIL-STD-1629A); no rig chapter: no held DVP&R template or gearbox DFMEA (collection 11 guide §4) |
| Cost and weight benchmarks | ch35 Weight, cost and the benchmark band (S26.1 on the packs and L12-019 slide 11; FEV/ICCT 8HP70 increment) |
| Architectures compared, electrification | ch36 The architectures compared, and what electrification does to each (the synthesis; S27; EPA Trends 2025) |

## Sheets and number conventions

- S02 is built; its module is v0.3.0 against SPEC v0.4.5 (BACKLOG 260). ch34 prints the module's own outputs on its benchmark car without `\pend` (S02 is not changed this round), each with an `\rc` id whose sheet column is S02.
- S25, S26, S27 have no module. Their numbers are the SPEC forms by hand (S25.1–S25.3, S26.1) under `\pend{S25}` / `\pend{S26}`, as Part IX did for S10/S14. S27 is a register with no computed values.
- No number in Part X comes from S10, S11, S12, S14, S15, S17, S18 or S20 except those repeated from Parts VII and IX by their row ids.
- Rows: `tools/partX_checks/ch34–36_bookrows.py` → `tools/recompute_partX.py` → `tools/PartX_recompute.csv` (64 rows). Lane C: add recompute_partX.py to 09_Tools/rerun_verified_numbers.py SOURCES.

## Supplied reasoning (for the reviewer to confirm or cut)

1. ch34 worked example: a single-level bending-equivalent block on gear 2 at T_max and at 1.3 T_max (rows X-34.17–20) to show S25 §9's exponent pitfall in numbers. The choice of one level and of gear 2 is mine.
2. ch34 conflict: L11-015's location γ = 0.041 η inserted into S25.1 as t_0 (rows X-34.30–34), and its conversion to t_0/B10 ≈ 0.19 (row X-34.35) to show that it is not the bearing 0.7–0.9 of S25 step 1. The form (t − t_0)/η is S25's. Settled in round 12 (R12-X-02): the recast CDF is eq. [3] p. 7 (not eq. [1]), S = exp[−(L/η − C)^β], so it scales by η; S25 v0.1.0 reproduces Table V p. 22 within 0.6 % on that reading.
3. ch34 key idea: 1/430 and 1/98 damage per cycle at half torque (rows X-34.37, 38).
4. ch35: the Model 3 motor-basis density (416/91 = 4.6 N m/kg) uses pack B9's Low trade-press torque; the DOE target unit cost 180 kW × $6.50/kW = $1170.
5. ch36: the framing "a ratio buys an operating point, or a machine"; the reconciliation in the conflict box (equal machine vs resized machine) of Rosenberger, Eaton, the DHT benchmark and the EPA fleet; the coverage reading of B1–B13 against the EPA categories, and the observation that no multi-speed DHT is benchmarked.
6. ch36 Table tab:synarch: the "ratio changed by" and "launch element" columns summarise Parts III–IX in my words; each row points at its part.

## Logged

BACKLOG 259 (S25 t_0 for gears from L11-015; bearing 0.7–0.9 basis; §7(b) band unsourced), 260 (S02 module v0.3.0 vs SPEC v0.4.5), 264 (S26 §5/§7 example wording vs pack B1), 265 (S27 example rows without sources; no multi-speed DHT in the benchmark set). No ERRATA rows: the four erratum boxes are against the S02 benchmark case (already lane D's S2-04), the S26 and S27 specifications (BACKLOG 264, 265) and nothing in the library.

## Sources and reading limits

Read: S02 SPEC, S25 SPEC, S26 SPEC, S27 SPEC; results/S02.json; pack data.json value rows B1, B3, B4, B5, B7, B9, B13; L11-001 p. 1; L11-015 (abstract, pp. 2–3, 17, §6); L12-019 slide 11 (image); L12-012 pp. 77–79; reading guides of collections 11 and 12. Not read: L12-001 (S26's primary benchmark, the EPA/FEV 8HP45 teardown), L11-008/009/011 bodies, MIL-HDBK-338B. Evidence: 05_Evidence/PartX/ch34–36_notes.md.

## Open

- No figures. (Round 12: S25, S26, S27 built at v0.1.0; no `\pend` left in the part. The 'Sheets and number conventions' bullets above describe round 10.)
- Three `\srcs` citations want `\defsrc` aliases (L12-001, L11-010, L12-005) so Appendix D lists them.
- ch36 relies on US fleet data only (L12-012); no India or EU split is held.
- Part X review: REVIEW_REQUEST_PartX.md, deferred to v1.1.
