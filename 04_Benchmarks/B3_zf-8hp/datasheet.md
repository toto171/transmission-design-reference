# B3 · ZF 8HP (8HP45 / 8HP70 / 8HP90 and later generations)

8-speed torque-converter automatic, longitudinal · Supplier ZF Friedrichshafen AG (Saarbrücken; Chrysler-built 845RE variant) · Production years of Gen1-3: null (not stated in retrieved primary documents); Gen4 industrialised April 2022 [B3-S04] · Pack version 0.1 · Built 2026-10-31

All values below trace to the documents in `sources.csv`. "null" means not public in the documents retrieved; nothing is estimated. Derived numbers are marked (derived) with the formula.

## Applications

| Vehicle | Engine | Torque | Power (EPA rated hp) | Axle ratio | ETW (test weight) | Tyre | Source |
|---|---|---|---|---|---|---|---|
| 2014 Dodge Charger SXT RWD, 845RE | 3.6 L V6 | null | 292 hp (218 kW, derived 292 x 0.7457) | 2.65 | 4250 lb (1928 kg, derived) | P215/65R17 | B3-S02, B3-S08 |
| 2014 Chrysler 300 AWD (MY2016 list row) | 3.6 L V6 | null | 292 hp | 3.07 | 4500 lb (2041 kg) | null | B3-S09, B3-S01 |
| 2014 BMW 760Li RWD | 6.0 L V12 N74T | null | 535 hp | 2.81 | 5250 lb (2381 kg) | null | B3-S08, B3-S01 |
| 2014 BMW 750i RWD | 4.4 L V8 N63T | null | 448 hp | 2.81 | 4750 lb (2155 kg) | null | B3-S08, B3-S01 |

Notes: engine torque and kerb mass are not in any open document retrieved (EPA lists give rated hp and equivalent test weight only; ETW is not kerb mass). Only the Charger is tied to an 8HP-family unit by an open primary document (EPA paper calls the 845RE a clone of the 8HP45); the Chrysler 300 and BMW 7 Series are tied to the 8HP70 by FEV/ICCT Table E-11. EPA N/V ratios: Charger 22, 300 AWD 36.6, 760Li 23.4, 750i 23.6 rpm/mph.
Check (derived): Charger top-gear N/V = (rev/mile of 215/65R17 at nominal diameter 711.3 mm = 720.2) / 60 x 2.65 x 0.67 = 21.3 rpm/mph vs EPA 22 (3% low; loaded radius and slip not included).

## Ratios and spread

| Gear | 8HP70 (FEV/ICCT, B3-S01) | 845RE = 8HP45 clone (EPA, B3-S02) | Patent example (US 7,789,792, B3-S05) |
|---|---|---|---|
| 1 | 4.696 | 4.71 | 4.700 |
| 2 | 3.130 | 3.14 | 3.133 |
| 3 | 2.104 | 2.10 | 2.143 |
| 4 | 1.667 | 1.67 | 1.700 |
| 5 | 1.285 | 1.29 | 1.298 |
| 6 | 1.000 | 1.00 | 1.000 |
| 7 | 0.839 | 0.84 | 0.839 |
| 8 | 0.667 | 0.67 | 0.667 |
| R | 3.300 | null | 3.280 |
| Spread (derived i1/i8) | 7.04 | 7.03 | 7.05 (patent prints 7.05) |
| Steps (derived i_k/i_k+1) | 1.500, 1.488, 1.262, 1.297, 1.285, 1.192, 1.258 | 1.500, 1.495, 1.257, 1.295, 1.290, 1.190, 1.254 | 1.500, 1.462, 1.261, 1.310, 1.298, 1.192, 1.258 |

ZF states "total spread of 7.0" for 8HP70 [B3-S03]. Gen2 (8HP50/75/95) and Gen3 (8HP51/76) ratios: null, not in any open primary document retrieved. Final drives seen: 2.65 (Charger), 3.07 (300 AWD), 2.81 (BMW 750i/760Li and ICCT reference), 3.08 (BMW 740Li).

## Capacity and package

| Item | Value | Unit | Source | Confidence |
|---|---|---|---|---|
| Max input torque 8HP70 | 700 (516 lb-ft printed; derived 699.6) | Nm | B3-S01 | Medium (source labels it output torque) |
| Family torque range (current) | 220 to 1000 | Nm | B3-S03 | High |
| Other variants (45/50/51/55/65/75/76/90/95) | null | Nm | not public in retrieved docs | |
| Mass 8HP70 with oil | 87 | kg | B3-S03 | High |
| Mass 8HP70 with ATF (ICCT) | 88.9 (196 lb, derived) | kg | B3-S01 | Medium-high |
| Torque density 8HP70 (derived 700/87) | 8.05 | Nm/kg | B3-S01, B3-S03 | Medium |
| Max input speed, GVW limit, length, housing material | null | | | |
| Centre distance | not applicable (coaxial epicyclic) | | | |

## Shift elements and actuation

- Four planetary gearsets, 3 multi-disc clutches, 2 multi-disc brakes, two elements open per gear [B3-S03, B3-S05].
- Engagement table as printed in US 7,789,792 Fig. 2 (letters per patent, B3-S05; three elements closed per gear):

| Gear | A | B | C | D | E |
|---|---|---|---|---|---|
| 1 | X | X | X | | |
| 2 | X | X | | | X |
| 3 | | X | X | | X |
| 4 | | X | | X | X |
| 5 | | X | X | X | |
| 6 | | | X | X | X |
| 7 | X | | X | X | |
| 8 | X | | | X | X |
| R | X | X | | X | |

  A, B are brakes; C, D, E clutches. Adjacent forward gears share two elements (checked in code).
- Example stationary ratios of the gearsets (patent numbering, DE 10 2005 002 337 [B3-S06]): RS1 -2.10, RS2 -1.60, RS3 -3.70, RS4 -2.00. Production tooth counts: null (SAE 2009-01-0510 paywalled, B3-S10).
- Actuation: electro-hydraulic, 1 on/off + 7 pressure-regulating solenoids (ICCT hardware matrix) [B3-S01]. Pump: parallel-axis vane-cell [B3-S03]; displacement, line pressure, friction material: null.
- Launch device: torque converter with lock-up clutch, flex plate [B3-S01]. K-factor, stall torque ratio, diameter: null.

## Fluid and service

Specification, fill quantity, service interval, cooler: null. No owner's or service manual was retrievable in this session (see pack_report).

## Efficiency, shift and durability data

- EPA stand-alone test of the 845RE (converter locked, 100 C): peak efficiency >95% in all gears, generally >90% above 60-70 Nm input torque; tested 1000-4000 rpm, up to 250 Nm, three oil temperatures; maps are graphs only [B3-S02].
- Dynamometer, Charger 845RE vs NAG1 five-speed (same 3.6 V6, axle 2.65, ETW 4250 lb): fuel consumption FTP -5.9%, HWFET -7.7%, US06 -6.0%, combined -6.5% [B3-S02].
- ZF estimates quoted by EPA: 8HP50 about -3% vs 8HP45 (of which -1.8% from wider spread and lower drag); Gen3 a further -1.4% [B3-S02, from paywalled B3-S12]. ZF page: 3% lower average consumption for the optimised 8HP [B3-S03]. FEV: 6% net improvement vs 6HP [B3-S01].
- Shift times, NVH, durability: null.
- Argonne D3 data for an 8HP vehicle: not retrieved (Argonne site returns a bot-check page; not bypassed).

## Cost and teardown findings

FEV/ICCT teardown, 8HP70 vs 6HP28 (VW Touareg segment) [B3-S01]: net incremental direct manufacturing cost EUR 52 (2010/11). By subsystem: geartrain +49, internal clutch -7, electrical controls +10, all others 0. Direct + indirect with learning: EUR 73 (2012), 67 (2016), 58 (2020), 54 (2025). Part-by-part BOM and part counts: null. The EPA teardown named in the request (EPA-420-R-11-xxx, 8HP45) was not found.

## Design observations

- Gearset: 4 planetaries, 5 elements, 8 forward + 1 reverse, sixth gear direct, eighth overdrive 0.667 [B3-S01, B3-S05].
- Lower mass than 6HP28 (88.9 kg vs 92.1 kg per ICCT lb values) with same installation envelope [B3-S01, B3-S03].
- ICCT lists one sprag in the 8HP70; ZF and the patents show none (see conflicts).

## What the sheets will check against this pack

- S01 gear ratios: ratios, steps, spread of 8HP70 / 845RE (three consistent sets within 3% on 2nd-5th gears).
- S14 planetary synthesis: engagement table, 4 gearsets, example stationary ratios; tooth counts not available.
- S18 efficiency: peak >95%, >90% above 60-70 Nm, 250 Nm test limit; graph-only maps.
- Ratio selection / vehicle check: Charger 3.6 V6, axle 2.65, P215/65R17, N/V 22; BMW 7 Series with axle 2.81 (torque and kerb mass missing).
- Cost sheets: EUR 52 direct, subsystem split.

## Conflicts and open items

See `pack_report.md`.

## Sources

1 B3-S01 FEV/ICCT Phase 1 cost report (2013) · 2 B3-S02 EPA/SAE 2016-01-1142 · 3 B3-S03 ZF 8-speed page · 4 B3-S04 ZF Gen4 story · 5 B3-S05 US 7,789,792 · 6 B3-S06 DE 10 2005 002 337 · 7 B3-S07 US 7,682,282 · 8 B3-S08 EPA test-car list MY2014 · 9 B3-S09 EPA test-car list MY2016 · 10-14 B3-S10 to B3-S14 paywalled, cited only. Full URLs, bytes and MD5 in `sources.csv`.
