# S16: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S16: traction-drive life may read too long.** Under review. The sheet uses an approximate life factor at every contact shape ratio. Below a ratio of about 5 the full solution in the source gives a shorter life. At a ratio of 1.6 the sheet's life reads about 1.8 times too long. In the sheet's own example it reads about 3.3 times too long, because two of its inputs do not belong together. This concerns the toroidal drive, not belts or chains. **Treat traction-drive life at contact shape ratios below 5 as unverified.**
