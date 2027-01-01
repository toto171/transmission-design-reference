"""Run the S08 benchmark cases (SPEC v0.1.3 §7/§8; BACKLOG 162/187/188/206) and write them to 04_Benchmarks/benchmarks.json (S08 block)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "_common"))
import s08_final_drive_differential as M  # noqa: E402
from sheetkit import check, roll_status, record_benchmark  # noqa: E402

G3175 = {"z1": 9, "z2": 34, "a": 31.75, "m_mn": 3.988, "beta_m1": 44.932, "beta_m2": 20.975, "delta1": 24.822, "delta2": 63.155,
         "R_m1": 60.387, "R_m2": 81.381, "b1": 31.132, "b2": 26.0}


def g3175():
    t = G3175
    des = M.hypoid_geometry(t["z1"], t["z2"], t["a"], t["beta_m1"], t["delta2"], m_mn=t["m_mn"], b2=t["b2"], b1=t["b1"])
    chk = M.hypoid_geometry(t["z1"], t["z2"], t["a"], t["beta_m1"], t["delta2"], m_mn=t["m_mn"], beta_m2=t["beta_m2"], b2=t["b2"])
    fv = M.force_vector_check(des, 400.0, 20.0)["orientations"][0]
    cs = [check("δ_1 from (β_m1, β_m2, δ_2) by the pitch-plane offset angle [°]", chk["delta1"], t["delta1"], tol=0.001),
          check("R_m1 = m_mn z_1/(2 cos β_m1 sin δ_1) [mm]", chk["R_m1"], t["R_m1"], tol=0.001),
          check("R_m2 [mm]", chk["R_m2"], t["R_m2"], tol=0.001),
          check("offset implied by tangent pitch cones at the printed angles [mm]", chk["a_implied"], t["a"], tol=0.02,
                note="r_1 = |a − r_2 sin φ| √(1 + tan²δ_2/sin²φ) is a small difference of large terms: 1 % in a moves r_1 by 7 %"),
          check("design mode: β_m2 solved from a, m_mn, β_m1, δ_2 [°]", des["beta_m2"], t["beta_m2"], tol=0.02),
          check("design mode: δ_1 [°]", des["delta1"], t["delta1"], tol=0.005),
          check("design mode: R_m1 [mm]", des["R_m1"], t["R_m1"], tol=0.005),
          check("design mode: R_m2 [mm]", des["R_m2"], t["R_m2"], tol=0.005),
          check("3-D force check: trace at β_m1 to the pinion generatrix, T_2/T_1 = z_2/z_1 (frictionless)",
                bool(abs(fv["angle_trace_g1_deg"] - t["beta_m1"]) < 1e-6 and abs(fv["T2_over_T1"] - t["z2"] / t["z1"]) < 1e-9), kind="bool")]
    return {"benchmark": "worked example", "application": "FZG hypoid test set G31.75 geometry (L09-032 Table 4.2.1, KIMoS data): pitch-cone tangency",
            "inputs": {k: {"value": v, "unit": "mm/°", "source": "L09-032 p. 54 Table 4.2.1", "confidence": "High"} for k, v in t.items()},
            "checks": cs, "status": roll_status(cs)}


def lsd_l09034():
    TB_off = 6.34
    L_off = (TB_off - 1) / (TB_off + 1)
    K = L_off * math.tan(math.radians(30))                    # n_f μ r_m / r_ramp of the unit
    on45 = M.lsd_clutch(1000.0, 45.0, 1, K, 1.0, mu=1.0)["TBR"]
    on60 = M.lsd_clutch(1000.0, 60.0, 1, K, 1.0, mu=1.0)["TBR"]
    cs = [check("on-power TB from the off-power TB 6.34 with θ 45°/30° (S08.4 ∝ cot θ)", on45, 2.45, tol=0.01,
                note=f"with the text's 60° on-power ramp the same unit gives TB {on60:.2f}; Fig. 12's caption (45°/30°) is the consistent reading (ERRATA)"),
          check("locking 42 % on power ↔ TB 2.45 (L09-034 eqs. 33, 36)", M.tbr_from_locking(0.42), 2.45, tol=0.01),
          check("locking 73 % off power ↔ TB 6.34", M.tbr_from_locking(0.73), 6.34, tol=0.015, note="0.73 is rounded; 6.34 needs 72.75 %"),
          check("TBR = 1 at T_c = 0; spool when 2T_c ≥ T_case", M.lsd_clutch(1000, 45, 0, 50, 45)["TBR"] == 1.0 and
                math.isinf(M.lsd_clutch(1000, 10, 20, 60, 30)["TBR"]), kind="bool")]
    return {"benchmark": "worked example", "application": "Ramp LSD torque bias (L09-034, motorsport unit of Fig. 12: ramps 45°/30°, 6 faces)",
            "inputs": {"TB_off": {"value": TB_off, "unit": "–", "source": "L09-034 eq. 35", "confidence": "Medium-high"}},
            "checks": cs, "status": roll_status(cs)}


def settings_l07097():
    st = M.settings({"wheel_apex_above_P": 0, "pinion_apex_from_P_foot": 0})
    cs = [check("CAL_S08_backlash default inside the held AAM range 0.076–0.127 mm (L07-097 item 3)", st["backlash"], kind="range",
                lo=0.0762, hi=0.127, note="default 0.10 mm (L07-097 items 3 and 7; RULINGS round 8 §187(f)); the 0.15 mm 'service manuals' default of v0.1.1 was above the held range"),
          check("pinion-bearing preload new 1.7–3.4 N m; carrier +0.56–1.13 N m at the pinion (L07-097 items 10–11)", None, status="INFO",
                note="printed in Settings as the rolling-torque targets for S07")]
    return {"benchmark": "practice check", "application": "Assembly settings vs GM/AAM rules of thumb (L07-097 PIP3720D)",
            "inputs": {"backlash_in": {"value": [0.003, 0.005], "unit": "in", "source": "L07-097 item 3", "confidence": "High"}},
            "checks": cs, "status": roll_status(cs)}


def b1():
    r = M.run()
    cand = M.choose_teeth(3.73)
    cs = [check("ratio 3.73 from the pack's tooth counts", None, note="pack B1 prints the axle ratio only (no tooth counts, ring size, offset or LSD)"),
          check("step-1 choice reproduces the printed 3.73 at its two decimals", round(cand[0]["z2"] / cand[0]["z1"], 2) == 3.73, kind="bool",
                note=f"{cand[0]['z2']}/{cand[0]['z1']} = {cand[0]['i_actual']:.4f} (builder's step-1 choice, not GM's part data)"),
          check("S_H at the spectrum in 1.0–1.6 with the derated allowable", None, note="no ring-gear size, offset or spiral angle in pack B1; S02 axle spectrum not linked"),
          check("drive-side axial force out of mesh (locating bearing)", None, note="production pinion-bearing arrangement not in the pack; the sheet's own rule check is in Forces")]
    return {"benchmark": "B1", "application": "Camaro SS rear axle 3.73 (SPEC §7)", "inputs": {"i_fd": {"value": 3.73, "unit": "–", "source": "B1-S07", "confidence": "High"}},
            "checks": cs, "status": roll_status(cs)}


def not_run():
    return [{"benchmark": "B6", "application": "DQ381/DQ500 transverse final drive and differential (SPEC §7)", "inputs": {},
             "checks": [check("final-drive ratio from tooth counts; differential checks", None,
                              note="pack B6 prints final-drive ratios (4.16/3.12, 4.47/3.30, 4.059) only; helical pair rating belongs to S03/S04")], "status": "NOT_RUN"},
            {"benchmark": "worked example", "application": "Published ISO 10300 / AGMA 2003 example within 2 % on stresses (SPEC §7, §8)", "inputs": {},
             "checks": [check("σ_H, σ_F within 2 %", None, note="no held document prints a bevel/hypoid stress example with its inputs (L09-008/010 are FE/test reports; L09-032's BECAL results are images; ISO 10300 and AGMA 2003 are cited, not held)")],
             "status": "NOT_RUN"},
            {"benchmark": "LSD", "application": "LSD TBR vs a pack's published TBR (SPEC §7)", "inputs": {},
             "checks": [check("TBR within 20 %", None, note="no pack prints a TBR or clutch LSD description (B2: helical LSD, no TBR); no helical relation is held (RULINGS round 9 §198(a)): TBR is a measured or supplier input")],
             "status": "NOT_RUN"}]


def main():
    es = [g3175(), lsd_l09034(), settings_l07097(), b1()] + not_run()
    p = record_benchmark(es, "S08", M.VERSION)
    import importlib.util                          # load S08's own export_workbook by path: another sheet's module of that name
    sp = importlib.util.spec_from_file_location("s08_export_workbook", os.path.join(HERE, "export_workbook.py"))   # may sit in sys.modules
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
            print("  ", c["status"], c["name"][:80], "|", round(o, 4) if isinstance(o, float) else o, "|", c["public"], "|", c["deviation"])
