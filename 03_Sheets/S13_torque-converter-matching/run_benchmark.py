"""Run the S13 benchmark cases and write them to 04_Benchmarks/benchmarks.json (this sheet's block only)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s13_torque_converter as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def stall_cases():
    a = B.L01054
    KT = M.KT_from_lam(a["lam"], a["D_mm"], a["rho"])
    n = M.K_from_KT(KT) * math.sqrt(a["T_stall"])
    c = [check("L01-054: stall speed from lambda 3.1e-3, D 276.2 mm, rho 860 at 317 Nm within 10 % of 2,600 rpm", n, a["n_stall"], tol=0.10,
               note=f"K_T {KT:.3e} Nm/(rad/s)^2, K {M.K_from_KT(KT):.1f} rpm/sqrt(Nm); lambda recomputed from the stall point "
                    f"{a['T_stall'] / (a['rho'] * (a['D_mm'] / 1000) ** 5 * (a['n_stall'] * M.W) ** 2):.4e}")]
    for n_s, T_s, K_pub in B.L01013["stall"]:
        c.append(check(f"L01-013: K = n/sqrt(T) at {n_s:.0f} rpm, {T_s} Nm (S13.1)", n_s / math.sqrt(T_s), K_pub, tol=0.01))
    c.append(check("stall speed from an engine full-load curve (S13.2 solver)", None,
                   note="no held case prints an engine full-load curve in text (L01-054 Fig. 1 raster; L01-013 none); solver tested on synthetic curves"))
    return {"benchmark": "worked example", "application": "S13 §7(a): stall point L01-054 (Audi A4, 276.2 mm) and L01-013 (Camry UB80E)",
            "inputs": {"L01-054": a, "L01-013": B.L01013["stall"], "source": "L01-054 eqs. 8, 14; L01-013 Table 4", "confidence": "High"},
            "checks": c, "status": roll_status(c)}


def idle_case():
    K = B.L01013["stall"][0][2]
    ch = M.Characteristic([[0.0, 2.0, M.KT_from_K(K)], [1.0, 1.0, M.KT_from_K(K)]])
    n_d, T_d = B.L01013["idle"]["drive"]
    T_n = B.L01013["idle"]["neutral"][1]
    Tp = M.idle_creep(n_d, ch)["T_pump_idle"]
    c = [check("L01-013: converter idle load (n_idle/K)^2 within the measured Drive-minus-Neutral increment", Tp, kind="range", lo=0, hi=T_d - T_n,
               note=f"{Tp:.2f} Nm of the measured {T_d - T_n:.1f} Nm (Drive {T_d} Nm at {n_d:.0f} rpm, Neutral {T_n} Nm); the rest is pump/spin load")]
    return {"benchmark": "worked example", "application": "S13 step 7: idle load in Drive, L01-013 Table 5", "inputs": {"values": B.L01013["idle"], "source": "L01-013 Table 5"},
            "checks": c, "status": roll_status(c)}


def family():
    ch = M.Characteristic([[a, b, cc * 1e-3] for a, b, cc in M.L01006])
    pk = M.peak_efficiency(ch)
    c = [check("family curve converter-phase efficiency peak in 0.85-0.90 (SPEC §7(c))", pk[1], kind="range", lo=0.85, hi=0.90,
               note=f"peak {pk[1]:.4f} at SR {pk[0]:.3f}; eta(0.8) = {ch.eta(0.8):.3f}"),
         check("coupling point SR_c (TR = 1)", M.coupling_point(ch), 0.85, tol=0.001, note="L01-006: 'coupling point reached at SR = 0.85'"),
         check("§7(d) published characteristic from L01-054 / L01-006 test data within 5 % on K(SR) after fitting K_T,stall", None, status="NOT_RUN",
               note="NOT_RUN (BACKLOG 213, D-S13-2): the family default is L01-006 Table 2.1 itself (CAL_S13_family_curve basis), so reproducing it cannot fail and is no check "
                    f"(self-check max deviation {max(abs(M.Characteristic.family(3.272e-3, 2.14).K(sr) / ch.K(sr) - 1) for sr in [0.05 * i for i in range(20)]):.2e}); L01-054's characteristic is a raster figure")]
    fam = M.Characteristic.family()
    k07 = dict(B.L01021["K"])[0.7]
    for sr, Kp in B.L01021["K"][1:]:
        c.append(check(f"cross-check L01-021 K({sr})/K(0.7) vs the family shape (INFO)", fam.K(sr) / fam.K(0.7), Kp / k07, tol=None, status="INFO",
                       note=f"family {fam.K(sr) / fam.K(0.7):.3f} vs published {Kp / k07:.3f} ({fam.K(sr) / fam.K(0.7) / (Kp / k07) - 1:+.1%}); different converter"))
    lm = M.launch_multiplication(M.Characteristic.family())
    c.append(check("launch multiplication TR at SR 0.1 / 0.2 / 0.3 beside the stall value (SPEC §9)", None, status="INFO",
                   note="TR_stall {:.2f}; ".format(lm["TR_stall"]) + ", ".join(f"SR {sr}: {v['TR']:.2f} ({v['share_of_stall']:.0%})" for sr, v in lm["at_SR"].items())))
    return {"benchmark": "published characteristic", "application": "S13 §7(c)(d): family curve L01-006 Table 2.1; L01-021 K points as cross-check",
            "inputs": {"source": "L01-006 Table 2.1/C.1; L01-021 p. 9"}, "checks": c, "status": roll_status(c)}


def held_list():
    c = []
    for src, h in B.HELD_CASES.items():
        c.append(check(f"{src}: K_T,stall {h['KT']:.3e} within the §140 band 3.3-4.3e-3 (to 2 significant figures)", round(h["KT"], 4), kind="range",
                       lo=M.KT_BAND[0], hi=M.KT_BAND[1], note=f"K_stall {M.K_from_KT(h['KT']):.1f} rpm/sqrt(Nm); {h['src']}; L01-006's 3.27e-3 rounds to the band's 3.3e-3"))
        if h["D"]:
            c.append(check(f"{src}: lambda = K_T/(rho D^5) with its rho and D round-trips to the printed {h['lam_printed']} (listed beside the case)",
                           M.lam_from_KT(h["KT"], h["D"], h["rho"]), h["lam_printed"], tol=1e-9))
    lo, hi = M.K_from_KT(M.KT_BAND[1]), M.K_from_KT(M.KT_BAND[0])
    c.append(check("K_stall band from K_T = 9.549/sqrt(K_T): 146-166 rpm/sqrt(Nm) (§140)", (round(lo), round(hi)) == (146, 166), kind="bool",
                   note=f"{lo:.1f}-{hi:.1f}"))
    c.append(check("default CAL_S13_KT_stall 4.0e-3 inside the band", M.kt_in_band(M.cal("CAL_S13_KT_stall")), kind="bool"))
    return {"benchmark": "spec data", "application": "S13 §6 K_T,stall band and per-case lambda (RULINGS round 6 §140, corrects round 5 §99(e))",
            "inputs": {"values": B.HELD_CASES, "source": "L01-054 eqs. 8, 14; L01-006 Table 2.1"}, "checks": c, "status": roll_status(c)}


def not_run():
    return [{"benchmark": "worked example", "application": "S13 §7(b): launch 0-100 km/h vs L01-054 Table 2 (6.3 s)", "inputs": {},
             "checks": [check("0-100 km/h within 10 %", None, note="L01-054's engine curve is a raster figure and its Table 1 symbols are lost in the text layer; S01 vehicle data for the A4 not in a pack (BACKLOG)")],
             "status": "NOT_RUN"},
            {"benchmark": "held cases", "application": "S13 §8 step 8: lock-up capacity, shudder, k_eff, pendulum against L01-013/L01-006", "inputs": {},
             "checks": [check("step-8 equations vs held cases", None, note="neither L01-013 nor L01-006 prints lock-up, damper or pendulum numbers (L01-006 models the open lock-up only); formulas unit-tested (BACKLOG)")],
             "status": "NOT_RUN"},
            {"benchmark": "B3/B4", "application": "converter data", "inputs": {}, "checks": [check("converter benchmark", None, note="packs hold no K, TR or diameter")],
             "status": "NOT_RUN"}]


def main():
    es = [stall_cases(), idle_case(), family(), held_list()] + not_run()
    return es, record_benchmark(es, "S13", M.VERSION)


if __name__ == "__main__":
    es, _ = main()
    for e in es:
        print(e["application"][:85], e["status"])
        for c in e["checks"]:
            o = c["ours"]
            print("  ", c["status"], c["name"][:95], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", (c["note"] or "")[:140])
