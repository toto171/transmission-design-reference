"""S12 benchmark and demonstration cases (SPEC v0.5.1 §7/§8; RULINGS round 5 §98, §112, §113; round 7 §157; round 8 §183; Fable §193, §203).

(a) AWD coupling guide §9 worked example (project document 'awd-torque-couplings-study-guide', B11 context): 20 faces on
    75/55 mm plates, uniform-wear r_m 65 mm, worst/nominal/best mu 0.09/0.11/0.15, design torque 1,600 Nm; printed outputs
    below; thermal mass 1,720 J/K; plate gap 0.10 mm, oil 0.025/1.0 Pa s.
(b) B5 7DT45 (991.1 PDK): 450 Nm rating (B5-S10), clutch outer diameters 201.9/152.9 mm (B5-S01/S02); inner friction radius,
    piston area and plate count not public -> plausibility with stand-ins (r_i/r_o 0.75, A_p = facing area), logged.
(c) L02-052 (Takagi et al. 2012, Tribology Online 7(4)): single smooth paper disc, r 47.5/59.5 mm, ATF 870 kg/m3,
    41.5 mm2/s at 30 degC, 200 mL/min, 0.20 mm. Digitised by lane D (00_Charter/reviews/2026-11-03_L02-052-digitised.md): peak
    0.249 Nm (Fig. 5, h 0.20 mm, the 1,400 rpm point; Fig. 3 normalised 0.248 Nm at 1,200 rpm), so the peak speed is 1,200-1,400 rpm.
(d) B3 8HP: no plate data in the pack -> NOT_RUN.
L02-024 (Barr 2014) Table 5.7: simulated 02E friction sets (Coulomb mu_C, static mu_s): the thesis states the slope is positive
    for the ideal set and case 1 and negative for cases 2-5 -> S12.6 end-point test classification.
L02-057 p. 92: parked (open) clutch held at ~1.5 bar; L02-024 Appendix C pp. 208-209 (page images, review 2026-11-07_batch8b.md D-S12-7):
    K1 F_initial 2,700 N on A_N,1 4.5e-3 m2 (6.0 bar), K2 1,330 N on A_N,2 6e-3 m2 (2.2 bar), N_p 8, 10.
Stand-in element K1: friction radii 96.5/81.5 mm and 8 faces (N_p,1 read as faces), Appendix C spring and piston area; chamber
    annulus from A_p with r_o,p = r_o (a full chamber's F_cf depends on A_p alone, so r_o,p does not matter); 350 Nm requirement (CHANGES.md).
L10-017 (Robinette 2026): Taycan 1-2 upshift, Table 1 p. 26, 96 % SOC; rear motor 370 kW, 610 Nm (Fig. 2 p. 4); teeth 82/29, 103/49 (Fig. 3
    p. 5); C1 12 faces, 104.8/97.2 mm (p. 8). T_c and the slip are the book's reading (ch23): C1 holds the motor's torque at the shift speed through
    82/29, and the slip is the carrier's speed minus the ring's, omega_m/((82/29)(103/49)).
"""
import json
import math
import os

GUIDE = {"z": 20, "r_o": 75.0, "r_i": 55.0, "mu": {"worst": 0.09, "nominal": 0.11, "best": 0.15}, "T_design": 1600.0,
         "mc_JK": 1720.0, "gap_mm": 0.10, "eta_oil": {"warm": 0.025, "cold": 1.0},
         "printed": {"F_a": 13675.0, "p_mean": 1.67, "p_peak": 1.98, "F_16f_65_45": 20200.0, "p_16f": 2.92, "F_12f": 22800.0,
                     "p_12f": 2.79, "T_mu011": 1956.0, "T_mu015": 2667.0, "P_abuse_kW": 16.9, "dT_per_s": 9.8, "dT_5s": 49.0,
                     "dT_5s_full": 163.0, "drag_warm_subaru": 0.10, "drag_cold_subaru": 3.9, "drag_cold_turn": 14.4},
         "cases": {"abuse": {"T": 800.0, "dw": 21.1}, "abuse_full": {"P_W": 55.9e3}, "subaru": {"dw": 0.55}, "turn": {"dw": 2.03}}}

B5 = {"T_rating": 450.0, "D_outer": {"clutch_1": 201.9, "clutch_2": 152.9}, "role": {"clutch_1": "slipping", "clutch_2": "static"},
      "ri_ro_standin": 0.75, "faces_band": (6, 8)}   # role: clutch 1 = odd gears + reverse (launch, B5 pack note), clutch 2 = even gears

L02052 = {"r_o": 59.5, "r_i": 47.5, "rho": 870.0, "nu": 41.5e-6, "Q_Lmin": 0.2, "h": 0.20, "T_peak_meas": 0.249,
          "n_peak_rpm": (1200.0, 1400.0), "aphale": {"r_o": 81.3, "r_i": 72.0, "h": 0.10, "Q_Lmin": 0.1, "n": 1000.0, "kitabayashi_Nm": 1.3227}}

_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "friction_data.json"), encoding="utf-8"))["pairs"]
BARR_T57 = {k.split("_")[-1]: (v["mu_C"], v["mu_s"], v["slope_positive"]) for k, v in _P.items() if "T5.7" in k}
BARR_T53 = _P["02E_T5.3_new_fluid"]


def chamber(r_o_p, A_p):
    """Stand-in apply chamber of area A_p [mm2] with outer radius r_o_p [mm], full to r_i,p: (r_o,p, r_i,p, r_fill = None)."""
    return (r_o_p, math.sqrt(r_o_p ** 2 - A_p / math.pi), None)


PARKED = {"p_park": 1.5}
# N_p 4 plates = 8 faces: L02-024's N_p,1 8 counts friction interfaces (pdf p. 75, eq. 3.59), S12's n_f (SPEC v0.6.0 §3)
K1_02E = {"name": "02E K1 (stand-in)", "r_o": 96.5, "r_i": 81.5, "N_p": 4, "n_f": 8, "F_spring": 2700.0, "A_p": 4500.0, "p_kiss": 6.0, "T_req": 350.0, "p_line": 20.0}
K2_02E = {"name": "02E K2 (chamber only)", "r_o": 96.5, "F_spring": 1330.0, "A_p": 6000.0, "p_kiss": 2.2}

TAYCAN = {"P_W": 370e3, "T_m": 610.0, "i_in": 82 / 29, "i_0": 103 / 49, "r_o": 104.8, "r_i": 97.2, "N_p": 6, "n_f": 12, "t_tp": 0.15,
          "rows": [(10700.0, 0.100, 21.0), (13900.0, 0.160, 31.0), (15300.0, 0.210, 34.0)],   # rpm, t_ip s, C1 energy kJ (Table 1, 96 % SOC)
          "T_owc_public": 1565.0, "C1_clamp_N": 6000.0}
