# Changes and open items: Part VIII (chapters 26–29)

New in Revision B; no Revision A text. Lane B, 2026-11-07, round 8 stage 3. Four chapters: ch26 final drives, ch27 differentials and limited-slip devices, ch28 AWD couplings (guide merged), ch29 transfer cases and portal axles.

Structure: the charter's five topics sit in four chapters. Transfer cases and portal axles share one chapter because the held material is one thesis and patents, and it comes after couplings so that the on-demand case can reuse the coupling physics.

## Charter topics to chapters and sections (RULINGS_2026-11-07_fable.md, 'Part VIII in four chapters')

| Charter topic (§5, Part VIII) | Chapter and sections |
| --- | --- |
| Final drives and differentials | ch26 Final drives, §26.1–26.9 (the hypoid and bevel stage); ch27 §27.1 The open differential, §27.2 Sizing the open differential |
| Limited-slip devices | ch27 §27.3 Describing limited slip, §27.4 The ramp clutch LSD, §27.5 Preload, §27.6 Speed-sensitive and helical devices, §27.7 Lockers and electronic LSDs, §27.8 Choosing |
| Transfer cases | ch29 §29.1 What a transfer case does, §29.2 The low range, §29.4 What to do without a sheet |
| AWD couplings | ch28 AWD couplings, §28.1–28.11 (guide merged; map below) |
| Portal axles | ch29 §29.3 Portal axles and hub reduction, §29.4 What to do without a sheet |

## Round 9 (2026-11-07): rulings applied

| Ruling | Passage | Change |
| --- | --- | --- |
| Fable §188(d); round 9 table | ch27 intro, §27.4 S08.4, §27.5 box, §27.8, summary 5 | The two seatings stated: spring between the side gears, sum; spring grounded to case or cross, maximum. Each cited to its own basis (spec owner's free-body argument; L09-034 Fig. 14c, L09-095 Fig. 3.17b). The 2800 N m values of the table are now S08 pending marks (rows VIII-27.17–20, S08 SPEC v0.1.3 §8) |
| Round 9 §198(a) | §27.6 | Helical TBR a measured or supplier input, NOT_RUN without one |
| Round 9 §198(b) | §27.4 | Ramp angle band 30–80° on motorsport units, now S08 §3's typical |
| Round 9 §198(c) | §27.1 box | Not a method conflict: S08 stays ideal (L09-095 eq. 3.21), friction figures INFO; TBR printed 1.445 and 1.408, with L09-036 p. 62's 1,406 and p. 65's 'worst case' wording |
| Round 9 §196(a) | ch26 conflict box | b ≈ 0.33 R_m = 0.283 R_e on b_2, as an optimum (new row VIII-26.52) |
| Round 9 §196(b) | ch26 conflict box | 20°/20°, included 36–40°; 39.711° on G31.75 (new row VIII-26.53); 'traction'/'thrust' stays a labelled reading |
| Round 9 §196(c) | §26.2, ch26 oil box | Flag at E > 0.05 d_e2, INFO below; E/d_e2 18.9 % on d_e2 168.4 mm replaces 18.7 % on 'about 170 mm' (row VIII-26.13 and VIII-26.51 withdrawn, VIII-26.12 now S08) |
| Round 9 §196(d) | §26.3 | d_e2,max a programme input, no typical printed |

## S08 this round

S08 is being updated in parallel: no value was read from the module, results/S08.json or the workbook. Every `\pend{S08}` carried value is the v0.1.2 spec formula evaluated in `tools/partVIII_checks/` on printed values. BACKLOG 188(d) (sum or maximum): ch27 §27.5 reports it in a conflict box with L09-034 and L09-095, shows both on L09-034's case, adopts neither. The worked example runs at T_pre = 0.

## AWD guide merge map (06_Guides/awd-torque-couplings-study-guide.md, frozen)

Rule, as in ch09: a guide fact is carried only if it maps to a held L/C/B11 ID. About 30 of the guide's 135 URLs resolve; the rest are left out or stated without a number.

| Guide section | Where it went | Left out |
| --- | --- | --- |
| 1 Why AWD needs a coupling | §28.1 | History table cut to rows with IDs (L09-084, C09-031, C09-022, L09-059, L09-060); dates resting on press pages, including the Jensen FF note, left out |
| 2 Where the coupling sits | §28.2 table | Vehicle examples without a held source |
| 3 Anatomy | §28.3 | The part-by-part table as a table; its held facts are in the prose |
| 4 Actuation families | §28.4 table | Magna and Honda SH-AWD figures; naming table beyond ITM |
| 5 The physics | §28.5 | Subaru tyre limit; patent numbers not read on the page (20/640 ms, 40 %, 20 mph, 1–5 % slip) |
| 6 Control | §28.6 | Driver modes; Suzuki, Volvo, DE102015214624 |
| 7 Friction, fluid, thermal | §28.7, §28.5 | Lining table (Chapter 16 covers it); service-interval table (trade sources) |
| 8 Design steps | §28.8 list | none |
| 9 Worked example | §28.8 | Subaru step replaced by the 1.5 % spare; numbers recomputed, all within rounding |
| 10 Failure modes | §28.9 table | FCP Euro and AAA items |
| 11 Testing | §28.10 | SAE 2006-01-3271, FZG KLP-260 rows |
| 12 Trends | §28.11 | Toyota, AAM, Magna eDecoupling, market estimates, company news |
| 13 India | not carried | All trade press; the charter puts India in Part XI |
| 14 Glossary, 15 Sources | not carried | Terms defined in the text; sources by ID |

## Sources and reading limits

- Patents L09-046–049, 051–054, 076–079, 081–084, 086–093 have no text layer and no OCR tool is on this machine. Cited by title for the mechanism only; no numbers. L09-080 cols 3–4 were read as page images, L09-059 pp.01–02 likewise (shifted text layer). L09-085 has text.
- L09-068's ball-ramp equations are images; the friction form in §28.5 is the guide's reading.
- Pack sources cited as IDs: B11-S01, S14, S17, S18, S21, S22 (Part VII precedent, not yet ruled by lane D).

## Logged

BACKLOG 196 (S08 from ch26), 198 (S08 from ch27, lane-a-lite note), 203 (S12 coupling role, unowned relations), 204 (no sheet for transfer case or portal; library), 205 (lane D review). ERRATA 2026-11-07: L09-034 60° against 45°. BACKLOG 188(d), 196 and 198 ruled 2026-11-07.

## Numbers

178 recompute rows (`tools/recompute_partVIII.py`, `PartVIII_recompute.csv`), 55 pending (37 S08, 18 S12), 13 calibration uses, one `\nosrc`.
