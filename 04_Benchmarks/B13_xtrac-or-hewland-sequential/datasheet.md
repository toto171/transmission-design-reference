# B13 · Hewland LLS-200 / LWS-200 sequential (primary); Xtrac P-series (secondary)
Type: 6-speed sequential dog-engagement GT rear transaxle · Supplier: Hewland Engineering · Production years: null · Pack version 0.1 · Built 2026-10-31

Hewland chosen because its pages publish complete ratio option tables, mass and torque; Xtrac's pages give torque, mass and actuator data but no ratio tables.

## Applications
Clients named on the pages: Michelotto Ferrari 458 GT3/GTE (MLS variant), Chevron GT3, GTA GT300 mother chassis (LLS); Chevron GT3, SCG003, Mosler, KRB Lotus Esprit (LWS). No engine torque, mass or tyre data are public for these (null).

## Ratios and spread
Final drive options (crown/pinion): LLS-221-9:31 = 3.444, LLS-221-10:31 = 3.1, LLS-221-11:31 = 2.818, LLS-221-12:31 = 2.583, LLS-221-13:31 = 2.385.
Layshaft integral 1st: LLS-13:37-INT = 2.846, LLS-14:37-INT = 2.642, LLS-14:36-INT = 2.571, LLS-14:34-INT = 2.429.
3rd/4th options L (23): 2.167 down to 1.217. 5th/6th options H (26): 1.474 down to 0.889. LWS hubbed 2nd (5): 2.235, 2.125, 2.063, 2.0, 1.882.
Full lists with part numbers are in data.json. Derived in Python: ratio = driven teeth/driving teeth agrees with every listed ratio within 0.002. Theoretical gear span (max 1st / min 6th, no final drive) = 3.201; first-gear overall incl. final drive spans 5.793 to 9.802. Step sizes are not computed because no complete production set is published.

## Capacity and package
| Item | LLS-200 | LWS-200 | Source | Confidence |
|---|---|---|---|---|
| Max engine torque (Nm) | 610 | 935 | S01, S02 | High |
| Mass Mg / Al (kg) | 58 / 66 | 63 / 69 | S01, S02 | High |
| Torque density Mg (Nm/kg, derived) | 10.52 | 14.84 | derived | Medium-high |
| Case | Mg or Al | Mg or Al | S01, S02 | High |
| Length, centre distances | null | null | - | not public |
| Max input speed | null | null | - | not public |

Xtrac for comparison (torque Nm / mass kg): P1152 540/59, P1159 820/64, P1293 670/62, P1276 800/null (S05-S08). Torque density (derived): Xtrac P1152 59 kg: 9.15, Xtrac P1159 64 kg: 12.81, Xtrac P1293 62 kg: 10.81 Nm/kg.

## Shift elements and actuation
Non-synchronised face dogs (stated on the sister RGT-200 page), 'sophisticated dog and fast selection mechanism', selector barrel (LWS). Manual sequential or Hewland Semi-Auto 'Paddle Shift', integrated with the 'SE' selection mechanism. Piston/seal assembly tools in the LLS tooling list imply a built-in piston actuator; pneumatic vs hydraulic not stated. Xtrac: IVA pneumatic rotary actuator (9-position barrel, 40 deg per shift, 1.2 kg) and ESA electric ratchetless actuator (30 A nominal during shifting); P1276 'overlapping gearchange barrel enabling near seamless gear shifting'. Published shift times: none.

## Fluid and service
Pressurised distribution, 250 micron internal and 50 micron pressure filters, cooler connections, magnetic drain plugs (S01). Oil spec, fill, pump type: null.

## Efficiency, shift and durability data
None public.

## Cost and teardown findings
None public.

## Design observations
Longitudinal straight-cut cluster behind the spiral bevel final drive (transaxle). Plate-type Powerflow differential with adjustable preload. Gear option lists show a fixed final-drive, layshaft, L-set and H-set modular structure (customer picks ratio pairs). LWS = LLS with wider gears, new pinion shaft, selector barrel and spacer plate for +53% torque (derived: 935/610).

## What the sheets will check against this pack
- Ratio selection for sequential boxes: option ranges per position.
- Dog-clutch capacity sheet: only torque ratings and masses (no dog geometry).
- Torque density benchmark: 9.2 to 14.8 Nm/kg across Hewland/Xtrac units.
- Shift-time and seamless-shift sheets: no public numbers (qualitative Xtrac claim only).

## Conflicts and open items
1. Brief expected shift times and Xtrac/Hewland seamless-shift/ISG patents. Shift times: none public. Patents (corrected, BACKLOG 238): the Xtrac patents are held in the library as L08-025 (US 8,424,405) and L08-026 (US 7,428,854), and the Zeroshift family as L08-021 to L08-024; this pack did not read them. No Hewland seamless-shift patent is among the held documents. The finding that no public shift time exists stands.
2. Hewland publishes no PDF data sheets found; its web pages serve as the sheets (web_page rows, no hashes).
3. Pneumatic vs hydraulic actuation for the Hewland built-in actuator is not stated.
4. Hewland '*' marks on some ratios are unexplained on the page.
5. LLS 2nd-gear options are not listed on the LLS page.

## Sources
1. B13-S01 - LLS-200 (Hewland Motorsport product page) (Hewland Engineering, 2026) https://motorsport.hewland.com/browse-products/?singleproduct=723
2. B13-S02 - LWS-200 (Hewland Motorsport product page) (Hewland Engineering, 2026) https://motorsport.hewland.com/browse-products/?singleproduct=725
3. B13-S03 - RGT-200 (Hewland Motorsport product page) (Hewland Engineering, 2026) https://motorsport.hewland.com/browse-products/?singleproduct=729
4. B13-S04 - Hewland Motorsport product catalogue (browse-products) (Hewland Engineering, 2026) https://motorsport.hewland.com/browse-products/
5. B13-S05 - P1152 Longitudinal Sportscar Transaxle (Xtrac Limited, 2026) https://www.xtrac.com/product/p1152-longitudinal-sportscar-transaxle/
6. B13-S06 - P1159 Transverse LMP Gearbox (Xtrac Limited, 2026) https://www.xtrac.com/product/p1159-transverse-lmp-gearbox/
7. B13-S07 - P1293 Australian Supercars Transaxle (Xtrac Limited, 2026) https://www.xtrac.com/product/p1293-australian-supercars-transaxle/
8. B13-S08 - P1276 GT Transmission Range (Xtrac Limited, 2026) https://www.xtrac.com/product/p1276-gt-transmission-range/
9. B13-S09 - P1254 Integrated Valve Actuator (IVA) gearchange unit (Xtrac Limited, 2026) https://www.xtrac.com/product/p1254-integrated-valve-actuator-iva-gearchange-unit/
10. B13-S10 - P1399 Electric Servo Actuator (ESA) gearchange unit (Xtrac Limited, 2026) https://www.xtrac.com/product/p1399-electric-servo-actuator-esa-gearchange-unit/
11. B13-S11 - Xtrac and Hewland seamless-shift / ISG patents (Google Patents / Espacenet, ): held as L08-025, L08-026 (Xtrac) and L08-021 to L08-024 (Zeroshift), collection 08; not read into this pack 
