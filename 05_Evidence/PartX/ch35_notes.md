# ch35 Weight, cost and the benchmark band: evidence notes (lane B, 2026-11-07, round 10 stage 3)

Sources read, and only these:
- S26 SPEC v0.2 (all). No module: S26.1 by hand, rows X-35.01–23 in 01_Book/RevB/tools/partX_checks/ch35_bookrows.py.
- Pack data.json value rows with their source rows and notes: B1 (B1-S01: six input ratings 430–650 lb ft = 583–880 N m; 66.3 kg wet, flywheel/clutch not included; pack-derived 8.79–13.27), B3 (B3-S01 = FEV for ICCT 2013, L12-026: 516 lb ft, 196 lb with ATF, Table E-12 incremental direct cost 52 EUR with subsystem split, Table 14/E-14 totals 73/67/58/54 EUR for 2012/2016/2020/2025; B3-S03 ZF page: 87 kg incl. oil, 220–1000 N m family), B4 (B4-S09/S10: 650 lb ft = 881.3 N m; 107.586 kg from the Supermatic 10L90 kit instructions), B5 (B5-S10 450 N m; B5-S17 trade press 115 kg fully wet, 440 N m, Low), B7 (B7-S05: JF016E 250 N m, 94.0 kg wet), B9 (B9-S01 416 N m Low; B9-S10 91 kg), B13 (B13-S01/S02: 610/935 N m, 58/63 kg Mg; pack-derived 10.52/14.84).
- L12-019 (Crecelius 2021, AAM DOE project) slide 11, table read from the rendered slide image: I-PACE 2-in-1 147 kW, 3146 N m (axle), 93.4 kg, 30.8 L, motor-inverter 17.1 L, 8.6 kW/L; AAM Gen 5 3-in-1 155, 3150, 72, 23.3, 11.8, 13.1; DOE target 3-in-1 180, 3269, 63, 21.6, 10.1, 17.8, $6.50/kW; Tesla Model 3 3-in-1 211, 3669, 91, 37.8, 18.8, 11.2. The text layer carries only the bullets (17.8 kW/L, $6.50/kW).
- Collection 12 reading guide (IDs of the teardown reports).

Not read: L12-001 (EPA/FEV 8HP45 teardown, S26's primary benchmark), L12-005, L12-007.

Lane B reasoning (also in CHANGES_PartX.md): the drive unit's motor-basis density (416/91) as the like-for-like illustration, using a Low trade-press torque; the DOE target unit cost 180 kW x $6.50/kW.

## Round 12 (lane B, 2026-11-08)

- S26 v0.1.0: `python -m unittest tests.test_s26 -k ook` 7 tests OK (Book rows X-35.01–13, 18–20, 23 on module and workbook).
- L12-001 (EPA-420-R-13-007, FEV, revised final report April 12, 2013) read now (pdftotext -layout): case 1005 "8-Speed AT ... + $74.81" (summary table); Table 1-1 (spans pp. 1-6 to 1-7) item 5 "Annual Capacity Planning Volume 450,000 Units", item 6/7 supplier and OEM location North America (USA or Canada), item 8 "2009/2010 Production Year Rates" (items 4–9 on p. 1-7); text after the p. 2-12 footer (so p. 2-13): "An internal clutch subsystem cost save of $12.56 ... gear train subsystem increased in cost by $74.40 resulting in a net incremental direct manufacturing cost of $+74.81", "an additional cost differential of $12.97" (electronic hardware and controls); Table 2-2 p. 2-14 subsystem roll-up net $74.81. It is the 8HP70 vs 6HP28 case, not an 8HP45 teardown.
- results/S26.json run B3: identity 436.41 / 361.60 / 74.81 USD to the cent; default class 432.36 / 361.32 / 71.04 (−0.9 / −0.1 / −5.0 %); unit mass NOT_RUN. B7 CVT NOT_RUN. Pack-derived densities all PASS. S26 CHANGES: step 5 one dated row (B5 7DT45, 2008, Low), no line; only S22 exports a mass.
- L12-005 pp. 7-26 to 7-28 read (pdftotext): "SG&A, like all mark-up rates, is an applied percentage to the Total Manufacturing Cost", profit 4-8 % of it, end-item scrap allowances; Table 7-2 "Standard Mark-up Rates Applied to Tier 1 and Tier 2/3 Suppliers" on p. 7-28. Appendix G.1-04 (MAQS rates) taken from S26 CHANGES and schema.json, not re-read.
