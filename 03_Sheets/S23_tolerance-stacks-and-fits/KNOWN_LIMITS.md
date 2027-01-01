# S23: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S23: the backlash row called cold is the 20 °C value.** Confirmed in v1.0, fix coming in v1.1. The sheet prints no backlash for a real cold extreme. An aluminium housing shrinks more than steel gears, so backlash falls as the gearbox gets colder and the teeth can bind. In the sheet's own example the cold row shows a minimum of +12.8 µm. The corrected value is −17.3 µm at −30 °C and −23.3 µm at −40 °C, with every tolerance at its worst. It falls further during warm-up, when the gears are hotter than the housing. This is the unsafe direction. Chapter 6 of the book also prints an older form of the backlash equation; the one in S23 is right. **Work out the backlash at your lowest temperature, and again with the gears warmer than the housing.**
