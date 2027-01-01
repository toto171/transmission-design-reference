# Collection 06 reading guide: manual gearboxes, shift systems, dry clutch, AMT

50 verified open documents (`manifest.csv`, IDs L06-001 to L06-050). Serves S09 (synchronisers and shift effort), S11 (dry clutch and DMF), S21 (NVH screening, rattle); S01/S02 only for churning and shift-strategy context.

## 1. What the collection covers

| Sub-topic | IDs | Notes |
|---|---|---|
| Synchronisers and shift mechanisms (theses, papers) | L06-001 to L06-005 | Chalmers thesis work on synchroniser engagement and failure modes; two short overview papers (Low confidence) |
| AMT shift strategy and control | L06-006, L06-019 to L06-023 | Gearshift sequence optimisation, clutchless AMT, S-AMT motorcycle, Politecnico di Torino theses on dry-clutch AMT/DCT control |
| Dual mass flywheel (DMF) | L06-007 to L06-011 | Three Chalmers theses with models and parameters; two student-level spring-design papers |
| Dry clutch design, thermal behaviour, wear | L06-012 to L06-018 | Diaphragm spring, disc temperature, facing wear, facing thickness, engagement control |
| Lubrication and churning | L06-024, L06-025 | Gearbox oil flow (Chalmers licentiate) and a TU/e churning report |
| Patents for production designs | L06-026 to L06-050 | 10 synchroniser (Hoerbiger, Dana, Eaton, Diehl, Schaeffler/INA, Toyota, Borg-Warner, Dynax), 6 DMF, 4 self-adjusting/wear-compensating clutch (LuK, Sachs), 4 rattle/damper, 1 launch control |

## 2. Ten documents to read first

1. **L06-001** Bedmar, Chalmers MSc: the most complete open synchroniser model (cone torque, indexing, blocking); its reference list is a map of the field. Start of S09.
2. **L06-003** Irfan et al., generic synchroniser failure modes: criteria you can turn into pass/fail checks for S09.
3. **L06-002** Irfan PhD (36-page PDF): shift-mechanism modelling and optimisation for heavy transmissions.
4. **L06-007** Wramner, DMF in truck powertrains: validated DMF model with friction and stiffness (S11).
5. **L06-008** Bourgois, DMF parametric study: stiffness, inertia split and damping against resonance (S11, S21).
6. **L06-009** Johansson and Karlsson, DMF simulation models: compares modelling approaches.
7. **L06-013** Faidh-Allah, clutch disc temperature under successive engagements: thermal check for S11.
8. **L06-014** Kulkarni et al., clutch facing wear lifetime: wear-to-life method for S11.
9. **L06-016** Pisaturo et al., dry clutch engagement MPC (pre-print): clutch torque and driveline model.
10. **L06-048** US 4,548,311 (Borg-Warner), two-stage clutch-disc damper: the standard idle-rattle damper layout; read with **L06-046/L06-049** for S21.

Runner-up: **L06-026** (Hoerbiger friction-coupled multi-cone synchroniser) and **L06-042/L06-043** (LuK self-adjusting clutch) show what is actually built.

## 3. Calibration numbers versus methods

- **Methods and models (parameters inside, mostly simulation):** L06-001, L06-002, L06-003, L06-007, L06-008, L06-009, L06-016, L06-019 to L06-021.
- **Some measured or test-based data:** L06-007 (DMF validation on a truck driveline), L06-013 and L06-014 (FE results with stated inputs, not bench data), L06-022 (S-AMT experiments), L06-024 (PIV-measured oil flow). Check each document for the conditions before taking a number.
- **No measured friction coefficients, cone torques or pedal-effort data in the open set.** Those sit in the blocked or paywalled items (Schaeffler/LuK, Hindawi, SAE). Treat any synchroniser friction number from this collection as a modelling assumption.
- **Patents (L06-026 to L06-050)** give geometry and construction, not calibrated numbers. They show what is built.
- **Low confidence:** L06-004, L06-005, L06-010, L06-011, L06-012 are student or low-tier journal papers; use only for orientation.

## 4. Gaps

- **Schaeffler Symposium and LuK Kolloquium proceedings (1998 to 2010 and later): none held.** schaeffler.com answers every request with an Akamai "Access Denied" 403, so all papers are in `cited_not_held.csv` as `blocked` (C06-001 to C06-014), with exact URLs from search results. The coordinator should decide whether to fetch them from the user's own machine.
- **Synchroniser friction, wear and durability tests (FZG, Hoerbiger, Oerlikon, Miba):** no open document. Stockinger's TUM thesis (mediaTUM) is blocked by a bot check (C06-027); the related paper is already in L05-009.
- **Swedish and Dutch theses on DiVA and the TU Delft repository** (Haggstrom synchroniser licentiate and master thesis, Andersson churning, KTH/LiU AMT and clutch theses): the DiVA and TU Delft hosts reset every connection from this environment (C06-028 to C06-030).
- **Hindawi, Wiley and SAGE open-access papers on synchronisation friction and DMF** (about ten, C06-015 to C06-024) are behind a Cloudflare challenge.
- **Springer open-access papers** (e.g. the CJME clutch-disc multistage damper, C06-025) return a script shell instead of a PDF.
- **Gear rattle:** no open thesis or paper found beyond patents; SAE rattle papers (850979, 870395, 2020-01-2245; C06-043 to C06-045) are paywalled.
- **Gearshift-quality metrics and shift-effort budgets** (internal shift system, detents, force and travel targets): only the paywalled SAE items and a Schaeffler brochure (API 09, blocked).
- **Hoerbiger, Oerlikon, Miba technical literature:** not found; the search budget ran out before these sites could be searched (see sweep_report.md).
