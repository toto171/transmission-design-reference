"""Run the S17 benchmark cases (SPEC v0.2.2 section 7/8) and write 04_Benchmarks/results/S17.json (sheetkit.record_benchmark, which regenerates benchmarks.json)."""
import math, os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s17_ev_reducer as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def b10():
    R = M.run()
    w, t = R["w10"], R["teeth10"]
    g = M.two_speed_gain(t["i_1"], t["i_2"], w["i_max"], w["i_min"])
    cs = [check("single-speed window lower bound 4.32 (30 % grade, F_0 228 N, eta 0.96; ch23 VII-23)", w["i_min"], 4.32, tol=0.005,
                note="S17.1 as specified (f_0 cos th, f_0 = 228/(m g)) gives 4.316; the book's flat 228 N form gives 4.321; both inside 0.5 %"),
          check("single-speed window upper bound 8.54 (r 0.368 m, 16 000 rpm, 260 km/h)", w["i_max"], 8.54, tol=0.005),
          check("window is not empty (SPEC v0.2 (k), round 7 s182 'empty' withdrawn)", not w["empty"], kind="bool"),
          check("upper bound at 14 000 rpm = 7.47 (ch23 VII-23.130)", R["w10_14k"], 7.47, tol=0.005),
          check("i_2 = (82/29)(101/35) = 8.160", t["i_2"], 8.160, tol=0.001, note="L10-017 Fig. 3 p.5; Robinette prints 8.16"),
          check("i_1 = i_2 i_0/(i_0 - 1), i_0 = 103/49 = 15.56", t["i_1"], 15.56, tol=0.001, note="S14.1; Fig. 4 GR 15.56"),
          check("phi = i_1/i_2 = 103/54 = 1.907", t["phi"], 1.907, tol=0.001),
          check("i_2 inside the window", g["i2_inside"], kind="bool"),
          check("i_1 above the window (the performance case for two speeds)", g["i1_above"], kind="bool"),
          check("upshift motor speed phi n_m,b at 370 kW, 610 Nm vs 11 050 rpm (ch23 equal-axle-torque upshift)",
                M.upshift_motor_speed_rpm(t["phi"], M.base_speed_rpm(370e3, 610.0)), 11050.0, tol=0.005, note="Fable 193: upshift at phi n_m,b"),
          check("pack's 'roughly 15' vs i_1 teeth (-3.8 %)", 15.0, t["i_1"], status="INFO", note="Porsche approximate words; BACKLOG 184"),
          check("pack's 'around 8' vs i_2 teeth (-2.0 %)", 8.0, t["i_2"], status="INFO")]
    return {"benchmark": "B10", "application": "Porsche Taycan rear two-speed: single-speed window and ratios by teeth (SPEC section 7)",
            "inputs": {"r_dyn": {"value": 0.368, "unit": "m", "source": "L10-017 Fig. 2 p.4 (Robinette model)", "confidence": "Medium"},
                       "m": {"value": 2359.0, "unit": "kg", "source": "L10-017 Fig. 2 p.4", "confidence": "Medium"},
                       "T_pk, P_pk": {"value": [610.0, 370.0], "unit": "Nm, kW", "source": "L10-017 Fig. 2 p.4 (modelled from public data, not Porsche's)", "confidence": "Medium"},
                       "n_max": {"value": 16000, "unit": "rpm", "source": "L10-017 p.17", "confidence": "Medium"},
                       "v_max": {"value": 260.0, "unit": "km/h", "source": "B10-S05", "confidence": "High"},
                       "teeth": {"value": [82, 29, 101, 35, 49, 103], "unit": "-", "source": "L10-017 Fig. 3/5 pp.5-6", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def b9():
    R = M.run()
    b = R["b9"]
    w = R["w9"]
    sp = M.stage_split(b["i_teeth"], tol=0.002, m_n_mm=1.0, n_motor_rpm=15000.0)
    first = sp[0]
    teeth_in = (31, 81, 24, 83) in [s["z"] for s in M.stage_split(b["i_teeth"], tol=0.001, z_max=40, m_n_mm=1.0, n_motor_rpm=15000.0)]
    alt = M.grade_bound(b["r_dyn"], b["m"], b["grade"], b["f0"], b["T_pk_motor"], b["eta"])
    cs = [check("lower bound 5.71 at GVW 2449 kg, 30 % grade, T eta = 3669/9.04 (ch22 VII-22.10)", w["i_min"], 5.71, tol=0.01),
          check("window contains the target 9.04 (EPA MY2019 RWD, High)", w["contains"], kind="bool",
                note=f"window {w['i_min']:.3f} to {w['i_max']:.3f}; v_max 245 km/h is 18 100 rpm through 9.04 read the other way (pack v_max by variant not held, B9-S19's 262 km/h pair rejected by the book), so the upper bound is a consistency figure, not a prediction"),
          check("teeth 81/31 x 83/24 = 9.0363 vs EPA 9.04", b["i_teeth"], 9.04, tol=0.001, note="teeth Low; match 0.04 %"),
          check("the enumeration contains the held split 31/81, 24/83 (exact integer check)", teeth_in, kind="bool"),
          check("motor-side stage ratio below the output-side one (SPEC v0.2.3 section 7)", first["i_a"] < first["i_b"], kind="bool",
                note=f"rank-1 split {first['z']}: i_a {first['i_a']:.3f}, i_b {first['i_b']:.3f}"),
          check("motor-side stage ratio of the sheet's own split inside 2.3 to 2.7 (SPEC v0.2.3 section 7; Tesla 2.613, Marano 2.304)", first["i_a"], kind="range", lo=2.3, hi=2.7,
                note=f"rank-1 split {first['z']} i_a {first['i_a']:.3f}"),
          check("S17.1b top-speed power: 176 kW at 18 100 rpm gives 2480 N (book VII-22.19)", R["pw9"]["F_wheel"], 2480.0, tol=0.01, note="against road load 1790 N: margin %.2f" % R["pw9"]["margin"]),
          check("traction flag band starts at i = 6.21 (static form, book VII-22.12); 9.04 flagged, window not cut", w["traction"]["i_trac"], 6.21, tol=0.01,
                note="F_z,drive of S01.5a not held for B9; static xi 0.5 used as the input"),
          check("rating torque 416 x 1.2 = 499 N m (book VII-22.76)", R["T_rating_b9"], 499.0, tol=0.002),
          check("if 416 N m and 0.96 replace the axle figure the lower bound moves +1.6 % (book VII-22.131)", alt / w["i_min"] - 1, 0.016, tol=0.2, kind="rel",
                status="INFO", note="INFO only: 416 N m (Low) vs 3669 N m axle (Medium-high), no primary Tesla figure"),
          check("B9 cycle energy Wh/km", None, note="NOT_RUN: no Model 3 map held (CAL_S17_motor_loss_map empty)")]
    return {"benchmark": "B9", "application": "Tesla Model 3 RWD drive unit: single-speed window and stage split (SPEC section 7)",
            "inputs": {"i": {"value": 9.04, "unit": "-", "source": "B9-S08, B9-S09", "confidence": "High"},
                       "T eta (motor shaft)": {"value": 3669 / 9.04, "unit": "Nm", "source": "AAM Crecelius 2021 slide 11 / 9.04", "confidence": "Medium-high"},
                       "r_dyn": {"value": b["r_dyn"], "unit": "m", "source": "2040 mm circumference, Continental data, B9-S21", "confidence": "High"},
                       "m GVW": {"value": 2449.0, "unit": "kg", "source": "AAM Crecelius 2021 slide 23", "confidence": "Medium-high"},
                       "n_max": {"value": 18100, "unit": "rpm", "source": "B9-S11, S12", "confidence": "Medium"}},
            "checks": cs, "status": roll_status(cs)}


def not_run():
    return [{"benchmark": "B8", "application": "Toyota THS power split (S17 step 9 DHT sizing)", "inputs": {},
             "checks": [check("B8 THS check", None, note="NOT_RUN here: stays S14's power-split check (SPEC section 7); S17.9 is tested against hand values")], "status": "NOT_RUN"}]


def main():
    es = [b9(), b10()] + not_run()
    p = record_benchmark(es, "S17", M.VERSION)
    sp = importlib.util.spec_from_file_location("s17_export_workbook", os.path.join(HERE, "export_workbook.py"))
    X = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(X)
    X.save(entries=es)
    return es, p


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:90], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:85], "|", round(o, 5) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
