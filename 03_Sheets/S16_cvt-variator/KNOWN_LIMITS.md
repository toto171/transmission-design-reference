# S16: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S16: traction-drive life reads too long.** Confirmed in v1.0, fix coming in v1.1. The sheet uses an approximate life factor at every contact shape ratio. Below a ratio of about 6.5 the full solution in the source gives a shorter life: the sheet reads 1.8 times too long at a ratio of 1.6 and 2.1 times at 1.0. The sheet's own example has two further input errors, one of them a wrong unit, so the hours it prints mean nothing. This concerns the toroidal drive, not belts or chains. **Do not rely on traction-drive life from version 1.0, and ignore the hours in its example.**
