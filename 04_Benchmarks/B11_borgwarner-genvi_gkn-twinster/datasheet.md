# B11 · BorgWarner GenV/GenVI AWD coupling and GKN Twinster
Type: electro-hydraulic multi-plate AWD coupling (BorgWarner) and twin-clutch rear drive (GKN) · Pack version 0.2 · Built 2026-10-31 (pass 2)

Pass 2: BorgWarner GenVI mechanism and weight claims, Haldex Gen3-Gen5 pressures, JTEKT ITCC benchmark data, Honda i-VTM4 capacity, GKN Twinster applications and the Focus RS / Evoque figures are now filled. BorgWarner and GKN still publish no torque capacity, plate count, absolute mass or millisecond response figure.

## Applications

| Vehicle | Engine / motor | Torque (Nm) | Power (kW) | Years | Source |
|---|---|---|---|---|---|
| Range Rover Evoque (L551) multi-plate AWD (supplier per brochure not named) | various | None | None | 2019- | B11-S02 |
| BorgWarner CTV demonstration vehicle (rear differential side unit) | n/a | None | None | 2016 | B11-S01 |
| Ford Focus RS (2016-) with GKN Twinster rear drive | 2.3 L EcoBoost petrol | 440 | 258 | 2016- | B11-S21;B11-S22 |
| Range Rover Evoque (MY2014) with GKN PTU disconnect and Twinster rear drive module | not stated | null | null | 2014- | B11-S18;B11-S19 |
| Opel/Vauxhall Insignia Grand Sport and Sports Tourer AWD (Twinster) | not stated | null | null | 2017- | B11-S20 |
| Lincoln Continental, Lincoln MKZ, Cadillac XT5, Buick LaCrosse (GKN Twinster) | not stated | null | null | not stated | B11-S20 |
| Lynk & Co 01 (BorgWarner electro-hydraulic AWD coupling, integrated ECU) | not stated | null | null | 2018- | B11-S15 |
| Volkswagen Crafter (BorgWarner AWD coupling, two versions) | not stated | null | null | 2018- | B11-S16 |
| Honda Pilot 2023 (fourth generation) with second-generation i-VTM4 | not stated | null | null | 2023- | B11-S17 |
| Honda Pilot 2015 (third generation) with first-generation i-VTM4 | not stated | null | null | 2015- | B11-S17 |
| VW Golf, Audi TT, Skoda Octavia, Seat Toledo (Haldex Gen4) | not stated | null | null | not stated | B11-S10 |

## Ratios and spread

## Capacity and package

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| coupling_torque_capacity_genV_genVI | 3600 | Nm | B11-S10 | Low | Haldex Gen5 coupling: maximum torque on the rear axle 3600 N*m, 'corresponding to engine torque up to 380 N*m' (Lviv paper). Basis (axle, coupling or clutch) is unclear. BorgWarner publishes no capacity for GenV/GenVI in S05, S13, S15, S16. Honda i-VTM4 (a different supplier design) is 3,000 Nm (S17); the two are not like-for-like. |
| coupling_mass | null | kg |  |  | absolute mass not public. Relative only: GenVI actuator system >40 % lighter than previous generations (S05) and about 15 % lighter than a conventional AWD coupling (S05, S13); see keys genVI_weight_reduction_*. |
| ctv_mass | 13 | kg | B11-S01 | High | 'net weight of just 1 3 kg' (text spacing artefact of '13 kg'); BorgWarner compact torque vectoring unit, not a coupling |
| ctv_dimensions | {"length_to_driveshaft_mm": 183, "height_mm": 207, "width_mm": 198} | mm | B11-S01 | High | Spacing artefacts in PDF read as 183/207/198 |
| ctv_torque_vectoring_capacity | 1000 | Nm | B11-S01 | High | 'torque vectoring capacity of up to 1 000 Nm' |
| twinster_torque_capacity | null | Nm |  |  | not public: no GKN document read gives a capacity (S18, S19, S20 contain none; gknautomotive.com product pages were Cloudflare-blocked). |
| twinster_mass | null | kg |  |  | absolute Twinster mass not public. Focus RS: AWD system adds 60 kg of which 25 kg rear axle (S22, Low; key focus_rs_awd_added_mass). |

## Shift elements and actuation

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| coupling_friction_plates | null | - |  |  | not public: no BorgWarner or Haldex document read gives a plate count. S05 says only 'wet multi-disc clutch'. |
| coupling_actuation_borgwarner | "GenVI: patented centrifugally controlled 6-piston axial pump that creates and controls pressure (pressure is set by motor speed via centrifugal levers and a steel-ball check valve), driven by an in-house BLDC motor with integrated ECU. GenV: same centrifugal pump without accumulator, filter or control valve, brushed DC motor (patent embodiment). Gen4: electric pump + accumulator + control valve. Gen1 (1998): pump driven by front/rear speed difference." | - | B11-S05;B11-S13;B11-S23 | High | Replaces the pass-1 indirect CTV statement. |
| twinster_clutch_plates | null | - |  |  | not public: GKN says 'independent wet multi-plate clutch' per wheel (S18), no count. |

## Fluid and service

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| coupling_oil | null | - |  |  | not public for BorgWarner couplings. Workshop rule of thumb only (key haldex_service_rule_of_thumb, Low). |
| twinster_oil | null | - |  |  | not public. |

## Efficiency, shift and durability data

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| coupling_response_time | null | ms |  |  | not public as a number for GenV/GenVI: BorgWarner claims 'best-in-class response times' (S13, S15, S16) and says GenVI response improves through motor-controller flow control (S05) without any ms value. Related figures: Haldex Gen III full lock in 150 ms (S10, key haldex_gen3_full_lock_time). |
| twinster_response_time | 60 | ms | B11-S22 | Low | Focus RS clutches go 'from release to fully locked in just 0.06 seconds' (carsales, trade press). A maker-sourced figure is the Evoque disconnect-to-reconnect time, 300 ms (key twinster_disconnect_reconnect_time, S19), a different event. |

## Cost and teardown findings

## Design observations

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| coupling_control_strategy_claims | "Pre-emptive: operates independently of the front/rear speed difference and can give full locking torque at any speed (S13, S15, S16). Torque level selectable over the vehicle network, reacts to ESP requests (S05). ECO mode: motor fully shut off when no torque transfer is needed, shut-off valve for lubrication flow into the plate pack to cut churning (S05). Three control architectures: independent node, smart actuator on request of a main ECU, motor-only actuator (S05)." | - | B11-S05;B11-S13;B11-S15;B11-S16 | High | Maker statements; no quantitative control law published. |
| ctv_internals | {"sun_gears": 2, "sun_teeth": 76, "planet_gears": 12, "planet_teeth": [19, 21], "wet_clutches": 6, "actuator": "reversible CEH with annular hydraulic pistons"} | mixed | B11-S01 | High | Six concentric planet shafts each with a small wet clutch; inactive when no pressure applied |
| twinster_description | "Evoque (L551 brochure): electronically controlled multi-plate clutch shares torque front/rear, up to 100% of engine torque to opposite axle; Driveline Disconnect runs FWD when cruising; Active Driveline adds rear torque vectoring with two rear clutches that can both lock (S02). GKN (2014 Evoque): PTU with synchroniser and brake upstream of the PTU hypoid gears; TWINSTER rear drive module drives each rear wheel through an independent wet multi-plate clutch; both disconnect the driveline; module also acts as an electronic differential combining drive vectoring and limited-slip (S18). Twinster is more compact than a conventional rear differential (S20)." | - | B11-S02;B11-S18;B11-S20 | High | Supplier attribution (GKN) is now from maker text (S18, S19, S20), no longer from Wikipedia. |
| applications_confirmed | "GKN Twinster: Range Rover Evoque and Land Rover Discovery Sport platform, Lincoln Continental and MKZ, Cadillac XT5, Buick LaCrosse, Ford Focus RS, Opel/Vauxhall Insignia Grand Sport and Sports Tourer (S20). BorgWarner electro-hydraulic coupling: Lynk & Co 01 (S15), VW Crafter (S16). Honda i-VTM4: Pilot 2015, 2023 (S17)." | - | B11-S20;B11-S15;B11-S16;B11-S17 | High | Replaces the pass-1 statement that Focus RS / Cadillac Twinster use was not verified. Note: the pass-1 brief wording "Cadillac XT4" is not supported; GKN names XT5. |
| patents | [{"number": "US 8,708,123 B2", "title": "Hydraulic pump assembly", "assignee": "BorgWarner TorqTransfer Systems AB", "priority": "2009-10-06", "granted": "2014-04-29", "relevance": "axial-piston pump with centrifugal levers as overflow valve, six pistons in embodiment; matches the centrifugal-pump description in S05"}] | - | B11-S23 | Medium-high | No GKN Twinster patent located; patents are not searched exhaustively. |

## What the sheets will check against this pack

AWD coupling sheet: GenVI pump architecture (6 pistons, 3 centrifugal levers), Haldex Gen4/Gen5 pressure levels (0.39/9.8/4.4 MPa), the 150 ms Gen3 lock time, Honda i-VTM4 3,000 Nm and the 70 %/100 %/2.7 % vectoring figures are the only quantitative benchmarks; none is a BorgWarner-published capacity. Torque-vectoring gear-set sheet: CTV unit data (13 kg, 1,000 Nm, 19/21/76-tooth gears) and the TV dual clutch (2,600 Nm per clutch). Clutch-drag sheet: JTEKT ITCC drag data (pilot clutch 5 % alone, 83-88 % after cam amplification; Gen3 about 50 % lower drag at or below 0 degC; low-drag ITCC -94 %). Still to fill: GenV/GenVI capacity, plate count, mass, response in ms; Twinster capacity, plates, mass, oil.

## Conflicts and open items

1) The study guide was read in pass 2 and used only as a finding aid; guide-cited documents not retrieved (Honda TLX 1,200 Nm and Magna Actimax pages, Koyo ITCC catalogue whose Japanese text did not render, BorgWarner 2014 Huracan and 2015 one-million-GenV releases which now return 404, GKN Focus RS page which is Cloudflare-blocked) are NOT merged. 2) Focus RS: engine torque 439 Nm (carsales) vs 440 Nm (Mobility Engineering); rear share up to 70 % (carsales) vs 70 % called typical of other systems and 95 % seen in testing (Mobility Engineering); both trade press. 3) Haldex Gen5 3,600 Nm axle torque (Lviv paper) is of unclear basis and is not a BorgWarner-published capacity. 4) JTEKT paper prints both 83 % and 88 % for amplified pilot-clutch drag. 5) JTEKT says ITCC Gen1 developed 1997; the guide says 1998. 6) Several values come from the WebFetch summariser (S19-S23): re-check on the user's machine. 7) Remaining nulls: GenV/GenVI capacity, plates, response ms, absolute mass, oil; Twinster capacity, plates, mass, oil.


## Pass 2 additions (2026-10-31)

Pass 2 adds 31 new keys and fills 4 pass-1 nulls (torque capacity as a Low figure, control strategy, Twinster response, patents). 19 sources added (B11-S05..S23). S05-S12 are PDFs downloaded, verified and hashed; S13-S18 are web pages read locally; S19-S23 were read through the WebFetch page summariser (no local copy, no MD5). JTEKT ITCC and Honda i-VTM4 are other suppliers' designs recorded as benchmarks, not as BorgWarner or GKN data. Derived: implied first-generation i-VTM4 capacity 3000/1.4 = 2143 Nm.

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| genV_genVI_pump | "6-piston axial pump, piston drum with three centrifugal levers (preferred) acting as the pressure relief valve; pump speed sets pressure via a steel ball in the check valve. Patent embodiment: relief opens at about 40 bar example, DC brush motor, recalibration against two reference points." | - | B11-S05;B11-S23 | High | S05 gives the mechanism, S23 the embodiment numbers (40 bar example) - consistent with the Lviv paper Gen5 relief 4.4 MPa (key haldex_gen5_relief_pressure). |
| genVI_motor_and_ecu | "In-house brushless DC motor: wet rotor (no dynamic radial seal), dry stator and ECU, sensorless control with optional position sensor; ECU integrated on the actuator, stator and ECU diameters aligned; ECO mode with unlimited start/stop capability" | - | B11-S05;B11-S13 | High |  |
| genVI_weight_reduction_vs_previous_generations | 40 | % (more than) | B11-S05 | High | Actuator system, "more than 40% over previous generations", Graph 1 indexed to GenI 1998 = 100 |
| genVI_weight_reduction_vs_conventional_coupling | 15 | % (approx.) | B11-S05;B11-S13 | High | "approximately 15%" lighter than a conventional AWD coupling |
| genV_production_rate | 1500000 | units/year (more than) | B11-S05 | High | "more than 1.5 million GenV couplings per year" as of the 2020 paper; Gen1 hydraulic actuation introduced 1998 |
| borgwarner_generation_history | {"Gen1": "1998, hydraulic actuation, pump driven by front/rear speed difference", "Gen4": "speed-driven pump removed; electric pump, accumulator and control valve; pressure sensor no longer needed", "Gen5": "accumulator, filter and pressure control valve removed; centrifugal piston pump", "Gen6": "BLDC motor, integrated ECU, optional ECO mode"} | - | B11-S05 | High | Source describes Gen1, Gen4, Gen5, GenVI (no Gen2/Gen3 text) |
| tvdc_capacity_per_clutch | 2600 | Nm | B11-S14 | High | BorgWarner torque-vectoring dual-clutch for EVs: two clutches (inner and outer) replace the differential, two reversible GenVI actuators, disconnect feature, SOP first half 2022 for a major global OEM. Not an AWD coupling but a GenVI-actuated twin-clutch. |
| haldex_gen3_full_lock_time | 150 | ms | B11-S10 | Medium | Full locking within 150 ms; electric pump allows pre-locking before wheel slip (PreX); Gen3 developed for Land Rover Freelander 2, later Volvo |
| haldex_gen4_pressures | {"feed_pressure_MPa": 0.39, "feed_pump_active_from_rpm": 400, "relief_valve_MPa": 9.8, "accumulator_bar_approx": 30} | mixed | B11-S10;B11-S11 | Medium | Feed 0.39 MPa, 400 rpm and relief 9.8 MPa from S10 (Medium); accumulator about 30 bar from the workshop article S11 (Low). The two describe different pressures, not a conflict. |
| haldex_gen5_relief_pressure | 4.4 | MPa | B11-S10 | Medium | Relief valve opens above 4.4 MPa; pump calibrated at 0 and 4.4 MPa. Patent example 40 bar (S23) is consistent. |
| haldex_function_off_oil_temperature | 100 | degC | B11-S10 | Medium | Gen IV coupling functions switch off above 100 degC oil temperature (overheat protection) |
| haldex_gen2_engagement | "Engages within about 90 degrees of wheel slip; 90/10 front/rear converts to 50/50" | - | B11-S12 | Low | Workshop article; Gen1-2 are speed-difference pump designs |
| haldex_gen4_braking_behaviour | "Working pressure 0 % under braking; handbrake opens the coupling" | - | B11-S11;B11-S10 | Low | S11 workshop article (0 %), S10 (handbrake opens coupling) |
| haldex_service_rule_of_thumb | {"fluid_interval": "about every 3 years or 30,000 miles", "filter_interval": "every 4 years (time is the key factor)"} | - | B11-S12 | Low | Article author's rule of thumb and a repair-manual caution; the article says the Volvo interval varies by model and year. Not a maker-published figure. |
| itcc_generations | {"Gen1_developed": 1997, "Gen2_released": 2004, "twin_ITCC_on_market": "2010-11", "Gen3_mass_produced_since": 2013} | year | B11-S06;B11-S07 | Medium-high | Supplier technical journal. The project guide says ITCC since 1998; the paper says developed in 1997. |
| itcc_gen3_vs_gen2 | {"drag_torque_at_or_below_0C": "about -50 % max", "control_torque_temperature_dependence": "improved about 85 %", "changes": "crowning of inner plate lands (tens of micrometres), micro-groove outer plates, synthetic-base lubricant; Gen2 added DLC coating on the electromagnetic clutch and a special lubricant, allowing fewer plates"} | - | B11-S06;B11-S07 | Medium-high | Different coupling family (electromagnetic pilot) from BorgWarner; useful for clutch-drag checks |
| itcc_pilot_clutch_drag_share | {"pilot_clutch_alone_pct": 5, "after_cam_amplification_pct": [83, 88]} | % | B11-S06 | Medium-high | The paper itself prints both 83 % and 88 % for the amplified share (internal inconsistency) |
| itcc_drag_test_range | {"temperature_degC": [-40, 120], "slip_speed_rpm": [0, 300]} | mixed | B11-S06 | Medium-high | Drag-torque rig range, fig. 4 axis |
| itcc_low_drag | {"drag_reduction_pct": 94, "fuel_index_improvement_pct": 1.7, "means": "catch tank, spiral-grooved input shaft, return spring cancelling cam thrust"} | - | B11-S08 | Medium-high | Fuel index gain is for a 2WD highway case per JTEKT |
| itcc_high_response | {"actuation_time_reduction_pct": 54, "integrated_differential_unit_ms": [80, 45]} | - | B11-S08 | Medium-high | 80 -> 45 ms reading follows the project guide; extracted text prints "8045 ms" |
| awd_on_demand_fuel_penalty_breakdown | {"rotational_loss_share_pct": 80, "bearings_seals_pct": 42, "rear_differential_pct": 20, "PTU_pct": 20, "added_mass_pct": 18, "inertia_pct": 0.01} | % | B11-S07 | Medium-high | Share of the extra fuel an on-demand AWD uses over 2WD in highway mode; figures as printed (rotational parts sum to 82, printed total 80 %) |
| itcc_fr_based | {"housing_mass_vs_conventional_pct": -10, "temperature_sensor": true, "first_for_FR_based_4WD": true} | - | B11-S09 | Medium-high | Housing about 10 % lighter; clutch with highly heat-resistant friction material |
| twin_itcc | "Coupling on each side of the rear axle with no differential gears; differential rotation absorbed by the clutches" | - | B11-S07 | Medium-high | Market launch November 2010 |
| honda_ivtm4_gen1 | {"max_rear_share_pct": 70, "max_to_one_rear_wheel_pct_of_rear": 100, "rear_overdrive_pct": 2.7, "layout": "torque-transfer unit at the transaxle + rear drive unit with two hydraulic clutch packs (one per rear wheel), electric motor driving one hydraulic pump per pack, two linear solenoids", "introduced": "2015 third-generation Pilot"} | - | B11-S17 | High |  |
| honda_ivtm4_gen2_capacity | 3000 | Nm | B11-S17 | High | 2023 Pilot (fourth generation): rear differential handles 40 % more torque, 30 % faster response. DERIVED implied first-generation capacity = 3000/1.4 = 2143 Nm (not stated by Honda). |
| honda_atts_1997 | "Active Torque Transfer System, 1997 Prelude Type SH: up to 80 % of engine torque to the outside wheel, outside wheel overdriven up to 15 %" | - | B11-S17 | High | Earlier generation, cited for context |
| focus_rs_twinster_torque_split | {"max_rear_share_pct": 70, "max_to_one_rear_wheel_pct_of_rear": 100} | % | B11-S22 | Low | carsales: up to 70 % rearwards, up to 100 % of that to either side. Conflict: SAE Mobility Engineering (S21) calls 70 % typical for other systems and reports upwards of 95 % to the rear of the RS in extreme testing; neither is a Ford document. Honda quotes the same 70/100 for i-VTM4 (S17). |
| focus_rs_rear_overspeed | 2 | % | B11-S21 | Low | Rear overspeed 2 % relative to front (trade press, Mobility Engineering) |
| focus_rs_hydraulic_update_rate | 100 | Hz | B11-S21 | Low | "software updates the hydraulic control settings 100 times per second" |
| focus_rs_awd_added_mass | {"total_kg": 60, "of_which_rear_axle_kg": 25} | kg | B11-S22 | Low | Mass added by the AWD system over the front-drive Focus (carsales) |
| twinster_disconnect_reconnect_time | 300 | ms | B11-S19;B11-S18 | High | Evoque: reconnects "within 300 milliseconds" when traction needed; disconnects in steady-state driving above 22 mph; fuel consumption reduction up to 11.4 % depending on model |

## Sources

1. B11-S01 - Compact Torque Vectoring Technology (BorgWarner Knowledge Library 2016) (John Barlage, BorgWarner PowerDrive Systems, 2016) - https://www.borgwarner.com/docs/default-source/default-document-library/2016_whitepaper_compact-torque-vectoring-opens-up-new-possibilities_en.pdf?sfvrsn=770bcd3c_15 - free_from_rightsholder
2. B11-S02 - New Range Rover Evoque Brochure (L551) (Jaguar Land Rover, 2019) - http://cab.jaguarlandrover.com.edgesuite.net/L551/New-Range-Rover-Evoque-Brochure-1L5512010000BGBEN01P.pdf - free_from_rightsholder
3. B11-S03 - 06_Guides/awd-torque-couplings-study-guide.md (this reference, 2026) -  - web_page
4. B11-S04 - Haldex/BorgWarner AWD Gen1-Gen5 product pages (legacy borgwarner.com/en/Haldex-AWD/products/Pages) (BorgWarner, None) - http://www.borgwarner.com/en/Haldex-AWD/products/Pages/Haldex-Gen5.aspx - free_from_rightsholder
5. B11-S05 - BorgWarner Next Generation AWD Actuators (Knowledge Library 2020) (C. Mansson, M. Ranaker, P. Soderberg, BorgWarner PowerDrive Systems, 2020) - https://www.borgwarner.com/docs/default-source/default-document-library/next-generation-awd-actuators.pdf - free_from_rightsholder
6. B11-S06 - Development of Third-Generation Electronically Controlled AWD Coupling with New High-Performance Electromagnetic Clutch (JTEKT Engineering Journal 1011E) (JTEKT, 2014) - https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf - free_from_rightsholder
7. B11-S07 - AWD trends and twin ITCC (JTEKT Engineering Journal 1013E) (JTEKT, 2016) - https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf - free_from_rightsholder
8. B11-S08 - Low-drag and high-response ITCC (JTEKT Engineering Journal 1017E) (JTEKT, 2020) - https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf - free_from_rightsholder
9. B11-S09 - ITCC for FR-based 4WD vehicles (JTEKT Engineering Journal 1019E, new-product note) (JTEKT, 2023) - https://www.jtekt.co.jp/e/engineering-journal/assets/1019/1019e_11.pdf - free_from_rightsholder
10. B11-S10 - Comparative analysis of the structure and operating properties of the fifth-generation electronically controlled Haldex coupling (Ukrainian, Visnyk Lviv Polytechnic) (B. I. Kindratskyi, O. Yu. Peleshchyshyn, Lviv Polytechnic National University, 2014) - https://science.lpnu.ua/sites/default/files/journal-paper/2017/jun/3509/vnulpdm20147886.pdf - open_access
11. B11-S11 - VW Haldex 4Motion Generation IV (workshop article, VCDS tests) (Augie Ferron (automotivetechinfo.com reprint), 2019) - https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf - open_access
12. B11-S12 - Volvo (DEM) and Haldex: history, function, diagnosis and repairs (Volvo Tech Tips 20) (automotivetechinfo.com reprint (trade article), 2018) - https://automotivetechinfo.com/wp-content/uploads/2018/04/Volvo-DEM-and-Haldex.pdf - open_access
13. B11-S13 - Brushless DC Motor Brings Amazing Performance to BorgWarner's New AWD Coupling (22 Aug 2019) (BorgWarner, 2019) - https://www.borgwarner.com/newsroom/press-releases/2019/08/22/brushless-dc-motor-brings-amazing-performance-to-borgwarner-s-new-awd-coupling - web_page
14. B11-S14 - BorgWarner Develops Innovative Torque-Vectoring Dual-Clutch System for Electric Vehicles (28 Oct 2019) (BorgWarner, 2019) - https://www.borgwarner.com/newsroom/press-releases/2019/10/28/borgwarner-develops-innovative-torque-vectoring-dual-clutch-system-for-electric-vehicles - web_page
15. B11-S15 - BorgWarner's Latest AWD Coupling Delivers Dynamic Driving Experience for Lynk & Co 01 (25 Jun 2018) (BorgWarner, 2018) - https://www.borgwarner.com/newsroom/press-releases/2018/06/25/borgwarner-s-latest-awd-coupling-delivers-dynamic-driving-experience-for-lynk-co-01 - web_page
16. B11-S16 - BorgWarner Provides Leading All-wheel Drive Coupling for the New Volkswagen Crafter (25 Jan 2018) (BorgWarner, 2018) - https://www.borgwarner.com/newsroom/press-releases/2018/01/25/borgwarner-provides-leading-all-wheel-drive-coupling-for-the-new-volkswagen-crafter - web_page
17. B11-S17 - Honda i-VTM4 All-Wheel Drive (Honda America newsroom) (American Honda Motor Co., 2023) - https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive - web_page
18. B11-S18 - GKN Driveline Helps the 2014 Range Rover Evoque Achieve Greater Agility with Superior Fuel Economy (reprint of GKN release) (AI Online (GKN Driveline release), 2013) - https://www.ai-online.com/gkn-driveline-helps-the-2014-range-rover-evoque-achieve-greater-agility-with-superior-fuel-economy - web_page
19. B11-S19 - GKN Automotive: Range Rover Evoque (company insight page) (GKN Automotive, 2013) - https://gknautomotive.com/de/company/insights/range-rover-evoque - web_page
20. B11-S20 - GKN's Twinster provides intelligent all-wheel drive torque vectoring for new Opel Insignia (18 Apr 2017) (GKN Automotive, 2017) - https://gknautomotive.com/en/media-centre/news-releases/2017/gkns-twinster-provides-intelligent-all-wheel-drive-torque-vectoring-for-new-opel-insignia - web_page
21. B11-S21 - Focus RS AWD with GKN Twinster (SAE Mobility Engineering article) (SAE Mobility Engineering (trade publication), 2016) - https://www.mobilityengineeringtech.com/component/content/article/42635-sae-ma-01879 - web_page
22. B11-S22 - Ford Focus RS: full tech details (carsales) (carsales.com.au, 2016) - https://www.carsales.com.au/editorial/details/ford-focus-rs-full-tech-details-100948 - web_page
23. B11-S23 - US 8,708,123 B2 Hydraulic pump assembly (BorgWarner TorqTransfer Systems AB) (BorgWarner TorqTransfer Systems AB (Nilsson, Herven, Dahlstrom, Severinsson), 2014) - https://patents.google.com/patent/US8708123 - web_page
