# S18: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S18 and S19: losses read too low for transverse gearboxes.** Confirmed in v1.0, fix coming in v1.1. S18 counts the losses of one loaded gear mesh, with bearings and seals on the input and output shafts only. A transverse gearbox has a second loaded mesh, the final drive, as well as a ring gear turning in the oil and differential bearings on a third shaft. None of these are counted, so the losses read too low. S19 takes its heat from S18, so its oil temperature reads too low too. **For a transverse gearbox, add the final-drive mesh, ring-gear churning and differential bearing losses yourself before using S18 or S19.**
