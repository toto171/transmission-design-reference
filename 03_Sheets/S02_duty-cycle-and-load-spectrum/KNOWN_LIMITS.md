# S02: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S04 and S02: overload events are rated as if the gears stood still.** Confirmed in v1.0, fix coming in v1.1. S02 lists overload events, such as a clutch dump, without a speed. S04 then rates them at one turn per minute, where the factor for dynamic tooth loads all but disappears. An overload that happens at speed therefore gets a static safety that reads too high. **Type a realistic speed for every overload event in S04.**
