# S27 technology roadmap tracker: changes and open items

## 0.1.0 patch (2026-11-08, lane A-lite, BACKLOG 319)

No method or value change; three row texts corrected. TRD-006 now cites the Model 3 ratio 9.04 held in pack B9 (EPA test-car axle-ratio field, High) instead of calling the trade-press 9:1 the only held ratio; TRD-001 reads '6-speed transmissions' as L12-012 p. 76 does; OQ-001 no longer says the DHT needs 'the least' installed machine power (L04-050 p. 114: the P2 hybrid ties in C and D, lower in E). Outputs regenerated; 44 tests pass.

## 0.1.0 patch (2026-11-08, lane A-lite, BACKLOG 309)

No method or value change. (a) Ten matrix rows for six designations the S01-S26 specs cite and the first build missed: JASO M349 (S12), MIL-HDBK-338B (S25, held L11-003), MIL-STD-1629A (S25, held L11-026), AIAG-VDA FMEA handbook (S25, cited C11-002, not held), API GL-4 (S04, S18, S19, S20) and API GL-5 (S08, S20). Standards register 83 -> 93 rows, 137 rows in all. JASO M349 and API GL-4/GL-5 have no held text: edition_unstated, confidence Low, and a C-row for them is requested from lane C (BACKLOG 315); no details invented. (b) The completeness scan is now a broad token grep (upper-case family, separator, digit; plus hyphenated acronyms such as AIAG-VDA) in which every family must be in the matrix unless named in `NON_STANDARD_FAMILIES` with a reason, so a new family fails; `ALIASES` maps GL-4/GL-5 to the API names. `tests/test_s27.py` carries its own pattern and its own exclusion list and reads `standards_matrix.csv`, so it does not rely on the module (44 tests). (c) `check_schema()` reports any schema keyword outside `HANDLED_KEYWORDS` and `ANNOTATION_KEYWORDS` (`validate()` therefore reports it); a test checks the shipped schema.json uses only handled keywords.

## 0.1.0 (2026-11-08, lane A-lite, round 12 stage 3) against SPEC v0.1

First build. A register sheet: accepted on its JSON/CSV outputs and schema validation (SPEC_CONVENTIONS 'Built means'); no workbook, no calibration marks (SPEC §6), no benchmark case (SPEC §7), so no `record_benchmark` call and no `schema_calibrations.py` run.

Files: `s27_roadmap.py` (`load_register`, `validate`, `targets_in_force`, `standards_matrix`, `diff`, `render_md`, plus `spec_designations`, `missing_from_matrix`, `build_targets_json`, `write_outputs`), `diff_roadmap.py`, `schema.json`, `roadmap.json` (the register, source of truth), `roadmap.md`, `targets_in_force.json`, `standards_matrix.csv` (the last three are generated: `python s27_roadmap.py` regenerates, validates and checks matrix completeness), `tests/test_s27.py` (40 tests).

Register size: 127 rows = 10 trends, 14 regulation, 9 target periods (India 2, EU 4, US 2, China 1), 3 patents, 8 open questions, 83 standards (sheet x standard pairs for 54 designations from S01-S26 plus the S27 §5 step 2 list). 16 declared gaps (`gaps` table in roadmap.json). Targets table covers India, EU, US, China, 2024-2035.

### Method choices (none changes the SPEC; each is a reading)

1. **Rows from sources, not the SPEC examples** (BACKLOG 265, ruled 'as built' in fable-3). The first SPEC example ('speed counts plateaued 8-10 AT, 7-8 DCT') is replaced by TRD-001..004 from EPA Trends 2025 (L12-012), ICCT 2016 (L12-030) and packs B5/B6; no 'plateau' claim; the DCT market share is GAP-01. The India example ('manual share still dominant ... SIAM data held') is not borne out by the held L13 files: L13-027 (SIAM annual report) holds no transmission table, C13-013 (SIAM statistical profile) is cited-not-held. TRD-010 states only what is held (CAFE 2027 draft Table 1.3 row 4, 6-speed-or-higher credit; ICCT on AMT/CVT) and declares the share GAP-04. BACKLOG 293, 294.
2. **Confidence**: High = primary text read (regulation, EPA report); Medium = secondary summary (ICCT on Regulation 2023/851), pack datasheets, simulation study; Low = trade press (the one held figure, B9-S01 9:1 for the Model 3, is left out of the register; TRD-006 cites pack B9) or a builder's reading (TRD-008 link of 800 V/SiC to the gearbox).
3. **Regulation rows are never overwritten**: each carries `history` (date, status, source). The CAFE 2027 draft (16 Jul 2026, L13-020) stays 'draft' with the October 2026 final announcement (C13-003, not held) added to its history; the Table 1.1 coefficients are the draft's. Regulation (EU) 2019/631 is 'amended' with its 2030 car target (-37.5 %) kept beside 2023/851 (-55 % in 2030, -100 % in 2035, from ICCT's May 2023 summary L12-053; the regulation text is cited-not-held).
4. **targets_in_force(market, year)**: picks the row with the latest `effective_from <= year` and `effective_to` open or `>= year`. Calendar year; for India the fiscal year that starts in that year (2027 = FY2027-28), the way Table 1.1 labels it. Each of the five fields (cycle, fuel/CO2 metric, gradeability rule, noise rule, EV test standards) carries its own sources and status, or `value: null` with a GAP id. A year no row covers returns `in_force: false` with GAP-16 (India after FY2031-32, US after MY2032) rather than a carried-forward value. India rows add `fuel_co2_coefficients` (a, b, c) for the FY. How S01/S02 read it: they import `targets_in_force` or read `targets_in_force.json[market][str(year)]`; a field whose `status` is `draft` is not a final value.
5. **Standards matrix**: one row per (sheet, standard) from a grep of the S01-S26 SPEC text (designations normalised: edition years stripped, `-type` and trailing punctuation removed; `NOT_STANDARDS` drops steel grades SAE 4320/8620/9310 and paper numbers SAE 2019-01-1303, SAE 810102), plus the S27 §5 step 2 list. Edition implemented: the sheet's own SPEC where it states one, else the §5 step 2 edition, else blank with status `edition_unstated`. S04's ISO 6336-1 carries '2019 (default) / 2006 (iso_edition switch)' from S04's §3 (the grep alone shows only 2006). `edition_current` is blank and status `catalogue_not_checked`: the ISO/DIN/AGMA/SAE catalogues are not reachable from the agents, so no current edition is guessed. The completeness test greps the SPEC files and fails if a designation is missing.
6. **Patents**: classes and assignees are the SPEC's; the four query strings are constructed from them and have not been run (`last_checked` is null). PAT-002 (US 9,688,132 B2, B8-S07) and PAT-003 (L12-057, read by keyword only, pdf pp. 71 and 73) are the only held filings/analyses.
7. **Open questions**: the three resolved items of §5 step 5 cite their DECISION_LOG rows of 2026-10-31 (India scope, standalone guides, benchmark label corrections); open: OQ-001 multi-speed DHT benchmark (BACKLOG 265(b)), OQ-005 edition currency, OQ-006 India transmission mix, OQ-007 US programme status, OQ-008 calibration marks of S25/S26. Review dates of open items are 2027-11-08, a year on (SPEC §1 'revisit each year').
8. **validate()** is a built-in checker for the JSON-Schema subset in `schema.json` (no `jsonschema` package in this environment), plus: unique ids, dates, source ids that exist (L ids in the manifests, C ids in `cited_not_held.csv`, B ids as packs or pack sources), every GAP referenced is defined in `gaps` and vice versa, regulation rows keep history; it also validates `targets_in_force.json` and the CSV header when present.

### What ch36 (Part X) can take now

Book Part X ch36 prints no S27 numbers under `\pend{S27}` (the pending markers in the chapter are in its S25/S26 text; S27 is described in `\S` sec:synregister without values). The register supplies, for the round-12 text, with the row ids to cite:

| ch36 statement | Row | Source |
| --- | --- | --- |
| MY2024 US pairings (ten-speed lock-up with diesels, 8/9-speed mild hybrids, hybrid CVT strong hybrids, single-speed BEVs, few two-speed EVs) | TRD-002, TRD-006 | L12-012 printed p. 78 |
| speed counts (8-speed 33 %, 6-speed 60 % in MY2013 to 8 % in MY2024, non-hybrid CVT and 9+ each > 20 %) | TRD-001 | L12-012 printed p. 76 |
| manuals < 1 % since MY2021; automatic gear count above manual since MY2012 | TRD-003 | L12-012 printed p. 79 |
| DCT: share not identifiable from EPA; ICCT 2016 'less widespread than projected' | TRD-004 (GAP-01) | L12-012 p. 78, L12-030 p. 1 |
| no multi-speed DHT in the benchmark set; DHT 190 kW vs 80 kW with a 4-speed | OQ-001, TRD-009 | BACKLOG 265(b), L04-050 |
| India example row: stated only as far as held (6-speed credit in CAFE 2027 draft); share is a gap | TRD-010, GAP-04 | L13-020 Table 1.3, L13-029 p. 9 |
| the erratum box on the S27 example rows: now resolved for the first example (rows are written from sources) | TRD-001, TRD-004 | BACKLOG 265 |

Lane B: the ch36 erratum 'example rows without sources' can be closed with TRD-001..004 and TRD-010; the sentence 'S27 is not built' in the chapter's closing paragraph and in the summary list can change to 'S27 v0.1.0 holds N rows'.

### Open items and BACKLOG rows raised

BACKLOG 293 (lane C: library gaps: EU Regulation 2023/851 text, UN GTR 15 and Regulation (EU) 2017/1151, UN R51 / Regulation (EU) 540/2014, UN R101 and R85, an India transmission-mix source, CAFE III final, later US CAFE/GHG status, China GB/T EV standards); BACKLOG 294 (spec owner: SPEC §5 step 1 India example, `edition_current` unverifiable, India fiscal-year convention, `targets_in_force` shape, 'CAFE III draft 2026' naming); BACKLOG 295 (lane B: ch36 supply).

Not done: the catalogue checks of every edition (needs the user's machine), the manual patent queries, the pass-by noise limit and the pre-2027 Indian fuel consumption standards (not held), EU/US/China gradeability, noise and EV test-standard rows (not held).
