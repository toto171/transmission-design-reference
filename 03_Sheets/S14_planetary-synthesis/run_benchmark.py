"""Run the S14 benchmark cases (SPEC v0.4.1 §7, ruling §100) and record them through sheetkit (results/S14.json, then the merge)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s14_planetary as M  # noqa: E402
import benchmark_cases as B  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402


def e_6hp26():
    A = B.lepelletier_6hp26(rounded=True)
    c, o = [], {}
    for g, ap in B.GEARS_6HP.items():
        k = M.kinematics(A, ap)
        pf = M.power_flow(A, ap, 400.0, 4500.0, 0.97, 0.99)
        st = pf["torques_lossless"]
        sp = [k["omega"][n] * 4500 for n in B.NODE_COLS]
        tq = [st["members"][s]["T_" + m] for s, m in B.TABLE_COLS]
        dsp = max(abs(a - b) for a, b in zip(sp, B.L01037_TABLE5[g]))
        dtq = max(abs(a - b) for a, b in zip(tq, B.L01037_TABLE6[g]))
        o[g] = {"applied": ap, "ratio": k["ratio"], "eta": pf["eta"], "eta_rp": pf["eta_rolling_power"], "w": pf["w"],
                "max_speed_dev_rpm": dsp, "max_torque_dev_Nm": dtq}
        c.append(check(f"gear {g} ({ap}) ratio vs Table 4 within 0.0005 (printed to 3 decimals)", abs(k["ratio"] - B.L01037_TABLE4[g]) <= 0.0005 + 1e-12,
                       kind="bool", note=f"{k['ratio']:.5f} vs {B.L01037_TABLE4[g]}"))
        c.append(check(f"gear {g} speeds vs Table 5 within 1 rpm (printed to 1 rpm)", dsp <= 1.0, kind="bool", note=f"max deviation {dsp:.2f} rpm"))
        c.append(check(f"gear {g} member torques vs Table 6 within 0.1 N m", dtq <= 0.1, kind="bool", note=f"max deviation {dtq:.3f} N m"))
        c.append(check(f"gear {g} efficiency (standing-ratio, eta_w 0.97, eta_n 0.99) vs Table 7 within 0.0001",
                       abs(pf["eta"] - B.L01037_TABLE7[g]) <= 1e-4, kind="bool", note=f"{pf['eta']:.5f} vs {B.L01037_TABLE7[g]}"))
        c.append(check(f"gear {g} rolling-power cross-check within 0.002", pf["agree"], kind="bool",
                       note=f"{pf['eta_rolling_power']:.5f} vs {pf['eta']:.5f}"))
    ex = B.lepelletier_6hp26(rounded=False)
    for g, ap in B.GEARS_6HP.items():
        r = M.kinematics(ex, ap)["ratio"]
        c.append(check(f"gear {g} ratio from the exact tooth counts vs Table 4 within 0.5 %", r, B.L01037_TABLE4[g], tol=0.005,
                       note="Table 4 is computed with alpha rounded to 2 decimals (1.92, 2.24, 2.74); exact counts give 71/37, 85/38, 85/31"))
    return {"benchmark": "worked example", "application": "ZF 6HP26 (Lepelletier) L01-037 Tables 4-7: kinematics, statics, efficiency",
            "inputs": {"source": "L01-037 pp. 10-15", "tooth_counts": "37/71/17; 38/85/23; 31/85/23 long/28 short", "T_in": 400, "n_in": 4500,
                       "alpha_used_by_paper": [1.92, 2.24, 2.74], "eta_w": 0.97, "eta_n": 0.99},
            "outputs": o, "checks": c, "status": roll_status(c),
            "notes": ("Engagement inferred from Table 3's formulas (Table 2's dots are lost in the text layer); efficiency by the "
                      "standing-ratio method (ruling §100) with the paper's mesh efficiencies, which is the paper's 'transmission "
                      "ratio method' (eqs. 9-12); a double-star set has eta_0 = eta_w^2 eta_n.")}


def e_lepelletier():
    en = M.enumerate_gears(B.lepelletier_6hp26(), 2)
    ok = [e["applied"] for e in en if e["status"] == "ok"]
    c = [check("10 element pairs -> 7 admissible", len(en) == 10 and len(ok) == 7, kind="bool",
               note="inadmissible: " + ", ".join(f"{e['applied']} ({e['status']})" for e in en if e["status"] != "ok")),
         check("the 7 admissible pairs are the published gears (1-6, R)", sorted(ok) == sorted(B.GEARS_6HP.values()), kind="bool")]
    return {"benchmark": "acceptance", "application": "Lepelletier 6-speed enumeration (SPEC §7/§8)", "inputs": {}, "outputs": {"enumeration": en},
            "checks": c, "status": roll_status(c)}


def e_8hp():
    v = B.b3()
    pat = v["ratios_patent_example"]["value"]
    A = B.zf8hp()
    c, o = [], {}
    targets = {str(k + 1): r for k, r in enumerate(pat)}
    targets["R"] = -v["reverse_ratio_patent_example"]["value"]
    for g, ap in B.GEARS_8HP.items():
        r = M.kinematics(A, ap)["ratio"]
        o[g] = r
        c.append(check(f"gear {g} ({ap}) from the patent's stationary ratios vs the patent example within 0.0005 (printed to 3 decimals)",
                       abs(r - targets[g]) <= 0.0005 + 1e-12, kind="bool", note=f"{r:.5f} vs {targets[g]}"))
    en = M.enumerate_gears(A, 3)
    okk = [e for e in en if e["status"] == "ok"]
    fwd = [e for e in okk if e["ratio"] > 0]
    c.append(check("5 elements choose 3 = 10 -> 8 forward + 1 reverse + 1 invalid", len(en) == 10 and len(fwd) == 8 and len(okk) == 9, kind="bool",
                   note="invalid: " + ", ".join(f"{e['applied']} ({e['status']})" for e in en if e["status"] != "ok")))
    m = M.match_engagement(A, en, targets)
    c.append(check("published engagement table (pack B3, Fig. 2) emerges from the enumeration",
                   all(m[g]["applied"] == B.GEARS_8HP[g] for g in targets), kind="bool"))
    seq = [B.GEARS_8HP[str(k)] for k in range(1, 9)]
    c.append(check("forward gears form a single-transition sequence", M.shift_pattern_check(seq)["single_transition"], kind="bool"))
    fev = v["ratios_8HP70_icct"]["value"]
    tp = {str(k + 1): r for k, r in enumerate(fev)}
    tp["R"] = -v["reverse_ratio_8HP70_icct"]["value"]
    syn = M.synthesise(B.zf8hp(), B.GEARS_8HP, tp, window=0.03, keep=6, top=3)
    best = syn["best"][0]
    c.append(check("synthesis finds tooth counts reproducing the 8HP70 ratios and reverse within 0.5 %", best["max_abs_error"] <= 0.005, kind="bool",
                   note=(f"max error {best['max_abs_error'] * 100:.3f} %; sets " +
                         "; ".join(f"{k} {s['z_s']}/{s['z_p']}/{s['z_r']} n_p {s['n_p']}" for k, s in best["sets"].items()) +
                         f"; fitted i_0 {', '.join(f'{k} {x:.4f}' for k, x in syn['fit_i0'].items())} (production counts not public)")))
    o["synthesis_best"] = best
    return {"benchmark": "B3", "application": "ZF 8HP: US 7,789,792 topology, example stationary ratios, enumeration, synthesis to the 8HP70 ratios",
            "inputs": {"topology": "US 7,789,792 description of Fig. 1 (B3-S05)", "stationary_ratios": B.US7789792_I0,
                       "patent_example_ratios": {"value": pat, "source": "B3-S05"}, "production_ratios": {"value": fev, "source": "B3-S01"}},
            "outputs": o, "checks": c, "status": roll_status(c),
            "notes": "Topology read from the patent text (not yet in pack B3: BACKLOG). Production tooth counts not public; the synthesis shows a set exists."}


def e_lenco():
    rows = B.b12()["planetary_set_options_CS2"]["value"]
    c, o = [], []
    for r in rows:
        i = (M.lenco_section_ratio(r["sun"], r["ring"]) if r["layout"].startswith("single")
             else M.lenco_section_ratio(r["sun"], r["ring"], r["planets"][1], r["planets"][0]))
        o.append({"stated": r["stated"], "teeth": [r["sun"], r["planets"], r["ring"]], "i": i})
        c.append(check(f"CS2 {r['stated']} {r['variant'] or r['layout'][:8]} ({r['sun']}/{r['planets']}/{r['ring']}) within 0.006",
                       abs(i - r["stated"]) <= 0.006 + 1e-12, kind="bool", note=f"i = {i:.4f}"))
    return {"benchmark": "B12", "application": "Lenco CS2 section ratios from the published tooth counts (23 options)",
            "inputs": {"source": "B12-S03"}, "outputs": {"rows": o}, "checks": c, "status": roll_status(c)}


def e_ths():
    v = B.b8()
    t = v["power_split_planetary_teeth"]["value"]
    st = M.PSet("PS", "MG1", "RING", "ENG", "single", t["sun"], t["ring"], t["pinion"], n_p=t["n_planets"])
    cond = M.conditions(st)
    ps = M.power_split(st, 2000.0, 1500.0, 100.0)
    pr = M.power_split(st, 2000.0, 3500.0, 100.0)
    m = v["mg2_reduction_planetary_teeth"]["value"]
    st2 = M.PSet("MG2", "S", "R", "C", "single", m["sun"], m["ring"], m["pinion"], n_p=m["n_planets"])
    cam = M.closure_profile_shift(23, 18, 57)
    c = [check("ORNL power-split counts 30/23/78 close with profile shift: sun-planet x_sum ~ +1.13 (ruling round 6 §153(d))",
               cond["coaxial_diff_teeth"] == 2 and abs(cond["x_sum_sun_planet"] - 1.13) <= 0.05, kind="bool",
               note=f"z_r - z_s - 2 z_p = 2; x_sum {cond['x_sum_sun_planet']:.3f} at alpha_n 20 deg (spur); accepted, not corrected"),
         check("Camry MG2 reduction 23/18/57 (pack note) closes with profile shift (INFO)", cam, status="INFO",
               note=f"z_r - z_s - 2 z_p = -2; sun-planet x_sum {cam:.3f} with the ring pair unshifted (ruling §153(d))"),
         check("power split above the mechanical point recirculates (P_el < 0 flag, ruling round 6 §153(c))",
               pr["recirculation"] and not ps["recirculation"], kind="bool",
               note=(f"two points: ring/engine 0.75, P_el {ps['P_el_kW']:.2f} kW (generating, no flag); ring/engine 1.75, P_el {pr['P_el_kW']:.2f} kW "
                     f"(motoring, flag); mechanical point {ps['mechanical_point_ring_over_engine']:.4f} between them")),
         check("ring torque share rho/(1 + rho)", ps["ring_torque_share"], v["power_split_torque_share_ring"]["value"], tol=0.001),
         check("MG2 reduction (carrier held) 58/22", -st2.i0(), v["mg2_reduction_ratio"]["value"], tol=0.001)]
    return {"benchmark": "B8", "application": "Toyota THS (2010 Prius) power-split and MG2 reduction sets",
            "inputs": {"source": "B8-S01"}, "outputs": {"power_split_example": ps, "conditions": cond}, "checks": c, "status": roll_status(c)}


def e_mesh_loads():
    """S14.4 by set kind (§216(b)): the hand values of ERRATA 2026-11-07 for the CS2 stepped set; double-star by the closed form 2 F sin(A/2)."""
    h = B.CS2_HAND
    arch, gears = B.lenco_cs2_section()
    row = M.mesh_loads(arch, gears["1"], h["T_r"], 1000.0)[0]
    b = row["planets"][0]
    i_hi = M.lenco_section_ratio(h["z_s"], h["z_r"], h["z_a"], h["z_b"])
    i_swap = M.lenco_section_ratio(h["z_s"], h["z_r"], h["z_b"], h["z_a"])
    d = M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0, alpha_wt_sp=0.0, alpha_wt_pp=0.0, alpha_wt_pr=0.0)
    dh = B.P3_HAND
    full = {sg: M.planet_bearing_loads(M.PSet("P3", "S", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, n_p=3, m_n=2.0), sg * 100.0, 0.0) for sg in (1, -1)}
    a1, a12, a2 = 29.5, 25.5, 31.0
    A1 = math.acos((a1 ** 2 + a12 ** 2 - a2 ** 2) / (2 * a1 * a12))
    A2 = math.acos((a2 ** 2 + a12 ** 2 - a1 ** 2) / (2 * a2 * a12))
    F = 2000 * 100.0 / (3 * 62.0)
    pl = M.planet_bearing_loads(d, 100.0, 0.0)
    c = [check("CS2 22/[21, 36]/79 sun mesh F_t,sp vs ERRATA 2026-11-07", row["F_t_sp"], h["F_sp"], tol=0.0005, note="1,000 Nm on the ring, n_p 3, module 2; printed to 1 N"),
         check("CS2 ring mesh F_pr = F_sp z_a/z_b vs ERRATA", row["F_t_pr"], h["F_pr"], tol=0.0005, note=f"z_a/z_b = 36/21 = {36 / 21:.3f}"),
         check("CS2 tangential sum vs ERRATA", b["F_mesh_tangential"], h["F_tan"], tol=0.0005, note="parallel forces; the ERRATA bearing load is this tangential-only reading"),
         check("CS2 planet bearing load with F_r = F_t tan 20 deg (Fable-2 §236(a))", b["F_bearing"], h["F_b"], tol=0.0002,
               note="hand hypot(6,681, (4,219 - 2,461) tan 20 deg) = 6,711.6 N; alpha_n 20 deg spur, standard centres; no centrifugal load"),
         check("bracket order: stated 1.16 with z_a = 36 on the sun within 0.006 (BACKLOG 225(b))", abs(i_hi - 1.16) <= 0.006, kind="bool", note=f"i = {i_hi:.4f}; the other order gives {i_swap:.4f}"),
         check("double-star 31/[28, 23]/85: p1 mesh sum vs 2 F sin(A_1/2)", pl[0]["F_mesh_sum"], 2 * F * math.sin(A1 / 2), tol=1e-9, note="A_1 at planet 1 by the law of cosines, 100 Nm, module 2"),
         check("double-star: p2 mesh sum vs 2 F cos(A_2/2)", pl[1]["F_mesh_sum"], 2 * F * math.cos(A2 / 2), tol=1e-9, note="A_2 at planet 2"),
         *[check(f"6HP26 P3 full vector sum, T_s {'+' if sg > 0 else '-'}100 Nm, {pn} bearing load (Fable-2 §236(a))", full[sg][j]["F_bearing"],
                 dh["full"]["+" if sg > 0 else "-"][pn], tol=0.0002,
                 note=f"alpha_wt 20 deg on all meshes, pp_side +1; hand along the lines of action; tangential-only {dh['tangential_only'][pn]:,.1f} N")
           for sg in (1, -1) for j, pn in enumerate(("p1", "p2"))],
         check("double-star loads not provisional once the full vector sum is in (BACKLOG 252 flag)", not any(p["provisional"] for p in full[1]), kind="bool",
               note="key 'provisional' per planet-load row, 'planet_loads_provisional' per mesh-load row")]
    return {"benchmark": "worked example", "application": "S14.4 mesh and planet-bearing loads by set kind (hand values)", "inputs": {"source": "ERRATA 2026-11-07, review 2026-11-07_batch8b.md D-S14-3; B12-S03"},
            "outputs": {"CS2": {k: row[k] for k in ("F_t_sp", "F_t_pr", "F_r_planet")}, "double_star_tangential_only": pl, "double_star_full": {"+": full[1], "-": full[-1]}}, "checks": c, "status": roll_status(c)}


def e_hybrid():
    """Steps 4, 9, 10: L04-050 Table 3 modes from the enumeration; series-parallel DHT ratios and speeds as L10-071 p. 17 prints them."""
    mm = {tuple(e["elements"]): e for e in M.enumerate_gears(B.mm_dht_two_pgs())}
    a = B.accord()
    mot = M.solve_speeds(a, ("K",), {"AXLE": 1.0})["speeds_rpm"]
    i_m, i_e, i_g = mot["MOT"], mot["ENG"], abs(mot["GEN"] / mot["ENG"])
    ax60 = 13.0 * 60.0
    mc = M.mode_change_check(a, (), ("K",), {"AXLE": ax60, "ENG": 2000.0}, T_in=200.0)
    t = M.enumerate_gears(B.ths())
    c = [check("L04-050 Table 3 rows from the enumeration: eCVT 1st B, parallel B+C, eCVT 2nd C, electric 1st OWC+B", all(mm[tuple(sorted(e))]["mode"] == m for m, e in B.MM_DHT_TABLE3), kind="bool",
               note="basic ratios illustrative; the labels do not depend on them"),
         check("L04-050 Table 3 electric 2nd: element state B also drives with the engine off", mm[("B",)]["electric_possible"], kind="bool", note="same element state as eCVT 1st"),
         check("THS: OWC gives electric, no element gives eCVT, both kept and flagged", [e["mode"] for e in t] == ["eCVT", "electric"] and all(e["flagged"] for e in t), kind="bool", note="status 'neutral' and 'locks input' no longer drop them"),
         check("series-parallel DHT: motor to axle vs L10-071 p. 17", i_m, 8.38, tol=0.001, note="(49/20)(65/19)"),
         check("series-parallel DHT: engine to axle, clutch closed vs L10-071 p. 17", i_e, 2.75, tol=0.002, note="printed 'about 2.75'; (49/61)(65/19) = 2.748"),
         check("series-parallel DHT: generator speed-up vs L10-071 p. 17", i_g, 1.94, tol=0.001, note="66/34"),
         check("step 10: engine swing at 60 mph, 2,000 rpm before, clutch closing", mc["swing"]["ENG"]["swing_rpm"], status="INFO", note=f"generator swing {mc['swing']['GEN']['swing_rpm']:.0f} rpm, motor {mc['swing']['MOT']['swing_rpm']:.0f} rpm; dw_0 {mc['to_S12']['K']['dw_0_rad_s']:.1f} rad/s and T_c to S12.8; 2,000 rpm is illustrative")]
    return {"benchmark": "worked example", "application": "Steps 4, 9, 10: DHT modes and mode-change swing (L04-050 Table 3, L10-071 p. 17)", "inputs": {"source": "L04-050 Fig. 6, Table 3; L10-071 p. 17; B8-S01"},
            "outputs": {"mode_change": mc["swing"], "to_S12": mc["to_S12"]}, "checks": c, "status": roll_status(c)}


def e_long_pinion():
    """Fable-3 §266 test: the 6HP26 / Lepelletier long pinion as one body. Operating point from review 2026-11-07_batch10a.md D-S14-8
    (the ruling gives none, BACKLOG 273(a)): the workbook case, 400 N m at 4,500 rpm, module 2 mm, planet 0.25 kg, n_p 3, gear 2."""
    a, g, T, n, _ = B.workbook_case()
    r = {k: {x["set"]: x for x in M.mesh_loads(a, g[k], T, n)} for k in ("2", "3")}
    body = {k: r[k]["P2"]["planets"][0] for k in r}
    a_m, g_m, _, _, _ = B.workbook_case()
    for st in a_m.sets:
        st.pp_side = -1
    body_m = {k: {x["set"]: x for x in M.mesh_loads(a_m, g_m[k], T, n)}["P2"]["planets"][0] for k in ("2", "3")}
    ring = {k: [m for m in r[k]["P2"]["meshes"] if m["mesh"] == "planet-ring"][0]["F_t"] for k in r}
    c = [check("6HP26 long pinion bearing load, gear 2, vs Fable-4 §277 value 7,124 N (supersedes Fable-3 §266 5,130 N)", body["2"]["F_bearing"], 7124.0, tol=0.001,
               note="one body, three physical contacts each counted once: ring contact 3,675 N with one separating force 1,338 N (SPEC v0.5.2 §8); "
                    "re-derived 7,124.2 N from L01-037 Tables 5-6 (review 2026-11-08_batch12a.md)"),
         check("pp_side caveat: gear 2 long pinion at pp_side -1 (BACKLOG 308, not a change)", body_m["2"]["F_bearing"], status="INFO",
               note="pp_side +1 is the default and the ruled test value; -1 gives a different load (7,577 N expected, +6.4 %) because L01-037/L01-035 do not give the side"),
         check("6HP26 long pinion-ring contact F_t, gear 2, vs review D-S14-8 (one contact)", ring["2"], 3675.0, tol=0.001),
         check("6HP26 long pinion-ring contact F_t, gear 3, vs review D-S14-8 (one contact)", ring["3"], 2391.0, tol=0.001),
         check("one row per physical planet (no partial long-pinion rows)", all([p["planet"] for p in r[k]["P3"]["planets"]] == ["p1"] for k in r), kind="bool")]
    return {"benchmark": "worked example", "application": "S14.4 per physical planet: 6HP26 / Lepelletier long pinion (Fable-3 §266)",
            "inputs": {"source": "RULINGS_2026-11-07_fable-3.md §266; review 2026-11-07_batch10a.md D-S14-8; L01-037 6HP26", "T_in": T, "n_in": n,
                       "gear": "2 (and 3)", "module_mm": 2.0, "planet_kg": 0.25, "n_p": 3},
            "outputs": {k: {"F_bearing": body[k]["F_bearing"], "ring_mesh_F_t": ring[k]} for k in r}, "checks": c, "status": roll_status(c)}


def e_10r80():
    c = [check("10R80 ratios from its 4-set, 6-element layout", None, note="NOT_RUN: pack B4 holds the ratios and element counts but no layout or tooth counts (BACKLOG)")]
    return {"benchmark": "B4", "application": "Ford 10R80 / GM 10L80 (SPEC §7)", "inputs": {}, "outputs": {}, "checks": c, "status": roll_status(c)}


def main():
    es = [e_6hp26(), e_lepelletier(), e_8hp(), e_lenco(), e_ths(), e_mesh_loads(), e_long_pinion(), e_hybrid(), e_10r80()]
    return es, record_benchmark(es, "S14", M.VERSION)


if __name__ == "__main__":
    es, p = main()
    for e in es:
        n = {}
        for x in e["checks"]:
            n[x["status"]] = n.get(x["status"], 0) + 1
        print(e["benchmark"], "|", e["application"][:70], "|", e["status"], n)
        for x in e["checks"]:
            if x["status"] != "PASS":
                print("   ", x["status"], x["name"][:90], x["note"][:120])
