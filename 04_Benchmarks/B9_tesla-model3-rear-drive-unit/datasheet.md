# B9 · Tesla Model 3 rear drive unit (single-speed reducer)
Type: single-speed fixed-ratio EV reduction gear with rear PM motor · Supplier: Tesla (in-house) · Production years: 2017- · Pack version 0.2 · Built 2026-10-31 (pass 2)

THIN PACK: only trade-press (Low) data were reachable. The primary sources (ORNL, ANL D3, Tesla manual) are listed in sources.csv but were not retrievable in this run.

## Applications

| Vehicle | Engine / motor | Torque (Nm) | Power (kW) | Years | Source |
|---|---|---|---|---|---|
| Tesla Model 3 RWD (2017 launch, single rear motor) | rear IPM motor | 416 | 202 | 2017- | B9-S01 |

## Ratios and spread

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| final_drive_ratio_overall | {"EPA_MY2017_2018_Long_Range_RWD_and_AWD": 9.0, "EPA_MY2019_Standard_Range_Plus_Mid_Range_RWD_and_MY2020_most_AWD": 9.04, "from_tooth_counts_DERIVED": 9.0363} | - | B9-S06;B9-S07;B9-S08;B9-S09;B9-S19 | High | EPA test-car 'Axle Ratio' field (government): 9 for the 2017/2018 Long Range RWD and AWD test vehicles, 9.04 for 2019 SR/SR+/MR RWD and 2020 AWD (one 2020 AWD Performance test vehicle with 19 in wheels lists 9). Pass-1 value 9.0 came from trade press quoting the owner's manual ('9:1'). Teeth-derived 9.0363 (InsideEVs, Low) matches 9.04. The field is rounded to 0.01 so 9.0 vs 9.04 may be a rounding or a real running change; EPA does not say. |
| stage_ratios | [2.6129, 3.4583] | - | B9-S19 | Low | DERIVED in code from tooth counts: 81/31 = 2.6129, 83/24 = 3.4583, product 9.0363. Tooth counts come from a video timeline summarised by trade press (not verified against a teardown report). |

## Capacity and package

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| motor_peak_torque | 416 | Nm | B9-S01 | Low | 307 lb-ft x 1.3558 = 416.2 Nm (DERIVED conversion) for the 2017 launch RWD car; Tesla confirmed 307 lb-ft Pass 2 cross-check: DOE/AAM table gives 3669 Nm at the axle for a Model 3 EDU; /9.04 = 405.9 Nm and /9.0 = 407.7 Nm motor-equivalent (DERIVED, ignores losses); ICEM 2022 benchmark requires Tmax > 430 Nm (front-axle motor model). |
| motor_peak_power | 202 | kW | B9-S01 | Low | Article: 'Tesla says our 271 hp figure is the correct one'. 271 hp x 0.7457 = 202 kW (DERIVED, assumes mechanical hp); article also quotes 165 kW which Tesla said was not the final figure Pass 2: DOE/AAM table EDU peak power 211 kW; EPA rated horsepower for 2019 SR/SR+ RWD 282 hp = 210.3 kW, Mid Range 270 hp = 201.3 kW (DERIVED), 2017/2018 Long Range 258 hp = 192.4 kW. See key epa_test_car_data. |
| motor_type | "Interior permanent magnet (PM) synchronous motor, single-barrier V-shape rotor with iron ribs, 3 pole pairs, 54 stator slots, NdFeB magnets (BMN-52UH in the model); inverter SiC MOSFET, integrated 3-in-1" | - | B9-S10;B9-S13;B9-S12 | Medium | DOE/AAM benchmark table lists motor topology PM and SiC MOSFET inverter (Medium-high); pole/slot geometry from thesis and IEEE paper models of the Model 3 motor (Medium). InsideEVs calls the rear motor 'IPM-SynRM' (Low). The model geometry is of the Model 3 motor in general (ICEM 2022 says front-axle), not confirmed for the rear unit. |
| drive_unit_mass | 91 | kg | B9-S10 | Medium-high | AAM benchmark table, Tesla Model 3 EDU mass 91 kg (3-in-1: motor, inverter, gearbox). Electrek: whole drive unit 'just under 200 lbs' (= 90.7 kg DERIVED), consistent but Low and variant unstated. |
| gearbox_portion_mass | null | kg |  |  | not public: the DOE table gives only the whole 3-in-1 EDU mass (91 kg). |
| max_motor_speed | 18100 | rpm | B9-S11;B9-S12 | Medium | Maximum operational speed 18100 rpm used as the Model 3 benchmark requirement in two Politecnico di Torino papers (overspeed at least 20000 rpm in S12). InsideEVs: 18,447 rpm at 262 km/h (Low). Tesla-published value not retrieved. |
| max_vehicle_speed | 262 | km/h | B9-S19 | Low | 262 km/h (163 mph) at 18,447 rpm in the video summarised by InsideEVs; the vehicle variant is not stated. Implied rolling radius from the two figures and the 9.0363 ratio: 0.340 m (DERIVED). Tesla owner's manual (403) not retrieved. |

## Shift elements and actuation

## Fluid and service

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| oil_specification_and_quantity | {"rear_3DU_refill_mL": 2100, "rear_4DU_refill_mL": 2300, "front_3DU_refill_mL": 1300, "fluid_3DU_up_to_MY2023": "ATF-9 (P/N 1135241-00-A) or EDF2 (1616951-00-A), ultimately KAF1 (V1.2) (1646886-02-B or -04-B)", "fluid_3DU_MY2024_on": "KAF1 (1646886-02-A or -04-A)", "fluid_4DU": "KAF1 (V1.2)", "minimum_refill_3DU_L": 2.1} | mL | B9-S14;B9-S15 | High | Tesla service manual. Conflict resolved: the 3DU drain-and-refill page tells the technician to fill the measure container with 2300 mL so the oil pump can dispense the full 2.1 L without drawing air (leave under 200 mL); the minimum refill of the rear drive unit is 2.1 L, matching Fluids and Capacities (2100 mL). The 2300 mL figure is the container volume, not the capacity. 4DU capacity is 2300 mL. |

## Efficiency, shift and durability data

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| efficiency_map | null | % |  |  | not public. The DOE report's drive-cycle efficiencies (about 94 to 96 %) belong to AAM's own simulated motor with a 22.93:1 reduction, not to the Tesla unit, and are not recorded. |

## Cost and teardown findings

## Design observations

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| gear_tooth_counts | {"input_shaft": 31, "countershaft_gear": 81, "countershaft_pinion": 24, "ring_gear": 83} | teeth | B9-S19 | Low | From a teardown video timeline as summarised by InsideEVs; not stated which unit (rear 3DU assumed from the 9.0363 ratio matching EPA). Gear module, helix angle and face width not public. |
| centre_distances | null | mm |  |  | not public in sources retrieved; no teardown report or drawing with scale was found. Tooth counts exist (gear_tooth_counts) but module and helix angle do not. |
| bearings_arrangement | null | - |  |  | not public in sources retrieved (Munro and A2Mac1 reports are commercial). |
| patents | null | - |  |  | no Tesla drive-unit patent identified: the one search hit (US 12,162,343, 'Drive module with improved efficiency') is a BorgWarner patent and is not a Tesla design. |

## What the sheets will check against this pack

Single-speed EV reducer sheet: overall ratio 9:1 (Low, to be replaced by ORNL/Tesla exact value). Nothing else is usable for tooth counts, centre distance or efficiency yet.

## Conflicts and open items

1) Article quotes 165 kW (kW) and 271 hp; Tesla said 271 hp is final; converted 202 kW. 2) Everything else null: tooth counts, stage split, masses, oil, efficiency, max rpm. 3) Next step on the user's machine: fetch Tesla owner's manual specs (B9-S02), ORNL AMR EDT087 decks 2019-2022 and ANL D3 pages (B9-S03/S04) in a browser.


## Pass 2 additions (2026-10-31)

Pass 2 fills 7 pass-1 nulls (stage ratios, motor type, drive-unit mass, tooth counts, oil, max motor speed, max vehicle speed), upgrades the overall ratio to EPA data and adds 8 keys. Sources B9-S06..S20 (15 added). Hashed files: EPA xlsx x4, DOE/OSTI 2499794 PDF (463 pp), three Politecnico di Torino PDFs. The full EPA table is in key epa_test_car_data of data.json (10 test vehicles). Derived numbers (computed in code): stage ratios 81/31 = 2.6129 and 83/24 = 3.4583, product 9.0363; implied rolling radius 0.340 m from 262 km/h at 18,447 rpm; 3669/9.04 = 405.9 Nm; 200 lb = 90.7 kg; 211/91 = 2.32 kW/kg.

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| edu_doe_benchmark | {"integration": "3-in-1", "inverter": "SiC MOSFET", "motor_topology": "PM", "nominal_dc_bus_V": 350, "edu_peak_power_kW": 211, "max_output_torque_axle_Nm": 3669, "edu_mass_kg": 91, "edu_volume_L": 37.8, "motor_inverter_volume_L_estimate": 18.8, "power_density_kW_per_L": 11.2, "power_per_mass_kW_per_kg_DERIVED": 2.32} | mixed | B9-S10 | Medium-high | Reference columns: I-PACE 147 kW, 3146 Nm, 93.4 kg, 30.8 L. Basis (measured or catalogue) and Model 3 variant not stated. The 350 V bus value is as printed. |
| epa_test_car_data | [{"model_year": 2017, "model": "Tesla Model 3 Long Range", "drive": "2-Wheel Drive, Rear", "test_vehicle_id": "3R217-R00012", "axle_ratio": 9.0, "N_V_ratio": 116.1, "ETW_lb": 4250.0, "ETW_kg_DERIVED": 1928.0, "rated_hp": 258.0, "rated_kW_DERIVED": 192.4, "source": "B9-S06"}, {"model_year": 2018, "model": "Tesla Model 3 Long Range AWD", "drive": "All Wheel Drive", "test_vehicle_ ... | mixed | B9-S06;B9-S07;B9-S08;B9-S09 | High | All distinct Tesla Model 3 rows in the EPA test-car lists MY2017-MY2020 (test vehicle, axle ratio, ETW, N/V, rated hp). ETW lb x 0.45359237 = kg and hp x 0.7457 = kW are DERIVED. N/V is 116.1 (speed per rpm ratio) for every Model 3 row. Later MY2021+ lists not read. Caution: for AWD rows the meaning of Rated Horsepower is not stated (the 2018 Long Range AWD shows 252 hp, below the 258 hp RWD), so only RWD rows are compared with motor power; the 487 hp row is the 2020 Performance at vehicle level. |
| motor_geometry_model | {"pole_pairs": 3, "stator_slots": 54, "stator_outer_diameter_mm": 225, "rotor_outer_diameter_mm": 149.9, "airgap_mm": 0.7, "stack_length_mm": 134, "stator_core": "M270-35A", "magnet": "BMN-52UH", "total_motor_mass_model": 34.8848, "flux_linkage_PM_Vs": 0.067, "characteristic_current_A": 896, "imax_Apk": 1404, "dc_link_V": 231} | mixed | B9-S12;B9-S13 | Medium | FEA model parameters of the Model 3 motor from Politecnico di Torino (SyR-e baseline built from the Vepco/MotorXP analysis). Mass unit not printed in the thesis (model active parts, probably kg). The paper ICEM 2022 lists stack <132 mm and Imax <1414 A where the later papers use 134 mm and 1404 A. |
| motor_fea_power_curve | {"peak_kW": 217, "kW_at_max_speed_18100rpm": 176} | kW | B9-S12 | Medium | FEA result for the Model 3 motor at 231 V and 1404 Apk, PM 80 degC; modelled, not measured. Compares with DOE/AAM 211 kW EDU and EPA 282 hp = 210 kW. |
| motor_requirements_polito | {"Tmax_Nm_over": 430, "Pmax_kW_over": 192, "nmax_rpm_over": 18100, "nbase_rpm_over": 4200, "Vdc_V_under": 231, "Imax_Apk_under": 1414, "stator_D_mm_under": 225, "stack_L_mm_under": 132, "PM_mass_kg_under": 1.8} | mixed | B9-S11 | Medium | Requirement list the authors derived from a Model 3 front-axle motor analysis; not Tesla-published. Pmax > 192 kW equals 258 hp (EPA, MY2017/18 Long Range) = 192.4 kW, a numerical coincidence worth checking. |
| rear_unit_oil_system | "Electric oil pump bolted to the 3DU (two bolts), spin-on oil filter (63.5 mm socket), oil-to-coolant heat exchanger (plate stack), breather; oil drained by removing the oil pump; fill plug" | - | B9-S15;B9-S16;B9-S17 | High | Tesla service manual; 3DU oil pump 5 Nm + 20 deg, oil filter 3 Nm + 135 deg (3DU drain page), fill plug 15 Nm. Oil-cooled stator is stated only in the InsideEVs video timeline (Low). |
| service_torque_values_Nm | {"3DU_oil_pump_bolts": "5 Nm + 20 deg", "3DU_oil_filter": "3 Nm + 135 deg", "3DU_fill_plug": 15, "4DU_drain_plug": 15, "4DU_fill_plug": 15, "3DU_inverter_to_gearbox_bolts_x12": 12.5, "3DU_3phase_terminal_bolts_x3": 11.5} | Nm | B9-S18;B9-S15 | High | Tesla service manual (lb-ft values omitted). |
| drive_unit_variants | "3DU: Model years up to 2023 (rear fluid ATF-9/EDF2, 2100 mL); 3DU MY2024 on: KAF1; 4DU: newer unit with KAF1 (V1.2), 2300 mL, bulkhead resolver connector; front 3DU 1300 mL" | - | B9-S14 | High | Names 3DU and 4DU as used in the service manual; Tesla does not explain the codes there. |

## Sources

1. B9-S01 - Here's What We Learned From the Tesla Model 3 Owner's Manual (Collin Woodard, MotorTrend/Automobile Magazine, 2017) - https://www.automobilemag.com/news/heres-what-we-learned-from-the-tesla-model-3-owners-manual/ - web_page
2. B9-S02 - Tesla Model 3 Owner's Manual (specifications chapter) (Tesla, Inc., 2024) - https://www.tesla.com/ownersmanual/model3/en_us/ - free_from_rightsholder
3. B9-S03 - Argonne D3 database, Tesla Model 3 test data pages (anl.gov/taps) (Argonne National Laboratory, 2018) - https://www.anl.gov/taps/downloadable-dynamometer-database - web_page
4. B9-S04 - ORNL/DOE VTO Annual Merit Review, Electrical Performance, Reliability Analysis, and Characterization (EDT087), 2019-2022 editions (Burress) (Oak Ridge National Laboratory, 2020) - https://www.energy.gov/eere/vehicles/annual-merit-review-presentations - public_domain
5. B9-S05 - Munro & Associates Tesla Model 3 teardown material (Munro & Associates, 2018) -  - paywalled_cited
6. B9-S06 - EPA Data on Cars used for Testing Fuel Economy, MY2017 test-car list (17tstcar-2018-05-30.xlsx) (US EPA, 2018) - https://www.epa.gov/sites/default/files/2018-06/17tstcar-2018-05-30.xlsx - public_domain
7. B9-S07 - EPA test-car list MY2018 (18tstcar-2018-10-24.xlsx) (US EPA, 2018) - https://www.epa.gov/sites/default/files/2018-10/18tstcar-2018-10-24.xlsx - public_domain
8. B9-S08 - EPA test-car list MY2019 (19tstcar-2020-10-02.xlsx) (US EPA, 2020) - https://www.epa.gov/sites/default/files/2020-10/19tstcar-2020-10-02.xlsx - public_domain
9. B9-S09 - EPA test-car list MY2020 (20tstcar-2021-03-02.xlsx) (US EPA, 2021) - https://www.epa.gov/sites/default/files/2021-03/20tstcar-2021-03-02.xlsx - public_domain
10. B9-S10 - Electrification 2021 Annual Progress Report (DOE/EE-2614), project I.2.5 AAM Low Cost HRE-Free 3-in-1 EDU, Table I.2.5.1, report page 231 (PDF page 267) (US DOE Vehicle Technologies Office (OSTI 2499794), 2022) - https://www.osti.gov/servlets/purl/2499794 - public_domain
11. B9-S11 - Design of IPM Synchronous Machines Using Fast-FEA Corrected Design Equations (ICEM 2022) (P. Ragazzo, G. Dilevrano, S. Ferrari, G. Pellegrino, Politecnico di Torino (IEEE accepted manuscript), 2022) - https://iris.polito.it/bitstream/11583/2972548/1/2022124952.pdf - self_archived
12. B9-S12 - High-speed IPM Motors with Rotor Sleeve: Structural Design and Performance Evaluation (IEEE WEMDCD 2023) (J. Binder, M. Silvagni, S. Ferrari, B. Deusinger, A. Tonoli, G. Pellegrino, Politecnico di Torino (IEEE accepted manuscript), 2023) - https://iris.polito.it/retrieve/handle/11583/2978293/640175 - self_archived
13. B9-S13 - High-speed IPM motors for traction application (Master thesis) (Roberto Acquaviva, Politecnico di Torino, 2023) - https://webthesis.biblio.polito.it/29169/1/tesi.pdf - self_archived
14. B9-S14 - Model 3 Service Manual (2017-2023): Fluids and Capacities (Tesla, Inc., 2026) - https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-E7469E86-090D-4A12-842C-7AAD00446096.html - web_page
15. B9-S15 - Model 3 Service Manual: Gearbox Fluid - Rear Drive Unit (3DU) (Drain and Refill) (Tesla, Inc., 2026) - https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-411B3CD5-2F03-465F-A72C-3E1B68EA7F76.html - web_page
16. B9-S16 - Model 3 Service Manual: Oil Pump - Rear Drive Unit (3DU) (Remove and Replace) (Tesla, Inc., 2026) - https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-83A0AB75-4A1A-4839-8B1B-76CD1C09D125.html - web_page
17. B9-S17 - Model 3 Service Manual: Filter - Oil - Rear Drive Unit (Remove and Replace) (Tesla, Inc., 2026) - https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-E393DF7D-AA1D-462E-9333-BB8A93125EF4.html - web_page
18. B9-S18 - Model 3 Service Manual: Torque Specifications - Rear Drive Unit (Tesla, Inc., 2026) - https://service.tesla.com/docs/Model3/ServiceManual/en-us/GUID-E2D56CB3-D3F7-4A28-9B61-2D5AF6423E6A.html - web_page
19. B9-S19 - Check Out Tesla Model 3/Model Y's Modular Electric Drive Units (InsideEVs; summary of a teardown video timeline) (InsideEVs, 2021) - https://insideevs.com/news/518692/tesla-model-3y-drive-units/ - web_page
20. B9-S20 - Tesla Model 3 teardown: electric powertrain (Electrek) (Electrek, 2018) - https://electrek.co/2018/07/26/tesla-model-3-teardown-electric-powertrain/ - web_page
