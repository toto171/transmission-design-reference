# S22: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S22: no check of pressure under the bolt head.** Confirmed in v1.0, fix coming in v1.1. The sheet does not check whether the surface under the head can carry the bolt load, although its source asks for it. In the source's M12 example the pressure is 691 MPa against a limit of 700 MPa. In the sheet's housing example, an M8 bolt in die-cast aluminium, it is 486 MPa, about three times the yield strength of the alloy, and no source held gives a limit for that material. **Check the pressure under the head and nut separately, above all on aluminium and magnesium.**

**S20, S22 and S23: some results belong to a built-in example, not to your case.** Confirmed in v1.0, fix coming in v1.1. When you run your own case in Python, parts of the output still use fixed example data. S20 always reports the contacts of a NASA test rig. S22 always reports its two example bolts. S23 uses bearing seats of 50 mm and 90 mm and an example carrier stack. **Do not use those rows for your design. Call the single functions with your own data instead.**
