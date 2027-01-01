# Cycle traces (EPA dynamometer drive schedules)

Retrieved 2026-10-31 UTC from epa.gov (public, no login). Original files are tab-separated "test time [s], target speed [mph]" at 1 Hz. Converted: v_kmh = mph x 1.609344, 3 decimals. Each CSV starts with two `#` comment lines (source URL, retrieval date, original units) followed by the header `t_s,v_kmh`.

Distance = trapezoidal integral of the 1 Hz trace (identical to the rectangle sum because every trace starts and ends at 0 mph). Computed from the files, not copied from EPA text.

| CSV | EPA file / source URL | Samples | Duration [s] | Distance [mi] | Distance [km] | Mean speed incl. stops [km/h] | Max speed [km/h] (mph) | Idle samples (v=0) | Max accel / decel [mph/s] |
|---|---|---|---|---|---|---|---|---|---|
| ftp75.csv | https://www.epa.gov/sites/default/files/2015-10/uddscol.txt | 1370 | 1369 | 7.450 | 11.990 | 31.53 | 91.2 (56.7) | 259 | +3.3 / -3.3 |
| hwfet.csv | https://www.epa.gov/sites/default/files/2015-10/hwycol.txt | 766 | 765 | 10.257 | 16.507 | 77.68 | 96.4 (59.9) | 6 | +3.2 / -3.3 |
| us06.csv | https://www.epa.gov/sites/default/files/2015-10/us06col.txt | 601 | 600 | 8.008 | 12.888 | 77.33 | 129.2 (80.3) | 45 | +8.4 / -6.9 |

Notes

- ftp75.csv is the EPA file UDDS.TXT (Urban Dynamometer Driving Schedule), 1369 s, 7.45 mi. The full FTP-75 certification test is this UDDS trace followed (after a 10 min hot soak, not in the file) by a repeat of the first 505 s (hot-start phase), 1874 s in total; that repeat is NOT included in ftp75.csv. Rows 0-505 of ftp75.csv give it.
- hwfet.csv is EPA HWYCOL.TXT (Highway Fuel Economy Test). The obvious URL `.../2015-10/hwfetcol.txt` returns Access Denied (file does not exist under that name); the file is published as `hwycol.txt`.
- us06.csv is EPA US06.TXT (Supplemental FTP, aggressive driving). The original file header line is quoted; parsing ignored it.
- Speeds are the EPA target speeds (the driver trace), 1 s resolution. Acceleration is not given by EPA; derive it by differencing if needed.
- Rated EPA figures for comparison (from EPA text, not from the files): UDDS 7.45 mi, HWFET 10.26 mi, US06 8.01 mi. The computed values above agree to the printed precision.
