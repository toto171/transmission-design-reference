# B2 · Honda Civic Type R 6MT (primary); Aisin AZ6 / TL70 (secondary)
Type: 6-speed manual transaxle, transverse FWD, helical LSD, rev-match · Supplier: Honda Motor (in-house) · Production years: null (not in sources) · Pack version 0.2 · Built 2026-10-31 (pass 2)

Primary choice: Honda, because Honda's EU press release gives a full ratio/final-drive/torque/mass/tyre table. The Aisin AZ6 is a rear-wheel-drive longitudinal unit (not transverse as the brief says) and has no public ratings in the documents reachable; it is recorded as secondary with all values null.

## Applications
| Vehicle | Engine | Torque Nm | Power kW | Kerb kg | Tyres | Final drive | Source |
|---|---|---|---|---|---|---|---|
| Honda Civic Type R (FK8), Europe, 2017 (2.0 VTEC TURBO, 6MT) | 2.0 L VTEC TURBO I4 | 400 | 235 | 1380 | 245/30 R20 front and rear | 4.111 | B2-S01 |
| Honda Civic Type R (FK2), Europe, 2015 | 2.0 L VTEC TURBO I4 | null | null | null | 235/35 R19 | null | B2-S02 |
| Honda Civic Type R (FL5), 2023 | 2.0 L VTEC TURBO I4 (more powerful, no figures in S03/S04) | null | null | null | null | null | B2-S03,B2-S04 |
| Honda Civic Type R (FL5), US, 2023 (2.0 VTEC TURBO, 6MT) | 2.0 L VTEC TURBO I4 | 420.3 | 234.9 | 1446 | 265/30 R19 | 3.842 | B2-S07 |
| Honda Civic Type R (FK8), US, 2021 (2.0 VTEC TURBO, 6MT) | 2.0 L VTEC TURBO I4 | 400.0 | 228.2 | 1416 | 245/30ZR20 | 4.111 | B2-S08 |

FK8 (EU), FL5 (US 2023) and FK8 (US 2021) rows are complete; the original FL5 row and FK2 have no numbers.

## Ratios and spread
| Gear | 1 | 2 | 3 | 4 | 5 | 6 | R | Final drive |
|---|---|---|---|---|---|---|---|---|
| Ratio | 3.625 | 2.115 | 1.529 | 1.125 | 0.911 | 0.734 | 3.757 | 4.111 |
| Step g(i)/g(i+1) | 1.714 | 1.383 | 1.359 | 1.235 | 1.241 | - | - | - |
| Overall (x FD) | 14.902 | 8.695 | 6.286 | 4.625 | 3.745 | 3.017 | 15.445 | - |

Spread 1st/6th = 4.939 (derived). Speed per 1000 rpm by gear (derived, nominal rolling radius 0.3275 m from 245/30R20): 8.29 / 14.2 / 19.64 / 26.7 / 32.97 / 40.92 km/h.
Check: 272 km/h in 6th gives about 6648 rpm, near the 6,500 rpm power peak (derived, plausibility only).

## Capacity and package
| Item | Value | Unit | Source | Confidence |
|---|---|---|---|---|
| Engine peak torque | 400 | Nm | S01 | High |
| Gearbox torque rating | null | Nm | - | not public |
| Max permissible vehicle weight | 1760 | kg | S01 | High |
| Vehicle kerb weight | 1380 | kg | S01 | High |
| Gearbox mass | null | kg | - | not public |
| Length / centre distance | null | mm | - | not public |
| Housing | fin-shaped case, material null | - | S01 | Medium |

## Shift elements and actuation
Manual lever. Rev-match control aligns engine speed to mainshaft speed on up and downshifts (switchable; stronger blip in +R). Synchroniser type: not public in the Honda documents found (the 'carbon synchro' claim from the brief was not located). Single-mass flywheel (clutch inertia 25% lower). Helical LSD. Water-cooled gearbox oil cooler and finned case.

## Fluid and service
Not public in documents retrieved (owner's manual not found). Null.

## Efficiency, shift and durability data
None public. Top speed 272 km/h; 0-100 km/h 5.7 s (vehicle level).

## Cost and teardown findings
None public.

## Design observations
FK8 final drive is 7% lower than FK2 (implied FK2 final drive about 4.42, derived, Low). First-gear tractive force at the wheels, ideal: 18.2 kN, i.e. 1.345 x vehicle weight at kerb mass (derived; FWD traction will limit this).

## What the sheets will check against this pack
- Ratio selection and step progression (S01-type check): 3.625 to 0.734, spread 4.939, steps 1.714, 1.383, 1.359, 1.235, 1.241 (not strictly progressive: last step 1.241 is larger than 1.235).
- Gradeability: first-gear force above; kerb 1380 kg, tyre 245/30R20, FD 4.111.
- Top-speed gearing: 272 km/h at peak-power rpm (derived).
- Rev-match logic: qualitative only.

## Conflicts and open items
1. Brief says AZ6 is transverse: it is not (RWD, longitudinal). Brief also says 'GR Supra? no - check': AZ6 is not documented for the Supra here.
2. Honda's table is preliminary (press release, pre-homologation); final values may differ slightly.
3. FL5 and FK2 specs, Honda carbon-synchro description, fluid, fill and mass: not found. Web search budget ran out, so Honda UK/JP spec sheets and owner's manuals were not located.
4. Honda JP 'civic_spec_list.pdf' (1 page, May 2026) is image-based Japanese with no machine-readable text; not used.
5. Only one application has kerb mass, tyre size and final drive (target was three).

## Pass 2 additions (2026-10-31)

Pass 2 adds two Honda US spec pages (B2-S07, B2-S08), both read through the WebFetch summariser (no local copy or MD5), and fills production_years (Medium). The EU FL5 table was not located.

| Item | FK8 EU 2017 (S01) | FK8 US 2021 (S08) | FL5 US 2023 (S07) |
|---|---|---|---|
| Gear ratios 1-6 | 3.625/2.115/1.529/1.125/0.911/0.734 | 3.625/2.115/1.529/1.125/0.911/0.735 | 3.625/2.115/1.529/1.125/0.911/0.734 |
| Reverse | 3.757 | 3.758 | 3.757 |
| Final drive | 4.111 | 4.111 | 3.842 |
| Overall ratios (DERIVED, gear x final) | 14.902, 8.695, 6.286, 4.625, 3.745, 3.017 | n/a | 13.927, 8.126, 5.874, 4.322, 3.5, 2.82 |
| Torque / power | 400 Nm / 235 kW | 295 lb-ft (400.0 Nm) / 306 hp (228.2 kW) | 310 lb-ft (420.3 Nm) / 315 hp (234.9 kW) |
| Kerb / curb | 1380 kg | 3121 lb (1416 kg DERIVED) | 3188 (lb assumed; 1446 kg DERIVED) |
| Tyres | 245/30 R20 | 245/30ZR20 | 265/30 R19 |

The FL5 uses the same gear set with a numerically lower final drive (3.842 vs 4.111, about 7 percent taller, 4.111/3.842 = 1.070 DERIVED). Overall spread 1st/6th = 4.939 in both.

## Sources
1. B2-S01 - 2017 Honda Civic Type R: press release and technical specifications (preliminary) (Honda Motor Europe, 2017) https://hondanews.eu/eu/en/cars/media/pressreleases/108909/2017-honda-civic-type-r1
2. B2-S02 - New Honda Civic Type R Throws Down Nurburgring Gauntlet (news release, 3 Mar 2015) (Honda Motor Co. (Honda Global), 2015) https://global.honda/en/newsroom/worldnews/2015/4150303Civic-Type-R.html
3. B2-S03 - Honda Holds World Premiere of the All-new Civic Type R (news release, 21 Jul 2022) (Honda Motor Co. (Honda Global), 2022) https://global.honda/en/newsroom/news/2022/4220721eng.html
4. B2-S04 - All-New 2023 Honda Civic Type R is the most powerful Type R ever (US news release, 21 Jul 2022) (American Honda Motor Co., 2022) https://hondanews.com/en-US/honda-automobiles/releases/release-40b876fa88ce36bf41449f6e4401464a-revealed-all-new-2023-honda-civic-type-r-sets-new-benchmark
5. B2-S05 - Were we (and Aisin) wrong about the BRZ / FR-S / GT 86 manual transmission? Or is Scion? (Kaizen Factor (J. Ruhi), 2012) https://kaizenfactor.wordpress.com/2012/04/26/were-we-and-aisin-wrong-about-the-brz-fr-s-gt-86-manual-transmission-or-is-scion/
6. B2-S06 - Toyota 86 (Wikipedia) (Wikipedia contributors, 2026) https://en.wikipedia.org/wiki/Toyota_86

7. B2-S07 - 2023 Honda Civic Type R - Specifications & Features (American Honda Motor Co., 2022) - https://hondanews.com/en-US/honda-automobiles/releases/2023-honda-civic-type-r-specifications-features - web_page
8. B2-S08 - 2021 Civic Type R specifications (Honda Information Center) - https://www.hondainfocenter.com/2021/civic-type-r/feature-guide/civic-type-r-specifications/ - web_page
