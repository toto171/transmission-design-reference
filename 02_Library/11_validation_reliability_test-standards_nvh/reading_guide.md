# Collection 11: validation, reliability, test standards and NVH (L11-001 to L11-059)

## 1. What the collection covers

59 verified open documents (about 284 MB in total). They serve calculation sheets S02 (duty cycle and load spectrum), S25 (reliability and DVP), S21 (NVH screening) and S19 (thermal and test data). German-language Stuttgart theses (15 files) carry much of the method content because the open English literature on transmission test planning is thin.

| Sub-topic | IDs | What is there |
|---|---|---|
| Reliability statistics and test planning | L11-001 to L11-015 | Success run, Bayesian success run, Weibull handbooks and tutorials, accelerated test planning, Weibull shape parameter, measured gear fatigue lives |
| Load spectrum, damage accumulation, duty cycles | L11-016 to L11-025 | Miner and Haibach damage, torque-time to load collective, customer usage, WLTP GTR 15, Indian driving cycle data |
| FMEA | L11-026 to L11-029 | MIL-STD-1629A, NASA FMEA ground rules, a wind-turbine FMEA example, an automotive FMEA practice study |
| Rigs, test procedures, thermal and efficiency data | L11-030 to L11-038 | FZG rigs, NASA full-scale transmission test procedure, measured automatic transmission data, loss-rig designs, transmission thermal model, rattle rig, adaptive driveline bench |
| Failure modes and failure analysis | L11-039 to L11-041 | Failure appearance vs mechanism, a helicopter transmission failure analysis, oil-debris monitoring of pitting |
| NVH: rattle, clonk, whine, housing, psychoacoustics | L11-042 to L11-059 | Stuttgart rattle theses, Chalmers rattle and clonk theses, NASA gear noise data, housing radiation, whine prediction chain, sound-quality metrics, Ohio State gear dynamics theses |

## 2. Ten documents to read first

1. **L11-011** Dazer 2019 (German): the fullest open treatment of Bayesian success-run planning with calculated life as prior knowledge. Start here for sample size and test time (S25).
2. **L11-009** Weidler 2005 (German): acceleration factors for compressing a gearbox endurance programme. The core of test-time compression (S02, S25).
3. **L11-008** Maisch 2007 (German): a full reliability-oriented test concept for commercial-vehicle transmissions, from field load data to verification (S02, S25).
4. **L11-002** NIST Handbook chapter 8: compact reference for Weibull fitting, acceleration models and zero-failure plans (S25).
5. **L11-015** Cameron and Krantz 2022: 950 gear pitting tests fitted with a three-parameter Weibull; shows why B1 and B10 extrapolation depends on the minimum-life term (S25).
6. **L11-016** Kissling, duty cycles and measured torque-time data: how to turn a measurement into a rainflow load spectrum for gear rating (S02).
7. **L11-018** Vietze, Pellkofer, Stahl: linear Miner versus Haibach and nonlinear damage accumulation for gears (S02).
8. **L11-032** NASA TP-3265: a complete full-scale gearbox test procedure with speed and torque steps, temperature control and failure criteria (S25, S19).
9. **L11-042** Ryborz 2003 (German): the reference study of rattle and clatter in car and truck transmissions with measured drag torque and backlash effects (S21).
10. **L11-054** Bihr et al., Gear Noise Prediction in Automotive Transmissions: the chain from loaded tooth contact and transmission error to housing response and radiated noise (S21).

Also worth early reading: L11-003 (MIL-HDBK-338B, full handbook), L11-023 (GTR 15, WLTC definition), L11-048 (DCT clonk validation), L11-049 (Lim and Singh housing acoustics review).

## 3. Which documents give calibration numbers

Measured data or numerical parameters:
- **L11-033** Bujold, Ford C4 transmission test (385 pages): measured efficiency, losses and oil temperatures of a production automatic. Sister reports exist on NTRS (NASA CR-159882, CR-165181, CR-165510).
- **L11-015** measured gear fatigue lives and fitted Weibull parameters; **L11-013** Weibull shape parameter versus load level and failure mechanism; **L11-014** Weibull test data handling and sample size.
- **L11-041** oil-debris mass versus pitting progression.
- **L11-050** radiated gearbox noise versus contact ratio, helix angle, load and speed; **L11-051** NASA gear noise programme overview.
- **L11-023** WLTC speed-time definition and shift prescription; **L11-024** and **L11-025** Indian real-world driving statistics (average speed, idle share, MIDC comparison); **L11-022** plug-in hybrid usage statistics.
- **L11-034**, **L11-035**, **L11-036**: loss-rig designs and a transmission thermal model with measured temperatures (S19).
- **L11-044**, **L11-045**, **L11-047**: measured rattle behaviour against oil, idler-gear decoupling and geartrain backlash.

Methods only (no transferable constants): L11-001, L11-004 to L11-012, L11-016 to L11-021, L11-026 to L11-029, L11-052 to L11-059.

## 4. Gaps and what is in cited_not_held.csv

- **AIAG-VDA FMEA Handbook, SAE J1739, IEC 60812**: paywalled (C11-001 to C11-003). Open substitutes are MIL-STD-1629A, the NASA ground rules and the Chalmers study of AIAG-VDA practice. No open DFMEA of an automotive gearbox was found; the wind-turbine FMEA (L11-028) is only a format example. DVP&R templates were not found.
- **Rainflow standard ASTM E1049, ISO 6336-6, Haibach's book, IEC 61649**: paywalled (C11-004, C11-006, C11-007, C11-016). L11-016 and L11-018 describe the same methods.
- **Gear failure terminology AGMA 1010 and ISO 10825**: paywalled (C11-008, C11-009). L11-039 maps appearances to mechanisms; the Gear Technology archive holds more articles that were not added for reasons of count.
- **Shift-quality objective rating (AVL-DRIVE) and shift robots**: no open paper found (C11-017, C11-018). Clonk rating is partly covered by L11-048.
- **EPA, NHTSA, ORNL, ANL durability programmes**: nhtsa.gov and rosap.ntl.bts.gov returned 403 and the OSTI search did not surface a transmission durability report; EPA cycle data is an HTML page (C11-020, C11-021). Only the NASA/DOE tests (L11-033) fill this role.
- **FVA test methods and power-recirculating rigs beyond FZG**: no open FVA document; only L11-030 and L11-031 describe FZG rigs.
- **MIDC official definition (ARAI AIS-137)**: links returned 404 (C11-019).
- **Ohio State GearLab transmission-error and rattle theses**: OhioLINK search is disallowed for automated access, so only two dissertations found through other results are held (L11-058, L11-059). TUM mediaTUM theses were not reached.
- **French HAL rattle, whine and reliability theses**: 12 high-value items (C11-024 to C11-035) are listed in cited_not_held.csv as blocked by a bot check; they would add rattle regimes, tooth-finishing noise and the FZG thermal model.
- **SAE J1266, J1948, J2998**: the scopes could not be confirmed from open sources, so the rows (C11-011 to C11-013) only flag them for the coordinator. J2807 (tow rating) is listed with its known scope.
- **Psychoacoustics of gear noise specifically**: only a rotorcraft sound-quality study (L11-057) was found; it supplies the metric set (loudness, sharpness, tonality) but not gear-specific targets.
