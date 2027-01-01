# S23 Tolerance stacks and fits — build changes

## v0.2.0 · 2026-11-08 · [A] S23.3 aligned with S03.9 (SPEC v0.2.5; fable-4 §279, round 12 §289)

- `backlash_j(Δa, E_1, E_2, α_wt, α_n, β_b)`: j_n = Σ|E_sn| + 2 Δa sin α_wt cos β_b/cos α_n (normal section, no division of the allowances by cos α_n), j_bn = j_n cos α_n (the S03.9 form), j_t,w = j_bn/(cos α_wt cos β_b) (operating pitch circle, L07-014 p. 392). The v0.2.3 form j_t = 2 Δa tan α_wt + Σ|E_sn|/cos α_n and the derived j_n = j_t cos α_t cos β are withdrawn.
- `backlash_stack(a, α_wt, α_n, β_b, Δa_tol, E_sns, E_sni, ΔT_h, ΔT_g, F_r)`: the signature takes β_b instead of α_t, β. Runout is ± (F_r1 + F_r2) on j_n (minus on the minimum, plus on the maximum; fable-4 §279); the builder mark `CAL_S23_runout_backlash` ((F_r1 + F_r2) tan α_wt on the minimum only) is withdrawn. Each limit is reported as j_n, j_bn and j_t,w, cold and hot.
- Backlash tab rewritten to the same forms (26 live formulas: j_n, j_bn, j_t,w × min/max × cold/hot; β_b imported from S03). Zero-tolerance acceptance row: Σ|E_sn| = 80 µm (was 80/cos 20° = 85.13 µm).
- New checks: S23.3 helical hand value; j_t,w against the L07-014 p. 392 operating-circle form; the round 12 §289 identity at α_wt = α_t; S23 j_bn against S03's own engine (S03.9) on a helical, profile-shifted pair (z 23/51, β 25°, a 83 mm): equal to 1e-12.
- Benchmark tab: deviation and status cells are live formulas wherever the check has a closed form (relative or range), the module record supplying 'ours' (Fable-2 §236(e) pattern); a test checks them against the record.
- Tab-set test reads the first 'Workbook:' line inside §10 (was the last occurrence in the file) and ignores Imports.

Backlash outputs of the illustrative pair (z 25/55, m_n 2, β 0, a 80 mm, Δa_tol ±50 µm worst case, E_sn −40/−80 µm per gear, F_r 15 µm per gear, S19 temperatures), v0.1.0 → v0.2.0 [µm]: cold minimum j_t 37.82 → j_t,w 13.60 (−24.21: allowance term 85.13 → 80.00, runout −10.92 → −30.00), cold maximum 206.67 → 226.40 (+19.73: allowance 170.27 → 160.00, runout 0 → +30.00); hot minimum 88.23 → 64.01, hot maximum 257.07 → 276.80 (the same shifts; Δa_th 69.25 unchanged). The line-of-action values (v0.1.0 'j_n' = j_t cos α_t cos β, now j_bn): cold 35.54 → 12.78 and 194.20 → 212.74, hot 82.90 → 60.15 and 241.57 → 260.11. For this spur pair α_wt = α_n = 20°, so j_t,w = j_n and the centre-distance term (2 Δa tan 20°) does not move; on a helical pair it would. Fits, stacks, shims, f_ma and capability flags are unchanged.

Tests 37 (0 skips, 1 expected failure: the carrier shim range, ERRATA 2026-11-07); LibreOffice agreement passes; 333 live formulas.


## v0.1.0 · 2026-11-07 · [A] first build from SPEC v0.2.3

Built from SPEC.md v0.2.3 with its header change lines (v0.2 to v0.2.3), RULINGS round 5 §95 (f_ma in two forms), round 6 §128(b)(e) (CAL_S23_f_bearing 5 µm; S04 takes f_ma,rss for the rating and f_ma,wc for the static check), round 9 §194(c) (local-use line: D, T, t_i, ΔT written bare in the method text) and the Imports rule (SPEC_CONVENTIONS 'Built means').

Files: `s23_tolerances.py`, `benchmark_cases.py`, `run_benchmark.py`, `export_workbook.py`, `make_schema.py`, `schema.json`, `tests/test_s23.py`, `S23_tolerance-stacks-and-fits.xlsx`.

Workbook: the SPEC §10 tabs (Cover, Inputs, Fits, Stack_<name> instantiated as Stack_Carrier, Shims, Backlash, f_ma, Capability, ToleranceTable, Benchmark, Calibrations) plus `Imports`. Live formulas everywhere except the seeded Monte Carlo percentiles (simulation values, labelled). The LibreOffice agreement test passes cell by cell on Fits, Stack, Shims, Backlash, f_ma, Capability and ToleranceTable.

Imports: S03 `geometry()` (a, α_t, α_wt, β_b of the z 25/55, m_n 2 pair, a = 80 mm) and S19 `coupled_point()` (T_house, T_int of its illustrative base case, giving ΔT for the thermal terms), with run ids by `sheetkit.run_id`. S07 exposes no bearing-tilt engine function, so f_bearing stays CAL_S23_f_bearing; S05 and S06 are consumers, not sources, of S23 values.

Built as written, with these readings (BACKLOG row of this date holds each open point):
- ISO 286: IT grades, h, js, k, m, n, H, JS, K, M, N by formula (K, M, N, P by the ISO rule ES = −ei + Δ); j/J and p/P by short tables for 18–180 mm (CAL_S23_iso286_tables, transcribed, not checked against a held page).
- Bearing bore (0/−12 µm at 50 mm) and OD (0/−15 µm at 90 mm) tolerances: CAL_S23_bearing_tol (builder, unverified).
- S23.3 is built as written, j_t = 2 Δa tan α_wt + (|E_sn1| + |E_sn2|)/cos α_n; the division by cos α_n for a normal-section allowance looks off against DIN 3967 (BACKLOG).
- Hot centre-distance growth uses the general form (α_Al ΔT_housing − α_st ΔT_gears) a, which equals the SPEC's (α_Al − α_st) a ΔT when the two ΔT are equal (88 µm check passes).
- Runout term (F_r1 + F_r2) tan α_wt reduces the minimum backlash (CAL_S23_runout_backlash, builder: the SPEC gives no formula).
- Tooth-thickness allowances: the DIN 3967 cd25 values are not held; −40/−80 µm per gear are illustrative (CAL_S23_sn_allowance).
- RSS of an asymmetric tolerance is taken about the tolerance centre with t_i = (plus + minus)/2; the Monte Carlo uses a normal with σ = t/(3 C_p) about that centre (shift option for the long-term 1.5σ case) and a uniform within the limits for as-cast and bearing-width contributors.
- Shim classes = ceil(range/step); the residual scatter is ± (step/2 + measurement error); the statistical column uses MC P1/P99.
- Capability flag: 'tighter' below the lower edge of the S24 band (SPEC step 6 text), 'marginal' inside it, 'ok' above.

Benchmark (results/S23.json): table checks PASS (IT5–IT7 at three ranges within 0.4 µm; k6, m6, n6, K6, K7, M6, N6, H7 at 30–50 mm within 0.7 µm; H7/k5 at 50 mm within 0.05 µm), 88 µm / 64 µm thermal example, zero-tolerance backlash, ordering WC ≥ RSS ≥ MC, class count, thermal fit sign, f_ma forms. SPEC §7 shim range 1–2 mm FAIL: the stand-in carrier loop (mid-band as-cast ±200 µm) gives 0.8 mm / 16 classes (ERRATA row; expectedFailure). Backlash band 0.10–0.20 mm, service-manual ranges and the j/J/p/P table check NOT_RUN.
