r"""Chapter 35 rows X-35.*. S26 SPEC v0.2 S26.1 by hand on the pack values (S26 has no module) and on
L12-019 slide 11 (AAM benchmark table, read from the slide image, Crecelius 2021). Pack rows: B1-S01, B3-S01 (L12-026),
B3-S03, B4-S09/S10, B5-S10/S17, B7-S05, B9-S01, B13-S01/S02."""
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"X-35.{i:02d}", w, q, p, float(v), o, n))
LBFT = 1.35582
dens = [  # id, label, torque, mass, basis note, pack's own derived value or None
    (1, "TR-6060 lowest rating (ATS-V)", 583, 66.3, "input; wet, no flywheel/clutch", 8.79),
    (2, "TR-6060 highest rating (ZL1 1LE, Hellcat)", 880, 66.3, "input; wet", 13.27),
    (3, "8HP70", 700, 87.0, "input; with oil (ZF)", 8.05),
    (4, "10L90", 881.3, 107.586, "input; basis not stated", None),
    (5, "PDK 7DT45 (ZF rating / trade-press wet mass)", 450, 115.0, "input; fully wet, Low", 3.91),
    (6, "Jatco JF016E", 250, 94.0, "input; wet incl. converter", None),
    (7, "Hewland LLS-200 Mg", 610, 58.0, "input; not stated", 10.52),
    (8, "Hewland LWS-200 Mg", 935, 63.0, "input; not stated", 14.84),
    (9, "Tesla Model 3 rear EDU, axle", 3669, 91.0, "axle; 3-in-1 incl. motor and inverter", None),
    (10, "Jaguar I-PACE EDU, axle", 3146, 93.4, "axle; 2-in-1, no inverter", None),
    (11, "AAM Gen 5 EDU, axle", 3150, 72.0, "axle; 3-in-1", None),
    (12, "DOE target EDU, axle", 3269, 63.0, "axle; 3-in-1", None),
    (13, "Tesla Model 3 rear EDU, motor torque", 416, 91.0, "motor (B9-S01 Low); 3-in-1", None),
]
for i, lab, T, m, basis, pk in dens:
    add(i, "35.1 T", f"rho_T {lab} [N m/kg]", T / m, "S26", f"S26.1; {basis}", pk if pk is not None else "")
add(14, "35.1", "516 lb ft in N m", 516 * LBFT, "rc", "B3-S01 FEV/ICCT")
add(15, "35.1", "196 lb in kg (ICCT 8HP70 with ATF)", 196 * 0.45359, "rc", "B3-S01")
add(16, "35.1 CF", "ICCT vs ZF 8HP70 mass [%]", 100 * (196 * 0.45359 / 87 - 1), "rc", "")
add(17, "35.1 CF", "Model 3 axle vs motor basis ratio", (3669 / 91) / (416 / 91), "rc", "same mass; = 3669/416")
add(18, "35.1", "Model 3 power density on 18.8 L motor-inverter volume [kW/L]", 211 / 18.8, "S26", "L12-019 prints 11.2")
add(19, "35.1", "Model 3 power density on 37.8 L EDU volume [kW/L]", 211 / 37.8, "S26", "same unit, whole EDU")
add(20, "35.1", "I-PACE power density on 17.1 L [kW/L]", 147 / 17.1, "S26", "L12-019 prints 8.6")
add(21, "35.2", "8HP70 incremental direct cost, subsystem sum [EUR]", 0 + 0 + 49 - 7 + 0 + 0 + 0 + 10 + 0 + 0, "rc", "Table E-12 col. 3; pack: 52")
add(22, "35.2", "8HP70 incremental total cost 2012 to 2025 change [%]", 100 * (54 / 73 - 1), "rc", "Table 14 / E-14")
add(23, "35.2", "DOE target EDU cost at 180 kW and $6.50/kW [USD]", 180 * 6.5, "S26", "L12-019 slide 11")
add(24, "35.3 ER", "650 lb ft in N m (S26 s7 '600 lb-ft class')", 650 * LBFT, "rc", "B1-S01 top rating")
add(25, "35.3 ER", "430 lb ft in N m", 430 * LBFT, "rc", "B1-S01 lowest rating")
# Round 12: the US EPA/FEV increment, L12-001 (EPA-420-R-13-007) case 1005, Table 2-2 p. 2-14 (text pp. 2-12/2-13)
add(26, "35.2 T", "8HP70 over 6HP28, US net incremental direct cost, subsystem sum [USD]", 74.40 - 12.56 + 12.97, "rc",
    "L12-001 Table 2-2: gear train +74.40, internal clutches -12.56, electrical controls +12.97; printed +74.81", 74.81)
import json, os
_T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
_r = json.load(open(os.path.join(_T, "04_Benchmarks", "results", "S26.json"), encoding="utf8"))
_v = [c["ours"] for r in _r["runs"] if r["benchmark"] == "B3" for c in r["checks"]
      if c["name"].startswith("S26.2 default rates: increment")]
# Guarded: if a rerun renames the check, the row reads nan (and says so) instead of stopping every Part X row.
add(27, "35.2", "8HP70 increment at S26's default supplier class (CAL_S26_markups) on the printed M, L, B [USD]",
    _v[0] if _v else float("nan"), "S26",
    "results/S26.json run B3 (S26 v0.1.0); -5.0 % against 74.81" if _v else "S26.json check 'S26.2 default rates: increment' not found")
if __name__ == "__main__":
    for r in rows: print(r[0], r[2], round(r[4], 3), r[3])
