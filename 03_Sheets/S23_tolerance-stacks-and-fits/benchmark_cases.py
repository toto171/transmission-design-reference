"""S23 benchmark cases (SPEC v0.2.5 §7, §8). Expected values are ISO 286 table values, SPEC statements or hand evaluations, never the module's own output.
ISO 286-1 table values below are the standard's tabulated figures as reproduced in bearing-maker catalogues (collection 07); the catalogue page IDs are not
resolved in this build (BACKLOG), so the source is named, not cited by ID."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s23_tolerances as M  # noqa: E402
from sheetkit import check, roll_status  # noqa: E402

# ISO 286-1 Table 1, IT5/IT6/IT7 [µm] for the ranges 18-30, 30-50, 120-180
IT_TABLE = {(18, 30): (9, 13, 21), (30, 50): (11, 16, 25), (120, 180): (18, 25, 40)}
# fundamental deviations of the 30-50 mm range [µm] (ISO 286-1 Tables 2, 3): (upper, lower)
DEV_30_50 = {("shaft", "k", 6): (18, 2), ("shaft", "m", 6): (25, 9), ("shaft", "n", 6): (33, 17), ("hole", "K", 6): (3, -13), ("hole", "K", 7): (7, -18),
             ("hole", "M", 6): (-4, -20), ("hole", "N", 6): (-12, -28), ("hole", "H", 7): (25, 0)}


def method_case(res):
    ck = []
    for (lo, hi), tab in IT_TABLE.items():
        D = M.geo_mean(lo, hi)
        ours = [M.IT(g, D) for g in (5, 6, 7)]
        err = max(abs(o - t) for o, t in zip(ours, tab))
        ck.append(check(f"IT5/IT6/IT7 for {lo}-{hi} mm against ISO 286-1 Table 1 {tab} [max |Δ| µm]", err, None, kind="range", lo=0.0, hi=1.0,
                        note="SPEC §8 and §7 (within 1 µm): " + ", ".join(f"{o:.2f}" for o in ours)))
    for (kind, letter, grade), (up, low) in DEV_30_50.items():
        d = 40.0
        a, b = (M.shaft_dev if kind == "shaft" else M.hole_dev)(letter, grade, d)
        err = max(abs(a - up), abs(b - low))
        ck.append(check(f"{letter}{grade} at 30-50 mm: deviations ({up:+d}, {low:+d}) µm [max |Δ| µm]", err, None, kind="range", lo=0.0, hi=1.0,
                        note=f"ours ({a:+.2f}, {b:+.2f})"))
    f = res["fit_H7_k5_50"]
    err = max(abs(f["ES"] - 25), abs(f["EI"] - 0), abs(f["es"] - 13), abs(f["ei"] - 2))
    ck.append(check("H7/k5 at 50 mm: H7 +25/0, k5 +13/+2 [max |Δ| µm] (SPEC §7)", err, None, kind="range", lo=0.0, hi=1.0,
                    note=f"ours H7 {f['ES']:+.2f}/{f['EI']:+.2f}, k5 {f['es']:+.2f}/{f['ei']:+.2f}"))
    th = M.thermal_growth_a(80.0, 100.0)
    jt = 2 * th * math.tan(math.radians(20.0))
    ck.append(check("thermal centre-distance growth, a = 80 mm, ΔT = 100 K: 88 µm (SPEC step 4)", th, 88.0, tol=1e-9, note="(23e-6 − 12e-6) × 80 × 100 × 1000"))
    ck.append(check("hot backlash gain j_t = 2 Δa_th tan 20° ≈ 64 µm (SPEC step 4)", jt, 64.0, tol=0.005, note="64.06 by hand"))
    zero = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 0.0, (-40.0, -40.0), (-40.0, -40.0))
    ck.append(check("zero tolerances: j_n from the tooth-thickness allowances only, Σ|E_sn| = 80 µm (SPEC §8, S23.3 v0.2.5)", zero["cold"]["j_n_min"], 80.0,
                    tol=1e-12, note="no division by cos α_n (fable-4 §279); v0.1.0 gave 80/cos 20° = 85.13 µm"))
    hot = M.backlash_stack(80.0, 20.0, 20.0, 0.0, 0.0, (0.0, 0.0), (0.0, 0.0), dT_housing=100.0)
    ck.append(check("j_t,w hot − cold with zero allowances, a = 80 mm, ΔT = 100 K, α_wt 20°: 2 Δa_th tan 20° = 64.06 µm (step 4, §4 j_t row)",
                    hot["hot"]["j_tw_min"] - hot["cold"]["j_tw_min"], 2 * 88.0 * math.tan(math.radians(20.0)), tol=1e-9))
    # helical hand value of S23.3: β_b 18°, α_wt 21.5°, α_n 20°, Δa 30 µm, E_sn −40/−60 µm
    awt, an, bb = (math.radians(x) for x in (21.5, 20.0, 18.0))
    jn = 100.0 + 2 * 30.0 * math.sin(awt) * math.cos(bb) / math.cos(an)
    r = M.backlash_j(30.0, -40.0, -60.0, 21.5, 20.0, 18.0)
    ck.append(check("S23.3 helical hand value: j_n = Σ|E_sn| + 2 Δa sin α_wt cos β_b/cos α_n (β_b 18°, α_wt 21.5°, Δa 30, E −40/−60 µm)", r["j_n"], jn, tol=1e-12,
                    note=f"j_n {jn:.3f}, j_bn {jn * math.cos(an):.3f}, j_t,w {jn * math.cos(an) / (math.cos(awt) * math.cos(bb)):.3f} µm"))
    ck.append(check("... j_t,w = j_bn/(cos α_wt cos β_b) (L07-014 p. 392, round 12 §289)", r["j_tw"], jn * math.cos(an) / (math.cos(awt) * math.cos(bb)), tol=1e-12))
    # S03.9 cross-check: S03's engine computes j_bn for a helical, profile-shifted pair (sibling sheet, not S23's own output)
    M03 = M.s03()
    p = M03.GearPair(z1=23, z2=51, mn=2.0, beta=25.0, alpha_n=20.0, a=83.0, E_sn1=-0.045, E_sn2=-0.065, da_tol=0.035)
    g = M03.geometry(p)
    r = M.backlash_j(35.0, -45.0, -65.0, math.degrees(g["alpha_wt"]), 20.0, math.degrees(g["beta_b"]))
    ck.append(check("S23.3 j_bn equals S03.9 j_bn (S03 geometry(), z 23/51, m_n 2, β 25°, a 83 mm, Δa 35 µm, E −45/−65 µm)", r["j_bn"], g["j_bn"] * 1000.0,
                    tol=1e-12, note=f"S03 {g['j_bn'] * 1000:.4f} µm; α_wt {math.degrees(g['alpha_wt']):.4f}°, α_t {math.degrees(g['alpha_t']):.4f}°"))
    sym = M.Stack("sym", [{"name": f"c{k}", "nom": 1000.0, "plus": 50.0, "minus": 50.0, "dist": "normal", "Cp": 1.0} for k in range(5)])
    wc = (sym.worst_case()[1] - sym.worst_case()[0]) / 2
    rss = sym.rss()[1]
    mc = sym.monte_carlo(n=200000)
    half = (mc["P99"] - mc["P1"]) / 2
    ck.append(check("symmetric normal stack: WC ≥ RSS ≥ (P99 − P1)/2 (SPEC §8)", wc >= rss >= half, kind="bool", note=f"WC {wc:.1f}, RSS {rss:.1f}, MC {half:.1f} µm"))
    ck.append(check("RSS of five equal ±50 µm contributors = 50 √5 = 111.8 µm", rss, 50 * math.sqrt(5), tol=1e-12))
    sp = M.shim_plan(0.0, 975.0, 50.0, 150.0)
    ck.append(check("shim classes = range / step rounded up: 975 µm / 50 µm = 20 (SPEC §8)", sp["classes"], 20, tol=0.0, note="19.5 rounds up"))
    ck.append(check("exact multiple does not round up: 1,000 µm / 50 µm = 20", M.shim_plan(0.0, 1000.0, 50.0, 150.0)["classes"], 20, tol=0.0))
    hot = M.fit_three_temperatures(90.0, "H7", "h6")
    ck.append(check("thermal fit sign: Al housing grows, the outer fit loosens hot (c_min 120 °C > c_min 20 °C > c_min −30 °C) (SPEC §8)",
                    hot[2]["c_min"] > hot[1]["c_min"] > hot[0]["c_min"], kind="bool"))
    r = M.f_ma(20.0, 200.0, 30.0, 8.0, 8.0, 5.0)
    ck.append(check("f_ma,rss = √(3² + 8² + 8² + 5²) = 12.73; f_ma,wc = 24 µm (S23.2, hand)", r["f_ma_rss"], math.sqrt(9 + 64 + 64 + 25), tol=1e-12))
    return {"benchmark": "worked example", "application": "S23.1-S23.3 table values, hand values and SPEC §8 acceptance checks",
            "inputs": {"tables": {"value": "ISO 286-1 Tables 1-3", "unit": "µm", "source": "bearing catalogues, collection 07 (page IDs not resolved)", "confidence": "High"}},
            "checks": ck, "status": roll_status(ck)}


def shim_case(res):
    sh, st = res["shim"], res["shim_stat"]
    ck = [check("differential-carrier taper pair, die-cast tolerances (as-cast ±200 µm mid-band, S24 text): worst-case shim range in 1-2 mm (SPEC §7)", sh["range"] / 1000.0, None,
                kind="range", lo=1.0, hi=2.0, note=f"{sh['range']:.0f} µm, {sh['classes']} classes at 0.05 mm; the loop is a stand-in (not a service manual): contributors ±200 as-cast, 2 × ±25 faces, "
                f"±50 carrier, 2 × T +100/0 (L07-051 class N)"),
          check("... classes 20-40 at 0.05 mm steps (SPEC §7)", sh["classes"], None, kind="range", lo=20, hi=40, note="worst-case column"),
          check("statistical (MC P1/P99) shim classes", st["classes"], None, status="INFO", note=f"{st['range']:.0f} µm range")]
    return {"benchmark": "B1/B3/B5/B6 stand-in", "application": "carrier shim range and classes (SPEC §7)", "inputs": {}, "checks": ck, "status": roll_status(ck)}


def info_case(res):
    bl = res["backlash"]["stack"]
    ck = [check("backlash band cold j_n [mm]: min / max", bl["cold"]["j_n_min"] / 1000.0, None, status="INFO",
                note=f"{bl['cold']['j_n_min'] / 1000:.4f}-{bl['cold']['j_n_max'] / 1000:.4f} mm with illustrative allowances −40/−80 µm per gear, ±25 µm positions "
                     f"and F_r 15 µm per gear; hot {bl['hot']['j_n_min'] / 1000:.4f}-{bl['hot']['j_n_max'] / 1000:.4f} mm (S19 temperatures)"),
          check("backlash band cold j_bn [mm]: min / max", bl["cold"]["j_bn_min"] / 1000.0, None, status="INFO",
                note=f"{bl['cold']['j_bn_min'] / 1000:.4f}-{bl['cold']['j_bn_max'] / 1000:.4f} mm; hot {bl['hot']['j_bn_min'] / 1000:.4f}-{bl['hot']['j_bn_max'] / 1000:.4f} mm"),
          check("backlash band cold j_t,w [mm]: min / max", bl["cold"]["j_tw_min"] / 1000.0, None, status="INFO",
                note=f"{bl['cold']['j_tw_min'] / 1000:.4f}-{bl['cold']['j_tw_max'] / 1000:.4f} mm; hot {bl['hot']['j_tw_min'] / 1000:.4f}-{bl['hot']['j_tw_max'] / 1000:.4f} mm "
                     "(spur pair, α_wt = α_n: j_t,w = j_n)"),
          check("f_ma,rss / f_ma,wc [µm over b]", res["f_ma"]["f_ma_rss"], None, status="INFO", note=f"wc {res['f_ma']['f_ma_wc']:.1f}"),
          check("capability flags", sum(1 for c in res["capability"] if c["flag"] != "ok"), None, status="INFO",
                note="; ".join(f"{c['name']}: {c['flag']}" for c in res["capability"]))]
    return {"benchmark": "missions", "application": "illustrative case figures", "inputs": {}, "checks": ck, "status": roll_status(ck)}


def not_run():
    rows = [("B1/B3/B5/B6", "backlash spec 0.10-0.20 mm reproduced from a cd25-type allowance with Q6 position tolerances (SPEC §7)",
             "the DIN 3967 cd25 allowances are not held (BACKLOG); the case uses illustrative allowances, so the band is reported INFO only"),
            ("B1/B3/B5/B6", "service-manual shim ranges and preload specs for axles (SPEC §7)", "no held manual lists the housing/bearing tolerances of its carrier loop"),
            ("ISO 286 j, J, p, P", "table check of the tabulated deviations (j5/j6, J6/J7, p; ranges 18-180 mm)",
             "no held catalogue page was resolved to cite; CAL_S23_iso286_tables stays unverified")]
    return [{"benchmark": b, "application": a, "inputs": {}, "checks": [check(a, None, note=n)], "status": "NOT_RUN"} for b, a, n in rows]


def all_cases(res=None):
    res = res or M.run()
    return [method_case(res), shim_case(res), info_case(res)] + not_run(), res
