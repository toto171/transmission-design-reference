# Collection 09 reading guide: final drives, differentials, transfer cases, couplings

## 1. What the collection covers

106 documents on disk (manifest.csv; the ids run L09-001 to L09-107 and L09-097 is unused), serving S08 (final drive and differential), S12 (wet clutches, coupling clutches), S21 (NVH: axle whine and clunk) and the book's Part VIII (ch. 26 to 29: final drives, differentials and limited-slip devices, AWD couplings, transfer cases and portal axles). The first pass (L09-001 to L09-054) is strong on bevel and hypoid gears and limited-slip differentials; the second pass (L09-055 to L09-093, `pass2/notes.md`) and the later additions (L09-094 to L09-107) added AWD couplings, transfer-case and portal-axle patents and a hub-reduction thesis. Transfer cases and portal axles are held, but almost only as image-only patents (section 5). CV joints and propeller shafts are thin (section 4).

- Bevel and hypoid geometry and contact (L09-001 to L09-004, L09-007, L09-011, L09-012, L09-025, L09-102 to L09-104): NASA/Litvin reports, the Gleason TCA paper, French theses on spiral bevel dynamics and geometry.
- Bevel and hypoid rating and strength (L09-008, L09-010, L09-017, L09-029, L09-032): Vijayakar, Handschuh tests, FZG methods, the Politecnico/FZG hypoid rig thesis.
- Design practice and tribology (L09-013 to L09-016, L09-027 to L09-031): Stadtfeld and Gleason excerpts, mounting and oil selection.
- Axle efficiency, losses and lubricants (L09-019 to L09-021, L09-044, L09-045, L09-105, L09-106): L09-106 is the truck-axle thermo-mechanical efficiency study.
- NVH: whine, transmission error, clunk (L09-005, L09-009, L09-022, L09-023, L09-026, L09-041, L09-043, L09-096, L09-098).
- Differentials and limited slip (L09-020, L09-024, L09-033 to L09-038, L09-046 to L09-049, L09-068, L09-069, L09-095): L09-046 to L09-049 are image-only patents.
- Electronic LSD, coupling control and torque vectoring (L09-037, L09-039, L09-040, L09-050 to L09-054, L09-107).
- AWD couplings, supplier and academic (L09-055 to L09-061, L09-064 to L09-072, L09-094, L09-099, L09-100): third-generation electronically controlled coupling, ITCC, Haldex control and actuator models, wet-clutch pack models. L09-056 and L09-057 are driveline trend papers. The AWD guide in `06_Guides/` is merged into ch. 28 and is now frozen.
- Wet-clutch friction, judder and energy (L09-062, L09-063, L09-067, L09-073): background for S12, which owns the coupling-clutch role.
- Coupling-control patents (L09-076 to L09-085): image-only except L09-085; L09-084 is the 1971 viscous coupling.
- Transfer cases (L09-086 to L09-089) and portal axles (L09-090 to L09-092): image-only patents, cited by title for the mechanism only. The one text source is L09-074, the 207-page hub-reduction-gear thesis (the held material of ch. 29).
- Shafts and joints (L09-075, L09-093, L09-101): tripod joint axial force, a GKN longitudinal shaft, CV-joint grease.
- Driveshaft load collective (L09-042).

## 2. Read these ten first

1. L09-008 Vijayakar, contact and bending durability of spiral bevel gears: the closest open stand-in for the AGMA 2003 / ISO 10300 rating step.
2. L09-017 Wirth, Hoehn, Braykoff, load capacity of bevel and hypoid gears: FZG method including flank breakage.
3. L09-016 Stadtfeld, rules for optimal basic design of bevel gears: the design rules a Gleason engineer applies first.
4. L09-019 Joachim, Boerner, Kurz, power losses in axles and transmissions: axle efficiency levels and loss mechanisms.
5. L09-032 Ayrancilar and Aghayev, bevel and hypoid thesis with the FZG hypoid rig: hypoid rating, test rig and simulation in one document.
6. L09-034 Gadola, Chindamo, Lenzo, mechanical LSD review: locking-torque principles for clutch and ramp differentials.
7. L09-025 Fan and Wilcox, TCA and loaded TCA: how Gleason computes contact under load.
8. L09-006 Handschuh et al., face-milled against face-hobbed spiral bevel gears: experimental comparison of the two production methods.
9. L09-045 Ford/Argonne PAG axle lubricant final report: axle-oil effect on efficiency and durability.
10. L09-043 Yilmaz and Xiong, clonk NVH validation: the most complete open method for backlash-impact noise.

## 3. Where the calibration numbers are

Methods only (no allowables): L09-001 to L09-004, L09-011, L09-012, L09-025, L09-016, L09-024.

Measured or test-based numbers:
- Bending stress against prediction for spiral bevel gears: L09-010, L09-029.
- Spiral bevel noise and strength improvement: L09-005. Production-method comparison: L09-006.
- Axle and driveline efficiency levels: L09-019, L09-021 (fuel-economy effect of superfinish), L09-045 (axle oil).
- Axle oil friction and wear on a bench rig: L09-044.
- Hypoid rig scatter and test practice: L09-032; axle test loads: L09-018.
- Driveshaft torque and joint-angle collective: L09-042.
- Differential efficiency analysis: L09-020.
- eLSD control structures as practised by OEMs: L09-050 to L09-054 (patents; no numeric calibration).

No document in this collection gives hypoid allowable stresses, wet-clutch friction slopes for a coupling fluid, or AWD coupling torque curves. Those stay `CALIBRATE` in S08 and S12.

## 4. Gaps and what is in cited_not_held.csv

37 rows in cited_not_held.csv (C09-001 and up); the ones that matter here:

- AWD couplings: the second pass found supplier and academic material (section 1), but none gives a coupling torque curve with its inputs for a fluid and a pack you can reproduce. Wet-clutch drag torque for coupling packs is in C09-012 (blocked). Those numbers stay `CALIBRATE` in S12.
- Transfer cases and portal axles: held as patents with no text layer, plus L09-074. No tested efficiency, ratio-range data or load rating for either is held; S08 and S14 assemble them by parts (RULINGS_2026-11-07_fable.md section 204, `00_Charter/INDEX.md` rows T20 and T21), and a dedicated step is a v1.1 candidate.
- CV-joint efficiency, propeller-shaft design: nothing beyond L09-075, L09-093 and L09-101. The CV joint grease and durability thesis is C09-009 (blocked); driveshaft damping is C09-018 (no file).
- Hypoid efficiency with thermal model: Fossier's truck-axle thesis (C09-008) was blocked by a bot check. L09-019, L09-044, L09-045 and L09-106 cover part of it.
- Rating standards: AGMA 2003 and ISO 10300 (C09-001, C09-002) are paywalled; use L09-008, L09-017, L09-029 as method substitutes. ISO 23509 (hypoid geometry) is cited, not held.
- Torsen bias and efficiency measurements: SAE 2002-01-1046 (C09-003) is paywalled; the Gleasman patent (L09-046, image-only), L09-095 and the LSD reviews are the substitute.
- Axle whine and clunk: open material is mostly gear-level (L09-009, L09-022, L09-041), DCT clonk (L09-043) and the hypoid NVH dissertation (L09-096); axle-specific papers are in cited_not_held (C09-006, C09-007).

## 5. Reading limits and the v1.1 library task

- **Image-only files.** `manifest.csv` marks 27 files as image-only PDFs (L09-046 to L09-054 and L09-076 to L09-093): their titles and numbers were confirmed from page 1 only, and no OCR tool is on the machine. Patents are therefore cited by title for the mechanism, never for a number. Lane B read L09-080 (columns 3 and 4) and L09-059 (pages 1 and 2, shifted text layer) from page images, and found a text layer on L09-085 (CHANGES_PartVIII.md), which the manifest lists as image-only.
- **Task for v1.1 (RULINGS_2026-11-07_fable.md section 204): OCR of L09-086 to L09-092**, the four transfer-case and three portal-axle patents. Until then ch. 29 cites them by title and takes no value from them. The rest of the image-only list (the differential and coupling-control patents) is not part of that ruling; it is recorded in the BACKLOG row for the library lane to decide.
- **L09-068** (ball-ramp activation for a dual-function clutch pack) prints its equations as images; the friction form used in ch. 28 is the AWD guide's reading, flagged there.
- Coupling and differential sizing in Part VIII rests on the guide, the LSD reviews and L09-034 and L09-095; the L09-034 60 degree against 45 degree ramp question is in ERRATA (2026-11-07).
