# Part VI (chapters 18–21): sources, decisions and open items

Lane B, 2026-11-02. Part VI, "Continuously variable transmissions" (charter §5: belt and chain, control, toroidal, power split), is rebuilt from Revision A Part IV (chapters 11–14). Build: `build/PartVI.pdf`, 93 pages; whole book 325 pages; no undefined or multiply-defined references, no overfull boxes, no `ID?`. 88 pending markers and 27 calibration uses in the build log (one requested mark, empty), every `\calib` name and `\sheq` label checked by script against the current specifications. Arithmetic: `tools/recompute_partVI.py` → `tools/PartVI_recompute.csv`, 514 rows, ids unique, every `\rc` id present.

| Rev B | Title | Rev A source (raw text lines) | Pages | \pend / \calib / \rc / \nosrc | Boxes (conflict / erratum / WE) |
| --- | --- | --- | --- | --- | --- |
| 18 `ch:beltvariator` | The pushbelt and chain variator | ch 11 (105–1150) | 20 | 36 / 10 / 73 / 7 | 15 / 8 / 3 |
| 19 `ch:cvtcontrol` | Controlling the variator | ch 12 (1150–2085) | 16 | 30 / 8 / 98 / 6 | 6 / 1 / 4 |
| 20 `ch:toroidal` | The traction drive and the toroidal variator | ch 13 (2085–3140) | 22 | 2 / 3 / 88 / 6 | 3 / 6 / 6 |
| 21 `ch:powersplit` | The power-split eCVT | ch 14 (3140–end) | 18 | 19 / 4 / 47 / 14 | 6 / 7 / 1 |

## How it was built

Four writer agents (Opus), one per chapter, from a common brief (`05_Evidence/PartVI/WRITER_BRIEF.md`): each read its Revision A chapter in full, opened the library pages behind every number it kept, searched the manifests for held documents Revision A had not used, wrote the chapter, two check scripts and a notes file. The notes files (`05_Evidence/PartVI/ch18_notes.md` … `ch21_notes.md`) list the sources read with pages, the reasoning supplied without a printed source, the Revision A errors, the spec items and the library defects, chapter by chapter; this file does not repeat them. Lane B then wired the citations (25 new aliases in `tools/build_citations.py`), checked labels, marks and row ids by script, built the part and the book, and re-read on the page a sample of the riskiest attributions (below). Revision A's two Part IV figures are cropped by `05_Evidence/RevA/crop_figures.py` (text layer limited to the figure) and used in chapters 18 and 20.

Lane B's page checks (all hold): van der Meulen Table A.1 (L03-109 pdf p.233: A_p 197.92, A_s 97.19 cm², L 649.68 mm, E_b 1.73 × 10¹¹ and E_e 2.10 × 10¹¹ N/m²) and Table A.2 (WFC280 is a Mercedes-Benz unit); van Drogen (L03-119) "approximately 400 elements"; Nakazawa 2018 (L03-011) f_1st 1150 Hz at N_in 1450 rpm; de Metsenaere (L03-104) 79.01 % and the garbled 82.71 %; ORNL 2010 Prius (L10-001 printed p.41) power-split set 30/23/78 with four planets, reduction set 22/18/58, (77/24)(55/54) = 3.27; ICCT (L04-006 pdf p.32) €2,231 / €2,081 / €1,175 with the €869 credit.

## Decisions lane B took

- Part VI keeps the dedicated hybrid transmission to Revision A's scope in ch21 and points to Part VII for the rest (charter §5 puts DHTs in Part VII).
- The toroidal chapter is written although no sheet owns the variator; it says so in its first box and uses `\rc` (not `\pend`) for every number no sheet will produce. The missing sheet is a BACKLOG row, not a reason to shorten the chapter.
- Revision A's unresolved citation labels are replaced by held documents ("Van Doorne P811" → van der Meulen Table A.1 and Bonsen; "LuK chain" → the Toyota CRDL/JTEKT chain of L03-010, which is what Revision A tabulated; "GCI" 500 N m → Aladagli p.90, a GCI SUV chain). Statements resting on L03-084/085 (not on disk) are dropped.
- Locators are printed pages, as in Part V; Burress 2017 (slides) uses slide numbers.
- Chapter 18 carries fifteen conflict boxes, most of them S16 gaps. S16 is v0.1 and has not had a review round; the boxes are the evidence the spec owner needs. Once S16 is ruled, most become notes.

## Specification items (BACKLOG rows of 2026-11-02, from the notes files)

- **S16 (belt/chain, v0.1):** speed vs geometric ratio not separated (S16.1); Toyota 9° claim in §9 unsourced and contradicted by flank-angle matching; step 2 open "?" on which pulley sets capacity (min(F_p, F_s)); no absolute safety form (30–50 N m); slip-control S_clamp 1.05–1.15/1.08 unsourced; step 5 traction peak "1–2 %" ratio-independent (Low peaks near 3 % at ~0.09); no adhesive-wear failure line; step 6 efficiency not the validated factorisation, §7(c) relies on unretrieved Argonne data; no Ide/CMM shift-rate model, no sheave-deflection term; order frequencies and chain link tension listed as outputs without formulas; §7(b) 20–60 bar unsourced (B7 example gives 64.6 bar); thrust-ratio range 0.6–2.0 against the held map 0.57–1.75; no centrifugal/spring term although cylinder pressures are output; no variator minimum-pressure mark; no torque feedforward; ratio convention inverse of the control literature; a minimum-primary-radius mark is requested (ch18 WE, empty `\calib`).
- **Toroidal variator:** no sheet. An S16 toroidal step or a new sheet: cavity geometry and spin, contact load Q = T/(n μ_app r₁), Hertz and S20.2 film, Lundberg–Palmgren contact life (RP-1154 eq. 27) with the Weibull system rule (eq. 33) over the S02 spectrum, loading cam (eq. 56), power-split share; marks for μ_max(p, U, T, spin), applied fraction, K₄. No benchmark pack.
- **S20:** no CVT-fluid boundary-friction record (CAL_S20_gamma_lim is EHL traction-fluid physics); gamma_lim has no temperature or spin dependence; step 2a Roelands with temperature-independent Z unsafe for traction fluids (Hamrock p.58).
- **S07:** no traction-contact brinell check (5.17 GPa AFBMA limit) if S07 is to hold traction life.
- **S15:** β_eff(p, x_air) air term (BACKLOG 133, also from ch19's comparison with van der Meulen, ×11.6 at 30 bar; gauge or absolute p unstated); no structural compliance term in S15.3 (for a pulley cylinder ~15× the oil's); CAL_S15_p_min 4.5 bar does not cover a variator.
- **S18:** variator loss is an input map only; pump power not tied to S16's clamping pressure; no electrical-branch loss term for a power split.
- **S14/S17:** no recirculation flag (negative P_el) in S14 steps 7/9; S17's motor loss map is set up for an EV drive unit, not an eCVT branch. S14 §7 B8 case: the 30/23/78 set does not close as a standard-centre set (profile shift ≈ +1.13 on the sun–planet mesh), nor does the Camry's 23/18/57 reduction set; accept with profile shift.
- **Packs:** B8 MG2 13 500 rpm (ORNL 2011) vs 13 000 rpm (ORNL 2017 slides); B7 holds no radii, torque split, cylinder areas, clamping pressures or pump displacement for the K120.
- **NOTATION:** chapter-local Ω, Ω_MP, χ_el, η_el, η_tr (ch21) and the S16 local β (β_v globally).

## Library defects (lane C)

L03-010 font maps "=" to "1" in the text layer; L03-104 xref errors, OCR text; RP-1154 (L03-082) and both Tanaka papers are image-only scans (OCR'd by the writer); L03-084, L03-085, L03-094, L03-095 not on disk (timeouts); van der Sluis 2006 and van der Noll 2009 cited second-hand, candidates for the to-source list.

## Open

Lane D review (REVIEW_REQUEST_PartVI.md). 88 pending markers wait for S16/S14/S15/S20; most numbers in ch20 are literature arithmetic until a toroidal sheet exists. Temporary page renders from the writers are in `T/_to_delete/ch18_writer_tmp/` and `ch21_writer_tmp/` (safe to delete; lane B cannot delete in the connected folder).
