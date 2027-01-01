# S12: known faults and open questions

Found after version 1.0 was released by checking sheets against their sources. Confirmed faults are being fixed for version 1.1. The ones marked under review are not yet settled.

**S12: repeated wet-clutch launches leave out the surface temperature rise.** Confirmed in v1.0, fix coming in v1.1. For repeated launches the sheet compares only the bulk plate temperature with the limit. The short rise at the friction surface comes on top of it. With the workbook's clutch pack and ten hard launches of 50 kJ, the sheet shows 224 °C and passes a 250 °C limit, while the peak is 283 °C and fails. This is the unsafe direction. **Add the surface rise of a single launch before comparing with the limit.**
