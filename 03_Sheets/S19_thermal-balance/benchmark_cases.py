"""S19 benchmark cases (SPEC v0.2.0 §7, §8; RULINGS_2026-11-08_round12.md §278). Expected values are SPEC statements, the ruling's figures or hand
evaluations, never the module's own output."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s19_thermal as M  # noqa: E402
from sheetkit import check, roll_status  # noqa: E402


def method_case(res):
    c = res["case"]
    p = c["p"]
    P = res["base"]["P_nodes"]
    st = M.steady(p, P)
    # (1) steady = long-time limit of the transient (no cooler in the base case, so the thermostat plays no part)
    tr = M.transient(p, lambda t, T: P, {n: p["T_amb"] for n in st["T"]}, 36000.0, 20.0, 1000)
    lim = max(abs(tr["T_end"][n] - st["T"][n]) for n in st["T"])
    # (2) energy closure on the towing transient
    t = res["tow"]["transient"]
    closure = abs(t["E_in"] - t["E_out"] - t["dE_stored"]) / t["E_in"]
    # (3) cooler limits
    mc = M.mdot_cp(p)
    q0 = M.cooler_Q(1e-9, mc, 120.0, 20.0)
    qinf = M.cooler_Q(1e9, mc, 120.0, 20.0)
    # (4) radiation (SPEC v0.2.0 §8, §278(b)): the converged balance radiates ε σ A (T_h⁴ − T_amb⁴); the T⁴ form is evaluated here by hand
    def rad_rel(pp, s_):
        Th = s_["T"]["house"]
        q4 = pp["eps"] * 5.670374419e-8 * pp["A_h"] * ((Th + 273.15) ** 4 - (pp["T_amb"] + 273.15) ** 4)
        return abs(s_["out"]["radiation"] / q4 - 1)
    t_ = res["tow"]
    ident = max(rad_rel(p, st), rad_rel(t_["p"], t_["steady_with_cooler"]), rad_rel(dict(t_["p"], UA=0.0), t_["steady_no_cooler"]))
    Ta, Top = 25.0, 85.0
    a_, b_ = Top + 273.15, Ta + 273.15
    other = max(abs((a_ + b_) * (a_ ** 2 + b_ ** 2) * (Top + d - Ta) / ((Top + d + 273.15) ** 4 - b_ ** 4) - 1) for d in (-20, 20))
    # (5) hand reduction vs matrix solve
    cf = M.closed_form_oil(p, sum(P.values()), 0.0, st["f"], st["T"]["house"])
    # (6) UA round trip
    UA = 180.0
    rt = M.cooler_UA_for(M.cooler_Q(UA, mc, 130.0, 95.0), mc, 130.0, 95.0)
    ck = [check("steady linear solve equals the transient long-time limit (36,000 s) [max |ΔT| K]", lim, None, kind="range", lo=0.0, hi=1e-3,
                note="SPEC §8; the long-time limit of the backward-Euler march"),
          check("energy conservation: (E_in − E_out − ΣCΔT)/E_in over the 3,600 s towing transient", closure, None, kind="range", lo=0.0, hi=1e-9,
                note="SPEC §8; closes to rounding because the sink flows use the same conductances as the step"),
          check("cooler UA → 0 gives Q → 0 [W] (UA = 1e-9 W/K)", q0, None, kind="range", lo=0.0, hi=1e-6, note="SPEC §8"),
          check("cooler UA → ∞ gives Q → m_dot c_p ΔT (ratio, UA = 1e9 W/K)", qinf / (mc * 100.0), 1.0, tol=1e-9, note="SPEC §8"),
          check("radiation: the converged balance radiates ε σ A (T_h⁴ − T_amb⁴) within the solver tolerance [worst |q_net/q_T⁴ − 1|; base, towing "
                "with and without cooler]", ident, None, kind="range", lo=0.0, hi=1e-9,
                note="SPEC v0.2.0 §8 (RULINGS round 12 §278(b)); the network relinearises the secant coefficient each iteration and stops at "
                     "|ΔT_h| < 1e-12 K; the withdrawn '2 % at ±20 K' line is not tested"),
          check("radiation: fixed linear flux about T_op = 85 °C (T_amb 25) against T⁴ at T_op ± 20 K [worst relative deviation]", other, None, status="INFO",
                note="SPEC v0.2.0 §8: the deviation of a fixed linearisation over ±20 K, reported as INFO (§278(b)); not used by the solver"),
          check("hand reduction of the topology equals the matrix solve [K]", abs(cf - st["T"]["oil"]), None, kind="range", lo=0.0, hi=1e-8,
                note="module closed_form_oil against ThermalNetwork.steady"),
          check("cooler UA round trip: UA = −m_dot c_p ln(1 − Q/(m_dot c_p ΔT)) recovers 180 W/K", rt, UA, tol=1e-9, note="S19.3 inverted")]
    return {"benchmark": "worked example", "application": "S19.1-S19.3 hand values and SPEC §8 acceptance checks",
            "inputs": {"case": {"value": "illustrative e-drive reducer, 100 N m, 3000 rpm, 25 °C, 100 km/h", "unit": "–",
                                "source": "SPEC §3 typicals, §6 defaults", "confidence": "—"}},
            "checks": ck, "status": roll_status(ck)}


def sanity_case(res):
    c = res["case"]
    p = dict(c["p"], motor=False, clutch=False, UA=0.0)
    r = M.coupled_point(c["case18"], p, **c["op"], fit=c["fit"])
    tow = res["tow"]["steady_no_cooler"]["T"]["oil"]
    ck = [check("manual gearbox at 100 km/h steady, 25 °C ambient: T_oil [°C] in the 70-90 °C band (SPEC §7(d))", r["T_oil"], None, kind="range", lo=70.0, hi=90.0,
                note=f"S18 illustrative two-gear stand-in at 100 N m, 3,000 rpm, P_loss {r['P_loss_kW']:.3f} kW, A_h 0.5 m², 15 W/K engine conduction, ATF 30/6 mm²/s; "
                     "a low-loss stand-in, not a measured manual box (ERRATA row)"),
          check("AT without a cooler at towing (10 kW, 40 °C, 4 m/s) exceeds 140 °C (SPEC §7(d)) [°C]", tow, None, kind="range", lo=140.0, hi=None,
                note="steady state with the cooler absent")]
    return {"benchmark": "sanity (d)", "application": "plausibility bands (SPEC §7(d))", "inputs": {}, "checks": ck, "status": roll_status(ck)}


def info_case(res):
    ck = []
    for Ta, r in res["cold"].items():
        ck.append(check(f"cold start {Ta:g} °C, 50 N m 2,000 rpm: time to 60 °C [s]" + (" (upper bound)" if r["upper_bound"] else ""), r["t60"], None,
                        status="INFO", note=("not reached in the 3,600 s run; " if r["t60"] is None else "") +
                        f"T_oil at 3,600 s {r['trace']['oil'][-1]:.1f} °C; extra loss energy over the run window {r['E_penalty_kJ']:.1f} kJ; {r['label']} "
                        "(RULINGS round 12 §278(e))"))
    ck.append(check("repeated launches: peak clutch-node T [°C] (30 kJ x 10, 2 s each, every 30 s)", max(res["launch"]["trace"]["clutch"]), None, status="INFO",
                    note="E_event is a labelled input (illustrative); S12's per-event energy through Imports is v1.1 (§278(g))"))
    ck.append(check("towing: UA required to hold 130 °C [W/K]", res["tow"]["req"]["UA_req"], None, status="INFO",
                    note=f"Q_cooler,req {res['tow']['req']['Q_req']:.0f} W; no-cooler steady T_oil {res['tow']['req']['T_oil_nocooler']:.0f} °C"))
    ck.append(check("hot soak: oil rise after shut-down [K]", res["soak"]["rise"], None, status="INFO",
                    note="engine held at 90 °C; the oil starts hotter than the housing, so there is no rise"))
    return {"benchmark": "missions", "application": "mission figures of the illustrative case", "inputs": {}, "checks": ck, "status": roll_status(ck)}


def not_run():
    rows = [("B7/B8/B9", "Argonne D3 HWFET steady oil temperature within 10 K (SPEC §7(a))",
             "the D3 site was blocked for agents; a hand download on the user's machine is queued; no D3 record is held"),
            ("B7/B8/B9", "Argonne D3 cold-start UDDS time to 60 °C within 20 % (SPEC §7(b))", "same: no D3 record held"),
            ("thesis rig", "published warm-up curve reproduced within 20 % with fitted conductances (SPEC §7(c))",
             "no thesis warm-up curve with its mass, area and loss data was located in this run; fitted conductances would also be tuning")]
    return [{"benchmark": b, "application": a, "inputs": {}, "checks": [check(a, None, note=n)], "status": "NOT_RUN"} for b, a, n in rows]


def all_cases(res=None):
    res = res or M.run()
    return [method_case(res), sanity_case(res), info_case(res)] + not_run(), res
