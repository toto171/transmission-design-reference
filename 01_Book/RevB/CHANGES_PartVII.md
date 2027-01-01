# Part VII (chapters 22–25): sources, decisions and open items

Lane B, 2026-11-02. Part VII, "Electrified drives" (charter §5: EV reducers and two-speeds, e-axles, dedicated hybrid transmissions, high-speed bearings and NVH), is new in Revision B; there is no Revision A source. Build on the device: `build/PartVII.pdf`, 83 pages; whole book 389 pages; no undefined or multiply-defined references, no overfull boxes, no `ID?`. 130 pending markers and 41 calibration uses in the build log; six requested (empty) marks; every named `\calib` and every `\sheq` checked by script against the specifications and the RULINGS files. Arithmetic: `tools/recompute_partVII.py` → `tools/PartVII_recompute.csv`, 413 rows, ids unique, every `\rc` id present.

| Rev B | Title | Pages (cloud test) | \pend / \calib / \rc / \nosrc | Boxes (conflict / erratum / WE) | Benchmark |
| --- | --- | --- | --- | --- | --- |
| 22 `ch:evreducer` | The EV reducer and the e-axle | 14 (cloud test) | 42 / 13 / 90 / 9 | 9 / 3 / 3 | B9 |
| 23 `ch:twospeed` | Two-speed EV transmissions | 16 | 56 / 11 / 63 / 6 | 8 / 3 / 1 | B10 |
| 24 `ch:dht` | Dedicated hybrid transmissions | 15 | 21 / 4 / 50 / 15 | 3 / 3 / 1 | B8 (reference) |
| 25 `ch:evbearnvh` | High-speed bearings, lubrication and NVH of electric drives | 15 | 11 / 12 / 40 / 5 | 9 / 1 / 2 | B9, B10 |

## Round 12 release pass (2026-11-08, lane B)

- ch23 §tspwhy (ERRATA 2026-11-08, BACKLOG 318 note): the L04-060 p. 86 result (45 % motor loss, 9 % energy) leaves the heavy-vehicle sentence. It is now its own paragraph as the report's light-duty case, a simulated BYD e6 (2380 kg, 90 kW, 450 → 225 N m at equal power, two-speed, FD 3.5, first 2.2; L04-060 pp. 85–86), with acceleration worse than baseline and the report's three reasons; the paragraph says it fails the key idea's first question and gives no cost. The bus results (p. 12) stay under 'Heavy vehicles'. Evidence: `05_Evidence/PartVII/ch23_notes.md`.
- ch22 §evrmass and Table tab:evrmass note: the two `\pend{S26}` switched to the F1 form (value kept, grey `\rc` on VII-22.100, .104, .108, .112, .116; S26.1). ch22 now has 40 `\pend`. Not fixed: the conflict box 'S26 has no drive-unit basis' predates the S26 build (v1.0 release notes, known errata).
- Part VII stays drafted and unreviewed (v1.1).

## Round 10 (2026-11-07, lane B, round 10 stage 3)

- ch23 conflict box 'S10 has no motor-synchronised engagement case' was out of date: S10 has step 9 since round 8 §183, with round 10 §202 and fable-2 §220. Retitled 'what S10's motor-synchronised case leaves open' and rewritten: the five-phase sequence (L02-010 pp. 7–8, L05-005 p. 573), the power bound with Δω_sync and η_m from S17, the open items (CAL_S10_ramp_EV with no default, x_end with no default, φ_res* test NOT_RUN, no L08-003 lower check per fable-2 §234). Summary list item for step 5 changed to match. New citation key Piracha 2020 = L05-005 (tools/build_citations.py ALIASES).
- BACKLOG 231(a): the 34 Part VII/VIII rows over 0.5 % classified in tools/verified_numbers_classes_r10.md (7 corrected, 9 record, 18 rounding; no Revision B error).

## How it was built

Four writer agents (Opus), one per chapter, from `05_Evidence/PartVII/WRITER_BRIEF.md`: library sources (mostly collection 10), the sheet specifications (S17 above all) and packs B8–B10; one check script and one notes file per chapter (`05_Evidence/PartVII/ch2N_notes.md`, which list sources with pages, supplied reasoning, published-source errata, spec items, library defects and what could not be verified). The user's computer went offline about two-thirds of the way through: every page reading was made on the device before that, but the chapters were finished and test-built in the cloud with a copy of revb.sty, and short quotations and the five locators ch25 names were not re-checked on the page afterwards. Lane B merged the citation labels (one label per document; "DOE APR 2022" folded into "DOE Electrification 2022"), wrote `parts/p07.tex` and `tools/recompute_partVII.py`, built the four chapters together in the cloud (61 pages, no LaTeX errors, every reference inside Part VII resolved), then, with the device back, copied the files into T (bundle MD5 checked), added 61 citation aliases (no clash with an existing label; every label used resolves), confirmed every cross-reference target in chapters 2–21, built on the device and checked marks, labels and row ids by script. Lane B's page checks (all hold): L10-017 (Robinette) prints the 29/82 pair in its constraint matrix and the 15.56:1 first gear; L10-071 p.17 gives engine-to-differential 2.75 and 13 differential rpm per mph, so 2000 rpm is 56 mph against the printed 66 (erratum stands); L04-050 Table 7 prints 190–210 kW (power split) and 270–280 kW (series–parallel), as ch24 says.

## Decisions lane B took

- Chapter 24 covers the DHT beyond the power split and points to chapter 21 for it; chapter 22 owns the reducer and the e-axle system; chapter 25 owns bearings, e-fluids and NVH; chapter 23 owns two-speeds.
- The Porsche and Audi press sources of pack B10 are cited by their pack source IDs (B10-S01 … S06); they are not library documents. `\srcid` prints the pack ID.
- The Model 3 worked examples rest on EPA data, an AAM benchmark slide (L12-019), a university motor model and service-manual pages, because the ORNL/ANL Model 3 evaluations are not held (to-source C10-015). The chapters say so; B9's tooth counts are Low.

## Key results and corrections

- Ch 23: Robinette's Taycan teardown (L10-017) prints every tooth count (29/82; sun 49, ring 103, double-star; final 35/101): i₂ 8.160, step 1.907, i₁ 15.564, matching the printed 15.56/8.16; Porsche's "roughly 15/around 8" are 3.8 % and 2.0 % low. Shift elements: a dog-lockable one-way clutch on the sun and a spring-applied wet clutch C1 (12 faces). 62.00 kg against 24.51 kg for the ID.3 single-speed (L04-058).
- Ch 24: fixed gears cut installed machine power (L04-050): single-ratio DHTs 1.9–2.7 × engine power in machines, multi-ratio 0.6–0.8 ×; 2014 Accord series–parallel DHT from the ORNL teardown (motor ratio 8.38, engine-clutch ratio 2.748, generator speed-up 1.94; the report's 39-tooth pinion is 19 on its own photo); worked example Chen 2020 two-mode DHT (6.235, 2.961) with a 16 600 rpm MG2 swing at the 105 km/h mode change; FEV Fusion eCVT cost, 72 % of $2216 in machines and controls.
- Ch 22: Model 3 reducer ratio 9.036 from tooth counts against S17's 9.0; the traction "cap" exceeded 1.46× by design; FMVSS 114 as held is 10 % grade with ≤ 150 mm roll-back, not S17's 30 %.
- Ch 25: bearing speed index conflict (S17 1.0 × 10⁶ steel / 1.8 × 10⁶ hybrid vs S07 1.8 × 10⁶ / 2.1 × 10⁶ EV from held NSK papers); centrifugal ball load 84 N per ball on a 6207 at 18 100 rpm; gear/motor order separation 3 % (Marano) vs a tested coupling at 7.1 % (Ueberbacher); no held measured bearing voltage in a production EV.

## Specification items (BACKLOG; full evidence in the notes)

- **S17 (v0.1):** Model 3 ratio still 9.0 (pack 9.0363); traction treated as a hard cap in static form (S01.5a dynamic form, reported as a band/flag); S17.1 mass and grade basis unstated; no top-speed power check; peak torque basis (motor or axle) unstated; S17.2 has no planetary form; step 4 helix band contradicts both held NVH designs; step 6 efficiency map has no equation number and no basis (DC link or AC side), B9 check NOT_RUN; step 8 park lock "30 %" vs FMVSS 114 10 %, ratcheting band unsourced, no CMVR/AIS clause found; §7 B10 expects an empty single-speed window (held motor data give 4.32–8.54), drop "step 1.875 reproduced"; §3 "dog/brake per pack" not in the pack; step 5 no base-speed symbol, no performance schedule, hysteresis without value or mark (Taycan 21 km/h), no regen downshift hold-off; requested marks: park-pawl ratcheting speed, shift hysteresis; CAL_S17_ndm_limit steel 1.0 × 10⁶ unsourced; e-drive design torque for micro-geometry 0.3 T_pk vs S05's 0.6 T_max; "covers DHT ratio choices via S14" with no machine-sizing method.
- **S14:** step 4 discards 1- and 2-DOF combinations a DHT needs as eCVT/EV modes; no non-planetary series–parallel DHT (Accord).
- **S12:** S12.8 slip energy omits the torque-phase slip (46–58 % low against L10-017's model; both phases within 12 %); CAL_S12_t_shift 0.4 s is an automatic's; C1 capacity at the hot minimum μ 0.10 is 727 N m against 1725 N m demand (assumed μ 0.22).
- **S10:** no motor-synchronised dog clutch case; benchmark racing-only (L02-010's no-clonk window as a DHT check). No sheet sizes a one-way clutch.
- **S18:** η_el "from S17" but S17 has no η_el output and one motor map (a DHT needs two); no term for a machine holding reaction torque at zero speed (requested mark); no mode-change slip-energy or machine-speed-swing check anywhere.
- **S07:** no hybrid-ball mark in §6 (module has CAL_S07_ndm_hybrid); no bearing-voltage/EDM step (S20 step 6 points to one); no centrifugal ball load; no wave-spring preload case; requested mark: hybrid-ball speed index.
- **S19/S20/S21/S26/S02:** S19 has no motor or inverter heat node and no e-fluid oil limit; S20 e-fluid viscosity band 20–25 mm²/s unsourced (no held fluid in it), no conductivity or thermal-conductivity field (requested mark), jet rule ≥ 1.5 × pitch-line velocity unsourced, reducer fill 0.8–1.5 L excludes B9's 2.1 L; S21 no gear-order/motor-order separation rule (requested mark); S26 no torque-basis rule for drive units (motor vs axle 8.8× for B9), no power-density metric or drive-unit cost benchmark; S02 spectrum indexed by gear only, no mode or power-source index.
- **Packs:** B10 derived rear motor torque ≈ 800 N m should be withdrawn ("almost 12 000 N m" fits both axles); B9 holds no bearing sizes, fluid data, noise data, top speed, base speed, module, helix, centre distances, gearbox mass or efficiency map.

## Errata in published sources (boxed or noted in the chapters)

L10-071 p.17 Accord pinion 39 → 19 and "66 mph" → 56 mph (also L10-038 slide 30); L04-050 p.119 machine powers vs its Table 7; L10-018 Table 2 tyre radius "mm" → m, Table 4 includes η 0.95 unstated; L04-046 Table 2 stage ratios multiply to 20.5 not 9.98, Table 9 gives 53 % not 94.13 %, "no pure-EV two-speed in production"; L03-090 single-speed baseline 8 reaches only 88.9 km/h; L10-017 VDV 0.7/13 800 vs Table 1 0.75/13 900, front reducer 8.16 vs Fig. 2 8.05; L10-024 p.6 overall 16.03 → 16.05; L10-061 p.28 disconnect speed formula multiplies instead of divides (93.6 km/h); L10-054 Table 4 conductivity unit mW/(m K); L10-053 Table 1 viscosity unit mm²/s.

## Library defects (lane C)

L10-089, L10-090 (park-lock patents), L10-057, L10-092, L10-093 have no text layer; L10-006 Fig. 10 illegible; L02-010 = L05-004 and L03-106 = L04-065 (same files); L04-027 duplicate text layer; L05-095 poor scan; L10-007, L10-072 not on disk; OSTI 2499794 (B9-S10) not held (same AAM table as L12-019); the ORNL/ANL Model 3 reports (C10-015), Honda i-MMD papers, Renault E-Tech, ZF/GKN/AAM two-speed primary documents and band-brake two-speeds not held. Writer page renders: `T/_to_delete/` (one file).

## Open

Lane D review (REVIEW_REQUEST_PartVII.md). Re-check on the page, as the writers could not after the device dropped: the short quotations listed in ch23_notes.md; ch25's Townsend 1985 (OCR), Crecelius 2021 slide 18, Ayers 2013 pp.6/19/23, Narita 2026 pp.7–8, NTN catalogue p.B-24.
