# S03: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S03: axial force reads too low for helical gears with positive profile shift.** Confirmed in v1.0, fix coming in v1.1. The sheet combines the force at the working diameter with the helix angle at the reference diameter. The corrected force is 1.6 to 2.7 % higher in the examples. The thrust on a layshaft bearing can change more, because it is the difference between two gear forces: on the S06 demonstration shaft it rises by 6.4 %. S06, S07 and S22 take this force over. This is the unsafe direction. Gears whose profile shifts add up to zero are not affected. **Multiply the axial force by the working diameter divided by the reference diameter.**
