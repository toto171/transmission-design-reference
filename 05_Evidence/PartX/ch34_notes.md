# ch34 From duty cycle to validation plan: evidence notes (lane B, 2026-11-07, round 10 stage 3)

Sources read, and only these:
- S02 SPEC v0.4.5 (steps 4, 9; §3 exponents; §6 marks), S02 module v0.3.0 run on its benchmark car (benchmark_cases.vehicle(300 mm), customer mix, 240 000 km): rows X-34.01–16 in 01_Book/RevB/tools/partX_checks/ch34_bookrows.py. Module lags the SPEC (BACKLOG 260).
- 04_Benchmarks/results/S02.json: Weidler car inputs with L11-009 page cites (§5.1 pp. 17–18, Tabelle 1: 1500 kg incl. driver and fuel, ca. 280 N m at 2500 rpm, ratios 4.459…0.838, axle 3.27); note on the driver counted twice (review S2-04).
- S25 SPEC v0.1 (all of it). S25 has no module: S25.1–S25.3 by hand, rows X-34.17–35.
- L11-001 (CRGRAPH, success run), pdf p. 1: R = (1 − P_A)^(1/(n L_v^b)) as printed in the chart (text layer garbled; form matches S25.2).
- L11-015 (Cameron and Krantz 2022): abstract; p. 17 "The total dataset comprised 950 data points … tests were conducted in from year 1973 to 2000 … common shape parameter of 1.3 and a minimum life coefficient of 0.041"; definition p. 2–3 "C is defined as the ratio of the location and scale parameters"; §6 trend with test date and cleanliness.
- Collection 11 reading guide §4 (AIAG-VDA, J1739, IEC 60812 cited not held C11-001–003; no open gearbox DFMEA or DVP&R template; EPA/NHTSA/ANL durability programmes not retrieved).

Not read: L11-008, L11-009 body beyond the S02 citations, L11-011 (cited by title for the Bayesian option, reading guide §2), MIL-HDBK-338B.

Lane B reasoning (also in CHANGES_PartX.md): the single-level block at T_max and 1.3 T_max on gear 2 (rows 17–20) as the illustration of S25 §9's exponent pitfall; the t_0/B10 conversion of L11-015's γ/η (row 35); inserting L11-015's location into S25.1 for B10/B1 (rows 30–34).

## Round 12 (lane B, 2026-11-08)

- S02 module now v0.4.5: `tools/recompute_partX.py` rerun on it, X-34.01–15 identical to the round-10 values.
- S25 v0.1.0 module run here: block_programme on S02's gear-2 bins, cases A (1.0 T_max) and B (1.3 T_max): AF 229.0424 / 2267.5294, other-mode damage share 0.89944 / 0.51464 (= X-34.17–20); success_run_n (0.9, 0.9) 21.854, (L_v 2, β 1.5) 7.727, (β 3) 2.732; allowed failures 38; (0.97, 0.6) 30.083, 12.217 (β 1.3), 8.639 (β 1.8), 3.760 (β 3); b_life(0.10/0.01, β 1.3, η 1, t_0 0 / 0.041) = 0.17710 / 0.02905 / 0.21810 / 0.07005; B10 at β 1.5 0.22308. All equal the X-34 rows.
- results/S25.json: §7(b) Σ gears compressed time 795.65 h at k_H (PASS in 300–1000 h), 258.21 h at k_F (FAIL, ERRATA 2026-11-08); reproduced from S02.compress_for_test summed over gears 1–6 (rows X-34.39, 40). §7(a): L11-010 p. 22 29 parts PASS; L11-001 p. 5 L_v 1.20 PASS. Run 'L11-015': Table V lives at S 0.95/0.99, 3P and 2P, deviations −0.24, −0.50, +0.32, +0.59 %.
- L11-015 p. 7 (pdftotext): "C is defined as the ratio of the location and scale parameters ... [2]. The Weibull cumulative distribution function, [eq. 1], can then be recast as ... [3]" (formula glyphs lost); S25's reading S = exp[−(L/η − C)^β] is the one Table V confirms.
- L11-001 pp. 7–8: "If previous knowledge of the components is available (Bayes method), it can be taken into account by using the Beyer/Lauster method."
- S25 DVP/DFMEA illustration (benchmark_cases.programme_case): DVP-02..04 no acceptance value (S07, S09, S19 not run for this car); FM-06 shaft fatigue S 9, no DVP line; S/O/D/AP are illustrative user ratings.
