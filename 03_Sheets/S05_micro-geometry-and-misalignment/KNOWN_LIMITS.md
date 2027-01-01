# S05: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S04 and S05: changing a tooth count in the workbook does not update the gear diameters.** Being fixed. In the S04 workbook the diameters, contact ratios and centre distance are typed values carried over from S03. If you change a tooth count, module or helix angle, they stay as they were and nothing warns you. The S05 workbook is laid out the same way and probably behaves the same. The Python modules are not affected. **Work out the new geometry in S03 and type all of it into the workbook, or run the Python module instead.**
