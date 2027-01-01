"""Run the S07 benchmark cases (SPEC v0.3.4 §7/§8) and write them to 04_Benchmarks/benchmarks.json (this sheet's block only)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s07_bearings as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

CAT = M.load_catalogue(os.path.join(HERE, "catalogue.json"))


def catalogue_examples():
    N, c = B.NTN, []
    e1 = N["ex1"]
    c.append(check("ex. 1 L10h (6208, 3.2 kN, 650 rpm) within 1 %", M.l10h(CAT["6208"], e1["Fr"], e1["n"]), e1["printed"]["L10h"], tol=0.01, note=e1["note"]))
    e2 = N["ex2"]
    eq = M.equivalent_load(CAT["6208"], e2["Fr"], e2["Fa"])
    c.append(check("ex. 2 e (interpolated)", eq["e"], e2["printed"]["e"], tol=0.01))
    c.append(check("ex. 2 Y", eq["Y"], e2["printed"]["Y"], tol=0.01))
    c.append(check("ex. 2 P", eq["P"], e2["printed"]["P"], tol=0.01))
    c.append(check("ex. 2 L10h within 1 %", M.l10h(CAT["6208"], eq["P"], e2["n"]), e2["printed"]["L10h"], tol=0.01, note=e2["note"]))
    e4 = N["ex4"]
    tp = M.taper_pair(CAT[e4["A"]], CAT[e4["B"]], e4["FrA"], e4["FrB"], e4["K_a"])
    c.append(check("ex. 4 F_a on the loaded bearing (induced load of the other)", tp["F_aB"], e4["printed"]["F_aB"], tol=0.01))
    c.append(check("ex. 4 P_A", tp["P_A"], e4["printed"]["P_A"], tol=0.01))
    c.append(check("ex. 4 P_B", tp["P_B"], e4["printed"]["P_B"], tol=0.01))
    c.append(check("ex. 4 L10h 32907XU", M.l10h(CAT[e4["A"]], tp["P_A"], e4["n"]), e4["printed"]["L10h_A"], tol=0.01, note=e4["note"]))
    c.append(check("ex. 4 L10h 32908XU", M.l10h(CAT[e4["B"]], tp["P_B"], e4["n"]), e4["printed"]["L10h_B"], tol=0.01))
    e5 = N["ex5"]
    Pcalc = [e5["X"] * a + e5["Y"] * b for a, b in zip(e5["Fr"], e5["Fa"])]
    c.append(check("ex. 5 P_i from X, Y (max deviation over five bins)", max(abs(p / q - 1) for p, q in zip(Pcalc, e5["P"])) <= 0.01, kind="bool",
                   note=f"ours {[round(p) for p in Pcalc]} N"))
    se = M.spectrum_equivalent(e5["P"], e5["n"], e5["phi"], 10 / 3)
    c.append(check("ex. 5 mean load F_m (S07.2)", se["P_m"], e5["printed"]["F_m"], tol=0.01))
    e6 = N["ex6"]
    c.append(check("ex. 6 L10h (NUP312, 10 kN, 2000 rpm)", M.l10h(CAT["NUP312"], e6["Fr"], e6["n"]), e6["printed"]["L10h"], tol=0.01))
    c.append(check("a_ISO and L_nm worked example to 1 %", None, note="no numeric a_ISO example in the held catalogues (L07-051/053/054/055); the §8 chart check stands in"))
    return {"benchmark": "worked example", "application": "L07-054 NTN CAT. 2203/E examples 1, 2, 4, 5, 6 (SPEC §7(a), L10 part)",
            "inputs": {"values": {k: {kk: vv for kk, vv in v.items() if kk != "printed"} for k, v in N.items()}, "catalogue": "catalogue.json",
                       "source": "L07-054 pp. A-43 to A-45", "confidence": "High"},
            "checks": c, "status": roll_status(c)}


def aiso_point():
    ch = B.chart_points()["charts"]
    b, r, rp = M.a_iso("ball", 0.1, 1.0), M.a_iso("roller", 0.1, 1.0), M.a_iso("roller", 0.1, 1.0, "spec_v0.3")
    c = [check("ball a_ISO(kappa 1, 0.1) = 2.43 (L05-048 eq. 19)", b, 2.43, tol=0.005),
         check("roller a_ISO(kappa 1, 0.1) = 0.399 (L07-057 eq. 5.13 as printed, ruling §116)", r, 0.399, tol=0.005),
         check("ball: chart digitised (L07-054 Fig. 3.3) within 15 %", b, ch["ball"]["a_ISO_chart"], tol=0.15, note=f"chart {ch['ball']['a_ISO_chart']}"),
         check("roller: chart digitised (L07-054 Fig. 3.4) within 5 % (ruling §116)", r, ch["roller"]["a_ISO_chart"], tol=0.05,
               note=(f"chart {ch['roller']['a_ISO_chart']}; superseded round-2 form gives {rp:.3f}; "
                     f"other kappa = 1 points chart / sheet form / superseded form: " +
                     ", ".join(f"{x}: {v} / {M.a_iso('roller', float(x), 1):.3f} / {M.a_iso('roller', float(x), 1, 'spec_v0.3'):.3f}"
                               for x, v in ch["roller"]["kappa1_other_points"].items()))),
         check("a_ISO -> 0.1 at kappa 0.1 and low load ratio", abs(M.a_iso("ball", 1e-4, 0.1) - 0.1) < 0.005 and abs(M.a_iso("roller", 1e-4, 0.1) - 0.1) < 0.005, kind="bool"),
         check("a_ISO capped at 50", M.a_iso("ball", 5, 4) == 50.0 and M.a_iso("roller", 5, 4) == 50.0, kind="bool")]
    return {"benchmark": "acceptance point", "application": "a_ISO at kappa = 1, e_C C_u/P = 0.1 with the maker-chart check (SPEC v0.3 §8)",
            "inputs": {"chart": "L07-054 Figs. 3.3/3.4 (vector paths, digitise_aiso_chart.py)", "confidence": "High"},
            "outputs": {"ball": b, "roller_sheet_form": r, "roller_superseded_form": rp, "chart": {k: v["a_ISO_chart"] for k, v in ch.items()}},
            "checks": c, "status": roll_status(c)}


def timken():
    t = B.TIMKEN_SPIN_RIGHT
    s = M.shim_classes(t["range_in"] * B.IN, t["factor"])
    c = [check("spin-right shim increment to 5 um", abs(s["shim_increment_mm"] - t["printed_increment_in"] * B.IN) <= 0.005, kind="bool",
               note=f"{s['shim_increment_mm']:.4f} mm vs 0.009 in = 0.2286 mm; the article gives no numeric preload/deflection example")]
    return {"benchmark": "worked example", "application": "L07-056 Timken setting techniques, spin-right shim increment (SPEC §7(c))",
            "inputs": {"values": t, "source": "L07-056 p. 42", "confidence": "High"}, "checks": c, "status": roll_status(c)}


def centrifugal():
    r = M.centrifugal_ball_load(18100.0)
    c = [check("F_c = K_B n^2 at 18,100 rpm, K_B(6207) 25.5e-8 N/rpm^2: 84 N printed (SPEC v0.3.4 step 8)", r["F_c"], 84.0, tol=0.01,
               note="L07-053 pp. 250-251; 83.5 N from the printed K_B, 84 N rounded in the text")]
    return {"benchmark": "worked example", "application": "L07-053 centrifugal ball load of the 6207 at 18,100 rpm (SPEC v0.3.4 step 8)",
            "inputs": {"K_B": {"value": 25.5e-8, "unit": "N/rpm^2", "source": "L07-053 pp. 250-251", "confidence": "Medium-high"},
                       "n": {"value": 18100, "unit": "rpm", "source": "L07-053", "confidence": "Medium-high"}},
            "checks": c, "status": roll_status(c)}


def not_run():
    return [{"benchmark": "B3", "application": "8HP45 input/output support bearings vs design life (SPEC §7(b))", "inputs": {},
             "checks": [check("L10h of the support bearings within a factor 2 of life", None,
                              note="pack B3 holds no bearing list (FEV/EPA teardown not extracted) and S14 member loads do not exist yet (BACKLOG)")],
             "status": "NOT_RUN"},
            {"benchmark": "worked example", "application": "Electrical screening (SPEC v0.3.4 step 11): bearing voltage and film withstand", "inputs": {},
             "checks": [check("U_b = BVR U_cm against 15 V/um x film", None,
                              note="no held document prints a bearing-voltage worked case with U_cm and the S20 film; the screening is covered by its closed-form tests; damage criterion and mitigation recorded at G3")],
             "status": "NOT_RUN"}]


def main():
    es = [catalogue_examples(), aiso_point(), timken(), centrifugal()] + not_run()
    return es, record_benchmark(es, "S07", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        print(e["application"][:80], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
