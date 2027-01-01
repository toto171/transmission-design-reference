# Transmission design reference

An open reference for designing vehicle transmissions: a 560-page book, 27 calculation sheets that run, 13 benchmark packs on real transmissions and couplings, and a list of 1,122 source documents with links. It covers manual, automated manual, torque-converter automatic, dual-clutch, continuously variable, electric, driveline and racing transmissions.

**Website:** https://toto171.github.io/transmission-design-reference/

Every number should carry a source ID, a sheet equation ID or a `CALIBRATE` mark that says which test would supply it. Where two sources disagree, both readings are given.

## Read this before you use a number

- **No engineer has independently signed off any sheet.** The reviews so far were done by an AI reviewer, and much of the writing and code was produced with AI. Check anything you intend to build on.
- The sheets and Parts I to V of the book have had that AI review. **Parts VI to XI are drafts whose review is not finished**: only Part VI and chapters 35 and 36 have had a first pass. Parts VI to IX still carry 355 pending values, marked in orange.
- Of the benchmark checks, **700 pass, 14 miss their tolerance, 95 have not been run** and 101 are for information only. The misses are listed with their suspected causes in the release notes at the front of the book.
- Values marked `CALIBRATE` are defaults, to be replaced with your own test or supplier data.

## Known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

- **S04 and S08: contact stress reads too low for helical gears.** Confirmed in v1.0, fix coming in v1.1. S04 leaves out a factor that ISO 6336:2019 adds for helical gears. For an overlap ratio of 1 or more, its contact stress is about 9.5 % too low with no flank modification and about 3.4 % too low where the modification comes from experience. This is the unsafe direction: a pair that passes in the sheet can fail. S08 uses the same calculation for its final-drive pair, and is assumed to be affected in the same way; no source held confirms the factor for bevel and hypoid gears. Bending stress is not affected in the unsafe direction: a second factor is left out there, which keeps the result on the higher, safe side. **Do not rely on version 1.0 of S04 for the contact rating of helical gears.**
- **S04, S08 and S03: gear life beyond 50 million cycles reads too long.** Confirmed in v1.0, fix coming in v1.1. Unless told otherwise, S04 holds the permissible stress constant once a gear passes 50 million cycles in pitting or 3 million in bending, and counts no damage below that level. The corrected life factor for case-hardened gears keeps falling: 0.93 for pitting and 0.90 for bending at 500 million cycles, and 0.85 for both at 10 billion. A pair that S04 passes with no damage can fail. Top gears, final drives and electric-vehicle reducers are the most exposed. S08 uses S04 with the same setting, and the first sizing in S03 holds the same constant line. **In the S04 Python module set long_life to "decline". In the workbook check that the input named decline is 1. S08 has no such switch, so do not rely on its fatigue results beyond these cycle counts.**
- **S04 and S08: teeth loaded on both sides read too strong.** Confirmed in v1.0, fix coming in v1.1. Planet and idler teeth bend both ways, which lowers their fatigue strength. S04 uses a factor of 0.7 for every steel. That is too high for shot-peened, nitrided, induction-hardened and through-hardened tooth roots, where the safety against bending reads 6 to 13 % too high. S08 leaves the factor out altogether for the small pinion gears in the differential, which are loaded on both sides too. It also counts too few load cycles on the side gears: each tooth meets every pinion gear once per turn, not one. **In S04, multiply the bending safety by 0.94 for peened or induction-hardened roots and by 0.87 for nitrided or through-hardened ones. In S08, multiply the bending safety of the pinion gear by 0.7 at most, and do not rely on the fatigue result of the side gear.**
- **S08: shear and bending in the differential pin read too low.** Confirmed in v1.0, fix coming in v1.1. The sheet loads the cross pin as if it were held at both ends and pushed in the middle, which is not how a differential loads it. Shear reads low, and so does bending for most real designs. This is the unsafe direction. In the example in chapter 27, shear rises from 74 to 111 MPa, assuming a case-bore radius of 40 mm. The corrected form comes from a force balance. It has no published source, and its independent check is still to come. **Do not rely on version 1.0 of S08 for the strength of the differential pin.**
- **S04 and S05: changing a tooth count in the workbook does not update the gear diameters.** Being fixed. In the S04 workbook the diameters, contact ratios and centre distance are typed values carried over from S03. If you change a tooth count, module or helix angle, they stay as they were and nothing warns you. The S05 workbook is laid out the same way and probably behaves the same. The Python modules are not affected. **Work out the new geometry in S03 and type all of it into the workbook, or run the Python module instead.**
- **S06: press-fit check can pass a hub that would yield.** Confirmed in v1.0, fix coming in v1.1. The hub check compares hoop stress alone with the yield strength and leaves out the contact pressure acting with it. This is the unsafe direction, and thick hubs are hit hardest. In one example the sheet gives a safety of 1.25 where the corrected check gives 0.79 to 0.83, depending on how much the surfaces smooth out. The sheet also does not check a hollow shaft at its bore. **Check the hub yourself with twice the contact pressure divided by (1 − (shaft diameter / hub outer diameter)²), which is the stress at the bore at standstill.**
- **S06: yield strength of quenched and tempered shafts reads too high.** Confirmed in v1.0, fix coming in v1.1. The sheet reduces yield strength with size as slowly as tensile strength, but it falls faster. Yield reads 5 % high at 50 mm, 7 % at 80 mm and 10 % at 120 mm, so the static safety factor reads high as well. This is the unsafe direction. Case-hardening steels are not affected. **Take 10 % off the static safety factor of quenched and tempered shafts up to 120 mm.**
- **S06: shaft fatigue safety reads too high.** Confirmed in v1.0, fix coming in v1.1. The sheet assumes that mean stress stays constant as the load rises. In a gearbox, torque raises the mean and the amplitude together. Safety reads up to 14 % high on the sheet's demonstration shaft, and 2 to 7 % high close to the usual limit of 1.2. This is the unsafe direction. **Do not rely on a narrow pass on shaft fatigue in version 1.0.**
- **S08: differential gear teeth and pin load: the outer module gives unsafe results.** Confirmed in v1.0, fix coming in v1.1. The sheet uses the module you type as the mean module but does not say so. Bevel gears are normally given by their outer module. With the outer module, the sheet's own example shows a static tooth safety of 1.21 where the corrected value is 0.74, so it fails. The pin radius in that example also lies outside the gear, which makes the load on the pin read too low: 72.6 kN against 102.6 kN. **Enter the mean module, and a pin radius of half the mean module times the side gear's tooth count.**
- **S12: repeated wet-clutch launches leave out the surface temperature rise.** Confirmed in v1.0, fix coming in v1.1. For repeated launches the sheet compares only the bulk plate temperature with the limit. The short rise at the friction surface comes on top of it. With the workbook's clutch pack and ten hard launches of 50 kJ, the sheet shows 224 °C and passes a 250 °C limit, while the peak is 283 °C and fails. This is the unsafe direction. **Add the surface rise of a single launch before comparing with the limit.**
- **S22: no check of pressure under the bolt head.** Confirmed in v1.0, fix coming in v1.1. The sheet does not check whether the surface under the head can carry the bolt load, although its source asks for it. In the source's M12 example the pressure is 691 MPa against a limit of 700 MPa. In the sheet's housing example, an M8 bolt in die-cast aluminium, it is 486 MPa, about three times the yield strength of the alloy, and no source held gives a limit for that material. **Check the pressure under the head and nut separately, above all on aluminium and magnesium.**
- **S14, S07 and S04: planet loads read too low.** Confirmed in v1.0, fix coming in v1.1. The sheet's load-sharing factors are lower than the published ones for gears of moderate quality. The corrected planet loads are 5 to 23 % higher for 3 to 7 planets. Three planets are affected too: by 5 % with a floating member and 23 % without. S07 then overstates planet bearing life, which falls to between 0.85 and 0.50 times the value shown. S04 stresses for planet gears loaded from S14 read low as well. This is the unsafe direction. **Type your own factor in the S14 calibration table. The corrected values are 1.05 for 3 planets, 1.25 for 4, 1.35 for 5, 1.43 for 6 and 1.50 for 7 with a floating member, and 1.23 for 3 and 1.32 for 4 without one. For more than 5 planets, type the value in the row for 5.**
- **S16: traction-drive life reads too long.** Confirmed in v1.0, fix coming in v1.1. The sheet uses an approximate life factor at every contact shape ratio. Below a ratio of about 6.5 the full solution in the source gives a shorter life: the sheet reads 1.8 times too long at a ratio of 1.6 and 2.1 times at 1.0. The sheet's own example has two further input errors, one of them a wrong unit, so the hours it prints mean nothing. This concerns the toroidal drive, not belts or chains. **Do not rely on traction-drive life from version 1.0, and ignore the hours in its example.**
- **S23: the backlash row called cold is the 20 °C value.** Confirmed in v1.0, fix coming in v1.1. The sheet prints no backlash for a real cold extreme. An aluminium housing shrinks more than steel gears, so backlash falls as the gearbox gets colder and the teeth can bind. In the sheet's own example the cold row shows a minimum of +12.8 µm. The corrected value is −17.3 µm at −30 °C and −23.3 µm at −40 °C, with every tolerance at its worst. It falls further during warm-up, when the gears are hotter than the housing. This is the unsafe direction. Chapter 6 of the book also prints an older form of the backlash equation; the one in S23 is right. **Work out the backlash at your lowest temperature, and again with the gears warmer than the housing.**
- **S03: axial force reads too low for helical gears with positive profile shift.** Confirmed in v1.0, fix coming in v1.1. The sheet combines the force at the working diameter with the helix angle at the reference diameter. The corrected force is 1.6 to 2.7 % higher in the examples. The thrust on a layshaft bearing can change more, because it is the difference between two gear forces: on the S06 demonstration shaft it rises by 6.4 %. S06, S07 and S22 take this force over. This is the unsafe direction. Gears whose profile shifts add up to zero are not affected. **Multiply the axial force by the working diameter divided by the reference diameter.**
- **S18 and S19: losses read too low for transverse gearboxes.** Confirmed in v1.0, fix coming in v1.1. S18 counts the losses of one loaded gear mesh, with bearings and seals on the input and output shafts only. A transverse gearbox has a second loaded mesh, the final drive, as well as a ring gear turning in the oil and differential bearings on a third shaft. None of these are counted, so the losses read too low. S19 takes its heat from S18, so its oil temperature reads too low too. **For a transverse gearbox, add the final-drive mesh, ring-gear churning and differential bearing losses yourself before using S18 or S19.**
- **S07 and S06: bearing stiffness changes unit between two sheets.** Confirmed in v1.0, fix coming in v1.1. S07 gives bearing stiffness in N/µm. The S06 code and workbook take it in N/mm, although the S06 specification says N/µm. A value copied straight across makes the bearing 1,000 times too soft, and the shaft deflections come out wrong. **Multiply the stiffness from S07 by 1,000 before typing it into S06.**
- **S03: axial force can point the wrong way.** Confirmed in v1.0, fix coming in v1.1. The full S03 run always assumes that the pinion drives and turns counter-clockwise. Where that is not so, as for a final-drive pinion on the output shaft, the axial force gets the wrong direction. Forces that should partly cancel on a shaft are then added, or the other way round. **Work out the direction of each axial force by hand before you add them on a shaft. In Python, mesh_forces() accepts the direction of rotation and which gear drives.**
- **S07: taper roller bearings: the thrust they cause in each other is left out.** Confirmed in v1.0, fix coming in v1.1. A taper roller bearing under radial load pushes sideways on its partner. The full S07 run uses only the axial load you type in, and does not add this thrust or warn that it is missing. Bearing life can then read too long. **In Python, work out the axial loads of the pair with taper_pair() first, and pass those to the life calculation.**
- **S20, S22 and S23: some results belong to a built-in example, not to your case.** Confirmed in v1.0, fix coming in v1.1. When you run your own case in Python, parts of the output still use fixed example data. S20 always reports the contacts of a NASA test rig. S22 always reports its two example bolts. S23 uses bearing seats of 50 mm and 90 mm and an example carrier stack. **Do not use those rows for your design. Call the single functions with your own data instead.**
- **S19: oil cooler: the heat removed may read too high.** Under review. The formula assumes that the coolant does not warm up as it takes the heat, and the sheet has no input for coolant flow. In the examples worked it reads 7 to 26 % too high, and more as the coolant flow gets closer to the oil flow. **Treat the cooler result as an upper limit, above all for an oil-to-coolant plate cooler.**

This is version 1.0.

## Where things are

| You want | Look in |
| --- | --- |
| The book | [`01_Book/RevB/build/main.pdf`](01_Book/RevB/build/main.pdf), with one PDF per part beside it; LaTeX source in `01_Book/RevB/` |
| A calculation sheet | `03_Sheets/S<nn>_<name>/`: `SPEC.md` is the method, then the Python module, the Excel workbook with live formulas, and the tests |
| Symbols | [`03_Sheets/NOTATION.md`](03_Sheets/NOTATION.md) |
| Benchmark gearboxes and results | `04_Benchmarks/B<n>_<name>/` and `04_Benchmarks/results/` |
| Sources | [`02_Library/manifest_all.csv`](02_Library/manifest_all.csv), with a reading guide for most collections |
| The website's source | [`site/build.py`](site/build.py) builds it from the data files here |
| A topic | [`00_Charter/INDEX.md`](00_Charter/INDEX.md): topic to chapter, sheet and sources |
| Known errors and open work | [`ERRATA.md`](00_Charter/ERRATA.md) and [`BACKLOG.md`](00_Charter/BACKLOG.md) in `00_Charter/` |

The `RULINGS_*` files in `00_Charter/` record the method decisions of each review round. Seven are numbered by round and four are labelled `fable`; a note such as "fable-4 §254" points to a section of the file with that label.

Identifiers: `L07-054` is a library document, `C07-028` a document cited but not held, `S09.3` an equation in a sheet, `B3` a benchmark gearbox.

## Run a sheet

Python 3.12. LibreOffice is needed for the tests that compare a workbook with its module.

```
pip install -r requirements.txt
cd 03_Sheets/S01_vehicle-targets-and-ratios
python -m unittest discover -s tests -v
python run_benchmark.py
python export_workbook.py
```

`python 09_Tools/build_book.py` builds the book with MiKTeX or TeX Live.

## What is not here

No library PDF is included. The manifest gives each document's source link instead. [`LEFT_OUT.md`](LEFT_OUT.md) lists everything else that was held back and why, so a few logs mention files you will not find.

## Licence

Code, calculation sheets and data tables made for this project: [Apache 2.0](LICENSE). The book, guides and other prose: [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Neither covers third-party material; see [`NOTICE`](NOTICE).

Corrections are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md).
