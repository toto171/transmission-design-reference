# Chapter 24 notes: Dedicated hybrid transmissions (lane B writer, 2026-11-02)

Chapter: `01_Book/RevB/chapters/ch24_dedicated-hybrid-transmissions.tex` (label `ch:dht`, sections `sec:dht*`).
Checks: `01_Book/RevB/tools/partVII_checks/ch24_bookrows.py` (82 rows, VII-24.01 to VII-24.83; VII-24.79 unused).
Rows VII-24.02-.13 (table ratios, cited as a range), .18, .22, .72 and .82 are support rows not individually cited.
Scope: ch21 (`ch:powersplit`) owns the power split; ch24 points to sec:psparch, sec:pspspace, sec:pspprius, sec:pspdht,
eq:psptorque, eq:psptr and tab:pspdht and repeats none of their numbers except the B8 reference ratios (rows VII-24.55/56 =
VI-21.95/94) and a back-reference to the 190 -> 80 kW result.

## Sources read (ID, pages) and what each supports

| ID | Label | Pages read | Supports |
| --- | --- | --- | --- |
| L04-050 | MDPI-Vehicles-DHT (Sieg, Kuecuekay 2020) | pp.100-125 (all) | concept list, shift matrices (Tables 1-4), mechanical effort, requirements (Tables 5-6), Fig. 10 machine powers (read from the bar labels on the page image, p.112), Table 7, mechanism quotes pp.113, 114, 119, 124, battery-state acceleration spread pp.120-121, ECMS p.111/116, eta_TM p.122 |
| L04-006 | ICCT (Dornoff et al. 2022) | pp.2-10, 24-26, 32-34 | series/parallel/power-split definitions p.6; P0-P5 positions pp.7-8; Table 2 p.9; Table 8 p.25 |
| L04-008 | Yang 2018 (new label) | pp.8-9 | ICCT DHT definition p.8; IHS 75 % / 50 % / 5 % p.9 |
| L04-027 | MDPI-Energies-Architectures (Wang et al. 2020) | pp.1, 7, 15-17 | "power-split (also called series-parallel)" p.1; wet-clutch cost sentence p.7; Renault IVT with dog clutches pp.16-17 |
| L10-018 | Chen 2020 (new label) | pp.1-20 (all) | worked example: architecture p.4, Table 1 p.4, eqs. 1-45 pp.5-13, Tables 2-4 pp.14-16, control rules p.16, WLTC p.18, acceleration p.19; i-MMD sizing statement p.2 |
| L10-071 | Burress 2015 (new label; ORNL FY2014 EDT annual report, OSTI 1220546) | printed pp.16-21 (pdf 34-39) | 2014 Accord teardown: mass, ratings, layout p.16; teeth, ratios, road speeds p.17; Fig. 2-15 labelled photo p.18 (checked visually: 65, 19, 49, 34, 20, 61, 66); laminations, 700 V p.18; Table 2-1 p.19; conclusions p.21 |
| L10-038 | Burress 2016 (new label; ORNL AMR 2016 EDT006 slides) | slides 9-10, 16-18, 30 | Accord inverter >99 %, motor+inverter >94 %, continuous 105/130 C, ratios 2.748 and 8.38 printed with the 19-tooth pinion |
| L02-010 | Piracha 2024 (existing label) | printed pp.19-24 (pdf 29-34) | CEVT P1/P3 dog-clutch DHT, modes, synchronisation by P1, "not time-critical", no-clonk window +5 to -20 rpm |
| L12-003 | FEV 2011 (new label; EPA-420-R-11-015) | printed pp.5, 56-57, 79-83 | Fusion eCVT cost: Table D-5 (2216.43 / 1047.17 / 1169.27), 1602.54 motor and controls, Table D-6, Table A-1, 95 % split p.57, 79 kW motor Table D-3 |
| L02-006 | Upendra 2014 (new label; existing alias "Chalmers DCT PHEV") | printed pp.12, 28, 30-31 | component price list Table 5.2 p.31; "very rough estimate" p.30 |
| L10-023 | Li 2022 (new label) | p.1 | hybrid reducer spectrum by power-source state; 26 % life difference |
| L10-025 | Wang 2026 (new label) | pp.1, 3 | P1-P3 DHT naming; whine from P3 motor orders 8 and 24 and MCU cover plates |
| L10-069 | Norman 2019 (new label) | printed pp.1-3 | P2-X definition; P3/P4 naming used differently (conflict box) |
| L10-001 | Burress 2011 (existing) | Table 2.1 p.6, p.3 | 2010 Prius MG1 42 kW, MG2 60 kW, engine 73 kW (reference point) |
| L04-040, L03-106, L10-030, L10-096, L12-029, L12-030, L12-049, L10-004, L10-060 | -- | skimmed | no DHT content usable beyond what is cited; not cited |

## New citation labels (lane B adds them to tools/build_citations.py)

| Label | Library ID |
| --- | --- |
| Yang 2018 | L04-008 |
| Chen 2020 | L10-018 |
| Burress 2015 | L10-071 |
| Burress 2016 | L10-038 |
| FEV 2011 | L12-003 |
| Upendra 2014 | L02-006 |
| Li 2022 | L10-023 |
| Wang 2026 | L10-025 |
| Norman 2019 | L10-069 |

Existing labels used: MDPI-Vehicles-DHT (L04-050), ICCT (L04-006), MDPI-Energies-Architectures (L04-027), Piracha 2024
(L02-010), Burress 2011 (L10-001).

## Reasoning supplied with no printed source (\nosrc in the text)

1. sec:dhtpower: the single-ratio traction machine must meet the top-speed cap and the launch torque, "torque and speed together
   are power" (link to S17.1). The paper states the requirement; the S17.1 link is the book's.
2. sec:dhtpower: "rerun the search, not scale this table".
3. sec:dhtsp: series round trip 0.94^2 = 0.88 assumes the generator path matches the motor's measured best (>94 %).
4. sec:dhtmatrix: a parallel mode needs one more element applied than its neighbouring eCVT mode (read from Table 4, generalised).
5. sec:dhtlogic: the slip energy and machine speed limit at a mode change are the design checks.
6. caution (fixed modes): a clutch-locked parallel mode has no reaction loss.
7. sec:dhteff, Table 24.6: the mode-by-mode loss structure.
8. sec:dhtwe, B8 paragraph: the Prius gain equals the MP ratio; "which member the engine drives is the first decision".
9. sec:dhtcost: mixing 2010 teardown and 2012-13 prices makes the 2200 USD vs 422 USD comparison indicative only.
10. sec:dhtchoose: the six-step decision path.
11. Worked example: "the published Table 4 includes the 0.95 efficiency, though the paper does not say so" (inferred from the
    recomputation, rows VII-24.41/43/45/47 within 0.4 %).

## Errata in published sources

1. L10-071 (ORNL FY2014 report) p.17 text: "the driven gear has 39" teeth; the labelled photo (Fig. 2-15, p.18) and
   L10-038 slide 30 show 19, and only 19 reproduces the printed 8.38 and 2.748 (row VII-24.20: 39 would give 4.08).
2. L10-071 p.17 and L10-038 slide 30: "2000 rpm correlates to 66 mph"; with the printed 2.748 and ~13 axle rpm per mph it is
   56 mph (row VII-24.23, -15.5 %); 4000 rpm -> 112 mph checks (VII-24.25).
3. L04-050 p.119: "total outputs of 170 kW-190 kW and 270 kW-290 kW" for PS-DHT and SP-DHT; Table 7 p.116 selects
   190-210 and 270-280 kW (and Fig. 10 gives 190 kW minimum).
4. L10-018 Table 2 p.14: tyre radius "0.376 mm" should be 0.376 m (rows VII-24.34 to .38 reproduce Table 4 with metres).
5. L10-018 Table 4 p.16: the wheel torques include the 0.95 average mechanical efficiency of Table 3 without saying so
   (stated in the worked example, not boxed).

## Spec items

| Sheet | Step | Defect | Evidence |
| --- | --- | --- | --- |
| S17 v0.1 | §1 Purpose, §7 | Says it "also covers the dedicated-hybrid (power-split) ratio choices via S14" but has no DHT method; B8 delegated to S14. | ch24 conflict box sec:dhtchoose |
| S17 / S14 | new step | No machine-sizing step for a DHT: Chen eqs. 39-45 (L10-018 p.13) for planetary DHTs; generator >= engine power and traction machine to the traction limit at one ratio for series-parallel DHTs (L04-050 p.113, p.124). | WE rows VII-24.48 to .53 |
| S14 | step 4 | Enumeration discards singular combinations (automatic logic); a DHT needs combinations with 1-2 degrees of freedom kept and labelled eCVT / electric, plus fixed (parallel) modes. | L04-050 Tables 2-4 |
| S14 | new | No mode-change check: machine speed swing across a clutch-to-clutch mode change (MG2 swings (k2+1) n_e, 16 628 rpm in the WE) and element slip energy (S12). | rows VII-24.61 to .64 |
| S14 / S17 | -- | No method for a non-planetary series-parallel DHT (Accord type: fixed motor ratio, engine clutch, generator speed-up). | L10-071 p.17 |
| S17 | §4 | S18 v0.2.1 step 5 takes eta_el "from S17", but S17 lists no eta_el output; S17 holds one motor loss map (CAL_S17_motor_loss_map) where a DHT needs two (motor and generator). | S18 header v0.2.1; S17 §4, §6 |
| S18 | step 5 | No term for the copper/inverter loss of a machine holding reaction torque at zero speed in a mechanical-point mode (L10-018 p.8, p.12). Requested mark: \calib{S18}{} (empty). | caution box sec:dhtlogic |
| S02 | spectrum format | Indexed by gear only; a hybrid reducer's spectrum needs a power-source/mode index (L10-023 p.1). | sec:dhteff |
| S10 | §7 benchmark | Racing sequential only; a DHT dog synchronised by a machine could be checked against Piracha's measured no-clonk window +5 to -20 rpm (L02-010 Fig. 32 p.23, p.24). | sec:dhtswitch |

Requested calibration marks: `\calib{S18}{}` (reaction-torque loss at zero speed), one use.

## Library defects

1. L02-010 and L05-004 are the same file (identical MD5 f0ae5472192adba116d91c7319224471), Piracha's thesis, held twice.
2. L03-106 and L04-065 are the same file (MD5 325c34d15248142b0dd0fa0c261516b3), Wei's thesis, held twice.
3. L10-057, L10-092, L10-093 (patents) give no text layer (pdftotext returns empty): image-only scans.
4. L04-027 (Wang et al. review) has an overlaid duplicate text layer ("FOR PEER REVIEW" draft under the final), which garbles
   extraction on most pages; quotations were checked on the non-layout extraction.
5. L10-071 is a 196-page DOE annual report; the Accord teardown is in chapter 2.1 (printed pp.15-21). Manifest title is
   correct but a page pointer would help.

## Could not verify / open

1. Renault E-Tech: no held document on it (or any production dog-clutch multi-mode DHT). Sourcing item: a primary description
   (SAE/ATZ paper or patent). Conflict box in sec:dhtdog.
2. Honda i-MMD own descriptions (Ide 2013; Kuroki 2013, cited by L10-018 refs 7-8) not held; the Accord's mode-selection
   logic, clutch specification and numeric efficiency maps are not in the library (ORNL slides show contours only).
3. L04-050 Fig. 10 bar values were read from the bar labels on the page image (printed numbers inside the figure).
4. The IHS DHT market shares (L04-008 p.9) are an analyst's figures quoted second-hand.
5. No measured cycle efficiency of any DHT is held; Table 24.6 gives best-point figures only.

## Test build

Scratch wrapper (book class, revb.sty, the \defsrc lines below, \setcounter{chapter}{23}, \input of the chapter), pdflatex
twice: 15 pages, no LaTeX errors, no undefined control sequences, no overfull boxes, no `ID?`. Unresolved refs (expected,
other chapters): ch:powersplit, ch:planetary, ch:evreducer, ch:twospeed, ch:evbearnvh, sec:psparch, sec:pspspace,
sec:pspprius, sec:pspdht, eq:psptorque, eq:psptr, tab:pspdht.

\defsrc lines used: Yang 2018 L04-008; Chen 2020 L10-018; Burress 2015 L10-071; Burress 2016 L10-038; FEV 2011 L12-003;
Upendra 2014 L02-006; Li 2022 L10-023; Wang 2026 L10-025; Norman 2019 L10-069.

Marker counts in the chapter: \pend 21 (S14 18, S01 3), \calib 5 (CAL_S14_eta_mesh 1, CAL_S17_motor_loss_map 3, S18 empty
request 1), \rc 50 (distinct ids 46), \nosrc 15.

## Note on the work

Built while the device link dropped repeatedly: evidence was read on the device; three PDFs (L10-071, L04-050, L10-018) were
re-fetched from their manifest URLs into the cloud scratch only to look at page images, and each matched the manifest MD5
(L10-071 a9d27ee6..., L04-050 25185233..., L10-018 e474e524...) before use.
