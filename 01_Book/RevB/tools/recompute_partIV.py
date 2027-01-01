"""Part IV (chapters 11-14) recomputation register.
Runs the evidence-agent scripts in partIV_checks/ (rows IV-11.*, IV-12.*, IV-13.*, IV-14.* that check Revision A)
and adds lane B's own rows for numbers the Revision B text prints that Revision A does not (ids IV-<ch>.8x/9x).
Usage: python3 recompute_partIV.py PartIV_recompute.csv"""
import csv, io, math, os, sys, contextlib, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = []
def rec(i, where, q, printed, val, sheet, note=""):
    ROWS.append((i, where, q, printed, val, sheet, note))

def load(script):
    p = os.path.join(HERE, "partIV_checks", script)
    if not os.path.exists(p):
        return
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(p, run_name="partIV_check")
    src = ns.get("rows") or ns.get("ROWS") or []
    for r in src:
        if isinstance(r, dict):
            ROWS.append((r.get("id"), r.get("sec", ""), r.get("qty", "") + (f" [{r['unit']}]" if r.get("unit") else ""),
                         "" if r.get("reva") is None else r.get("reva"), "" if r.get("rec") is None else r.get("rec"),
                         r.get("owner", ""), r.get("inputs", "")))
            continue
        r = list(r)
        if len(r) == 8:   # id, sec, qty, revA, rec, dev, owner, inputs
            i, sec, q, ra, v, dev, owner, inp = r
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, inp))
        elif len(r) == 9:   # id, sec, qty, revA, rec, dev, owner, inputs, note
            i, sec, q, ra, v, dev, owner, inp, note = r
            ROWS.append((i, sec, q, "" if ra is None else ra, "" if v is None else v, owner, (inp + ("; " + note if note else ""))))
        elif len(r) == 7:
            ROWS.append(tuple(r))
        else:
            ROWS.append(tuple(r[:7]))

for s in ("ch11_recompute.py", "ch12_recompute.py", "ch13_recompute.py", "ch14_recompute.py",
          "ch12_bookrows.py", "ch13_bookrows.py", "ch14_bookrows.py"):
    load(s)

# ---------------- chapter 11, lane B rows ----------------
RPM = math.pi / 30
def D_req(lam, rho, K):           # S13.3
    return (1 / (lam * rho * RPM**2 * K**2))**0.2
rec("IV-11.80", "11.6", "S13.3 D_req, lambda 3.1e-3, rho 860, K 146 [m]", 0.2762, D_req(3.1e-3, 860, 2600 / math.sqrt(317)), "S13", "round trip of L01-054 p.8 eq.14")
rec("IV-11.81", "11.6", "S13.3 D_req for K 185.1 at lambda 3.1e-3, rho 860 [m]", "", D_req(3.1e-3, 860, 185.1), "S13", "UB80E K with the A4 coefficient")
rec("IV-11.82", "11.6", "K change for +10 % diameter (factor)", "", 1.1**-2.5, "S13", "S13.1")
rec("IV-11.82b", "11.6", "capacity change for +10 % diameter (factor), D^5", "", 1.1**5, "S13", "S13.1; IV-11.16 is the same less one")
for K in (146.0, 185.1):
    T = (700 / K)**2
    rec(f"IV-11.83-{K:.0f}", "11.6", f"idle load at 700 rpm, K {K} [N m]", "", T, "S13", "S13 step 7; 700 rpm is S11's placement example idle")
    rec(f"IV-11.84-{K:.0f}", "11.6", f"idle power at 700 rpm, K {K} [kW]", "", T * 700 * RPM / 1000, "S13", "")
lam_cal = 3e-5
rec("IV-11.85", "11.6 conflict", "K from CAL_S13_lambda_stall 3e-5 at D 0.25, rho 860 [rpm/sqrt(N m)]", "", 1 / math.sqrt(lam_cal * 860 * RPM**2 * 0.25**5), "S13", "same as IV-11.63 rows at rho 830")
rec("IV-11.86", "11.6 conflict", "D_req from CAL_S13_lambda_stall 3e-5, K 185.1, rho 860 [m]", "", D_req(3e-5, 860, 185.1), "S13", "")
P = 203.3 * 2639 * RPM
C_oil = 7.47 * 2000; C_al = 10 * 900; C_st = 20 * 480
Ctot = C_oil + C_al + C_st
rec("IV-11.87", "11.9", "C_th oil 7.47 kg + Al 10 kg + steel 20 kg (S19 lower bounds) [kJ/K]", "", Ctot / 1000, "S19", "S19 section 3: Al 900, steel 480, oil 2000 J/kgK")
rec("IV-11.88", "11.9", "heating rate all nodes [K/s]", "", P / Ctot, "S19", "")
rec("IV-11.89", "11.9", "time 90 -> 150 C all nodes [s]", "", 60 / (P / Ctot), "S19", "150 C = CAL_S19_T_oil_max peak")
rec("IV-11.90", "11.9", "heating rate oil node alone [K/s]", "", P / C_oil, "S19", "S19.1 limit G_int -> 0")
rec("IV-11.91", "11.9", "time 90 -> 150 C oil alone [s]", "", 60 / (P / C_oil), "S19", "")
rec("IV-11.92", "11.9", "upper bound of cooler rejection UA 300 W/K x 30 K [kW]", "", 300 * 30 / 1000, "S19", "S19.3 <= UA dT; UA 50-300 W/K, coolant 90-105 C, oil 130 C")
rec("IV-11.93", "11.9", "stall loss / cooler bound", "", P / 9000, "S19", "")
rec("IV-11.94", "11.9", "temperature rise across converter at 5 L/min [K]", "", P / (5 / 60000 * 830 * 2000), "S19", "S15 converter through-flow 5-10 L/min")

# ---------------- round 5 (2026-11-02), lane D's Part IV review applied (BACKLOG 86) ----------------
rec("IV-11.95", "11.6 note", "torus diameter where rho D^5 = 1 at rho 830 (K_T equals lambda in number) [mm]", "261", 1000 * (1 / 830)**0.2, "rc", "S13 v0.3 names CAL_S13_KT_stall K_T = T_p/w^2 = lambda rho D^5")
rec("IV-11.96", "11.6 note", "K_T = lambda rho D^5 for the A4 converter, lambda 3.1e-3, rho 860, D 0.2762 [1e-3 N m s2]", "4.3", 3.1e-3 * 860 * 0.2762**5 * 1e3, "rc", "L01-054 p.8 eq.14")
rec("IV-11.97", "11.6 note", "K_T = C D^5 for L01-003, C 4.43, D 0.400 [N m s2]", "0.045", 4.43 * 0.400**5, "rc", "L01-003 Table 8, p.11; mark range 3-5e-3")
rec("IV-11.98", "11.6 conflict", "A4: printed lambda 3.1e-3 read as K_T, divided by rho D^5 (860, 0.2762) [1e-3]", "2.2", 3.1e-3 / (860 * 0.2762**5) * 1e3, "rc", "S13 v0.3.2 derivation applied to a lambda")
rec("IV-11.99", "11.6 conflict", "K_stall from K_T = 3.1e-3 [rpm/sqrt(N m)] (measured 146)", "171", 1 / math.sqrt(3.1e-3 * (math.pi / 30)**2), "rc", "L01-054: 2600/sqrt(317) = 146")
rec("IV-11.100", "11.6 note", "K_stall = 9.549/sqrt(K_T) at K_T 4.3e-3 (band top) [rpm/sqrt(N m)]", "146", 9.549 / math.sqrt(4.3e-3), "S13", "ruling 140")
rec("IV-11.101", "11.6 note", "K_stall at K_T 3.3e-3 (band bottom)", "166", 9.549 / math.sqrt(3.3e-3), "S13", "ruling 140")
rec("IV-11.102", "11.6 note", "K_stall at K_T 4.0e-3 (default)", "151", 9.549 / math.sqrt(4.0e-3), "S13", "ruling 140")
Vc, dp, b_oil, x0 = 42e-6, 8.0, 16760.0, 0.03          # 42 cm3 chamber, 8 bar step from 1 to 9 bar abs, S15 v0.3
rec("IV-14.120", "14.2 WE", "delivered flow 15 cm3 x 6000 rpm x 0.95 [L/min]", "85.5", 15 * 6000 * 0.95 / 1000, "S15", "S15.2")
rec("IV-14.124", "14.2 WE", "hydraulic power 20 bar x 85.5 L/min [kW]", "2.85", 20 * 85.5 / 600, "S15", "S15.2")
rec("IV-14.125", "14.2 WE", "shaft power, S15.2 v0.3.4: p Q/(600 eta_vol eta_mech), 0.95 x 0.85 [kW]", "3.53", 20 * 85.5 / (600 * 0.95 * 0.85), "S15", "S15.2; BACKLOG 233")
rec("IV-14.128", "14.2 WE", "part-load shaft power, 10 bar, 28.5 L/min, 0.95 x 0.85 [kW]", "0.59", 10 * 28.5 / (600 * 0.95 * 0.85), "S15", "S15.2; BACKLOG 233")
rec("IV-14.129", "14.2 WE", "geometric 90 L/min x 20 bar over eta_mech 0.85 [kW]", "3.53", 20 * 90 / 600 / 0.85, "rc", "equals row IV-14.125")
rec("IV-14.126", "14.7 note", "air-free oil compression, 42 cm3 by 8 bar at beta_oil 16760 bar [cm3]", "0.020", Vc * dp / b_oil * 1e6, "S15", "CAL_S15_beta_eff (v0.3)")
dV_iso = Vc * x0 * (1 - 1 / 9.0) + Vc * dp / b_oil
rec("IV-14.121", "14.7 note", "3 % air (at 1 bar) compressed isothermally 1 -> 9 bar abs, plus oil [cm3]", "1.1", dV_iso * 1e6, "rc", "ideal gas, local air fraction x0 p0/p")
rec("IV-14.127", "14.7 note", "3 % air compressed polytropically n 1.4, 1 -> 9 bar abs, plus oil [cm3]", "1.0", (Vc * x0 * (1 - (1 / 9.0)**(1 / 1.4)) + Vc * dp / b_oil) * 1e6, "rc", "lane D 1.02")
rec("IV-14.122", "14.7 note", "same as share of the 42 cm3 stroke volume [%]", "2.7", 100 * dV_iso / Vc, "rc", "")
dV_sheet = Vc * (dp / b_oil + x0 * math.log(9.0))
rec("IV-14.123", "14.7 note", "integral of S15 v0.3 form with x_air held at its 1 bar value, n 1 [cm3]", "2.8", dV_sheet * 1e6, "rc", "overstates by holding x_air; spec item")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "PartIV_recompute.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "where", "quantity", "printed", "recomputed", "rel_dev", "sheet", "note"])
        for i, wh, q, pr, v, sh, note in ROWS:
            try: dev = f"{(float(v) - float(pr)) / float(pr):+.4f}" if pr not in ("", None) and float(pr) != 0 else ""
            except (TypeError, ValueError): dev = ""
            w.writerow([i, wh, q, pr, f"{v:.6g}" if isinstance(v, float) else v, dev, sh, note])
    ids = [r[0] for r in ROWS]; dup = {x for x in ids if ids.count(x) > 1}
    print(len(ROWS), "rows;", "duplicate ids:", sorted(dup) if dup else "none")
    for r in ROWS:
        if r[0].startswith(("IV-11.8", "IV-11.9")): print(r[0], r[2], f"{r[4]:.5g}" if isinstance(r[4], float) else r[4])
