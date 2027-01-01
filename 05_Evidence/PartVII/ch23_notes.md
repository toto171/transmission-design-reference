# Chapter 23 (Two-speed EV transmissions) — writer notes, lane B, 2026-11-02

Chapter: `01_Book/RevB/chapters/ch23_two-speed-ev-transmissions.tex` (label `ch:twospeed`, sections `sec:tsp*`, equation `eq:tspstep`, tables `tab:tspstudies`, `tab:tsparch`, `tab:tsprob`). Checks: `01_Book/RevB/tools/partVII_checks/ch23_bookrows.py`, rows VII-23.01–VII-23.130 (146 rows, ids unique; letter suffixes a–i on .27, .28, .57-replacements .74–.76, .108, .111, .125, .126). Imports cleanly with `python3 -I`; `--print` lists the rows.

**Where these files were made.** The user's computer went offline mid-session. The three files were finished and test-built in the cloud scratchpad (`partVII_hold/`; test wrapper in `partVII_hold/ch23_build/`) and are to be copied by lane B into T. The test build used a reconstruction of `revb.sty` from the full text read on the device earlier in the session and a stand-in `citations.tex` with only the four existing labels this chapter uses (Ruan 2018 L03-090, Hengst 2022 L02-038, Piracha 2024 L02-010, Eaton/DOE final report L04-060, all confirmed present in the device's `citations.tex`/`build_citations.py`). Re-run the build on the device against the real `revb.sty` and `citations.tex`.

Test build (cloud wrapper, pdflatex ×2): 16 pages, no LaTeX errors, no undefined control sequences, no overfull boxes, no `ID?` with the labels below defined. Unresolved refs (expected, other chapters): ch:evreducer, ch:evbearnvh, ch:synchro, ch:wetclutch, ch:hydraulics, ch:planetary, sec:syncexample, sec:plnowc, sec:hydphases, sec:hydvdv. Marker counts: \pend 56 (56 log lines), \calib 11 (one empty: `\calib{S17}{}`), \rc 63, \nosrc 6.

## New citation labels (add to build_citations.py ALIASES)

| Label | ID | Document |
| --- | --- | --- |
| Rosenberger 2025 | L04-058 | Rosenberger et al., WEVJ 16 (2025) 296, Taycan two-speed and 800 V (TUM) |
| Robinette 2026 | L10-017 | Robinette et al., WEVJ 17 (2026) 427, Taycan AWD upshift simulation and teardown (MTU) |
| Huang 2020 | L01-038 | Huang, Huang, Yin, Appl. Sci. 10 (2020) 6612 (already in citations as "MDPI Appl. Sci., two-speed planetary AT") |
| Ahssan 2020 | L04-033 | Ahssan et al., Energies 13 (2020) 5073 (already as "GRO 2020") |
| Jeong 2023 | L04-046 | Jeong et al., Machines 12 (2024) 9, published Dec 2023 (already as "MDPI Machines, two-speed, 2023") |
| Meng 2021 | L04-016 | Meng et al., Actuators 10 (2021), in-wheel two-speed AMT with SOWC (already as "MDPI Actuators, in-wheel two-speed") |
| Lacock 2023 | L04-054 | Lacock et al., WEVJ 14 (2023) 342 |
| Amine 2026 | L10-015 | Amine et al., Technologies 14 (2026) 466, EV gearbox scoping review |
| Abrahamsson 2019 | L10-063 | Abrahamsson, MSc thesis, Lund 2019 (BorgWarner) |
| Kaneko 2021 | L10-075 | Kaneko, Yamada, Yamamoto, in NSK Motion & Control No. 32 (2021), pp.8–11 |
| Brauer 2025 | L10-047 | Brauer, Bohne, Falkenstein, WEVJ 17 (2026) 12, issue dated 2025 in the manifest |
| He 2012 | L06-023 | He et al., Energies 5 (2012) 3094–3109 |
| Zhao and Tang 2019 | L10-011 | Zhao, Tang, WEVJ 10 (2019) 53 |
| Miroschnitschenko 2025 | L05-023 | Miroschnitschenko et al., Actuators (2025), double-sided EM dog clutch |
| Hohn 2020 | L10-087 | US 11,892,063 (Höhn GmbH) |
| Petrov 2021 | L10-086 | US 11,898,624 (Volvo Car) |
| Zhong 2022 | L10-088 | US 11,708,898 (Huawei Digital Power) |
| Kalns 1981 | L10-059 | US 4,296,650 (Eaton), two-speed transaxle |
| Porsche 2019a | B10-S01 | Porsche newsroom, "The powertrain: Pure performance" (web page; no page numbers) |
| Porsche 2019b | B10-S04 | Porsche PI20190904e world-premiere press release |
| Porsche 2019c | B10-S02 | Porsche technical data Taycan Turbo S (PDF, md5 e4bfb00e…) |
| Porsche 2019d | B10-S03 | Porsche technical data Taycan Turbo (PDF, md5 9e78921d…) |
| Audi 2021 | B10-S06 | Audi MediaCenter e-tron GT facts and figures (web page) |

Benchmark-source labels point at pack source IDs (B10-Sxx), not library IDs; lane B to decide whether build_citations.py maps them as is.

## Sources read (ID, pages) and what each supports

- L04-058 (whole text; pages by the printed "n of 33" headers): vehicle and modes pp.4–5; shift schedule p.10 (8800/9500 rpm, 75/80 km/h, 54 km/h downshift, braking inhibit, 14000 rpm at 120 km/h and 230 km/h, power thresholds); maps p.11 (335 Nm to 8000 rpm, 97 %, 187 Nm at 14000) and p.12; Range mode pp.5, 15; 70 km/h point p.18; shift mechanism pp.18–20 (four states, teardown caveat p.19); Table 3 masses p.20; mass simulation p.20; Table 4 and ratio comparison pp.21–22; Table A1 p.29 (15.56:1, 8.16:1, 346.8 mm, 280 kW, 357 Nm).
- L10-017 (whole text; pages by "n of 32"): production two-speed EDUs Fig.1 p.2; Fig.2 p.4 (2359 kg, F0 228 N, 49/51, r 0.364/0.368 m, motors 190 kW/360 Nm and 370 kW/610 Nm at 16000 rpm, GR 8.05 and 15.56/8.16) — figure image viewed; Fig.3 p.5 stick diagram with all tooth counts — image viewed; Fig.4c p.5 tractive-effort plot — image viewed; Fig.5 p.6 parts and inertia table — image viewed; clutch data p.8 (654 N/mm, 104.8/97.2 mm, μ 0.22, 6 dual-sided plates, 6–7 mm, 180°/208°); p.12 (1600 Nm, 46.6:1); p.13 (μ_road 1.225, 1.11 g); pp.17–21 (16000 rpm per Porsche, 15.56 compliance remark, 0.16 s fastest IP, −280/−91 Nm, 675/515/87 A, 3000–5000 rpm stepper, short shift at 10700 rpm / 97 kph / 4977 Nm, VDV 0.7 in text); Table 1 p.26.
- L03-090: Table 1 p.270, Table 2 and loss assumptions p.270, Table 3 and eqs.(2)–(7) p.271, Table 4 p.272, Tables 5–6 p.273.
- L01-038: Table 2 p.5, eq.(5) p.5, Table 3 and Pareto text pp.9–10, layout pp.1–3.
- L02-038: pp.389, 393–398 (concepts, ratios 11.12 / 11.6 / 6.8, mass neglected p.394, Tables 2–3).
- L10-063: pdf p.3 summary (4 %, 51.1 km/h, BorgWarner double clutch); p.26 (ratios 12.75, 18/9); p.34 (14.5/7); Table 4.4 p.52.
- L04-033: abstract p.1; step bound 3.4 p.13; Table 7 p.16.
- L04-046: pp.2–3 (band-brake citation, GKN, "no production"); Tables 1–2 pp.6–9; Table 4 p.12; p.13 (0.43 s); Table 9 p.16.
- L04-054: pp.6, 11–14 (0.92, 1493 shifts, 78/73 %, Table 1).
- L10-015: pp.18, 43–46, 49 (screening example, Table 20 and its caveat, Taycan entry).
- L04-060: pp.9, 11–14, 38, 64, 86, 106–107, 127 (cost, efficiencies Table 2, NREL results, i8 remark, 0.5 s interrupt, 45 %/9 %, Table 49, YY shifter).
- L10-075: Kaneko pp.8–11 (step optimum near 2.5, eq.(1), feedback concept).
- L10-047: pp.1–3, 18. L06-023: pp.3098, 3104. L04-016: pp.1, 17–21. L10-011: pp.1, 12. L05-023: p.1. L02-010: p.9.
- Patents L10-059, L10-086, L10-087, L10-088: abstracts only (OCR of page 1; L10-059 pp.1, 6–7 for the spring-applied brake).
- Pack B10 (datasheet, data.json, sources.csv, pack_report). B10-S01 web page, B10-S02, B10-S03 and B10-S04 PDFs and B10-S06 web page re-fetched on the device and read (md5s of S02/S03/S04 match sources.csv).
- S17 v0.1 (whole); S01 v0.5.2, S09 v0.5.3, S10 v0.1, S12 v0.4.3, S14 v0.3.3 headers and the equations used; NOTATION rows i_1, i_2, φ_k,k+1, n_m,max, T_m,pk; RULINGS round 5/6 for S09, S12, S14; SPEC_CONVENTIONS; CHARTER §5, §7; DECISION_LOG 2026-10-31 (Taycan ratios withdrawn); ch16 as the house model.

## Reasoning supplied without a printed source (\nosrc items)

1. §23.1 conflict box: comparing Rosenberger's mass penalty (p.20) with its ratio benefit (p.22) as one net figure.
2. §23.2: the step is set by the low-gear torque band and shift quality, not by the broad energy optimum.
3. §23.3: a band brake's capacity depends on the direction of the reaction torque, which reverses between drive and regeneration.
4. §23.5: a single-motor upshift above base speed always loses 1 − 1/φ in the torque phase; the fill must come from another axle.
5. §23.6 conflict box: "almost 12,000 Nm" fits the sum of both axles, not the rear alone.
6. §23.6: the withdrawn charter ratios 15.5/8.05 resemble Robinette's first gear and front ratio; source unknown.

Also the book's own derivations (not \nosrc, flagged here for review): equal-axle-torque upshift at φ·n_base (11050 rpm); slip energy over torque + inertia phase E = ½ T Δω₀ (t_tp + t_ip) with a linear torque ramp in the torque phase; C1 torque in second = T_m · i_in with the sun unloaded.

## Errata in published sources

1. L04-046 (Jeong): Table 2 stage ratios 1.64/2.76/4.53 multiply to 20.5, not 9.98; they are r/s and 1+z₂/z₁ applied to external pairs. Tooth counts give 1.610 × 1.759 × 3.526 = 9.98 and 1.759 × 3.526 = 6.20. Table 9 (625 Nm, 199.5 rpm out; 117.64 Nm, 1995.2 rpm in) gives 53.1 %, not 94.13 %; its "second" row speed ratio is 9.99. "No production pure-EV transmission" (p.3) contradicted by the Taycan (2019).
2. L03-090 (Ruan): single-speed ratio 8 violates the paper's own bounds (≥ 9.5 grade, ≤ 5.1 speed); 88.9 km/h at 6250 rpm. The 16.4 %/9.6 % savings rest on it.
3. L10-017 (Robinette): VDV "0.7 … executed at 13,800 rpm" (p.21) vs Table 1 0.75 and 13,900 rpm; front reducer from Fig.3 teeth 8.16 vs Fig.2 8.05 (teeth read from the figure image — needs a second look).
4. L04-058 (Rosenberger): reads the full-power shift at 14000 rpm as waiting for base speed in second gear; on its own data the motor lands at 7342 rpm, below its 8000 rpm base speed. Not boxed as an erratum (interpretation), discussed in §23.5.
5. L04-058 Table 4 percentages are referred to the compromise gear for the second-gear column (3.11 % HWFET; 3.21 % if referred to the two-speed); stated in check rows .121–.123, not in the text.
6. Pack B10: derived rear motor torque ≈ 800 Nm (12000/15) should be withdrawn (see conflict box); not a published-source erratum.

## Spec items (sheet, step, defect, evidence)

1. S17 §7: B10 single-speed window "must be empty or marginal" — with held motor data it is 4.32–8.54 (7.47 at 14000 rpm). Check ratios against tooth counts (L10-017 Fig.3/5) and the step by S14.1; drop §8 "step 1.875 reproduced".
2. S17 §3: "Taycan: planetary first gear with dog/brake (per pack)" — the pack records shift elements as not public; teardowns (L04-058 pp.18–20, L10-017 pp.6–8) show a dog-lockable one-way clutch on the sun and a spring-applied rotating wet clutch C1.
3. S17 step 1: traction cap uses a static axle load and bounds i; S01 v0.5 uses S01.5a with load transfer and treats performance first gear as a flag. Use S01.5a and report the speed band where i_1 adds wheel torque above the traction limit.
4. S17 step 5: no base-speed symbol (n_m,b used chapter-locally), no performance schedule (upshift at φ·n_m,b), no hysteresis value or mark (`\calib{S17}{}` requested; Taycan measured 21 km/h vs CAL_S01_shift_hyst 6 km/h), no regeneration downshift inhibit (L04-058 p.10; L04-060 Table 49).
5. S10 v0.1: scope names EV dog engagement but step 2 assumes an engine free-wheeling with nothing synchronising; needs a motor-synchronised case (residual Δω and angular phasing as inputs, motor torque and battery power as time bounds, motor torque ramp instead of torque cut; J_free is the rotor's).
6. No sheet sizes a one-way clutch (B1 reacts 1565 Nm on the Taycan's sun at 610 Nm); S14/S12 owner to decide.
7. S12 step 9: S12.8 E = ½ T_c Δω₀ t_ip omits the torque-phase slip; with L10-017 Table 1 it is 46–58 % low, the both-phase form within 12 %. CAL_S12_t_shift default 0.4 s is an automatic's; Taycan inertia phases 0.10–0.21 s.
8. S17 step 7 / S12: the C1 capacity rests on an assumed μ 0.22 (L10-017 p.8); at S12's hot minimum 0.10 the same clamp gives 727 Nm vs 1725 Nm demand. No measured clamp in either teardown.

## Library defects

- None found in the files opened. L10-075 is an A3 two-up scan (two printed pages per PDF page); locators use printed page numbers. L10-063 has unnumbered front matter; locators "pdf p.3" for its summary. L11-077 (Lewicki two-speed) is a rotorcraft gearbox; its title in the manifest suggests EV relevance it does not have.

## What could not be verified

- **Device offline.** The device went offline after all source pages had been read and the check-script rows built. Every page locator in the chapter was taken on the device from the text layer (pdftotext, page-header mapping) or page images, before the outage. Not re-checked after drafting: the final wording of quotations against the page (the quotes used are short: "roughly 15 revolutions…", "around 8:1", "almost 12,000 Nm", "shift overboost", "neglectable", "just creates another problem, which is known as torque holes", "electronically controlled speed synchronization and electromechanical actuation", "cover the speed limit of most countries", "a shiftable planetary gear set"). Lane B: re-run the build on the device and spot-check these against the pages listed above.
- L10-017 Fig.3 tooth counts for the front unit (46, 98, 53, 150) were read from the figure image; the 8.16 vs 8.05 erratum depends on them.
- L10-017 Fig.4c traction limit "near 6800 Nm" is read from a plot; row VII-23.98 (72 km/h) is a reading, flagged as such in the text.
- Taycan transmission mass, planet count, C1 clamp force, actual friction coefficient, shift times on the vehicle: not published. The rear motor's 610 Nm/370 kW are Robinette's modelled values from public data, not Porsche's.
- B10-S01 and B10-S06 are web pages; no page numbers.
- Band-brake two-speed: Jeong's ref. [19] not held; no band-brake design data in the library.
- ZF two-speed drive, GKN eTwinster, AAM P3 and the BMW i8 unit: only second-hand mentions; no primary documents held.
- Bertucci 2024 and Ruan 2016 (cited via L10-015) are not held; their numbers are not used.

## For the memory/coordinator

Nothing new about the user.

## Round 12, release pass (2026-11-08), ERRATA 2026-11-08 (L04-060 p. 86)

- sec:tspwhy: the 45 % motor-loss / 9 % energy result moved out of the heavy-vehicle sentence. It is Subtask 6.2's light-duty BYD e6 simulation (printed pp. 85-86, pdf 87-88): 2380 kg, 90 kW, 450 -> 225 N m at equal power, two-speed, final drive 3.5, first 2.2, acceleration worse than baseline (0.5 s torque interrupt, motor inertia at the high ratio, untuned shift logic). The bus results (p. 12; Table 32 p. 85) stay with 'Heavy vehicles'. The report names cost and weight as benefits and quantifies neither.
