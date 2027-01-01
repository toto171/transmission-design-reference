# S27 technology roadmap register

Version 0.1.0 (SPEC v0.1), built 2026-11-08. Generated from roadmap.json by s27_roadmap.render_md(); edit the JSON, not this file. Each row: date, source IDs, confidence. A value no held source gives is a GAP-nn text, not a number.

## Technology trends

### 2026

- **TRD-007** [High] status: current
  - architecture: BEV (all)
  - metric: electric car sales share, 2025
  - market: global
  - direction: electric car sales exceeded 20 million in 2025, about one quarter of new cars; Europe 28 %, China nearly 55 %, US just under 10 %
  - note: Context for the single-speed volume case; not a transmission metric.
  - sources: L12-074 (pdf p. 10)
- **TRD-010** [Medium] status: current
  - architecture: India: manual, AMT, CVT, DCT
  - metric: transmission mix in new passenger cars
  - market: India
  - direction: the CAFE 2027 draft lists a 6-speed-or-higher transmission as an eligible technology (1.0 g CO2/km each, 5 % fuel-efficiency improvement criterion); ICCT names automated manual and continuously variable transmissions among the near-term efficiency measures
  - gap: GAP-04: no held source gives the India manual / AMT / CVT / DCT share; SIAM's statistical profile is cited-not-held (C13-013) and the SIAM annual report L13-027 holds no transmission table. The SPEC example 'manual share still dominant in entry segments' is not stated here.
  - note: BACKLOG 293.
  - sources: L13-020 (pdf p. 6 (Table 1.3, row 4)); L13-029 (pdf p. 9); C13-013 (cited, not held)

### 2025

- **TRD-001** [High] status: current
  - architecture: all (US light-duty fleet)
  - metric: speed count and CVT share, MY2024
  - market: US
  - direction: 6-speed transmissions fell from a 60 % peak (MY2013) to 8 % (MY2024); 8-speed is the largest single category (33 % of MY2024 vehicles); non-hybrid CVTs and transmissions of nine or more speeds each exceed 20 %
  - leaders: 8-speed automatics (most popular since MY2019); 10-speed lock-up with diesels (MY2024)
  - note: Replaces the SPEC example 'speed counts plateaued (8-10 AT, 7-8 DCT)' (BACKLOG 265): the source gives shares, not a plateau; no 'plateau' figure is stated here.
  - sources: L12-012 (pdf p. 82 (printed p. 76))
- **TRD-002** [High] status: current
  - architecture: all (US light-duty fleet)
  - metric: transmission type by powertrain, MY2024
  - market: US
  - direction: diesel: ten-speed lock-up with some 8-speed; mild hybrid: 8- or 9-speed; strong hybrid: hybrid CVT; PHEV: automatics, CVTs and single-speed; BEV: single speed
  - note: The fleet pairing the book (ch36) prints; out of date at the next EPA report.
  - sources: L12-012 (pdf p. 84 (printed p. 78))
- **TRD-003** [High] status: current
  - architecture: manual (US light-duty fleet)
  - metric: manual share and average gear count
  - market: US
  - direction: manuals almost 35 % of MY1980 vehicles and below 1 % since MY2021; the average gear count of automatics passed that of manuals in MY2012
  - sources: L12-012 (pdf p. 85 (printed p. 79))
- **TRD-005** [Medium] status: current
  - architecture: CVT
  - metric: CVT share
  - market: US
  - direction: US CVT share rose from 9 % (2012) to 18 % (2015); non-hybrid CVTs exceed 20 % of MY2024 vehicles; strong hybrids use hybrid CVTs
  - leaders: Toyota Direct Shift-CVT (K120, announced 2018-02-26, launch gear); Jatco CVT8 (JF016E/JF017E)
  - gap: GAP-02: concentration in Japan and in the US compact segment is not shown by a held source (no per-region or per-segment CVT share); the leaders are Japanese designs only.
  - note: SPEC example 'CVT share concentrated in Japan/US compact (B7)': the US share is sourced, the concentration is a gap.
  - sources: L12-030 (pdf p. 1); L12-012 (pdf p. 82 (printed p. 76)); B7-S01; B7-S02; B7-S03
- **TRD-006** [Medium] status: current
  - architecture: BEV single-speed and two-speed
  - metric: ratios per BEV drive
  - market: US
  - direction: BEVs are generally single speed; a limited number of high-performance EVs have a 2-speed transmission
  - leaders: Porsche Taycan rear axle, two-speed, announced 2019 (about 15:1 and about 8:1 per Porsche); Tesla Model 3 rear drive unit, single reduction, ratio 9.04 (pack B9, EPA test-car axle-ratio field)
  - note: The Model 3 ratio held is 9.04, from the EPA test-car axle-ratio field in pack B9 (government source, High); the trade-press 9:1 (B9-S01, Low) is not used. Two-speed limited to performance (B10) and single-speed for volume (B9) as the SPEC example says, now with the EPA source.
  - sources: L12-012 (pdf p. 81 (printed p. 75) and pdf p. 84); B10-S01; B9 (data.json, Model 3 ratio 9.04 (EPA test-car axle-ratio field))

### 2020

- **TRD-009** [Medium] status: current
  - architecture: dedicated hybrid (DHT)
  - metric: installed electric-machine power by DHT concept, C segment
  - market: global
  - direction: a power-split DHT needs 190 kW of installed machine power; with a 4-speed transmission added it needs 80 kW, comparable to a P2 hybrid
  - note: Simulation study under its stated requirements and machine maps, not a market trend. Feeds OQ-001 (no multi-speed DHT in the benchmark set).
  - sources: L04-050 (pdf p. 14 and p. 20 (printed pp. 112-113))

### 2019

- **TRD-008** [Low] status: current
  - architecture: BEV, e-axle
  - metric: 800 V and SiC inverters (where they change the transmission)
  - market: global
  - direction: 800 V first used on a series car by the Porsche Taycan (2019); SiC inverter development in the US DRIVE/AAM work; the link to the gearbox is the higher motor speed an 800 V SiC inverter allows
  - leaders: Porsche Taycan (800 V, two-speed rear axle)
  - gap: GAP-03: no held source ties 800 V or SiC to a motor-speed or ratio change in a transmission; the 'link' sentence is a reading, hence Low.
  - sources: L12-074 (pdf p. 175); L12-019 (pdf p. 5); B10-S01

### 2016

- **TRD-004** [Medium] status: current
  - architecture: dual-clutch (DCT)
  - metric: DCT adoption and speed count
  - market: US
  - direction: DCT use has been less widespread than the 2012 rulemaking projected (56 % of the fleet by 2025) because of early consumer-acceptance problems; held DCT designs are 6- to 8-speed
  - leaders: Porsche PDK (ZF 7DT, 7-speed from 2008/2009; 8DT 8-speed); VW DQ381/DQ500 (7-speed; DQ250 6-speed)
  - gap: GAP-01: no US DCT market share after 2016; the EPA report cannot give it (automaker submissions do not identify DCTs; EPA: 'likely DCTs').
  - note: Not a figure for the DCT share. The speed counts come from the B5/B6 packs; their production years are not established in B6.
  - sources: L12-030 (pdf p. 1); L12-012 (pdf p. 84 (printed p. 78)); B5 (datasheet); B6 (datasheet)

## Regulation calendar

### 2026-07-16

- **REG-IN-002** [High] status: draft
  - jurisdiction: India
  - instrument: CAFE 2027 (CAFE III), M1 category, Energy Conservation Act 2001
  - effective: 2027-04-01 (FY2027-28 to FY2031-32)
  - cycle: MIDC for the standard; MIDC and WLTP both declared; MIDC-to-WLTP conversion factor to be notified separately
  - metric: annual average fuel consumption standard, petrol-equivalent l/100 km = a x (W - b) + c, W the weighted unladen mass; table 1.1 coefficients per FY
  - impact: S01 (targets), S17, S26
  - gap: GAP-06: the final notification (announced October 2026) is cited-not-held; the coefficients below are the July 2026 draft and may differ.
  - status: draft
  - history 2026-07-16: draft (L13-020)
  - history 2026-10: final announced; text not held; draft values retained, not overwritten (C13-003)
  - FY2027-28: a = 0.00158, b = 1229, c = 3.996
  - FY2028-29: a = 0.00152, b = 1229, c = 3.86
  - FY2029-30: a = 0.00148, b = 1229, c = 3.7585
  - FY2030-31: a = 0.00139, b = 1229, c = 3.5313
  - FY2031-32: a = 0.00131, b = 1229, c = 3.3273
  - table 1.1 units: a in l/100 km per kg, b in kg, c in l/100 km
  - sources: L13-020 (pdf p. 3 (definitions), p. 4 (Table 1.1), p. 8 (conversion factor)); C13-003 (final announced, PIB Oct 2026, not held); C13-015 (final text, not held)

### 2024-08

- **REG-IN-001** [High] status: final
  - jurisdiction: India
  - instrument: BS-VI emission test method, AIS-137 Part 3 (M and N, GVW <= 3500 kg), Amendments 1 to 9
  - effective: edition 2019; Amendment 9 08/2024 (BS-VI start date not held)
  - cycle: MIDC (including cold start)
  - metric: mass emissions Type I, II, III; evaporative; OBD-II; RDE; fuel consumption per Rule 115G
  - impact: S01, S02 (cycle definition)
  - gap: GAP-05: GSR 889(E) (BS-VI legal basis and dates) is cited-not-held (C13-014).
  - status: final
  - history 2024-08: final (L13-001)
  - sources: L13-001 (pdf p. 92); L13-019 (pdf p. 2)
- **REG-IN-006** [High] status: final
  - jurisdiction: India
  - instrument: EV and hybrid test standards: AIS-038 Rev 2, AIS-039 Rev 1, AIS-040 Rev 1, AIS-041 Rev 1, AIS-049, AIS-102 Part 1
  - effective: editions per the L13 manifest
  - metric: electrical energy consumption (AIS-039), range (AIS-040), net power and 30-minute power (AIS-041), electric power train requirements (AIS-038), battery-operated vehicle type approval (AIS-049), hybrid type approval (AIS-102)
  - impact: S01, S02, S17
  - status: final
  - history 2024-08: final (L13-009)
  - sources: L13-007; L13-008; L13-009; L13-010; L13-011; L13-012

### 2024-04-18

- **REG-US-002** [High] status: final (as of the held text; later status not held)
  - jurisdiction: US
  - instrument: EPA multi-pollutant standards, model years 2027 and later (89 FR 27842)
  - effective: 2024-06-17; phase-in MY2027 to MY2032
  - cycle: EPA 2-cycle tests (CAFE); 5-cycle for the label
  - metric: criteria pollutant and GHG standards for light- and medium-duty vehicles, phase-in MY2027-2032
  - impact: S01, S26
  - gap: GAP-10 (see REG-US-001).
  - status: final (as of the held text; later status not held)
  - history 2024-04-18: final (L12-014)
  - sources: L12-014 (pdf p. 2); L12-012 (pdf p. 9)

### 2023-05-15

- **REG-EU-002** [Medium] status: final
  - jurisdiction: EU
  - instrument: Regulation (EU) 2023/851 amending 2019/631
  - effective: 2023-05-15 in force; targets 2030 and 2035
  - cycle: WLTP
  - metric: cars: 55 % below the 2021 baseline in 2030 and 100 % in 2035 (vans 50 % in 2030, 100 % in 2035); ICCT's absolute translation: 2021 baseline about 110 g/km, about 93 g/km in 2025 and 49 g/km in 2030 (pending final verification)
  - impact: S01, S17, S26
  - gap: GAP-09: the regulation text itself is not held (EUR-Lex blocked); figures are ICCT's summary of May 2023; the e-fuel carve-out was unresolved when it was written.
  - status: final
  - history 2023-05-15: final (L12-053)
  - sources: L12-053 (pdf p. 3 and p. 9)

### 2022-07-01

- **REG-IN-003** [Medium] status: draft (Rule 115-G insertion, GSR 503(E)); earlier notifications cited
  - jurisdiction: India
  - instrument: Fuel consumption standards before CAFE 2027 (Rule 115G; S.O. 1072(E) of 2015)
  - effective: not held
  - cycle: MIDC
  - metric: not held
  - impact: S01
  - gap: GAP-07: values of the standards in force before FY2027-28 are not held.
  - status: draft (Rule 115-G insertion, GSR 503(E)); earlier notifications cited
  - history 2022-07-01: draft (L13-021)
  - sources: L13-021 (draft rule 115-G); C13-007 (cited, not held)

### 2022-05-02

- **REG-US-001** [High] status: final
  - jurisdiction: US
  - instrument: NHTSA CAFE standards for model years 2024-2026 (87 FR 25710)
  - effective: 2022-07-01 (MY2024-2026)
  - cycle: EPA 2-cycle city and highway tests, weighted 55 % / 45 % for CAFE
  - metric: passenger car and light truck fuel economy standards rising 8 % per year for MY2024-2025 and 10 % for MY2026 (about 49 mpg fleet in MY2026)
  - impact: S01, S26
  - gap: GAP-10: later changes to the CAFE and GHG programmes are not held; check on the user's machine (nhtsa.gov blocked for the agents).
  - status: final
  - history 2022-05-02: final (L12-015)
  - sources: L12-015 (pdf p. 1); L12-012 (pdf p. 9)

### 2021-01-01

- **REG-CN-002** [High] status: final
  - jurisdiction: China
  - instrument: Parallel Management Regulation for CAFC and NEV credits, phase 2
  - effective: 2021-01-01
  - cycle: WLTC (fuel consumption in WLTC L/100 km)
  - metric: NEV credit percentage targets rising from 14 % to 18 % between 2021 and 2023
  - impact: S26 context
  - gap: GAP-11: targets after 2023 are not held.
  - status: final
  - history 2021-01-01: final (L12-052)
  - sources: L12-052 (pdf p. 1 and p. 5)

### 2019-04-17

- **REG-EU-001** [High] status: amended (the 2030 car target superseded by Regulation (EU) 2023/851)
  - jurisdiction: EU
  - instrument: Regulation (EU) 2019/631, CO2 standards for new cars and vans
  - effective: 2020-01-01; fleet targets from 2025-01-01 and 2030-01-01
  - cycle: WLTP (Regulation (EU) 2017/1151)
  - metric: fleet-wide target: 15 % below the 2021 target from 2025; 37.5 % (cars) and 31 % (vans) below from 2030
  - impact: S01, S02
  - status: amended (the 2030 car target superseded by Regulation (EU) 2023/851)
  - history 2019-04-17: final (L12-069)
  - history 2023-05-15: 2030 car target changed by 2023/851; row kept (L12-053)
  - sources: L12-069 (pdf p. 9 (Article 1(4)-(5)); recitals pdf p. 3)
- **REG-GL-001** [Low] status: cited, not held
  - jurisdiction: global
  - instrument: UN GTR 15 (WLTP)
  - cycle: WLTP / WLTC
  - metric: named by S02; the EU texts apply WLTP through Regulation (EU) 2017/1151
  - impact: S02 (cycle versions)
  - gap: GAP-12: the GTR 15 text is not in the library; the cycle definitions S02 needs (WLTC class 3) are not extracted here.
  - status: cited, not held
  - sources: L12-069 (pdf p. 3, recital on WLTP)

### 2018-08

- **REG-IN-007** [High] status: final
  - jurisdiction: India
  - instrument: AIS-053:2005 vehicle types and terminology (Amendment 7, 08/2018)
  - effective: edition 2005 with Amendment 7
  - metric: vehicle category definitions
  - impact: S01 (category)
  - status: final
  - history 2018-08: final (L13-005)
  - sources: L13-005

### 2017-09-27

- **REG-CN-001** [High] status: superseded by phase 2
  - jurisdiction: China
  - instrument: NEV mandate, phase 1 (MIIT, finalised 2017-09-27)
  - effective: 2018-04-01; credit targets 10 % (2019) and 12 % (2020)
  - cycle: NEDC (fuel consumption in L/100 km NEDC in the phase-1 note)
  - metric: NEV credit targets as a percentage of the conventional passenger-car market
  - impact: S26 context
  - status: superseded by phase 2
  - history 2017-09-27: final (L12-051)
  - history 2021-01-01: phase 2 in force; row kept (L12-052)
  - sources: L12-051 (pdf p. 1)

### 2004-12

- **REG-IN-005** [Medium] status: final
  - jurisdiction: India
  - instrument: Noise: AIS-020 interior noise; CMVR Rule 120 pass-by (IS 3028:1998)
  - effective: AIS-020 Dec 2004
  - metric: interior sound pressure level not above 90 dB(A) for type approval and conformity of production (clause 10, test per clause 7.4.3); pass-by limit not held
  - impact: S21
  - gap: GAP-08: the exterior pass-by limit (Rule 120) is not held; the category scope of the 90 dB(A) interior limit was not read.
  - status: final
  - history 2004-12: final (L13-016)
  - sources: L13-016 (pdf p. 11); L13-019 (pdf p. 2); C13-011 (IS 3028:1998, cited, not held)

### 2002-05

- **REG-IN-004** [High] status: final
  - jurisdiction: India
  - instrument: AIS-003/1999 starting gradeability (CMVR Rule 124(1)(38))
  - effective: edition AIS-003/1999 with Amendments 1 to 3
  - metric: vehicle in rated GVW condition starts and negotiates the gradient: all other vehicles 7 degrees; two-wheelers with fixed ratio up to 85 cc (Amendment 3, was 70 cc) 1 in 15 (3.81 degrees)
  - impact: S01 (gradeability), S02
  - status: final
  - history 2002-05: final (Amendment 3) (L13-004)
  - sources: L13-004 (pdf p. 7); L13-019 (pdf p. 3)

## Targets in force (read by S01 and S02)

### 2026-07-16

- **TGT-IN-002** [High]
  - market: India
  - effective from: 2027
  - effective to: 2031
  - cycle: MIDC for the standard; WLTP declared alongside; conversion factor to be notified [draft]
  - fuel co2 metric: petrol-equivalent l/100 km = a x (W - b) + c, per FY (REG-IN-002 table_1_1); fuel-consumption-reducing technology credit capped at 9.0 g CO2/km [draft]
  - gradeability rule: starting gradeability 7 degrees in rated GVW condition (all vehicles other than small two-wheelers)
  - noise rule: interior noise not above 90 dB(A) (AIS-020 cl. 10); pass-by limit (Rule 120, IS 3028:1998) not held
  - ev test standards: AIS-038 Rev 2, AIS-039 Rev 1 (energy), AIS-040 Rev 1 (range), AIS-041 Rev 1 (net power), AIS-049, AIS-102 Part 1
  - sources: L13-020; C13-003

### 2024-08

- **TGT-IN-001** [Medium]
  - market: India
  - effective from: 2019
  - effective to: 2026
  - cycle: MIDC
  - fuel co2 metric: GAP-07: standards in force before FY2027-28 not held
  - gradeability rule: starting gradeability 7 degrees in rated GVW condition (all vehicles other than small two-wheelers)
  - noise rule: interior noise not above 90 dB(A) (AIS-020 cl. 10); pass-by limit (Rule 120, IS 3028:1998) not held
  - ev test standards: AIS-038 Rev 2, AIS-039 Rev 1 (energy), AIS-040 Rev 1 (range), AIS-041 Rev 1 (net power), AIS-049, AIS-102 Part 1
  - sources: L13-001; L13-019

### 2024-04-18

- **TGT-US-002** [High]
  - market: US
  - effective from: 2027
  - effective to: 2032
  - cycle: EPA 2-cycle city and highway; 5-cycle for the label
  - fuel co2 metric: EPA multi-pollutant standards, phase-in MY2027 to MY2032 (final rule 2024-04-18, effective 2024-06-17)
  - gradeability rule: GAP-14: no US gradeability rule held
  - noise rule: GAP-14: no US noise rule held
  - ev test standards: GAP-14: no US EV test standard held
  - sources: L12-014

### 2023-05-15

- **TGT-EU-003** [Medium]
  - market: EU
  - effective from: 2030
  - effective to: 2034
  - cycle: WLTP
  - fuel co2 metric: 55 % below the 2021 baseline (about 49 g/km per ICCT); supersedes the 37.5 % of Regulation 2019/631
  - gradeability rule: GAP-13
  - noise rule: GAP-13
  - ev test standards: GAP-13
  - sources: L12-053
- **TGT-EU-004** [Medium]
  - market: EU
  - effective from: 2035
  - cycle: WLTP
  - fuel co2 metric: 100 % reduction (zero tailpipe CO2) for new cars and vans; e-fuel exception unresolved at the date of the source
  - gradeability rule: GAP-13
  - noise rule: GAP-13
  - ev test standards: GAP-13
  - sources: L12-053

### 2022-05-02

- **TGT-US-001** [High]
  - market: US
  - effective from: 2024
  - effective to: 2026
  - cycle: EPA 2-cycle city and highway (CAFE weights 55 % / 45 %); 5-cycle for the label
  - fuel co2 metric: NHTSA CAFE: standards rising 8 % per year MY2024-2025, 10 % for MY2026 (about 49 mpg fleet in MY2026)
  - gradeability rule: GAP-14: no US gradeability rule held
  - noise rule: GAP-14: no US noise rule held
  - ev test standards: GAP-14: no US EV test standard held
  - sources: L12-015; L12-012

### 2021-01-01

- **TGT-CN-001** [High]
  - market: China
  - effective from: 2021
  - effective to: 2023
  - cycle: WLTC (fuel consumption in L/100 km WLTC)
  - fuel co2 metric: CAFC with NEV credit targets 14 % to 18 % between 2021 and 2023
  - gradeability rule: GAP-15: no China gradeability rule held
  - noise rule: GAP-15
  - ev test standards: GAP-15: no China EV test standard held
  - sources: L12-052

### 2019-04-17

- **TGT-EU-001** [Medium]
  - market: EU
  - effective from: 2021
  - effective to: 2024
  - cycle: WLTP
  - fuel co2 metric: 2021 fleet target, about 110 g CO2/km WLTP baseline (ICCT, pending final verification)
  - gradeability rule: GAP-13: no EU gradeability rule held
  - noise rule: GAP-13: UN R51 / Regulation (EU) 540/2014 not held
  - ev test standards: GAP-13: UN R101 / R85 not held
  - sources: L12-069; L12-053
- **TGT-EU-002** [High]
  - market: EU
  - effective from: 2025
  - effective to: 2029
  - cycle: WLTP
  - fuel co2 metric: 15 % below the 2021 target (about 93 g/km per ICCT)
  - gradeability rule: GAP-13
  - noise rule: GAP-13
  - ev test standards: GAP-13
  - sources: L12-069

## Patent watch

### 2026-11-08

- **PAT-001** [Medium] status: watch-list defined, not yet checked
  - cpc classes: F16H 3/00; F16H 3/08; F16H 3/44-3/66 (planetary); F16H 57/04 (lubrication); F16H 57/02 (housings); F16D 13/ (clutches); F16D 23/ (synchronisers); B60K 6/ (hybrids); F16H 48/ (differentials)
  - assignees: ZF; Aisin; Jatco; BorgWarner; Schaeffler; GKN; Magna; Tesla; BYD; Toyota; Hyundai
  - queries: CPC=F16H3/08 AND assignee=ZF; CPC=F16H3/44 OR CPC=F16H3/66 AND assignee=Aisin; CPC=F16H57/04 AND assignee=Tesla; CPC=B60K6 AND (two-speed OR multi-speed) AND assignee=BYD
  - note: Classes and assignees are the SPEC's list; the query strings are the builder's construction from them (not run). Automated access was rate-limited; checks are manual (Google Patents, Espacenet), design-awareness only, not legal advice.
  - sources: S27 SPEC (section 3, patents)

### 2026

- **PAT-003** [Medium] status: noted
  - assignee: various
  - cpc classes: B60K 6/; F16H 3/
  - filing: Ebner and Wenisch, patent analysis of electric-drive topologies (Wilhelm Buechner Hochschule, Band 16/2026), including topologies with a shift gearbox between machine and wheels
  - relevance: source for topology candidates in S17 (multi-speed e-drive); the pages on shift-gearbox topologies are pdf pp. 71 and 73
  - sheet affected: S17
  - note: Read only by keyword search for this entry; not reviewed in full.
  - sources: L12-057 (pdf pp. 71, 73)

### 2017-06-27

- **PAT-002** [Medium] status: noted
  - assignee: Toyota
  - cpc classes: B60K 6/; F16H 3/
  - filing: US 9,688,132 B2, Hybrid vehicle (Nishimine et al., filed 2015-11-19): power split on the engine axis, parallel countershaft, MG2 reduction gear on a further parallel axis
  - relevance: layout of the 4th-generation THS II transaxle
  - sheet affected: S08 context, B8
  - sources: B8-S07

## Open questions

### 2027-11-08

- **OQ-001** [Medium] status: open
  - question: Add a multi-speed DHT benchmark (a B-code at v1.1)?
  - why: L04-050 finds that the P2 hybrid ties the multi-speed DHT on installed machine power in the C and D segments and is lower in E (p. 114); the benchmark set (B1-B13) holds no multi-speed DHT, so ch36 cannot test the equal-machine versus resized-machine question
  - affects: S17, S26, ch24, ch36
  - owner: reasoning
  - review date: 2027-11-08
  - sources: BACKLOG 265 (part (b)); L04-050 (pdf p. 20)
- **OQ-005** [Medium] status: open
  - question: Edition currency of every standard in the matrix is unchecked.
  - why: the catalogues (ISO, DIN, AGMA, SAE) are not reachable from the agents; the matrix shows the edition implemented only
  - affects: all sheets
  - owner: user
  - review date: 2027-11-08
  - sources: S27 SPEC (section 5 step 2); BACKLOG 294
- **OQ-006** [Medium] status: open
  - question: India transmission-mix data (manual, AMT, CVT, DCT shares).
  - why: the India trend row (TRD-010) cannot state a share until a source is held
  - affects: S26, ch36
  - owner: lane-c
  - review date: 2027-11-08
  - sources: C13-013 (SIAM statistical profile, not found)
- **OQ-007** [Medium] status: open
  - question: Status of the US CAFE and GHG programmes after the held texts.
  - why: REG-US-001 and -002 are final as held; later action is not held
  - affects: S01, S26
  - owner: user
  - review date: 2027-11-08
  - sources: L12-014 (pdf p. 2); L12-015 (pdf p. 1)
- **OQ-008** [Low] status: open
  - question: Weibull shapes for S25 and cost bases for S26 are calibration marks; S27 holds none.
  - why: kept here only so the annual review lists them
  - affects: S25, S26
  - owner: reasoning
  - review date: 2027-11-08
  - sources: BACKLOG 259

### 2026-10-31

- **OQ-002** [High] status: resolved
  - question: India collection scope.
  - why: decides how much of the Indian regulation the book carries
  - affects: Part XI appendix G
  - owner: reasoning
  - resolution: 2026-10-31
  - sources: DECISION_LOG 2026-10-31 (row: Collection 13 kept small)
- **OQ-003** [High] status: resolved
  - question: Standalone guides: keep published or fold into Revision B?
  - why: avoids two versions of one statement
  - affects: 06_Guides
  - owner: reasoning
  - resolution: 2026-10-31
  - sources: DECISION_LOG 2026-10-31 (row: Standalone guides)
- **OQ-004** [High] status: resolved
  - question: Benchmark label corrections: THS P-codes, AZ6 layout, K120 spread.
  - why: B8 reference generation is the P410 Prius; the Aisin AZ6 is withdrawn (longitudinal RWD, no public ratings); Toyota states 7.5 for the K120 spread, not 7.68
  - affects: B2, B7, B8
  - owner: lane-c
  - resolution: 2026-10-31
  - sources: DECISION_LOG 2026-10-31 (rows: B2/AZ6; B8 label; Taycan and K120 figures withdrawn)

## Standards matrix (see standards_matrix.csv)

| Sheet | Standard | Edition implemented | Edition current | Status |
| --- | --- | --- | --- | --- |
| (S27 list) | AIS-003 | see REG-IN-004 | - | catalogue_not_checked |
| (S27 list) | AIS-039 | see REG-IN-006 | - | catalogue_not_checked |
| (S27 list) | AIS-053 | see REG-IN-007 | - | catalogue_not_checked |
| (S27 list) | AIS-137 | see REG-IN-001 | - | catalogue_not_checked |
| (S27 list) | ISO 1328-1 | 2013 | - | catalogue_not_checked |
| (S27 list) | ISO 286-2 | 2010 | - | catalogue_not_checked |
| (S27 list) | ISO/TS 6336-21 | 2022 | - | catalogue_not_checked |
| (S27 list) | VDI 2230-1 | 2015 | - | catalogue_not_checked |
| S01 | ISO 21771 | - | - | edition_unstated |
| S01 | SAE J2263 | - | - | edition_unstated |
| S01 | SAE J2807 | - | - | edition_unstated |
| S02 | ASTM E1049 | - | - | edition_unstated |
| S02 | GTR 15 | - | - | edition_unstated |
| S02 | ISO 21771 | - | - | edition_unstated |
| S02 | ISO 281 | 2007 | - | catalogue_not_checked |
| S02 | ISO 6336-6 | 2019 | - | catalogue_not_checked |
| S03 | DIN 3960 | - | - | edition_unstated |
| S03 | DIN 3992 | - | - | edition_unstated |
| S03 | ISO 1328 | - | - | edition_unstated |
| S03 | ISO 21771 | - | - | edition_unstated |
| S03 | ISO 54 | - | - | edition_unstated |
| S03 | ISO 6336-2 | 2019 | - | catalogue_not_checked |
| S03 | ISO 6336-6 | 2019 | - | catalogue_not_checked |
| S04 | AGMA 2101 | - | - | edition_unstated |
| S04 | API GL-4 | - | - | edition_unstated |
| S04 | DIN 3990 | - | - | edition_unstated |
| S04 | ISO 1328 | - | - | edition_unstated |
| S04 | ISO 14179-2 | - | - | edition_unstated |
| S04 | ISO 6336 | - | - | edition_unstated |
| S04 | ISO 6336-1 | 2019 (default) / 2006 (iso_edition switch, benchmark L07-009) | - | catalogue_not_checked |
| S04 | ISO 6336-2 | 2019 | - | catalogue_not_checked |
| S04 | ISO 6336-3 | 2019 | - | catalogue_not_checked |
| S04 | ISO 6336-5 | 2016 | - | catalogue_not_checked |
| S04 | ISO 6336-6 | 2019 | - | catalogue_not_checked |
| S04 | ISO/TS 6336-20 | 2022 | - | catalogue_not_checked |
| S04 | ISO/TS 6336-22 | 2018 | - | catalogue_not_checked |
| S04 | ISO/TS 6336-4 | 2019 | - | catalogue_not_checked |
| S05 | ISO 1328 | - | - | edition_unstated |
| S05 | ISO 6336-1 | 2019 | - | catalogue_not_checked |
| S06 | DIN 5466 | - | - | edition_unstated |
| S06 | DIN 5480 | - | - | edition_unstated |
| S06 | DIN 6892 | - | - | edition_unstated |
| S06 | DIN 7190 | 2017 | - | catalogue_not_checked |
| S06 | DIN 743 | 2012 | - | catalogue_not_checked |
| S06 | DIN 743-1 | - | - | edition_unstated |
| S06 | DIN 743-2 | - | - | edition_unstated |
| S06 | DIN 743-3 | - | - | edition_unstated |
| S07 | ISO 281 | 2007 | - | catalogue_not_checked |
| S07 | ISO 4406 | - | - | edition_unstated |
| S07 | ISO/TS 16281 | 2008 | - | catalogue_not_checked |
| S08 | AGMA 2003 | - | - | edition_unstated |
| S08 | AGMA 2003-C10 | - | - | edition_unstated |
| S08 | AGMA 2005 | - | - | edition_unstated |
| S08 | API GL-5 | - | - | edition_unstated |
| S08 | ISO 10300 | 2023 | - | catalogue_not_checked |
| S08 | ISO 10300-1 | - | - | edition_unstated |
| S08 | ISO 23509 | 2016 | - | catalogue_not_checked |
| S08 | ISO 6336-5 | 2016 | - | catalogue_not_checked |
| S08 | VDI 2230 | - | - | edition_unstated |
| S11 | SAE J2487 | - | - | edition_unstated |
| S12 | JASO M349 | - | - | edition_unstated |
| S13 | SAE J643 | - | - | edition_unstated |
| S14 | ISO 6336-1 | 2019 | - | catalogue_not_checked |
| S17 | FMVSS 114 | - | - | edition_unstated |
| S17 | ISO 6336-6 | 2019 | - | catalogue_not_checked |
| S18 | API GL-4 | - | - | edition_unstated |
| S18 | ISO/TR 14179-1 | - | - | edition_unstated |
| S18 | ISO/TR 14179-2 | - | - | edition_unstated |
| S19 | API GL-4 | - | - | edition_unstated |
| S19 | ISO/TS 6336-20 | 2022 | - | catalogue_not_checked |
| S20 | AGMA 925 | - | - | edition_unstated |
| S20 | API GL-4 | - | - | edition_unstated |
| S20 | API GL-5 | - | - | edition_unstated |
| S20 | ASTM D130 | - | - | edition_unstated |
| S20 | ASTM D341 | - | - | edition_unstated |
| S20 | ISO 4406 | - | - | edition_unstated |
| S20 | ISO/TS 6336-22 | 2018 | - | catalogue_not_checked |
| S20 | SAE J306 | - | - | edition_unstated |
| S22 | VDI 2230 | 2015 | - | catalogue_not_checked |
| S23 | DIN 3967 | - | - | edition_unstated |
| S23 | ISO 1328 | - | - | edition_unstated |
| S23 | ISO 286 | - | - | edition_unstated |
| S23 | ISO 286-1 | 2010 | - | catalogue_not_checked |
| S23 | ISO 492 | - | - | edition_unstated |
| S24 | AGMA 923 | - | - | edition_unstated |
| S24 | ISO 1328 | - | - | edition_unstated |
| S24 | ISO 6336-5 | 2016 | - | catalogue_not_checked |
| S24 | ISO/TS 6336-4 | 2019 | - | catalogue_not_checked |
| S25 | AIAG-VDA FMEA handbook | - | - | edition_unstated |
| S25 | ISO 6336-6 | 2019 | - | catalogue_not_checked |
| S25 | MIL-HDBK-338B | B | - | catalogue_not_checked |
| S25 | MIL-STD-1629A | A | - | catalogue_not_checked |
| S25 | SAE J1739 | - | - | edition_unstated |
