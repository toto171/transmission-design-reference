"""S11 benchmark and demonstration cases (SPEC v0.4.0 §7/§8; RULINGS round 5 §97, round 6 §123(d), round 7 §163, §178; Fable §199, §200; round 10 §200).

Runnable: closed-form launch energy against the integration (SPEC §7); K_AL on L06-012 (§163(e)); L06-051 Table 3.2 with Fig. 3.26
(the §7/§8 Almen-Laszlo row, Fable §199(b)); the two held worked examples L09-073 ex. 1 and L06-012 (§163(g)); §8 DMF placement case.
Builder addition: Book RevB ch10 hill-start worked example
(a cross-check of the book's pending numbers, not the §7 hill-start check, which stays NOT_RUN by §97(a)).
NOT_RUN: B1/B2 S_T,new and DMF (no clutch diameter in the packs), hill start (no plate mass or facing area), L06-085 (no worked numbers).

REF is the workbook's reference case. It is a stand-in assembled from held values and SPEC §3 mid-values, not a design of any
vehicle's clutch: the S_T and p_f verdicts on it say nothing about the Camaro. See CHANGES.md.
"""

# L06-051 p. 18 Fig. 3.26, digitised from a 300 dpi render (plot frame 0-6 mm, 0-7000 N; +-20 N), spring of Table 3.2 p. 19
FIG326 = [(0.0, 0.0), (0.5, 2190.0), (1.0, 3790.0), (1.5, 4930.0), (2.0, 5670.0), (2.5, 6090.0), (2.75, 6200.0), (3.0, 6270.0),
          (3.25, 6290.0), (3.5, 6290.0), (4.0, 6230.0), (4.5, 6170.0), (4.9, 6170.0), (5.0, 6190.0), (5.5, 6370.0), (6.0, 6770.0)]
L06051 = {"r_i": 50.0, "r_o": 75.0, "h_0": 4.0, "t": 2.7, "E_mod": 210000.0, "G": 80000.0, "preload": 6200.0, "wear": 2.15}
L06051["nu"] = L06051["E_mod"] / (2 * L06051["G"]) - 1.0       # eq. 3.2

# L06-012 (Rupnar 2016) pp. 27-28
L06012 = {"T": 320.0, "mu": 0.27, "R_o": 140.0, "R_i": 85.0, "n_f": 2, "w_kg": 526.0, "R_mean": 114.7407, "D_a": 263.0, "D_actual": 215.427,
          "delta": 1.2208, "K_1": 0.3133}

# L09-073 worked example 1 (uniform wear)
L09073 = {"T": 550.0, "mu": 0.25, "p_a": 0.5, "D_o": 250.0, "n_f": 2, "r_i": 87.08, "F_a": 10390.28}

# Book RevB ch10 hill-start worked example (B1 vehicle data; a, delta_rot and plate mass are the book's example inputs)
BOOK_HILL = {"m": 2400.0, "delta_rot": 1.1, "a": 0.5, "grade_pct": 20.0, "n": 2000.0, "r_dyn": 0.3398, "i_1": 2.66, "i_fd": 3.73, "eta_dl": 0.95,
             "f_r": 0.010, "m_pf": 2.5, "c_p": 480.0, "printed": {"T_load": 174.8, "T_acc": 47.6, "T_c": 222.4, "J_ref": 3.26, "t_slip": 14.3,
                                                                 "E": 334000.0, "E_num": 334300.0, "dT": 139.0}}

# SPEC §8 DMF case, with the book's transmissibility figures (ch10, rows III-10.19)
DMF8 = {"J_1": 0.1, "J_2": 0.05, "k": 500.0, "n_idle": 700.0, "f_res": 19.5, "f_exc": 23.3, "f_limit": 16.5, "k_max": 358.0, "T_r_undamped": 2.3, "T_r_damped": 2.1}

REF = {
    # engine and vehicle: pack B1 (Camaro SS 6MT), as Book ch10
    "T_e_max": 617.0, "m_kerb": 1659.0, "m_gvw": 2400.0, "r_dyn": 0.3398, "i_1": 2.66, "i_fd": 3.73, "eta_dl": 0.95, "f_r": 0.010, "delta_rot": 1.1,
    "n_max": 6600.0,
    # clutch stand-in: L09-073 ex. 1 diameters, twin plate per SPEC §3 (> 500 Nm)
    "D_o": 250.0, "D_i": 174.16, "n_f": 4, "facing": "organic",
    # spring: L06-051 Table 3.2 and Fig. 3.26 as the input table; lifetime wear 2.15 mm from the printed point at 2.75 mm
    "spring_table": FIG326, "spring": {"D_e": 150.0, "D_i_s": 100.0, "h_0": 4.0, "t": 2.7, "E_mod": 210000.0, "nu": L06051["nu"]},
    "h_op": 4.90, "x_wear": 2.15, "sac": False, "i_lever": 5.0, "x_release": 5.0, "n_curve": 11,
    # pedal: SPEC §3 mid-values
    "i_pedal": 6.0, "i_hyd": 1.15, "i_fork": 2.0, "eta_rel": 0.8, "F_pedal_target": 120.0, 
    # launch and thermal
    "n_launch": 2000.0, "a_level": 2.0, "a_hill": 0.5, "grade_pct": 20.0, "n_hill": 2000.0, "n_repeat": 5, "repeat_window": 60.0,
    "m_pf": 2.5, "c_p": 480.0, "T_amb": 25.0,
    # judder, disc
    "dmu_dv": -0.002, "m_disc": 1.0,
    # DMF: SPEC §8 four-cylinder case, stage 2 at the top of SPEC §3
    "J_1": 0.1, "J_2": 0.05, "k_1": 500.0, "k_2": 1718.87, "theta_1": 30.0, "theta_2": 15.0, "n_idle": 700.0, "cylinders": 4, "limiter": False,
    "impact_factor": 1.8, "J_driveline": 0.0,
    # AMT
    "t_release": 0.2,
}

# input rows of the workbook: key, symbol, label, unit, source
REF_ROWS = [
    ("T_e_max", "T_e,max", "engine torque", "Nm", "B1 (617 Nm set, datasheet); Book ch10"),
    ("m_kerb", "m", "vehicle kerb mass (level, abuse, repeated)", "kg", "B1-S07"),
    ("m_gvw", "m", "vehicle gross mass (hill start)", "kg", "B1 datasheet, max GVW reference"),
    ("r_dyn", "r_dyn", "dynamic tyre radius", "m", "B1; Book ch10"),
    ("i_1", "i_1", "first-gear ratio", "-", "B1"),
    ("i_fd", "i_fd", "final-drive ratio", "-", "B1-S07"),
    ("eta_dl", "eta_dl", "driveline efficiency (spec step 4 eta)", "-", "CAL_S01_eta_dl manual"),
    ("f_r", "f_0", "rolling coefficient", "-", "CAL_S01_f0_f1"),
    ("delta_rot", "delta_k", "rotating-mass factor (spec delta_rot)", "-", "Book ch10 example input"),
    ("n_max", "n_max", "maximum engine speed (abuse)", "rpm", "stand-in: LT4 6,600 rpm, B1-S20; LT1 not public"),
    ("D_o", "D_f,o", "facing outer diameter", "mm", "stand-in: L09-073 ex. 1"),
    ("D_i", "D_f,i", "facing inner diameter", "mm", "stand-in: L09-073 ex. 1 (2 x 87.08)"),
    ("n_f", "n_f", "friction faces", "-", "SPEC §3 twin plate above 500 Nm"),
    ("h_op", "h", "spring deflection, new, installed", "mm", "stand-in: L06-051 Fig. 3.26, 2.75 + 2.15"),
    ("x_wear", "x_wear", "wear travel at the spring", "mm", "L06-051 Fig. 3.26 lifetime wear"),
    ("sac", "SAC", "self-adjusting clutch switch (1 = holds h)", "-", "SPEC step 2"),
    ("i_lever", "i_lever,spring", "diaphragm lever ratio", "-", "stand-in: no held range; L06-051 Table 4.2 p. 34 prints 4 (lever-type plate)"),
    ("x_release", "x", "release-bearing travel", "mm", "L06-096 p. 36 Fig. 13 axis"),
    ("i_pedal", "i_pedal", "pedal ratio", "-", "SPEC §3 mid"),
    ("i_hyd", "i_hyd", "hydraulic force ratio A_slave/A_master", "-", "SPEC §3 mid"),
    ("i_fork", "i_fork", "fork ratio", "-", "SPEC §3 mid"),
    ("eta_rel", "eta_rel", "release efficiency", "-", "SPEC §3 mid"),
    ("F_pedal_target", "F_pedal,target", "pedal force target", "N", "SPEC §3 upper"),
    ("n_launch", "n_launch", "engine speed at level launch", "rpm", "SPEC §3 mid"),
    ("a_level", "a_target", "target acceleration, level", "m/s2", "stand-in: no held value"),
    ("a_hill", "a_target", "target acceleration, hill", "m/s2", "Book ch10 example input"),
    ("grade_pct", "grade", "hill-start grade", "%", "SPEC §7"),
    ("n_hill", "n_launch", "engine speed at hill start", "rpm", "SPEC §7"),
    ("n_repeat", "-", "repeated launches", "-", "SPEC step 4"),
    ("repeat_window", "-", "repeat window", "s", "SPEC step 4"),
    ("m_pf", "m_pf", "pressure-plate mass", "kg", "Book ch10 example input"),
    ("c_p", "c_p", "specific heat, plate", "J/kgK", "L06-013 Table 1 p. 96"),
    ("T_amb", "T_amb", "ambient and start temperature", "degC", "SPEC §3, 25 degC (practice; Fable §200(d))"),
    ("dmu_dv", "dmu/dv", "facing friction slope", "s/m", "stand-in: L06-096 p. 30"),
    ("m_disc", "m_disc", "mass of one disc", "kg", "stand-in: no held source (round 10 §200(i))"),
    ("J_1", "J_1", "DMF primary inertia", "kg m2", "SPEC §8"),
    ("J_2", "J_2", "DMF secondary inertia", "kg m2", "SPEC §8"),
    ("k_1", "k_1", "DMF stage 1 stiffness", "Nm/rad", "SPEC §8 (deliberate placement failure)"),
    ("k_2", "k_2", "DMF stage 2 stiffness", "Nm/rad", "SPEC §3 top, 30 Nm/deg"),
    ("theta_1", "theta_1", "stage 1 travel", "deg", "stand-in: no held split; L06-082 Fig. 8 p. 15 about 40 deg total at 400 Nm"),
    ("theta_2", "theta_2", "stage 2 travel", "deg", "stand-in: no held split (round 10 §200(i))"),
    ("n_idle", "n_idle", "idle speed", "rpm", "SPEC §8"),
    ("cylinders", "-", "cylinders (four-stroke)", "-", "SPEC §8"),
    ("limiter", "-", "peak-torque limiter fitted (1 = yes)", "-", "RULINGS round 7 §178(b)"),
    ("impact_factor", "-", "clutch-dump factor", "-", "CAL_S02_impact_factor manual (S02)"),
    ("J_driveline", "J", "driveline inertia referred to J_2", "kg m2", "0: neutral"),
    ("t_release", "t_release", "AMT release time", "s", "SPEC step 8 mid"),
]
