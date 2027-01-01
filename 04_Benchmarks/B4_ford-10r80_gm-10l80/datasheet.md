# B4 · Ford 10R80 / GM 10L80 / GM 10L90

10-speed automatic, longitudinal · Supplier Ford (10R80) and General Motors (10L80/10L90), joint development · Production years: null (not in retrieved primary documents; EPA test lists show 10-gear vehicles from MY2017) · Pack version 0.2 · Built 2026-10-31 (pass 2)

This is a thin pack. Of the planned sources (Ford/GM press kits, owner's manuals, the SAE joint-development paper, ANL D3 data, Ford/GM kinematic patents) only the EPA test-car lists and one GM patent could be retrieved. Everything not listed below is null; nothing is estimated.

## Applications

| Vehicle | Engine | Torque | Power (EPA rated hp) | Axle ratio | ETW (test weight) | Tyre | Source |
|---|---|---|---|---|---|---|---|
| 2017 Ford F-150 RWD | 3.5 L V6 twin-turbo | null | 375 hp (280 kW, derived x0.7457) | 3.15 (also 3.31) | 4750 lb (2155 kg, derived) up to 5500 lb | null | B4-S01 |
| 2018 Ford Mustang RWD | 5.0 L V8 | null | 460 hp (343 kW) | 3.15 | 4000 lb (1814 kg) / 4250 lb | null | B4-S02 |
| 2018 Ford Expedition | 3.5 L V6 twin-turbo | null | 375 hp | 3.15 (also 3.31) | 6000 lb (2722 kg) | null | B4-S02 |
| 2017 Chevrolet Camaro (ZL1, 10L90) | 6.2 L V8 supercharged | null | 650 hp (485 kW) | 2.85 (also 2.77) | 4250 lb (1928 kg) / 4500 lb | null | B4-S01 |
| 2018 Cadillac Escalade | 6.2 L V8 | null | 420 hp (313 kW) | 3.23 | 6000 lb (2722 kg) | null | B4-S02 |
| 2019 Chevrolet Silverado 6.2 | 6.2 L V8 | null | 425 hp (317 kW) | 3.23 | 5500 lb (2495 kg) | null | B4-S03 |

Engine torque, kerb mass and tyre size are not in any open document retrieved; ETW is a test weight (not kerb mass). The EPA lists identify a 10-gear automatic but do not name 10R80 vs 10L80 vs 10L90; the family labels follow the vehicle (Camaro 650 hp = ZL1 = 10L90), which is an inference to be confirmed. EPA N/V ratios (rpm per mph in top gear): F-150 22.8, Mustang 25.7, Expedition 21.7, Camaro 23.3, Escalade 22.3, Silverado 21.7.

## Ratios and spread

Production ratios: null (no open primary document retrieved). Gear count 10 [B4-S01..S03].

Reference only, from GM patent US 8,047,951 Fig. 3 (not confirmed as production kinematics) [B4-S04]:

| Gear | Ratio | Step (derived i_k/i_k+1) |
|---|---|---|
| R | -4.929 | |
| 1 | 4.600 | 1.556 |
| 2 | 2.957 | 1.333 |
| 3 | 2.218 | 1.167 |
| 4 | 1.900 | 1.220 |
| 5 | 1.558 | 1.270 |
| 6 | 1.227 | 1.227 |
| 7 | 1.000 | 1.263 |
| 8 | 0.792 | 1.232 |
| 9 | 0.643 | 1.073 |
| 10 | 0.599 | |

Spread (derived 4.600/0.599) = 7.68. Available final drives: see axle column above.

## Capacity and package

All null: max input torque per variant, max input speed, GVW, mass, length, housing material. Centre distance not applicable (coaxial epicyclic).

## Shift elements and actuation

Patent example (B4-S04): 4 planetary sets, 6 torque-transmitting elements (2 brakes 34 and 36, 4 clutches), three engaged per gear, no one-way clutch. Engaged elements per gear: R 36,26,30 · 1 36,26,28 · 2 34,36,28 · 3 34,36,26 · 4 34,36,32 · 5 34,26,32 · 6 34,28,32 · 7 28,30,32 · 8 34,30,32 · 9 34,28,30 · 10 34,26,30. Adjacent forward gears share two elements (checked in code). The request describes the production 10R80 as having a one-way clutch; the patent has none, so the production table is unverified. Pump, line pressure, friction material: null.

## Fluid and service

Null (Mercon ULV / Dexron ULV from the request not verified in an owner's manual).

## Efficiency, shift and durability data

Null. Argonne D3 pages are behind a bot-check and were not bypassed.

## Cost and teardown findings

Null. No EPA/FEV/ICCT 10-speed teardown found.

## Design observations

Null from open primary documents. Ford US 8,968,142 was examined and is a nine-speed design (not the 10R80).

## What the sheets will check against this pack

- Ratio-selection / vehicle check: axle ratio, ETW, rated hp and N/V ratio for six 10-speed vehicles (torque and kerb mass missing).
- S01 gear ratios, S14 planetary synthesis, S18 efficiency: nothing production-grade; only the GM patent example as a kinematic exercise.

## Conflicts and open items

See `pack_report.md`.


## Pass 2 additions (2026-10-31)

Pass 2 replaces the pass-1 statement that no production ratios, torque rating, mass or fluid data were public. Source IDs B4-S06..S13 are new (see Sources). Items read through the WebFetch summariser (S06, S07, S08) are flagged because the PDFs return HTTP 403 to direct download.

### Production ratios (3 sets that disagree in 3rd-6th gear)

| Gear | Ford 10-speed (S06, S08) | GM 10L90 kit sheet (S10) | Chevrolet Performance 10L90-E web (S09) | Step i_k/i_k+1 (Ford, derived) |
|---|---|---|---|---|
| 1 | 4.696 | 4.696 | 4.70 | 1.573 |
| 2 | 2.985 | 2.985 | 2.99 | 1.391 |
| 3 | 2.146 | 2.156 | 2.15 | 1.213 |
| 4 | 1.769 | 1.779 | 1.80 | 1.164 |
| 5 | 1.520 | 1.526 | 1.52 | 1.192 |
| 6 | 1.275 | 1.278 | 1.28 | 1.275 |
| 7 | 1.000 | 1.000 | 1.00 | 1.171 |
| 8 | 0.854 | 0.854 | 0.85 | 1.239 |
| 9 | 0.689 | 0.689 | 0.69 | 1.083 |
| 10 | 0.636 | 0.636 | 0.64 |  |

Reverse: Ford 4.866 (S06); GM not printed. Spread 1st/10th (derived): Ford 7.384; GM kit 7.384; Chevrolet web 7.344. The Ford EU Mustang sheet (S07) prints 4.70/2.99/2.15/1.77/1.52/1.28/1.00/0.85/0.69/0.64, matching Ford.

### Capacity, package, fluid (10L90 kit guide S10 unless stated)

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| max_input_torque (10L90) | 881.3 | Nm | S10, S09 | High | 650 lb-ft x 1.3558 (derived); 10R80/10L80 ratings not found |
| mass | 107.586 | kg | S10 | High | 'approximately' (237.19 lb); fluid/converter state not stated |
| planetary sets / elements | 4 simple sets; 2 brakes + 4 rotating clutches | - | S10, S09 | High | no one-way clutch mentioned |
| pump | off-axis, gear-driven, variable-vane, in valve body | - | S10 | High | line pressure, displacement not published |
| torque converter | 4-element, mechanical lock-up plate, squashed | - | S10 | High | K-factor, stall ratio, diameter not published |
| fluid | DEXRON ULV (GM P/N 19352619) | - | S10, S11, S12 | High | Ford MERCON ULV unverified |
| fill: service / overhaul / full system incl. cooler | 7.7 / 10.95 / 12.52 | L | S10 | High | 8.1 / 11.6 / 13.23 US qt |
| ZL1 track fluid change | every 15 h of track use | - | S11 | High | |

### Applications added or completed in pass 2

| Vehicle | Engine torque | Kerb mass | Tyres | Final drive | Source |
|---|---|---|---|---|---|
| 2018 Ford Mustang GT 5.0 (EU spec, 10-speed) | 529 Nm @ 4600 rpm (331 kW) | 1756 kg (fastback) | 255/40R19 F, 275/40R19 R | 3.35 | S07 |
| 2017 Camaro ZL1 (10L90) | 881 Nm (650 lb-ft; supplement prints 640 lb-ft = 868 Nm) | null | 285/30ZR20 F, 305/30ZR20 R | 2.85 (EPA) | S11, S13 |
| 2017 F-150 3.5 EcoBoost (10-speed) | 637 Nm (470 lb-ft, MY2020 spec) | null (MY2021 sheet gives 4,021-5,540 lb across configs) | 245/70R17 std (MY2021) | 3.15 / 3.31 (EPA) | S06, S08 |
| 2019 Silverado 1500 6.2 (10-speed) | null | null | not assigned | 3.23 (EPA) | S12 |

### Design observations (S10)

Case with integral bell housing; off-axis pump drive low in the case; four rotating clutches ahead of the gearsets to shorten oil feeds; squashed converter; externally mounted TCM with three speed sensors.

### Still missing

Production kinematic/engagement table, 10R80 and 10L80 torque ratings, Ford MERCON ULV spec and quantities, max input speed, length, housing material, efficiency maps, teardown cost, kerb mass for ZL1 and F-150, engine torque for Silverado 6.2.

## Sources

1 B4-S01 EPA test-car list MY2017 · 2 B4-S02 MY2018 · 3 B4-S03 MY2019 · 4 B4-S04 US 8,047,951 · 5 B4-S05 US 8,968,142 (examined, rejected). URLs, bytes and MD5 in `sources.csv`.
6 B4-S06 Ford 2020 F-150 technical specifications (read via summariser) · 7 B4-S07 Ford 2018 Mustang EU technical specification (summariser) · 8 B4-S08 Ford 2021 F-150 technical specifications (summariser) · 9 B4-S09 Chevrolet Performance 10L90-E web page · 10 B4-S10 GM Supermatic 10L90 kit instructions (PDF, 22 pp) · 11 B4-S11 Camaro High Performance supplement 2017 (PDF, 48 pp) · 12 B4-S12 Silverado 1500 owner manual 2019 (PDF, 474 pp) · 13 B4-S13 GM 2024 Camaro ZL1 press sheet (PDF, 1 p).
