# Calculation-sheet specifications — conventions

Version 0.2 · 2026-11-07 · Applies to S01 to S27

Each sheet folder `03_Sheets/S<nn>_<slug>/` holds `SPEC.md` (this specification, written by the reasoning model), and, once built, `s<nn>_<slug>.py` (reference implementation), `S<nn>_<slug>.xlsx` (workbook exported from the module), `schema.json` (inputs and outputs), `tests/test_benchmark.py` (reruns the benchmark case) and `CHANGES.md`. The specification is the contract: the builder may add, never remove, and every departure from the specification is a dated row in `CHANGES.md` and a decision-log entry.

## Specification layout (every SPEC.md)

1. **Purpose** — what question the sheet answers and at which gate.
2. **Position in the chain** — sheets it takes inputs from, sheets that consume its outputs.
3. **Inputs** — table: symbol, name, unit, typical range, where it comes from (sheet code, benchmark pack, user).
4. **Outputs** — table: symbol, name, unit, consumed by.
5. **Method** — numbered steps with the equations, each tagged with its open source and a confidence tag. Equation numbers are `S<nn>.<k>` and are cited by the book.
6. **Calibration marks** — every value the sheet needs that is not in an open source: the placeholder name, the default used until calibrated, the basis of the default, and the test that would fill it.
7. **Benchmark case** — the benchmark pack(s) used, the inputs taken from the pack, the expected outputs, and the tolerance that counts as a pass.
8. **Acceptance tests** — what `tests/` must check before the sheet is marked v1.0.
9. **Pitfalls and source conflicts** — known traps, sign conventions, places where sources disagree and which reading is adopted.
10. **Build notes** — module structure, function names, workbook layout.

## Shared conventions

- **Units.** SI throughout: N, Nm, mm for gear geometry, m for vehicle dynamics, rad/s inside the code with rpm only at the interface, °C for temperature, MPa for stress, J for energy, kg. Every function signature states units in its docstring.
- **Notation.** One notation table for the whole set lives in `03_Sheets/NOTATION.md` (to be generated from the specs; it becomes Revision B Appendix A). Where this specification and an older guide differ, this specification wins and the erratum is logged.
- **Confidence tags** on equations and values: `High` (standard or official document), `Medium-high` (supplier technical journal, peer-reviewed measurement, patent matching production), `Medium` (thesis, consistent indirect evidence), `Low` (trade press, single figure). Nothing below Medium enters a sheet without a `CALIBRATE` mark.
- **`CALIBRATE` marks** are real cells: in the workbook a yellow cell with the placeholder name and the default; in the module a `Calibration` dataclass with `name, default, basis, fills_with` fields, listed by `list_calibrations()`. `verified_numbers.csv` records which defaults were in force when a number was produced.
- **Load spectra** are passed between sheets as a table `(gear, torque_bin_Nm, speed_bin_rpm, cycles)`, produced by S02. Every rating sheet accepts a spectrum and also a single `(T, n)` point for quick checks.
- **Sources** are cited by library ID (`L<cc>-<nnn>`) where the document is in the library, otherwise by the `cited_not_held` reference (`C<cc>-<nnn>`) or a benchmark source (`B<n>-S<nn>`). Until the collection sweeps are merged, specifications cite documents by name; the builder resolves them to IDs from the manifests and logs any that are missing.
- **Benchmark tolerance.** A sheet passes its benchmark when every checked output is inside the stated tolerance. A miss is not a failure of the project: it is logged in `ERRATA.md` with the deviation, and the sheet stays at `v0.x` until the cause is found (wrong method, wrong calibration, or a benchmark value that is not what it seems).
- **Self-description.** Workbooks and modules describe themselves as transmission design calculation sheets. A cover sheet states the purpose, the version, the inputs, the benchmark result and the calibration marks still open.
- **Machine twin.** `schema.json` follows JSON Schema draft 2020-12, with `inputs` and `outputs` objects, units in `description`, and `x-source` and `x-confidence` extension keys on every output property. `sheets_catalogue.json` at `03_Sheets/` lists every sheet with its chain links and status.


## Header precedence (2026-11-02)

A specification's header carries dated change lines (v0.x rulings). Where a change line and the body text disagree, the change line governs until lane E (the spec editor) has rewritten the body; a builder or writer who finds such a disagreement follows the header and notes it in CHANGES.md. Lane E's edits are limited to carrying header rulings into the bodies, symbol tables and §6 tables; it changes no method on its own.


## Rulings files and history clauses (2026-11-02)

From round 5 the spec owner's rulings are written to `00_Charter/RULINGS_<date>_round<n>.md`, one entry per BACKLOG row, and lane E carries them into the specs (header change line, body, symbol table, §6 table). A ruling entry has the same authority as a header change line. Lane E may delete a body's history clause ('v0.1 said …') when the ERRATA or DECISION_LOG row recording it exists; the logs are the history.


## Built means (2026-11-03; set comparison 2026-11-07; Imports tab 2026-11-07)

A sheet is 'built' only when: the module passes its tests; the benchmark case has run into benchmarks.json; the workbook's tab list matches the SPEC's 'Workbook:' line, compared as sets of tab names and not in order (per-item tabs such as Pair_<k> instantiated for the benchmark case); extra tabs are allowed only when the SPEC line lists them, so a built tab the line lacks is a SPEC correction by lane E (spec owner, 2026-11-07, RULINGS_2026-11-07_fable.md §218); and a module/workbook agreement test (LibreOffice recalculation) passes. Simulation traces may be value tables; everything else is live formulas generated by the module. A register sheet without a 'Workbook:' line (S27: no workbook by design, its §10 makes the Excel export optional) is accepted on its JSON/CSV outputs and schema validation only (spec owner, 2026-11-06). Imported results (spec owner, 2026-11-07): results one sheet imports from another sheet's engine are a third allowed cell category beside live formulas and simulation traces. An importing workbook carries an `Imports` tab listing each imported value with source sheet, version, run id and date (the run id is defined in RULINGS round 8, 'Imported results' (c)); the agreement test covers the sheet's own formulas; a workbook does not re-implement another sheet's engine. The `Imports` tab may be present without the SPEC 'Workbook:' line listing it, and the tab-set check ignores `Imports` (spec owner, 2026-11-07, RULINGS_2026-11-07_fable-3.md section B; applies to S20 and S21 to S27).
