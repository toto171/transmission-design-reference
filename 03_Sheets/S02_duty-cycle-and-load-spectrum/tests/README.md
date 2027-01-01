# Running the S02 tests

- Method and benchmark tests (seconds, any machine): `SHEETS_SKIP_LO=1 python3 -m unittest discover -s tests`
- Workbook agreement (`TestWorkbookAgreement`): exports the workbook, recalculates it in LibreOffice (`soffice`) and compares it with the module. The workbook carries ~5,000 per-second rows; a busy 2-core machine needs more than 180 s. Run it where LibreOffice has a free core: `python3 -m unittest tests.test_units.TestWorkbookAgreement` (about 20 s on an idle cloud workspace).
- Cloud route used by lane A when the device shell's 180 s limit bites: copy `03_Sheets/_common/`, this sheet's `.py` files, `tests/` and `cycles/` (plus `S01_vehicle-targets-and-ratios/s01_vehicle_targets_ratios.py`) into one tree with the same relative layout, then run the command above there.
- A stale LibreOffice profile lock (`~/.config/libreoffice/4/.lock`) left by a killed run makes `soffice` hang; delete it.
- No pytest on the device: the suites are `unittest`.
