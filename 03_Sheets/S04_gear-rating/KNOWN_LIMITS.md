# S04: known faults in this version

Found after version 1.0 was released. Fixes are being made for version 1.1.

**S04 and S08: contact stress reads too low for helical gears.** Confirmed in v1.0, fix coming in v1.1. S04 leaves out a factor that ISO 6336:2019 adds for helical gears. For an overlap ratio of 1 or more, its contact stress is about 9.5 % too low with no flank modification and about 3.4 % too low where the modification comes from experience. This is the unsafe direction: a pair that passes in the sheet can fail. S08 uses the same calculation for its final-drive pair. Bending stress is not affected in the unsafe direction: a second factor is left out there, which keeps the result on the higher, safe side. **Do not rely on version 1.0 of S04 for the contact rating of helical gears.**

**S04 and S05: changing a tooth count in the workbook does not update the gear diameters.** Being fixed. In the S04 workbook the diameters, contact ratios and centre distance are typed values carried over from S03. If you change a tooth count, module or helix angle, they stay as they were and nothing warns you. The S05 workbook is laid out the same way and probably behaves the same. The Python modules are not affected. **Work out the new geometry in S03 and type all of it into the workbook, or run the Python module instead.**
