# S05: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S04 and S05: changing a tooth count in the workbook does not update the gear diameters.** Being fixed. In the S04 workbook the diameters, contact ratios and centre distance are typed values carried over from S03. If you change a tooth count, module or helix angle, they stay as they were and nothing warns you. The S05 workbook is laid out the same way and probably behaves the same. The Python modules are not affected. **Work out the new geometry in S03 and type all of it into the workbook, or run the Python module instead.**

**S22 and S05: housing deflection is scaled by face width twice.** Confirmed in v1.0, fix coming in v1.1. S22 gives the housing deflection across the real face width of the gear. S05 expects it across a width of 25 mm and scales it again. The misalignment from the housing is then too small on gears narrower than 25 mm, which is the unsafe side, and too large on wider ones. **Before typing the S22 deflection into S05, multiply it by 25 and divide by the face width in mm.**
