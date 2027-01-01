# Part XI (Reference, appendices A–G) — changes and sources

Lane B, 2026-11-07, round 11 stage 2. Status: drafted, not done (review deferred to v1.1, Fable 219(b)). Whole book 544 pp.; Part XI pp. 427–544 (Appendix D lists every cited ID, 432).

## Map from the charter row (Revision A appendices A–E, extended)

| Appendix | Revision A | Revision B source | How made |
| --- | --- | --- | --- |
| A Notation | A Notation | `03_Sheets/NOTATION.md` v0.8 (lane C) | `tools/notation_to_tex.py`, mechanical; preamble with four boxes by hand |
| B Formula reference | B Formula reference | every `\sheq{}` in `chapters/*.tex`, `sheets_catalogue.json` | `tools/partXI_reference.py`; index ID → sheet → chapters (relations stay in the SPECs) |
| C Errata and conflicts | C Errata and conflicts (66 points) | every conflict/erratum box in `chapters/*.tex` | generated |
| D The library | D The reference library | `tools/citemap.csv`, `02_Library/*/manifest.csv` | generated |
| E Verified numbers | E Index of verified results | `00_Charter/verified_numbers.csv` | generated counts by part and status |
| F Sheet index | — (new) | `sheets_catalogue.json`, `\sheet{}` uses | generated; no versions or states printed (they change each round) |
| G Indian regulation | — (new; charter §9 India line) | L13-001, L13-004, L13-007, L13-011, L13-019, L13-020, L13-031; collection 13 reading guide | written by hand; rows XI-G.01–19 in `tools/partXI_checks/appG_bookrows.py`, register `tools/recompute_partXI.py` |

Sources read: L13-004 AIS-003 §§2–8 (PDF pp. 6–8); L13-001 AIS-137 Part 3 PDF pp. 224, 247–250, 401; L13-011 AIS-049 PDF p. 7; L13-007 AIS-039 PDF p. 1; L13-019 pp. 2–3; L13-020 pp. 1–8; L13-031 searched for gradeability (none found).

## Reasoning beyond the sources (lane B's; confirm or cut)

1. G §1 key idea: the AIS-003 test is a launch test, so the launch element (S11, S13, S17) carries it, and θ_t = 7° at GVW is the Indian input to S17.1 / S01 step 5.
2. G §1 worked example: the illustrative inputs G_o = 30 % and a 5 % shorter first gear; the force-balance check that §8.3's linear rule overstates by 0.44 % (sin vs tan, rolling resistance neglected).
3. G §2: the architecture split — a manual's certified result depends on ratios and prescribed shift speeds, an automatic's on its shift map.
4. G §3: the CAFE target rises with mass, so gearbox mass helps compliance only through measured consumption; the 6-speed credit is 21 % of the 5 % criterion's saving, and the reading that it pays for what the MIDC's fifth-gear tables do not see. The draft gives no rationale.
5. G erratum: the unit of c and "g CO/km" read as printing slips (dimensional argument and the 0.04217 factor).
6. A erratum: NOTATION's row `a` merges S01's acceleration with the centre distance (BACKLOG row, lane C).
7. G conflict: AIS-003 §6.2 holds 7° for all other vehicles, against the reading guide's "only the two-wheeler figure is held" (BACKLOG row, library owner).

## Corrections applied first (commit afaf997)

- ch31: the B13 seamless peak 1,544 vs 1,220 N m is a FAIL and a design finding, gated against CAL_S10_overload_factor × T_rating (default 2.0), with the engine-torque share as the lever (fable-3 §268); summary item 3 likewise.
- ch22: S17 step 2 gives the motor-side stage the smaller ratio, CAL_S17_stage_split as override; the struck 'larger first' and 3–4 band named (fable-3 §256, BACKLOG 256). ch23 stated neither, unchanged.
- ch34: S02 numbers X-34.01–15 carry [S02: pending] until S02 v0.4.x lands and lane C's rerun clears them (fable-3 §C).

## Deviations from the conventions

- Appendices B–F have a key-idea box each and no worked example, conflict or erratum box: they are generated indexes, and a box inside them would be invented. A has all four; G has all four.
- Notation tables are printed as escaped text, not typeset as math, so the conversion stays lossless.
