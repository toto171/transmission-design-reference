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
- **S08: shear and bending in the differential pin read too low.** Confirmed in v1.0, fix coming in v1.1. The sheet loads the cross pin as if it were held at both ends and pushed in the middle, which is not how a differential loads it. Shear reads low, and so does bending for most real designs. This is the unsafe direction. In the example in chapter 27, shear rises from 74 to 111 MPa, assuming a case-bore radius of 40 mm. The corrected form comes from a force balance. It has no published source, and its independent check is still to come. **Do not rely on version 1.0 of S08 for the strength of the differential pin.**
- **S04 and S05: changing a tooth count in the workbook does not update the gear diameters.** Being fixed. In the S04 workbook the diameters, contact ratios and centre distance are typed values carried over from S03. If you change a tooth count, module or helix angle, they stay as they were and nothing warns you. The S05 workbook is laid out the same way and probably behaves the same. The Python modules are not affected. **Work out the new geometry in S03 and type all of it into the workbook, or run the Python module instead.**
- **S06: press-fit check may pass a hub whose bore would yield.** Under review. The hub check compares hoop stress alone with the yield strength and leaves out the contact pressure acting with it. In one example the sheet gives a safety of 1.25 where the source's own methods give 0.94 or lower. **Check the hub with a combined stress at the bore.**
- **S06: shaft yield strength may read 5 to 10 % high.** Under review. This concerns quenched and tempered steel at diameters of 50 to 120 mm. The static safety factor would then read high as well. **Treat a narrow pass on static safety at these sizes as unverified.**
- **S06: shaft fatigue safety may read 6 to 12 % high.** Under review. The sheet assumes that mean stress stays constant as load rises. Where torque raises the mean and the amplitude together, the safety factor can read high. **Treat a narrow pass on fatigue as unverified where torque drives both stresses.**
- **S08: differential gear teeth: the sheet does not say which module to enter.** Under review. It does not say whether the module of the differential gears is the outer or the mean one. Entering the outer module overstates the safety factor: in one example the static root safety reads 1.98 against 1.22. **Enter the mean module.**
- **S12: repeated wet-clutch launches leave out the surface peak.** Under review. For repeated launches the sheet compares only the bulk plate temperature with the limit. The short peak at the friction surface comes on top of it. In one example the bulk reads 210 °C and passes a 250 °C limit, while the surface peak is 266 °C. **Add the surface rise of a single launch before comparing with the limit.**
- **S22: no check of pressure under the bolt head.** Under review. The bolted-joint calculation does not check whether the housing surface under the head can carry the bolt load. In the sheet's own example that pressure is 622 MPa. **Check the pressure under the head separately, above all on aluminium and magnesium.**
- **S14: planet load may read too low with four or more planets.** Under review. The sheet's load-sharing factor is 1.15 for four planets and 1.25 for five or more. For gears of moderate quality the published values found are higher, which would make the planet load read 7 to 15 % low. For high-quality gears the sheet's values look sufficient up to six planets. **With four or more planets of moderate quality, enter a load-sharing factor from your own standard or test.**
- **S16: traction-drive life may read too long.** Under review. The sheet uses an approximate life factor at every contact shape ratio. Below a ratio of about 5 the full solution in the source gives a shorter life. At a ratio of 1.6 the sheet's life reads about 1.8 times too long. In the sheet's own example it reads about 3.3 times too long, because two of its inputs do not belong together. This concerns the toroidal drive, not belts or chains. **Treat traction-drive life at contact shape ratios below 5 as unverified.**
- **S23: the backlash row called cold is the 20 °C value.** Under review. The sheet prints no backlash for a real cold extreme. An aluminium housing shrinks more than the steel gears, so backlash falls as the gearbox gets colder and the teeth could bind. In the sheet's own example the cold row shows a minimum of +12.8 µm, while the same calculation at −30 °C gives −17.3 µm with every tolerance at its worst. **Run the backlash check again at your lowest temperature.**
- **S03: axial force may read 2 to 3 % low for gears with positive profile shift.** Under review. The sheet divides by the working diameter where a work balance gives the reference diameter. The low thrust is passed on to the shaft, bearing and bolt sheets. Gears whose profile shifts add up to zero are not affected. The corrected form is a derivation and no source page is held for it. **Allow about 3 % more axial force for these gears.**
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
