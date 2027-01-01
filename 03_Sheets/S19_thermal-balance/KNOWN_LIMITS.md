# S19: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S19: oil cooler: the heat removed may read too high.** Under review. The formula assumes that the coolant does not warm up as it takes the heat, and the sheet has no input for coolant flow. In the examples worked it reads 7 to 26 % too high, and more as the coolant flow gets closer to the oil flow. **Treat the cooler result as an upper limit, above all for an oil-to-coolant plate cooler.**
