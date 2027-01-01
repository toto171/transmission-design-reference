# Collection 07 - Gear, shaft and bearing design and rating: reading guide

## 1. What the collection covers

62 verified open documents (25 NASA/US-government reports, 35 free-from-rightsholder items, 1 MDPI open-access paper, 1 university thesis). Sub-topics, in manifest order:

- **Gear macro-geometry and design rules (L07-001 to 007):** profile shift and nonstandard gears, tooth-number selection, optimal standard gearsets, minimum-weight design, geometry effect on scuffing.
- **Rating methods and software documentation (L07-008 to 014):** what changed in ISO 6336:2019, AGMA vs ISO vs API comparison, face load factor (AGMA 927), duty cycles, whole-drive-system rating, and the public KISSsoft product description and user manual (the manual describes the implemented ISO 6336, AGMA 2101, DIN 743, ISO 281, ISO/TS 16281 and VDI 2230 methods).
- **Root stress, bending and pitting life data (L07-015 to 030):** rim thickness, measured tooth stresses, low-cycle bending, Lundberg-Palmgren gear life, load-life exponents, shot peening, new carburised steel, life statistics, case depth versus strength, residual stress, specific film thickness (lambda) and roughness.
- **Dynamic load and micro-geometry (L07-031 to 038):** profile modification and dynamic load, tip relief, lead correction for shaft deflection, helical flank modification, transmission error, optimum microtopography.
- **Scuffing and micropitting (L07-039 to 046):** scuffing mechanisms, AGMA 925 predictions, tooth flank temperature, flash-temperature optimisation, ISO/TS 6336-22 results, critique of ISO 15144-1.
- **Splines, shafts, bolted joints (L07-047 to 050):** involute spline design, supercritical transmission shafts, NASA preloaded-bolt methods.
- **Rolling bearings (L07-051 to 062):** Timken, NSK, NTN and SKF engineering content; taper-roller setting and preload; a TRB internal-load thesis; NASA bearing-mechanics theory; Palmgren/ISO 281 background; oil-filtration life factor; bearing and gear failure modes.

Sheet codes in the manifest are inferred from the topic list in the assignment (gear design/rating S03-S07, shaft/bearing/housing/fit S22-S24, film parameter S20); the coordinator should confirm the mapping.

## 2. Ten documents to read first

1. **L07-014** KISSsoft Release 2026 User Manual - the most complete open description of how ISO 6336, AGMA 2101, DIN 743, ISO 281, ISO/TS 16281 and VDI 2230 are applied in a working calculation.
2. **L07-008** Dinner, Changes in ISO 6336:2019 - the convenor's summary of the current ISO rating method.
3. **L07-009** Rinaldo, AGMA vs ISO vs API rating methods - worked comparison showing how far the methods diverge.
4. **L07-012** Kissling, Holistic assessment of gears, shafts and bearings from measured torque-speed data - the integrated workflow behind a complete drivetrain check.
5. **L07-027** Errichello and Milburn, Optimum carburised case depth - the best open case-depth-versus-module guidance by failure mode.
6. **L07-026** Tobie, Oster, Hohn, Influence of case depth on pitting and bending strength - FZG test data behind case-depth rules.
7. **L07-041** Amendola et al., Calculated scuffing risk (AGMA 925, AGMA 6011, MAAG) - method comparison for flash-temperature scuffing.
8. **L07-051** Timken Engineering Manual - bearing selection, fits, housing tolerances, setting and preload for taper-roller arrangements.
9. **L07-053** NSK Technical Report - load ratings, life, clearance, preload and fits in one engineering document.
10. **L07-049** Ramsey and Myers, Factors of safety for preloaded bolts - open analogue of the VDI 2230 joint check.

Also high value: L07-058 (NASA bearing-mechanics theory manual), L07-019 and L07-020 (Lundberg-Palmgren gear life), L07-030 (roughness and gear surface fatigue, 188 pages).

## 3. Documents with calibration numbers (measured data) rather than methods

- Gear fatigue test data: L07-018 (low-cycle bending), L07-019, L07-020, L07-021 (load-life exponent, AISI 9310), L07-022 (shot peening), L07-023 (new carburised steel), L07-024 (life scatter at high reliability), L07-029 and L07-030 (lambda ratio and roughness versus pitting life), L07-026 and L07-028 (case depth and residual stress, FZG).
- Measured tooth stress: L07-017 (UH-60A transmission), L07-016 (heavily loaded pair), L07-015 (rim thickness FE).
- Dynamic and micro-geometry: L07-031 (dynamic tooth load with profile modification), L07-037 and L07-038 (optimum microtopography).
- Scuffing limits: L07-039, L07-041, L07-042, L07-044.
- Bearings: L07-061 (filtration life factor recalibration), L07-059 and L07-060 (life models versus ISO 281 basis), L07-057 (TRB thesis with measured and modelled stiffness).
- Supplier catalogue data (clearances, preload, fits): L07-051, L07-053, L07-054, L07-055.

Gear Technology items (confidence Low or Medium) are explanatory and should be cross-checked against the standard or a test report before numbers are used.

## 4. Gaps

- **Paywalled standards** (ISO 6336 series, ISO/TS 6336-20/-22, ISO 21771, ISO 1328, AGMA 2101/925, ISO 281, ISO/TS 16281, DIN 743, VDI 2230, DIN 5466, ISO 286): all in `cited_not_held.csv` with the open substitutes named.
- **No open thesis found yet** for ISO 6336 load distribution, flank fracture, micropitting or DIN 743 shaft calculation (mediaTUM, OhioLINK, DiVA, TU Delft). The assignment named these, but the web-search quota ran out before they could be searched. Only one thesis (L07-057) is in the collection.
- **No steel-maker data sheets** (Ovako, Sidenor, Timken Steel, JFE, Nippon Steel) and no gear-steel cleanliness document.
- **No ISO 1328 accuracy-grade summary** and no ISO 286 table outside supplier catalogues (L07-051, L07-053, L07-054).
- **No DIN 743 summary or worked shaft example**; shaft coverage is limited to L07-048 and the KISSsoft documents.
- **Press fits and keys:** no open source found; splines are covered only by L07-047.
- **SKF and Schaeffler:** Schaeffler PDFs returned Access Denied; no open SKF main catalogue URL was found (only the maintenance handbook L07-055).
- **Casting and housing design guides:** none found.
- **Taper-roller preload** is covered by L07-051, L07-056, L07-057; two further papers were blocked (see `cited_not_held.csv`).
