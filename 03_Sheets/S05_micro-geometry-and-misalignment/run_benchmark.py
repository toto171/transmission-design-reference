"""Run the S05 benchmark cases (SPEC v0.3.1 §7) and write them to 04_Benchmarks/benchmarks.json."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s05_micro_geometry as M  # noqa: E402
from benchmark_cases import L07036, TE_GATES, l07036_pair, relief_cases, workbook_case  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def gates():
    p = l07036_pair()
    g = M.S03.geometry(p)
    ms = M.mesh_stiffness(g, p)
    checks, outs = [], {"x1": g["x1"], "x2": g["x2"], "d_f1": g["df1"], "d_f2": g["df2"], "c_prime": ms["c_prime"]}
    checks.append(check("geometry: d_f1 from the printed d_a (x read at a = 160) within 0.1 mm of 145.01", g["df1"], 145.01, tol=0.1 / 145.01,
                        note="x_sum 0.2665 from a = 160 mm; Table 1 prints x = 0, which contradicts its own d_a, d_f and centre distance"))
    for name, c in relief_cases(p).items():
        te = M.te_estimate(g, p, L07036["T1"], *c[:4], form=c[4], ms=ms)["TE_pp"]
        outs[name] = te
        checks.append(check(f"TE_pp {name} within 30 % of the GATES prediction", te, TE_GATES[name], tol=0.30,
                            note=("reference is a 3-D FE/TCA prediction (L07-036 Table 3), not a measurement; the 30 % band is "
                                  "SPEC §7's band for measured TE; relief on both tips; c' ISO "
                                  f"{ms['c_prime']:.2f} N/(mm um), L07-036 assumed 14")))
    return checks, outs


def main():
    c1, o1 = gates()
    e1 = {"benchmark": "published TE", "application": "L07-036 160 mm test gears (33/34, m 4.5, beta 18.35, 4,000 Nm): GATES loaded TE, five relief cases",
          "inputs": {"source": "L07-036 Table 1 (geometry, load) and Table 3 (TE pk-pk)", "values": L07036}, "outputs": o1,
          "checks": c1, "status": roll_status(c1),
          "notes": ("The simple slice model with a parabolic single-pair stiffness (S05.4 as built) is 44-68 % from GATES: "
                    "+51 % unmodified, -44 to -68 % with relief. eps_beta = 0.98, so the TE is set by end effects the model "
                    "does not carry (ERRATA, BACKLOG). Relief lowers TE in both, as GATES shows.")}
    c2 = [check("TE_pp within 30 % of a measured loaded TE", None,
                note="NOT_RUN: no held document gives measured TE with complete gear data and modifications (library request, BACKLOG)"),
          check("strip-model K_Hbeta within 10 % of a published load-distribution factor", None,
                note="NOT_RUN: no held case with the gap and stiffness data (L07-010 prints KISSsoft results for shafts not given in full)")]
    e2 = {"benchmark": "published TE", "application": "measured TE and published K_Hbeta (SPEC §7)", "inputs": {}, "outputs": {},
          "checks": c2, "status": roll_status(c2), "notes": "Recorded as NOT_RUN until a case is held."}
    p, bd, lbl = workbook_case()
    r = M.run(p, bd)
    c3 = [check(f"ISO K_Hbeta (B1 = B2 = 0.5) vs strip model within 15 % at {row['T']:.0f} Nm", row["K_Hb_ISO"], row["K_Hb_strip"],
                tol=0.15, note="self-consistency on the L07-036 pair with an illustrative budget (no shaft data published)")
          for row in r["by_torque"]]
    e3 = {"benchmark": "internal", "application": "ISO face-load factor vs strip model, appropriately crowned pair",
          "inputs": {"case": lbl}, "outputs": {str(row["T"]): {"K_Hb_strip": row["K_Hb_strip"], "K_Hb_ISO": row["K_Hb_ISO"]} for row in r["by_torque"]},
          "checks": c3, "status": roll_status(c3), "notes": f"crown {r['crown']['C_beta']:.1f} um, B factors {r['crown']['B1']}"}
    return [e1, e2, e3], record_benchmark([e1, e2, e3], "S05", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["benchmark"], "|", e["application"][:80], "|", e["status"])
        for c in e["checks"]:
            print("   ", c["status"], c["name"][:70], c["ours"], c["public"], c["deviation"])
