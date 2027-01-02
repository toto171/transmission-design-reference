# ch36 The architectures compared (synthesis): evidence notes (lane B, 2026-11-07, round 10 stage 3)

New source read: L12-012 (EPA Automotive Trends 2025), text layer pp. 77–79 (printed page numbers at page foot): MY2024 pairings by powertrain ("diesel engines were most often paired with a ten-speed lockup transmission"; mild hybrids "most often paired with an 8- or 9-speed"; "strong hybrids most often use a hybrid CVT"; PHEVs "traditional automatic transmissions, CVTs, and single-speed"; BEVs single speed, "a limited number of high-performance EVs do have a 2-speed transmission"; "non-lockup transmissions (likely DCTs)") on p. 78; manuals "almost 35% … in model year 1980 … below 1% of all production since model year 2021" and the MY2012 gear-count crossover on p. 79.
- S27 SPEC v0.1 (§1–§8).
- Reused from earlier chapters, with their sources and row ids: ch24 (L04-050 Fig. 10 p.112, p.113: 190 → 80 kW; 1.9–2.7 vs 0.6–0.8), ch23 (Rosenberger L04-058 pp. 20–22, rows VII-23.66, 23.95; Eaton L04-060 p.86; Piracha L02-010 p.9; VII-23.104), ch22 (9.04, 18 100 rpm, controller-limited launch), ch25 (Mueller and Gorgels L12-044 p.58), ch15 (Li and Sunden L01-006 p.18, stall ratio 2.0), ch31 (IX-31.01, 31.07), ch35 (Table tab:bbdens), ch21 (78.4 kg, Burress 2017 p.17).

Lane B reasoning (also in CHANGES_PartX.md): the framing 'a ratio buys an operating point or a machine'; the reconciliation in the conflict box (equal machine vs resized machine); the coverage reading of the benchmark set against the EPA categories; the observation that the set has no multi-speed DHT (BACKLOG 265).

## Round 12 (lane B, 2026-11-08)

- S27 v0.1.0 roadmap.json read: 127 rows; TRD-001, 002, 003, 004, 006, 009, 010, OQ-001 and gaps GAP-01, GAP-04 as cited in ch36 (mapping: 03_Sheets/S27_technology-roadmap-tracker/CHANGES.md, BACKLOG 295).
- L12-012 printed p. 76 checked in the PDF (pdf p. 82): "6-speed transmissions peaked in model year 2013 at 60% of new vehicle production, but then fell quickly, down to 8% by model year 2024 ... In model year 2024, vehicles with 8-speed transmissions accounted for 33% of all new vehicles".
- S27 CHANGES method choice 1: L13-027 (SIAM annual report) holds no transmission table; C13-013 (SIAM statistical profile) cited-not-held. Corrects ch36's round-10 parenthesis on the India example.
- 'provisional': not in ch36's title or in any Part X file or its git history (git log -S); nothing to remove.

## Round 12, release pass (2026-11-08), BACKLOG 318 from 00_Charter/reviews/2026-11-08_synthesis.md

- L04-060 read with pdftotext, pdf pp. 87-88 (printed 85-86). Printed p. 85: Subtask 6.2, light-duty application, BYD e6, Table 33: 2380 kg, 140 km/h, 90 kW, 450 N m; baseline final drive 5. Printed p. 86: the simulation quantifies the energy saved by a smaller motor of the same 90 kW and half the baseline torque (225 N m); final drive 3.5, first gear 2.2; "the motor loss is decreased by 45% ... equal to 9% energy savings"; "the acceleration performance is worse than the baseline" (0.5 s torque interrupt, equivalent mass at high gear ratio incl. motor inertia, untuned shift logic). The bus is Table 32 (printed p. 85, 12 m city bus). ch36 box and ch23 sec:tspwhy rewritten to this; no cost claim (no held source prices the machine).
- L04-050 printed p. 114 (pdf 15): "In all segments, the P2 HEV requires the lowest total electrical power." ch24 Table tab:dhtpower: P2 80/100/140 kW, power split + four-speed 80/100/170 kW. ch36 worked example names both.
- S27 roadmap.json at 48f8f54: 137 rows (STD 93, REG 14, TRD 10, TGT 9, OQ 8, PAT 3), 16 gaps; STD-055 JASO M349, STD-056 MIL-HDBK-338B, STD-057 MIL-STD-1629A, STD-058 AIAG-VDA, STD-059 API GL-4, STD-060 API GL-5; JASO and API rows say 'no held text; C-row requested (BACKLOG 315)'. TRD-010 carries the CAFE 2027 credit (L13-020) and the ICCT note (L13-029 pdf p. 9, printed p. 7: "Advanced transmissions (automated manual and continuously variable) further improve real-world efficiency").
- L12-001 printed p. 3-22 (pdf 29), glossary: "For OEM internally manufactured components, the net manufacturing cost impact to the OEM includes total manufacturing costs and packaging costs; mark-up costs are addressed through the application of an indirect cost multiplier." Cited in ch35 sec. 35.2 (318(h)).
- ch35 TR-6060: B1 data.json gives 880 N m for the 650 lb ft rows; 650 lb ft = 881.28 N m (X-35.24). Erratum box now says which is which.
- s02 VERSION 0.4.6 (b2cfde8), ch36 sec:synopen.
