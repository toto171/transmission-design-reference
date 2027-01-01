"""S04 benchmark cases (SPEC v0.2 §7).
(a) L07-009 (Rinaldo 2018, Gear Technology July 2018, appendix example 1): ISO 6336:2006 rating print-out of set 1,
    29/151, m_n 5, alpha_n 20, beta 18, b 6.25 in, gas-nitrided MQ, grade 6, K_A 1.4, S_Hmin 1.2, S_Fmin 1.4, wheel
    driving at 3,600 rpm, 20 years (N_L 1.9705e11 / 3.7843e10). Values as printed (the stiffness, misalignment and
    Z_E labels are wrong, the numbers are SI: book ch. 4 erratum box).
(b) B1 plausibility: the sheet's own layout at TR-6060's 85 mm (no production tooth counts are held) with an S02
    spectrum is run as INFO; the check proper is NOT_RUN."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s04_gear_rating as M  # noqa: E402
from s04_gear_rating import S03  # noqa: E402

IN, LBF = 25.4, 4.4482216152605
UIN = 0.0254   # micro-inch to um

L07009_IN = {"z1": 29, "z2": 151, "mn": 5.0, "alpha_n": 20.0, "beta": 18.0, "b_in": 6.25, "n1": 18744.8,
             "Ft_lbf": 11179.1, "K_A": 1.4, "S_Hmin": 1.2, "S_Fmin": 1.4, "sigma_Hlim": 1250.0, "sigma_Flim": 420.0,
             "Q": 6, "nu40": 32.0, "Ra_flank_uin": 32.0, "Ra_root_uin": 64.0, "haP0": 1.4, "rhoa0": 0.3936,
             "thinning": 0.06, "N1": 1.9705e11, "N2": 3.7843e10, "F_bx_printed": 7.2653}
L07009_OUT = {  # as printed (ISO pages 1-6)
    "alpha_wt_deg": 20.9419, "eps_alpha": 1.6405, "eps_beta": 3.1230, "eps_gamma": 4.7635, "da1_in": 6.3961,
    "db1_in": 5.6059, "df1_in": 5.4188, "df2_in": 30.670,
    "Z_H": 2.3944, "Z_E": 189.812, "Z_eps": 0.7808, "Z_beta": 1.0254, "Z_L": 0.9224, "Z_R": 0.9833, "Z_v": 1.0690,
    "Y_F1": 1.5013, "Y_F2": 1.2643, "Y_S1": 1.7976, "Y_S2": 2.1428, "Y_eps": 0.6686, "Y_beta": 0.8500,
    "Y_dT1": 0.9616, "Y_dT2": 0.9989, "Y_dT_st1": 0.9595, "Y_dT_st2": 1.0286, "Y_RT1": 0.9948, "Y_RT2": 0.9948,
    "K_v": 1.1665, "m_red": 0.0741, "c_prime": 12.6634, "c_ga": 18.7465, "N": 3.58, "K_Hb": 1.0962, "K_Fb": 1.0884,
    "K_Ha": 1.1332, "K_Fa": 1.1332, "f_sh0": 0.0249, "F_bx": 7.2653, "F_by": 6.1755, "c_gb": 15.9345,
    "sigma_H0": 569.43, "sigma_H1": 811.06, "sigma_H2": 811.06, "sigma_F01": 143.712, "sigma_F02": 144.271,
    "sigma_F1": 289.480, "sigma_F2": 290.605, "sigma_HP1": 811.06, "sigma_HP2": 837.00, "sigma_FP1": 459.57,
    "sigma_FP2": 493.46, "S_H1": 1.2000, "S_H2": 1.2384, "S_F1": 2.2226, "S_F2": 2.3773,
    "agma_I": 0.2363, "agma_Lmin_in": 10.5500}


def l07009_case(F_bx=None):
    v = L07009_IN
    mn = v["mn"]
    p = S03.GearPair(v["z1"], v["z2"], mn, v["beta"], v["alpha_n"], x1=0.0, x2=0.0, b1=v["b_in"] * IN, b2=v["b_in"] * IN,
                     haP=1.0, hfP=v["haP0"], rhofP=v["rhoa0"], E_sn1=-v["thinning"] * mn, E_sn2=-v["thinning"] * mn,
                     name="L07-009 set 1 (29/151, m 5, beta 18, nitrided)")
    g = M.rating_geometry(p)
    T1 = v["Ft_lbf"] * LBF * g["d1"] / 2000
    mat = M.Material("NT", v["sigma_Hlim"], 2 * v["sigma_Flim"], Rz_flank=6 * v["Ra_flank_uin"] * UIN,
                     Rz_root=6 * v["Ra_root_uin"] * UIN)
    t = M.tolerances_iso1328_1995(v["Q"], mn, g["d1"], g["b"], g["alpha_t"])
    t2 = M.tolerances_iso1328_1995(v["Q"], mn, g["d2"], g["b"], g["alpha_t"])
    tol = M.Tolerances(f_pb=max(t["f_pb"], t2["f_pb"]), f_fa=max(t["f_fa"], t2["f_fa"]), f_Hb=max(t["f_Hb"], t2["f_Hb"]),
                       C_a=0.0, F_bx=F_bx, shaft_l=8 * IN, shaft_s=0.0, shaft_d=3 * IN, arrangement="a")
    opt = M.Options(K_A=v["K_A"], S_Hmin=v["S_Hmin"], S_Fmin=v["S_Fmin"], long_life="decline", Q=v["Q"], iso_edition="2006")
    oil = M.Oil(nu40=v["nu40"])
    return p, T1, v["n1"], (mat, mat), oil, tol, opt, v["N1"]


def workbook_case():
    """Workbook: L07-009 set 1 at its print point, first-principles chain (F_bx as printed, tolerances from ISO 1328
    grade 6); the Spectrum sheet carries an illustrative three-bin spectrum on the same pair at K_A = 1 (bin 1 is the
    print point's K_A x T1 at the print cycles, so its Miner damage restates the single-point relation)."""
    p, T1, n1, mats, oil, tol, opt, N1 = l07009_case(F_bx=L07009_IN["F_bx_printed"])
    spec = [(1.4 * T1, n1, N1), (1.0 * T1, n1, 5e10), (0.5 * T1, n1, 2e11)]
    return p, T1, n1, mats, oil, tol, opt, N1, spec, "L07-009 set 1 (ISO 6336:2006 print-out) + illustrative spectrum"
