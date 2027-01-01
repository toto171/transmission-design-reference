"""Run the S03 benchmark cases (SPEC v0.3 header and §7) and write them to 04_Benchmarks/benchmarks.json."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s03_gear_macro_geometry as M  # noqa: E402
from benchmark_cases import L07001, l07001_pair, IN, b1_inputs  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def worked_example():
    checks, outs = [], {}
    for cfg, v in L07001.items():
        g = M.geometry(l07001_pair(cfg))
        outs[cfg] = {k: g[k] for k in ("a", "alpha_wt", "x_sum", "k", "df1", "df2", "da1_unshortened", "da2_unshortened",
                                         "da1", "da2", "eps_alpha", "clearance1_unshortened", "clearance2_unshortened")}
        for key, ours in (("rf1", g["df1"] / 2), ("rf2", g["df2"] / 2), ("ra1", g["da1_unshortened"] / 2),
                          ("ra2", g["da2_unshortened"] / 2), ("a", g["a"]), ("c1", g["clearance1_unshortened"]),
                          ("c2", g["clearance2_unshortened"])):
            pub = v[key] * IN
            ok = abs(ours - pub) <= 0.01 or (cfg == "with" and key in ("a", "c1", "c2") and abs(ours - pub) <= 0.005 * IN)
            checks.append(check(f"{cfg} shift: {key} to 0.01 mm", ok, kind="bool",
                                note=f"ours {ours:.4f} mm, table {pub:.4f} mm ({v[key]} in), diff {ours - pub:+.4f} mm"
                                     + ("; table prints 6.78 / 0.01 in to 2 decimals" if cfg == "with" and key in ("a", "c1", "c2") else "")))
    return checks, outs


def tr6060():
    """SPEC v0.3 header: the Tremec ratings are peak ratings, so T_1 = T_peak against Z_NT(CAL_S03_peak_cycles) sigma_HP.
    Every application in pack B1 is run (v0.1.0 ran three); the spectrum-basis value is reported for comparison."""
    bi = b1_inputs()
    checks, outs = [], {}
    for app, (T, i1) in bi["ratings"].items():
        r = M.layshaft_centre_distance(T, i1, basis="peak")
        r0 = M.layshaft_centre_distance(T, i1, basis="spectrum")
        outs[app] = {"T_in": T, "i_1": i1, "a_sized": r["a"], "a_exact": r["a_exact"], "i_cm": r["i_cm"],
                     "governing": r["governing"], "Z_NT": r["Z_NT"], "a_exact_endurance_sigma": r0["a_exact"]}
        checks.append(check(f"pre-sized centre distance within 10 % of 85 mm ({app}, {T} Nm, i_1 {i1})", r["a_exact"], bi["a_mm"],
                            tol=0.10, note=(f"S03.1, peak-rating basis: T_peak against Z_NT {r['Z_NT']:.3f} x 1,400 MPa at "
                                            f"CAL_S03_peak_cycles 1e6; K 1.6, psi_d 0.8, beta 25 deg, eps 1.5/1.0 (CALIBRATE); "
                                            f"constant-mesh ratio chosen by the sheet {r['i_cm']:.2f}, governing {r['governing']}; "
                                            f"with the endurance sigma_HP (v0.1.0 basis) {r0['a_exact']:.1f} mm")))
    return checks, outs


def not_run():
    """Lane D S3-B4-04 / BACKLOG 89: the checks of §7/§8 that need production tooth counts are recorded, not dropped."""
    why = "NOT_RUN: no production tooth counts held for B1/B2 (packs hold centre distance only; BACKLOG 67)"
    return [check("§8 ratios from B1/B2 tooth counts match the published ratios to 4 decimals", None, note=why),
            check("§7 computed tip diameters inside the housing envelope", None,
                  note=why + "; no housing envelope in the packs either")]


def main():
    c1, o1 = worked_example()
    c2, o2 = tr6060()
    e1 = {"benchmark": "worked example", "application": "L07-001 Table 4 (Gear Technology 2001), spur 25/40, m 0.20 in",
          "inputs": {"source": "L07-001 p. 21 Table 4, read from the page image", "values_in": L07001},
          "outputs": o1, "checks": c1, "status": roll_status(c1),
          "notes": ("Geometry reproduced against a published table. The 0.001 contact-ratio acceptance test (SPEC §8) is a "
                    "self-consistency test: L07-001 prints no contact ratios, so the module is checked against S03.4 "
                    "written out by hand (tests/test_units.py) and a helical a -> x_sum -> a round trip, not against a "
                    "published value.")}
    e2 = {"benchmark": "B1", "application": "TR-6060 centre distance 85 mm vs S03.1 pre-sizing",
          "inputs": {"a": {"value": 85, "unit": "mm", "source": "B1-S01", "confidence": "High"},
                     "ratings": {"value": b1_inputs()["ratings"], "unit": "Nm, -", "source": "B1-S01", "confidence": "High"}},
          "outputs": o2, "checks": c2, "status": roll_status(c2),
          "notes": ("SPEC v0.3 (BACKLOG 84/89): Tremec input-torque ratings are peak ratings; sized with T_peak and "
                    "Z_NT(10^6) = 1.344 (ruling §106, log-log S-N line) on sigma_HP,prelim. Pass/fail at 10 % as ruled. v0.1.0 (endurance sigma_HP with the "
                    "peak torque) gave +16 to +24 %.")}
    c3 = not_run()
    e3 = {"benchmark": "B1", "application": "TR-6060 tooth-count ratio and tip-envelope checks (SPEC §7/§8)",
          "inputs": {}, "outputs": {}, "checks": c3, "status": roll_status(c3),
          "notes": "Recorded as NOT_RUN per lane D (BACKLOG 89); runs when a pack holds counted teeth and a housing envelope."}
    return [e1, e2, e3], record_benchmark([e1, e2, e3], "S03", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], e["status"])
        for c in e["checks"]:
            print("  ", c["status"], c["name"], "|", c["deviation"], "|", c["note"][:150])
