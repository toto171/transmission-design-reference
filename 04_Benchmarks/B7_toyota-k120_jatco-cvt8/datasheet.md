# B7 · Toyota Direct Shift-CVT (K120) and Jatco CVT8 (JF016E / JF017E)

Belt CVTs, transverse FWD · Toyota Motor Corporation / JATCO Ltd · Production years: Toyota announced Feb 2018; JF016E in production in Rogue MY2021 (Oct 2020) through Destinator (Jul 2025); start year of CVT8 not in retrieved documents · Pack version 0.1 · Built 2026-10-31

Coverage: the Jatco JF016E is documented from Jatco's own technical journal (spec tables, centre distance, torque, mass). The Toyota unit is covered only qualitatively - Toyota's pages print spread, belt angle and relative gains but no spec table, launch-gear ratio, final drive, torque or mass.

## Applications
Torque of the engines is not printed in the Jatco or Toyota pages (null). Jatco applications: Nissan Rogue MY2021 (PR25 engine), Nissan Serena (MR20, Dec 2022), Mitsubishi Destinator (1.5 l turbo, Jul 2025), Renault Duster 4WD, Mitsubishi Outlander. Toyota: the 2.0 l Dynamic Force engine with the Direct Shift-CVT (vehicle not named in the retrieved release).

## Ratios and spread
**Toyota Direct Shift-CVT (K120):** ratio spread 7.5 (Toyota, "class-leading ... for the 2.0-liter class", S02); launch gear raises spread by 15 % (S01); launch-gear ratio, end ratios, final drive: not public in retrieved documents.

**Jatco CVT8 JF016E:** pulley ratio range 2.631 to 0.378, "ratio coverage" 7.0 printed (derived 2.631/0.378 = 6.96); previous Jatco CVT 6.0 (S03, S04). Reverse reduction 0.745.

| Application | Torque cap. (Nm) | TC (mm) | Pulley ratios | Reverse | Final gear ratio | Length (mm) | Mass wet (kg) | Source |
|---|---|---|---|---|---|---|---|---|
| Nissan Rogue MY2021 | 250 | 236 | 2.631-0.378 | 0.745 | 5.694 | 362.3 | 94.0 (2WD) / 94.8 (4WD) | S05 |
| Renault Duster (4WD) | 250 | 235 | 2.631-0.378 | not printed | 5.694 | 375.2 | 95.2 (4WD) | S06 |
| Mitsubishi Outlander | 250 | 236 | 2.631-0.378 | 0.745 | 5.694 | 362.3 | 94.0 (2WD) / 94.8 (4WD) | S06 |
| Nissan Serena (Dec 2022) | 250 | 236 | 2.631-0.378 | 0.745 | 5.385 | 358.8 | 95.1 (2WD) / 95.6 (4WD) | S07 |
| Mitsubishi Destinator (2025) | 250 | 236 | 2.631-0.378 | 0.745 | 6.386 | 372.2 | 93.2 | S08 |

| Derived overall ratio (pulley x printed final) | Value |
|---|---|
| Rogue/Outlander/Duster final 5.694: low (2.631 x 5.694) | 14.98 |
| same: high (0.378 x 5.694) | 2.152 |
| Serena 5.385: low | 14.17 |
| Serena 5.385: high | 2.036 |
| Destinator 6.386: low | 16.8 |
| Destinator 6.386: high | 2.414 |

Derived overall ratios do not include the torque-converter ratio (not a fixed ratio). They are computed in Python from printed numbers.

## Capacity and package
| Item | Toyota Direct Shift-CVT | Jatco JF016E | Jatco JF017E |
|---|---|---|---|
| Torque capacity | null (not public) | 250 Nm (S04-S08, High) | 380 Nm (S04, High) |
| Mass | null | 93.2-95.6 kg wet by application (High) | null |
| Belt / chain | belt, angle 11 to 9 deg (S01); maker null | steel belt, maker not named (S04) | chain belt, maker not named (S04) |
| Pulley centre distance | null | 173 mm (S07, Medium-high) | null |
| Torque converter | n/a (launch gear) | 235-236 mm | null |
| Overall length | null | 358.8-375.2 mm by application | null |
| Housing material | null | null | null |

## Shift elements and actuation
- Toyota: launch gear (gear drive from standstill), belt used only for higher ratios, gear-to-belt changeover with AT-derived control (S01, S02); narrower belt angle (9 deg vs 11 deg), smaller pulleys with 40 % lower inertia, 20 % faster shifting.
- Jatco CVT8: torque converter, forward/reverse clutch with planetary reduction, steel-belt variator, two-tier control valve with 8 spool valves (12 before), small-discharge oil pump (S03, S04). Clamping-force control: hydraulic pressure on each pulley via the control valve; logic and pressures not public.
- Jatco CVT8 HYBRID: motor replaces converter; dry engine clutch inside the motor; forward/reverse clutch re-used as launch clutch (S04).

## Fluid and service
Not public in retrieved documents: CVT Fluid FE / NS-3, quantities, intervals (owner's manuals not retrieved). Jatco says CVT8 uses a "newly developed low viscosity oil" (S03).

## Efficiency, shift and durability data
- Toyota claim: +6 % fuel economy vs the previous CVT; launch gear improves belt efficiency at low ratios (no figure) (S01).
- Jatco CVT8: friction down about 40 % vs conventional Jatco CVT (in-house, 2.0-2.5 L class, US combined mode) (S03). The >90 % efficiency and -30 % mechanical loss claims in the JTR22 article belong to the CVT-X, not the CVT8 (S07).
- ANL dynamometer data and Eindhoven/Bosch pushbelt efficiency theses: not retrieved.

## Cost and teardown findings
EPA/FEV CVT teardown not located. About 500 components in the CVT8, about 300 reviewed for friction reduction (S03, Medium).

## Design observations
- Toyota places the launch gear ahead of the belt so the belt only works at higher ratios, which lowers belt load and allows smaller belt and pulleys.
- Jatco widens coverage from 6.0 to 7.0 by a smaller pulley shaft diameter and a belt reshaped for a small wrap diameter instead of bigger pulleys; the successor CVT-X uses a chain, 8.2 coverage and shaft distance 180 mm (S07).

## What the sheets will check against this pack
- CVT ratio-range / coverage sheet: Jatco 2.631-0.378 (coverage 7.0) with reverse and final per application; Toyota spread 7.5 only.
- Variator geometry sheet: Jatco CVT8 centre distance 173 mm; Toyota - nothing.
- Torque-capacity and mass checks: Jatco 250 / 380 Nm and 93-96 kg wet; Toyota none.
- Clamping-force, efficiency and cost sheets: no quantitative data.

## Conflicts and open items
See pack_report.md: Toyota spread 7.5 vs brief 7.68; belt angle 9 deg vs brief 11 deg; Jatco final ratio varies with application (5.385 / 5.694 / 6.386).

## Sources
1. B7-S01 - Direct Shift-CVT: A New Type of Continuously Variable Transmission (TNGA powertrain page) - Toyota Motor Corporation (global.toyota), 2018 - https://global.toyota/en/mobility/tnga/powertrain2018/cvt/index.html (web_page, web_page)
2. B7-S02 - Toyota Announces New Powertrain Units Based on TNGA (news release) - Toyota Motor Corporation (global.toyota), 2018 - https://global.toyota/en/newsroom/corporate/21179861.html (web_page, web_page)
3. B7-S03 - Jatco CVT8 (JF016E/JF017E) - product information - JATCO Ltd, n.d. - https://www.jatco.co.jp/english/products/cvtat/cvt8.html (web_page, web_page)
4. B7-S04 - JATCO Products brochure (jatco_products_e.pdf) - CVT8 pages - JATCO Ltd, n.d. - https://www.jatco.co.jp/wp-jatco/wp-content/themes/JATCO/assets/document/jatco_products_e.pdf (free_from_rightsholder, brochure)
5. B7-S05 - JATCO Technical Review No.20 (JTR20_EN) - Introducing the Jatco CVT8 (JF016E) for the Nissan Rogue (journal p.129) - JATCO Ltd, 2020 - https://www.jatco.co.jp/wp-jatco/wp-content/themes/JATCO/assets/document/review/english/2020/JTR20_EN.pdf (free_from_rightsholder, technical_paper)
6. B7-S06 - JATCO Technical Review No.21 (JTR21_EN) - Introducing the Jatco CVT8 (JF016E) for the Renault Duster and Mitsubishi Outlander (journal p.138-139) - JATCO Ltd, 2021 - https://www.jatco.co.jp/wp-jatco/wp-content/themes/JATCO/assets/document/review/english/2021/JTR21_EN.pdf (free_from_rightsholder, technical_paper)
7. B7-S07 - JATCO Technical Review No.22 (JTR22_EN) - Development of a new CVT featuring high efficiency and wide ratio coverage (CVT-X, journal p.74-77) and Introducing the Jatco CVT8 (JF016E) for the Nissan Serena (p.146) - JATCO Ltd, 2022 - https://www.jatco.co.jp/wp-jatco/wp-content/themes/JATCO/assets/document/review/english/2022/JTR22_EN.pdf (free_from_rightsholder, technical_paper)
8. B7-S08 - JATCO Technical Review (2025) - Introducing the Jatco CVT8 (JF016E) for the Mitsubishi DESTINATOR (journal p.59) - JATCO Ltd, 2025 - https://www.jatco.co.jp/wp-jatco/wp-content/themes/JATCO/assets/document/review/english/2025/JTR25_13_EN.pdf (free_from_rightsholder, technical_paper)
9. B7-S09 - ANL Downloadable Dynamometer Database (D3) - Toyota Corolla / Nissan Rogue / Altima CVT test data - Argonne National Laboratory, n.d. - https://www.anl.gov/es/reference/downloadable-dynamometer-database (web_page, government_report)
