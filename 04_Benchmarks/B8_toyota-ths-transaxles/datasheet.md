# B8 · Toyota Hybrid System transaxles (P-series: 2010 Prius reference, 4th-gen Prius, Camry A25A-FXS, RAV4 variant)
Type: power-split eCVT, THS II, planetary power split plus MG2 reduction · Supplier: Toyota (Aisin not stated in sources) · Production years: 2009- (reference) / 2015- (multi-axis) · Pack version 0.1 · Built 2026-10-31

NOTE ON DESIGNATION: the brief calls the 4th-gen Prius transaxle 'P710'. No open document read here states the P-codes. The generation naming in the SAE paper titles (compact class 2016, mid-size 2018, mid-size SUV 2020; B8-S09/10/11) suggests the Prius/Corolla class, Camry class and RAV4 class are separate transaxle families. The designations were NOT verified; tooth counts are for the 2010 Prius (ORNL) only. The 4th-gen/P710/P810 tooth counts are not public in the sources reachable.

## Applications

| Vehicle | Engine / motor | Torque (Nm) | Power (kW) | Years | Source |
|---|---|---|---|---|---|
| 2010 Toyota Prius (ZVW30) - reference generation, ORNL test car | 1.8 L (not stated in ORNL report) | None | 60 | 2009-2015 | B8-S01 |
| 4th-gen Toyota Prius (2015-) 'multi-axis' transaxle | 1.8 L VVT-i 72 kW @5200 | 142 | 53 | 2015- | B8-S04;B8-S02 |
| Toyota Camry Hybrid XV70 (A25A-FXS), FWD | 2.5 L 131 kW @5700 | 221 | 88 | 2017- | B8-S06 |
| 2.0 L TNGA THS II hybrid (vehicles not named on source page) | 2.0 L Dynamic Force | None | 80 | 2018- | B8-S05 |
| RAV4 Hybrid / E-Four (P810 per brief): only the rear-axle E-Four claim is public here | not retrieved | None | None | 2018- | B8-S08 |

## Ratios and spread

Derived in Python from the 2010 Prius tooth counts: rho = 78/30 = 2.600; MG2 reduction 58/22 = 2.6364; counter 55/54 = 1.0185; final 77/24 = 3.2083; ring-to-diff 3.2677; MG2-to-diff 8.615; engine-to-diff at MG1 stopped 2.360; ring share of engine torque 0.7222. No stepped gears exist (eCVT), so there are no step sizes.

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| power_split_planetary_teeth | {"sun": 30, "ring": 78, "pinion": 23, "n_planets": 4} | teeth | B8-S01 | High | Table 2.6. Check: sun+2*pinion=76 vs ring 78, so tooth data imply profile shift or the report has a transcription slip; flag for S14 |
| power_split_ratio_rho | 2.6 | - | B8-S01 | High | DERIVED: rho = Zr/Zs = 78/30 |
| power_split_torque_share_ring | 0.7222 | - | B8-S01 | High | DERIVED: engine torque to ring = Zr/(Zs+Zr); MG1 reaction share = 1 - this = 0.2778 |
| mg2_reduction_planetary_teeth | {"sun": 22, "ring": 58, "pinion": 18, "n_planets": 5, "carrier": "fixed to housing"} | teeth | B8-S01 | High | Table 2.6 / Fig 2.59. sun+2*pinion=58 OK. Camry column reads 23/57/18 (does not close: 23+36=59) |
| mg2_reduction_ratio | 2.636 | - | B8-S01 | High | Stated 2.636 = 58/22 (sun input, ring output, carrier fixed). Derived check 2.6364 |
| counter_gear_teeth | {"drive_on_ring": 54, "driven": 55} | teeth | B8-S01 | High | Ring-gear external drive gear 54 meshes with counter driven 55 |
| final_gear_teeth | {"drive": 24, "driven": 77} | teeth | B8-S01 | High | Table 2.6 (Camry column 23/80). Text gives (77/24)x(55/54) |
| ring_to_differential_ratio | 3.268 | - | B8-S01 | High | Table 2.6 total deceleration ratio 3.268 (text 3.27). DERIVED check 3.2677 |
| mg2_to_differential_ratio | 8.615 | - | B8-S01 | High | DERIVED: 2.636 x 3.268 (MG2 shaft to differential ring input side, before tyre) |
| engine_to_differential_ratio_mg1_locked | 2.36 | - | B8-S01 | High | DERIVED: ring/diff 3.268 divided by ring speed per carrier speed (1+Zs/Zr = 1.3846) at MG1 speed 0; geometric mechanical point, not an ECVT gear |
| final_drive_total_to_wheels_options | null | - |  |  | single ratio only; tyre-size-dependent overall ratio and market final-drive options not found in open sources |
| ecvt_ratio_range | null | - |  |  | continuously variable by MG1 speed; no published range |
| camry_a25a_motor_reduction_ratio | 3.389 | - | B8-S06 | High | Published 'Motor reduction ratio 3.389'; same figure printed for 'Differential gear ratio'. Possible duplication in the spec sheet; meaning not defined there |
| camry_a25a_differential_ratio | 3.389 | - | B8-S06 | High | As above |

## Capacity and package

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| transaxle_axes_2010 | 3 | - | B8-S01 | High | 2010 Prius and 2007 Camry: three gear axes; 2004 Prius had four (chain coupling) |
| mg2_2010_rating | {"peak_power_kW": 60, "peak_torque_Nm": 207, "max_speed_rpm": 13500} | mixed | B8-S01 | High | Table 2.1 published specs; Table 4.1 lists torque 205 Nm (internal conflict, 207 kept). Report notes 60 kW as tested 18 s rating |
| mg1_2010_rating | {"peak_power_kW": 42} | kW | B8-S01 | High | Table 2.1 'Generator specifications 42 kW'; torque and speed not published |
| mg2_2010_dc_link_voltage_max | 650 | V | B8-S01 | High | Boost converter to 650 Vdc max (201.6 V battery) |
| mg2_2010_mass | 36.7 | kg | B8-S01 | High | Motor assembly incl. casing and cooling system (Table 4.1); stator 15.99 kg, rotor 6.7 kg, motor 22.69 kg active |
| transaxle_mass_2010 | null | kg |  |  | not given in ORNL/TM-2010/253; see 2017 Prius value |
| transaxle_mass_2017_prius | 78.4 | kg | B8-S02 | High | '78.4 kg total transaxle mass, as received' (4th-gen Prius, ORNL slide 17); fluid and mounted components not stated |
| transaxle_length_change_4thgen | -47 | mm | B8-S02 | Medium-high | Toyota claim as quoted by ORNL: length shorter by 47 mm vs previous generation |
| mg2_2017_prius_rating | {"peak_power_kW": 53, "max_speed_rpm": 17000, "dc_link_V": 600} | mixed | B8-S02 | High | ORNL slide 19 (published ratings); torque not stated. Toyota UK also gives 53 kW (S04) |
| mg2_2017_prius_mechanical | {"stator_mass_kg": 11.4, "rotor_mass_kg": 6.8, "slots": 48, "poles": 8, "stack_mm": 59.7, "hairpin_winding": true} | mixed | B8-S02 | High | Stack 2.35 in / 2.4 in lamination; hairpin conductor ~0.150 x 0.088 in |
| camry_a25a_mg2 | {"peak_power_kW": 88, "peak_torque_Nm": 202, "max_voltage_V": 650} | mixed | B8-S06 | High | AC synchronous PM; system power 160 kW (215 bhp) with engine 131 kW |
| mg2_2L_THS2_rating | {"peak_power_kW": 80, "peak_torque_Nm": 202} | mixed | B8-S05 | High | Page text 'Maximum motor output 80kw (109PS)'; vehicle not named |
| rear_e_four_torque_increase | 30 | % | B8-S08 | High | New E-Four rear-axle (electric) total torque +30% vs previous; rear motor data not given |

## Shift elements and actuation

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| oil_pump_type | "Trochoid pump (label on ORNL Fig. 2.52); patent adds mechanical pump (MOP) plus an assist pump" | - | B8-S01;B8-S07 | Medium-high | Displacement and line pressure not public |
| mg_cooling_2010 | "Oil circulation plus separate ethylene-glycol/water loop" | - | B8-S01 | High | Motor cooled by oil circulation and glycol; inverter on glycol loop |
| park_mechanism | "Cycloidal gear driven by 12-8 switched-reluctance motor engages notches on ring-gear unit" | - | B8-S01 | High | 2010 Prius transaxle |

## Fluid and service

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| fluid_specification | null | - |  |  | not obtained from an open primary document (Toyota owner/service manual text not retrieved); forum copies not used |
| fluid_fill_quantity | null | L |  |  | not public in sources used |
| service_interval | null | km |  |  | not public in sources used |

## Efficiency, shift and durability data

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| transaxle_loss_reduction_claim_4thgen | 20 | % | B8-S03;B8-S04 | High | 'approximately 20 percent' mechanical-loss reduction vs previous Prius (manufacturer claim, not measured) |
| transaxle_loss_reduction_claim_2L_THS2 | 25 | % | B8-S05 | High | 'Loss reduced by more than 25%' for the 2.0 L system (manufacturer claim) |
| mg2_2010_peak_efficiency | 96 | % | B8-S01 | High | Measured at 650 Vdc, 4500-6500 rpm; >88% over large area; map is Fig 3.11 (figure only) |
| inverter_2010_efficiency | 99 | % | B8-S01 | High | Measured >99% above 4500 rpm and ~30 Nm at 650 V (Fig 3.12) |
| mg2_efficiency_map | "Published as contour figures (Figs 3.11-3.18) at 230/500/650 V; numeric grid not in report text" | - | B8-S01 | High | Digitise from figures or request ORNL data; MG1 map not published |
| transaxle_mechanical_efficiency_measured | null | % |  |  | ORNL tested motor+inverter, not the gear train; ANL D3 page not retrievable |
| mg2_continuous_rating_2010 | {"50kW_5000rpm_50C_coolant_s_to_150C_stator": 274, "25kW_5000rpm_50C_coolant_min_approx_to_150C_stator": 25, "25kW_3000rpm_50C_coolant_min_approx_to_150C_stator": 6, "60kW_4000rpm_s_to_150C_stator": 18} | mixed | B8-S01 | High | ORNL thermal-duration tests; report states no standard exists for HEV continuous/peak ratings |

## Cost and teardown findings

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| cost_teardown | null | USD |  |  | no EPA/FEV transaxle cost found in sources used |

## Design observations

| Item | Value | Unit | Source | Confidence | Note |
|---|---|---|---|---|---|
| mg_layout_4thgen | "MG1 and MG2 on separate axes; planetary MG2 speed reducer replaced by parallel gears; final reduction gear on MG2 axis" | - | B8-S03;B8-S04;B8-S02 | High | Toyota press plus ORNL teardown note 'Motor and generator no longer located on same axis' |
| patent_layout_axes | "Axis 1: engine, one-way brake, power split planetary (sun to MG1, carrier input, ring with external drive gear); Axis 2: counter shaft (driven gear 13 and drive gear 16 to differential ring); Axis 3: MG2 with reduction gear 17; differential axis" | - | B8-S07 | Medium-high | US 9,688,132 Fig. 1 description. Toyota patent in this family; not claimed to be the exact production P-series layout |

## What the sheets will check against this pack

S01 ratios: ring-to-diff 3.268, MG2-to-diff 8.615. S14 planetary synthesis: 30/78/23 (4 planets) and 22/58/18 (5 planets), including the 76 vs 78 closure question. S18 efficiency: MG2 96% peak and inverter >99%. Mass and torque-density: 78.4 kg (2017 transaxle, as received), MG2 36.7 kg (2010).

## Conflicts and open items

1) P-code designations unverified (see top). 2) ORNL Table 2.1 gives 207 Nm, Table 4.1 gives 205 Nm for MG2. 3) ORNL planetary rows do not close geometrically (30+2x23=76 vs 78; Camry 23+2x18=59 vs 57). 4) Camry UK spec prints 3.389 for both motor reduction and differential. 5) Not public in reachable sources: P610/P710/P810 tooth counts, transaxle fluid spec and quantity (Toyota ATF WS is widely cited on forums but no open primary document was read), 2010 transaxle mass, MG1 torque/speed rating, ANL D3 data (page blocked, 403), numeric efficiency maps, ratio options per market, A2Mac1/SAE content (paywalled_cited).

## Sources

1. B8-S01 - Evaluation of the 2010 Toyota Prius Hybrid Synergy Drive System (ORNL/TM-2010/253) (Burress, Campbell, Coomer, Ayers et al., Oak Ridge National Laboratory, 2011) - https://info.ornl.gov/sites/publications/files/Pub26762.pdf - public_domain
2. B8-S02 - Electrical Performance, Reliability Analysis, and Characterization (EDT087), 2017 DOE VTO Annual Merit Review (Burress, T., Oak Ridge National Laboratory, 2017) - https://www.energy.gov/sites/prod/files/2017/06/f34/edt087_burress_2017_o.pdf - public_domain
3. B8-S03 - Toyota Unveils Advanced Technologies in the All-New Prius (press release 13 Oct 2015) (Toyota Canada, 2015) - https://media.toyota.ca/en/releases/2015/toyota-unveils-advanced-technologies-in-the-all-new-prius.html - web_page
4. B8-S04 - Toyota Introduces Advanced Technologies for the Fourth Generation Prius (media release 13 Oct 2015) (Toyota Motor Europe / Toyota UK media, 2015) - https://media.toyota.co.uk/?p=16844 - web_page
5. B8-S05 - 2.0-liter Toyota Hybrid System (THS II), Toyota's New Powertrain (TNGA) (Toyota Motor Corporation (global.toyota), 2018) - https://global.toyota/en/mobility/tnga/powertrain2018/ths2/ - web_page
6. B8-S06 - Toyota Camry Hybrid Technical Specifications (Ref 210222M) (Toyota (UK) Media, 2021) - https://media.toyota.co.uk/wp-content/uploads/sites/5/2021/03/1614162882210222MCamryTechSpec.pdf - free_from_rightsholder
7. B8-S07 - US 9,688,132 B2 Hybrid vehicle (Toyota; Nishimine et al.; filed 2015-11-19) (Toyota Jidosha Kabushiki Kaisha / USPTO, 2017) - https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9688132 - open_access
8. B8-S08 - New Dynamic Torque Vectoring AWD and E-Four 4WD Systems (Toyota Motor Corporation (global.toyota), 2018) - https://global.toyota/en/mobility/tnga/powertrain2018/4wd/ - web_page
9. B8-S09 - Development of New Hybrid Transaxle for Compact-Class Vehicles (SAE 2016-01-1163) (Toyota authors, SAE International, 2016) - https://saemobilus.sae.org/content/2016-01-1163 - paywalled_cited
10. B8-S10 - Development of New Hybrid Transaxle for Mid-Size Vehicle (SAE 2018-01-0429) (Toyota authors, SAE International, 2018) - https://saemobilus.sae.org/content/2018-01-0429 - paywalled_cited
11. B8-S11 - Development of New Hybrid Transaxle for Mid-Size Sports Utility Vehicles (SAE 2020-01-0850) (Toyota authors, SAE International, 2020) - https://saemobilus.sae.org/content/2020-01-0850 - paywalled_cited
12. B8-S12 - Argonne D3 2017 Toyota Prius Prime test data page (Argonne National Laboratory, 2017) - https://www.anl.gov/taps/d3-2017-toyota-prius-prime - web_page
