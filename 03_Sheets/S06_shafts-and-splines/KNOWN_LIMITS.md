# S06: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S06: press-fit check can pass a hub that would yield.** Confirmed in v1.0, fix coming in v1.1. The hub check compares hoop stress alone with the yield strength and leaves out the contact pressure acting with it. This is the unsafe direction, and thick hubs are hit hardest. In one example the sheet gives a safety of 1.25 where the corrected check gives 0.79 to 0.83, depending on how much the surfaces smooth out. The sheet also does not check a hollow shaft at its bore. **Check the hub yourself with twice the contact pressure divided by (1 − (shaft diameter / hub outer diameter)²), which is the stress at the bore at standstill.**

**S06: yield strength of quenched and tempered shafts reads too high.** Confirmed in v1.0, fix coming in v1.1. The sheet reduces yield strength with size as slowly as tensile strength, but it falls faster. Yield reads 5 % high at 50 mm, 7 % at 80 mm and 10 % at 120 mm, so the static safety factor reads high as well. This is the unsafe direction. Case-hardening steels are not affected. **Take 10 % off the static safety factor of quenched and tempered shafts up to 120 mm.**

**S06: shaft fatigue safety reads too high.** Confirmed in v1.0, fix coming in v1.1. The sheet assumes that mean stress stays constant as the load rises. In a gearbox, torque raises the mean and the amplitude together. Safety reads up to 14 % high on the sheet's demonstration shaft, and 2 to 7 % high close to the usual limit of 1.2. This is the unsafe direction. **Do not rely on a narrow pass on shaft fatigue in version 1.0.**

**S07 and S06: bearing stiffness changes unit between two sheets.** Confirmed in v1.0, fix coming in v1.1. S07 gives bearing stiffness in N/µm. The S06 code and workbook take it in N/mm, although the S06 specification says N/µm. A value copied straight across makes the bearing 1,000 times too soft, and the shaft deflections come out wrong. **Multiply the stiffness from S07 by 1,000 before typing it into S06.**
