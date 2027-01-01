# B10 · Porsche Taycan rear-axle two-speed transmission (shared with Audi e-tron GT)
Type: two-speed EV transmission (spur stages + shiftable planetary), rear axle · Supplier: Porsche states in-house development; ZF involvement per brief unverified · Production years: 2019- · Pack version 0.1 · Built 2026-10-31

## Applications

| Vehicle | Engine / motor | Torque (Nm) | Power (kW) | Years | Source |
|---|---|---|---|---|---|
| Porsche Taycan Turbo S (rear two-speed) | PSM front + rear | 1050 | 460 | 2019- | B10-S02 |
| Porsche Taycan Turbo (rear two-speed) | PSM front + rear | 850 | 460 | 2019- | B10-S03 |
| Audi e-tron GT quattro | PSM front + rear | 630 | 350 | 2021- | B10-S06 |
| Audi RS e-tron GT | PSM front + rear | 830 | 440 | 2021- | B10-S06 |

## Ratios and spread

Step size derived in Python: 15 / 8 = 1.875 (approximate ratios from Porsche text; overall spread equals the step because there are two gears). The brief's 15.5 and 8.05 are not found; they may come from an unretrieved source.

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| ratio_rear_first_gear | 15 | - | B10-S01 | Medium-high | 'Roughly 15 revolutions of the motor represent one revolution of the wheel' (approximate by Porsche). Brief's 15.5 NOT confirmed |
| ratio_rear_second_gear | 8 | - | B10-S01 | Medium-high | 'around 8:1 like the front axle'. Brief's 8.05 NOT confirmed |
| ratio_step_first_to_second | 1.875 | - | B10-S01 | Medium-high | DERIVED: 15/8 using the approximate values; exact ratios not public |
| ratio_front_axle | 8 | - | B10-S01 | Medium-high | Coaxial single-speed planetary 'overall ratio of approx. 8:1' to spur-gear lightweight differential |

## Capacity and package

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| wheel_torque_first_gear | 12000 | Nm | B10-S01 | Medium-high | 'almost 12,000 Nm' wheel torque; DERIVED rear motor torque ~12000/15 = 800 Nm (ignoring efficiency), not stated by Porsche |
| rear_motor_torque_peak | null | Nm |  |  | per-axle motor torque not published in sources used; only vehicle total 1,050 Nm (Turbo S launch) / 850 Nm (Turbo) |
| vehicle_max_torque_turbo_s | 1050 | Nm | B10-S02 | High | With Launch Control, both axles combined (EU model) |
| vehicle_max_torque_turbo | 850 | Nm | B10-S03 | High | Taycan Turbo; both axles |
| system_power_turbo_s | {"power_kW": 460, "overboost_kW": 560} | kW | B10-S02 | High | Overboost with Launch Control |
| system_power_turbo | {"power_kW": 460, "overboost_kW": 500} | kW | B10-S03 | High | Overboost with Launch Control |
| rear_motor_dimensions | {"active_length_mm": 210, "active_diameter_mm": 245} | mm | B10-S01 | High | Front motor 160 mm x 190 mm; hairpin stator, fill factor just under 70% vs ~45% conventional |
| inverter | {"front_turbo_s_A": 600, "front_turbo_A": 300, "efficiency_pct": 98} | mixed | B10-S01 | High | Rear inverter current not stated; 'almost 98 per cent' efficiency |
| top_speed | 260 | km/h | B10-S05;B10-S01 | High | Both Turbo and Turbo S; second gear ~8:1 enables it |
| vehicle_mass_turbo_s | 2295 | kg | B10-S05 | High | Vehicle, not transmission |
| transmission_mass | null | kg |  |  | not public in sources used |

## Shift elements and actuation

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| shift_elements | null | - |  |  | clutch/brake/dog-clutch arrangement not described in Porsche press material; brief's 'dog clutch plus multi-plate brake' is unverified |
| actuation | null | - |  |  | not public in sources used |
| shift_strategy | "Stays in first gear for a relatively long time in Sport/Sport Plus (first gear mainly used there; Launch Control available); upshift to second with a 'shift overboost' of motor power; Normal mode favours efficiency" | - | B10-S01 | High | Porsche press kit |

## Fluid and service

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| fluid_specification | null | - |  |  | not public in sources used |
| fluid_fill_quantity | null | L |  |  | not public |

## Efficiency, shift and durability data

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| efficiency_map | null | % |  |  | not public |
| recuperation_power_max | 265 | kW | B10-S01 | High | Vehicle level |
| shift_time | null | ms |  |  | not public |

## Cost and teardown findings

## Design observations

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| rear_layout | "Three shafts; two spur-gear stages give the second-gear ratio; a shiftable planetary gear set provides the additional reduction for first gear; rear module parallel to axle; controllable differential lock" | - | B10-S01 | High | Porsche press kit text |
| reason_for_two_speeds | "First gear: more acceleration from standstill (high wheel torque); long second gear: high efficiency and power reserves at very high speed, and top speed 260 km/h" | - | B10-S01;B10-S04 | High | Official stated reason |
| supplier_attribution | "Porsche states the two-speed rear transmission is 'an innovation developed by Porsche'" | - | B10-S04;B10-S01 | High | Brief says ZF supplies it; no open primary document retrieved confirming ZF as manufacturer. Conflict recorded |
| audi_etron_gt_sharing | "Audi e-tron GT quattro and RS e-tron GT: electric AWD with one PSM per axle and a two-speed transmission on the rear axle; e-tron GT quattro 350 kW/630 Nm (boost 640 Nm), RS 440 kW/830 Nm" | - | B10-S06 | High | Sharing of the unit implied by same layout; ratios not stated by Audi |
| patents | null | - |  |  | patents not searched (budget exhausted) |

## What the sheets will check against this pack

Two-speed EV sheet: ratio pair ~15 / ~8 (spread 1.875), front 8:1; wheel torque ~12,000 Nm in 1st; motor sizing (rear active length 210 mm, diameter 245 mm); reason-for-two-speeds statement. Not checkable: planetary tooth counts, clutch/brake capacity, mass.

## Conflicts and open items

1) Brief ratios 15.5 / 8.05 vs Porsche 'roughly 15' and 'around 8': Porsche approximations kept. 2) Brief says ZF; Porsche says developed by Porsche; ZF manufacture/supply not confirmed. 3) Shift elements, planetary tooth counts, transmission mass, oil, shift time, efficiency map, patents: not obtained. 4) Taycan entry/4S variants (single-speed rear on RWD base car) not retrieved.

## Sources

1. B10-S01 - The powertrain: Pure performance (Taycan press kit article, 04/09/2019) (Porsche AG Newsroom, 2019) - https://newsroom.porsche.com/en/products/taycan/powertrain-18555.html - web_page
2. B10-S02 - Technical data Taycan Turbo S (PAG_TaycanTurboS_EN) (Porsche AG, 2019) - https://newsroom.porsche.com/dam/jcr:9ca8d085-14c8-4016-a865-ad0d8d29edc1/PAG_TaycanTurboS_EN.pdf - free_from_rightsholder
3. B10-S03 - Technical data Taycan Turbo (PAG_TaycanTurbo_EN) (Porsche AG, 2019) - https://newsroom.porsche.com/dam/jcr:620c272a-70eb-4031-a63f-b771f1b58fb5/PAG_TaycanTurbo_EN.pdf - free_from_rightsholder
4. B10-S04 - World premiere of the Porsche Taycan: Sports car, sustainably redesigned (press release PI20190904e) (Porsche AG, 2019) - https://newsroom.porsche.com/dam/jcr:3db1afff-7982-4b27-9b6b-145a73b240aa/PI20190904e%20-%20World%20premiere%20of%20the%20Porsche%20Taycan_Sports%20car,%20sustainably%20redesigned.pdf - free_from_rightsholder
5. B10-S05 - Taycan Turbo S infographic (03.09.2019) (Porsche AG, 2019) - https://newsroom.porsche.com/dam/jcr:b6d3f49a-6d77-4e45-b751-cb3c9dcf8a7c/03.09.2019_PORSCHE_Infografik_Taycan_Turbo_S_v4_EN.pdf - free_from_rightsholder
6. B10-S06 - Audi e-tron GT quattro and RS e-tron GT facts and figures (AUDI AG Media Center, 2021) - https://www.audi-mediacenter.com/en/emotive-design-and-revolutionary-technologythe-audi-e-tron-gt-quattro-and-the-audi-rs-e-tron-gt-13655/facts-and-figures-13657 - web_page
