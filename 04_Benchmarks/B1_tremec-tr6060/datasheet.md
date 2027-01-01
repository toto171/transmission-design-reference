# B1 · Tremec TR-6060 (six-speed RWD manual)
Type: 6-speed manual, longitudinal, RWD, dual overdrive · Supplier: TREMEC (Novi, MI) · Production years: not stated by Tremec (null) · Pack version 0.2 · Built 2026-10-31 (pass 2)

## Applications
| Vehicle | Engine | Engine torque (Nm) | Power (kW) | Kerb mass (kg) | Tyres | Final drive | Source |
|---|---|---|---|---|---|---|---|
| Chevrolet Camaro SS coupe, 2016-2018 model years, Europe spec (LT1 6.2 V8, 6-speed manual) | 6.2 L LT1 V8 | 617 | 333 | 1659 | null | 3.73 | B1-S07 |
| Ford Mustang Shelby GT500, 2013 model year (5.8 L supercharged V8, TR6060) | 5.8 L DOHC supercharged V8 | 855.5 | 493.7 | null | F P265/40-19, R P285/35-20 | 3.31 | B1-S08 |
| Chevrolet Camaro ZL1, 2012 model year (6.2 L LSA supercharged V8, manual) | 6.2 L LSA SC V8 | 754 | 427 | 1869 | F 285/35ZR20, R 305/35ZR20 (sizes listed in S04 tyre section; trim assignment inferred) | null | B1-S04,B1-S10 |
| Cadillac CTS-V, 2012 model year (6.2 L LSA supercharged V8, 6-speed manual) | 6.2 L LSA SC V8 | null | null | null | F 255/40ZR19, R 285/35ZR19 (sizes listed in S06; assignment to CTS-V inferred) | null | B1-S01,B1-S06 |
| Dodge Challenger SRT Hellcat (6-speed manual) | 6.2 L supercharged Hemi V8 | null | null | null | null | null | B1-S01,B1-S11 |
| Chevrolet Camaro ZL1, 2019 model year (6.2 L LT4 SC V8, 6-speed manual) | 6.2 L LT4 SC V8 | 868 | 485 | 1761 | F 285/30ZR20, R 305/30ZR20 | 3.73 | B1-S13 |

No application has all three of kerb mass, tyre size and final drive from a primary document; see Conflicts and open items. Values marked in the notes of data.json as Low (ZL1 torque/mass) come from trade press only.

## Ratios and spread
Tremec's own table (S01 p.2). Spread = 1st/6th, steps = g(i)/g(i+1), computed in Python (derived).

| Application column | 1 | 2 | 3 | 4 | 5 | 6 | R | Spread | Steps 1-2..5-6 | Input torque Nm | Nm/kg (derived) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Cadillac ATS-V | 2.66 | 1.78 | 1.3 | 1.0 | 0.8 | 0.63 | 2.9 | 4.222 | 1.494 / 1.369 / 1.300 / 1.250 / 1.270 | 583 | 8.79 |
| Cadillac CTS-V | 2.66 | 1.78 | 1.3 | 1.0 | 0.8 | 0.63 | 2.9 | 4.222 | 1.494 / 1.369 / 1.300 / 1.250 / 1.270 | 759 | 11.45 |
| Camaro SS | 2.66 | 1.78 | 1.3 | 1.0 | 0.74 | 0.5 | 2.9 | 5.32 | 1.494 / 1.369 / 1.300 / 1.351 / 1.480 | 617 | 9.31 |
| Camaro ZL1 | 2.29 | 1.63 | 1.21 | 1.0 | 0.82 | 0.54 | 3.11 | 4.241 | 1.405 / 1.347 / 1.210 / 1.220 / 1.519 | 810 | 12.22 |
| Camaro ZL1 / 1LE | 2.29 | 1.63 | 1.21 | 1.0 | 0.82 | 0.68 | 3.11 | 3.368 | 1.405 / 1.347 / 1.210 / 1.220 / 1.206 | 880 | 13.27 |
| Challenger Hellcat | 2.26 | 1.58 | 1.19 | 1.0 | 0.77 | 0.63 | 2.9 | 3.587 | 1.430 / 1.328 / 1.190 / 1.299 / 1.222 | 880 | 13.27 |

Other published sets: Shelby GT500 2013 (Ford supplement, S08) 2.66/1.82/1.30/1.00/0.77/0.50, R 2.90, spread 5.32, steps 1.462 / 1.400 / 1.300 / 1.299 / 1.540. Camaro SS 2018 EU (GM, S07) equals the Tremec 'Camaro SS' column.

Overall ratios including final drive (derived = gear x final drive): Camaro SS 2018 EU (3.73): 9.92 / 6.64 / 4.85 / 3.73 / 2.76 / 1.86; GT500 2013 (3.31): 8.80 / 6.02 / 4.30 / 3.31 / 2.55 / 1.66.
Peak engine torque at the wheels in 1st (derived, before efficiency): Camaro SS 6122 Nm; GT500 7532 Nm.

## Capacity and package
| Item | Value | Unit | Source | Confidence |
|---|---|---|---|---|
| Max input torque (six sets) | 583 / 759 / 617 / 810 / 880 / 880 | Nm | S01 | High |
| Max GVW (reference only) | 2400 | kg | S01 | High |
| Centre distance | 85 | mm | S01 | High |
| Overall length | 813 | mm | S01 | High |
| Mass, wet | 66.3 | kg | S01 | High |
| Mass, dry | null | kg | - | not public |
| Housing | Die-cast Al alloy, 3-piece end-load, integral clutch housing | - | S01 | High |
| Max input speed | null | rpm | - | not public |

## Shift elements and actuation
Double- and triple-cone synchronisers with hybrid and sintered-bronze friction material on all gears (which gears are triple is not published by Tremec); anti-friction ball struts and fine-pitch splines; two-piece gears with laser-welded clutch-teeth rings; asymmetric clutch teeth on 2nd/3rd; triple-supported output shaft and countershaft; taper and cylindrical roller bearings, needle bearings under all speed gears; roller-and-broached-groove detents; vehicle-speed-controlled reverse lockout. Mechanical shift only (S01, S02).

## Fluid and service
Tremec: Dexron III ATF, 3.45 L approx. GM V8 applications: Manual Transmission Fluid GM 88861800, 3.9 L (SS), 4.4 L (ZL1), 3.8 L (CTS-V); Ford GT500: MERCON V, 3.4 L / 3.9 L with cooler (S04, S06, S08). Optional air-to-oil cooler on GT500 Track Pack. No change interval published in the manuals read.

## Efficiency, shift and durability data
None public (no ANL/ORNL map, no shift-time data for a manual). Marketing claims only.

## Cost and teardown findings
None public.

## Design observations
Derived from S01: two-piece gear design, wide gears enabled by shorter shift travel and narrow synchroniser hubs, centre distance 85 mm (shorter than the T-56's), triple-supported shafts. Tremec's published input-torque for the 'Camaro SS' column (617 Nm) equals the LT1 engine's peak torque in S07 exactly, suggesting the rating column is keyed to the application's engine rather than to a unit capacity.

## What the sheets will check against this pack
- Ratio selection (progression, step sizes, spread 3.37 to 5.32 on the published sets): compare against ratios_by_application.
- Gradeability / launch (wheel torque in 1st, final drive): GT500 and Camaro SS sets with final drive; kerb mass only for Camaro SS EU (1659 kg).
- Gear-train sizing (centre distance 85 mm, torque rating vs. centre distance): torque density 8.8 to 13.3 Nm/kg.
- Synchroniser capacity sheet: triple/double cone data only qualitatively; no cone angle/diameter public.
- Fluid fill and thermal sheet: 3.4 to 4.4 L fill spread across applications vs 3.45 L Tremec.

## Conflicts and open items
1. Fluid fill: Tremec 3.45 L vs GM 3.8-4.4 L vs Ford 3.4/3.9 L; fluid grade Dexron III (Tremec) vs GM MTF 88861800 vs MERCON V.
2. Tremec 'Camaro ZL1' columns (2.29/1.63/1.21...) differ from Wikipedia's 2012-15 ZL1 set (2.66/1.78/1.30/1.00/0.80/0.63); Tremec gives no years, so the columns may be later-generation parts.
3. Wikipedia lists GT500 2013-14 reverse 3.98; Ford supplement says 2.90 (Ford used).
4. Kerb mass, tyre size and final drive are not all available from primaries for any one application.
5. Hellcat press kit CAPTCHA-gated; Ford media/manual hosts return 403 (GT500 supplement taken from a mirror).
6. Web search budget ran out during the run, so more press kits and NHTSA/EPA test reports were not searched for.

## Pass 2 additions (2026-10-31)

Pass 2 adds two sources (B1-S13, B1-S14), both read through the WebFetch summariser (no local copy or MD5), and one application row. No pass-1 null could be filled.

- Camaro ZL1 2019 (S13, mirror of GM product guide, Medium): 868 Nm, 485 kW, 1761 kg curb (coupe, manual), final drive 3.73 (manual), tyres F 285/30ZR20 / R 305/30ZR20. This is the first row with kerb mass, tyre size and final drive from a single document.
- Mustang Shelby GT350 (S14, Ford spec sheet): the gearbox is a Tremec TR-3160, not a TR-6060. Ratios 3.253 / 2.233 / 1.611 / 1.243 / 1.00 / 0.629, final drive 3.73, 429 lb-ft (581.7 Nm DERIVED), curb 3,760 lb. It is kept in the data.json key gt350_transmission_note, not in the applications table.
- Camaro SS 2016-2023: no primary source with tyre sizes and final drive for the US car could be fetched in this pass (GM owner-manual PDFs on assets.gm.com returned 404 for 2016-2020; the contentdelivery.ext.gm.com 2017 manual was only partly readable and its Technical Data section was cut off). Tyre size stays null.

## Sources
1. B1-S01 - TREMEC TR-6060 Transmission, 6-Speed RWD Manual Transmission (product sheet F-TR6060-0519) (TREMEC, 2019) https://tremec.com/wp-content/uploads/2023/05/Product.Sheet_TR-6060.pdf
2. B1-S02 - 6-Speed RWD Manual (TR-3160, TR-6060, Magnum family) (TREMEC, 2026) https://tremec.com/products-and-services/conventional-drivetrain/6-speed-rwd-manual/
3. B1-S03 - TREMEC TR-6070 Transmission, 7-Speed RWD Manual (product sheet F-TR6070-1017) (TREMEC, 2017) https://tremec.com/wp-content/uploads/2023/05/TREMEC_TR-6070_1017.pdf
4. B1-S04 - 2012 Chevrolet Camaro Owner Manual (incl. Mex) (General Motors, 2012) https://assets.gm.com/manuals/chevrolet/2012_chevrolet_camaro_owners.pdf
5. B1-S05 - 2010 Chevrolet Camaro Owner Manual (General Motors, 2010) https://assets.gm.com/manuals/chevrolet/2010_chevrolet_camaro_owners.pdf
6. B1-S06 - 2012 Cadillac CTS/CTS-V Owner Manual (incl. Mex) (General Motors, 2012) https://assets.gm.com/manuals/cadillac/2012_cadillac_cts_owners.pdf
7. B1-S07 - Chevrolet Product Information: Chevrolet Camaro (technical data, Oct 2018, Europe) (General Motors Europe (Chevrolet), 2018) https://media.gm.com/content/dam/Media/documents/INTL/chevrolet/2018/vehicles/camaro/Camaro-Technical-Data-EN-102018.pdf
8. B1-S08 - 2013 Mustang Shelby GT500 Supplement (DR3J 19A285 AB, Nov 2012) (Ford Motor Company, 2012) https://www.mustangspecs.com/wp-content/uploads/2020/05/2013-Ford-Shelby-GT500-Supplement.pdf
9. B1-S09 - 2024 Camaro ZL1 fact sheet (General Motors / Chevrolet, 2023) https://media.gm.com/content/dam/Media/images/US/Vehicles/Chevrolet/Cars/Camaro_ZL1/2024/2024-Chevrolet-Camaro-ZL1-110123.pdf
10. B1-S10 - Camaro ZL1 specs, equipment, options, allocation (GM Authority, 2011) https://gmauthority.com/blog/2011/10/camaro-zl1-specs-equipment-options-allocation/
11. B1-S11 - 2015 Dodge Challenger SRT Hellcat press kit (FCA US (Stellantis North America media), 2014) https://media.stellantisnorthamerica.com/pdf.do?id=16204
12. B1-S12 - Tremec TR-6060 transmission (Wikipedia) (Wikipedia contributors, 2026) https://en.wikipedia.org/wiki/Tremec_TR-6060_transmission

13. B1-S13 - 2019 Chevrolet Camaro ZL1 product guide (mirror at automobilrevue.cz) - free_from_rightsholder (mirror)
14. B1-S14 - 2016 Mustang Shelby GT350 / GT350R tech specs (Ford, 2015) - https://media.ford.com/content/dam/fordmedia/North%20America/US/2015/08/24/gt350-gt350r-tech-specs.pdf - free_from_rightsholder
