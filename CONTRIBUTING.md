# Contributing

The most useful contribution is a correction with a source.

**Found a wrong number, equation or reading of a source?** Open an issue with the place (chapter and page, or sheet and equation ID), what it says, what it should say, and the document and page that shows it.

**Are you a transmission engineer?** No sheet has been checked by one yet. A check of a single sheet against a case you know is worth more than anything else here.

Rules for changes:

- Every number carries a source ID, a sheet equation ID or a `CALIBRATE` mark. "Standard practice" is not a source.
- `SPEC.md` is the contract for its sheet. Propose a change of method as an issue before changing code.
- Do not adjust a default to make a benchmark pass. A miss is recorded in `00_Charter/ERRATA.md` with its suspected cause.
- Run the sheet's tests, and `run_benchmark.py` if results change. `04_Benchmarks/benchmarks.json` is generated, so do not edit it.
- Send links and citations, never copies of papers or standards, and nothing confidential to an employer or customer.

The maintained copy is exported from a private working repository at each release, so accepted changes are applied there and appear here with the next export.
