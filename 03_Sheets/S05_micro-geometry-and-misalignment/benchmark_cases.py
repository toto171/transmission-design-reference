"""S05 benchmark cases (SPEC v0.3.1 §7).
No held document gives a measured loaded TE with complete gear data, so the measured-TE check is NOT_RUN. The held
comparison is L07-036 (Gear Technology, August 2010), Table 1 (160 mm centre test gears: 33/34, m_n 4.5, alpha_n 20,
beta 18.3535 deg, b 44, ISO 1328 grade 5, 4,000 Nm at 3,000 rpm; d_a 166.61/171.39, d_f 145.01/149.79, tooth height
2.4 m_n) and Table 3 (GATES loaded TE pk-pk for no relief, 82 um linear relief from the HPSTC, and 82/90/100 um
parabolic relief from the reference diameter): a 3-D FE/TCA prediction, not a measurement."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s05_micro_geometry as M  # noqa: E402
S03 = M.S03

L07036 = {"z1": 33, "z2": 34, "mn": 4.5, "alpha_n": 20.0, "beta": 18.3535, "b": 44.0, "a": 160.0, "T1": 4000.0, "n1": 3000.0,
          "da1": 166.61, "da2": 171.39, "df1": 145.01, "df2": 149.79, "Q": 5, "Ft_printed": 50757.6}
TE_GATES = {"none": 1.27, "linear 82 from HPSTC": 0.78, "parabolic 82 from d": 0.95, "parabolic 90 from d": 0.80,
            "parabolic 100 from d": 0.83}


def l07036_pair():
    """x1 from the printed tip diameter at a = 160 mm (Table 1 prints x = 0, which with beta 18.3535 deg gives a_d
    158.83 mm and d_a1 165.46; the printed d_a and d_f need x_sum 0.2665 and a tool addendum of 1.4 m_n)."""
    v = L07036
    lo, hi = 0.0, 0.2665
    for _ in range(60):
        x1 = 0.5 * (lo + hi)
        p = S03.GearPair(v["z1"], v["z2"], v["mn"], v["beta"], v["alpha_n"], x1=x1, a=v["a"], b1=v["b"], b2=v["b"],
                         haP=1.0, hfP=1.4, name="L07-036 160 mm test gears")
        if S03.geometry(p)["da1"] < v["da1"]:
            lo = x1
        else:
            hi = x1
    return p


def relief_cases(p):
    """(Ca1, L1, Ca2, L2, form) per Table 3 case: amounts applied to both tips; 'from the HPSTC' = short length;
    'from the reference diameter' = roll length from each tip to its reference circle."""
    g = S03.geometry(p)
    pg = M.path_geometry(g, p)
    rel = M.tip_relief(g, p, L07036["T1"])
    Ls = rel["L_short"]
    r1, r2 = g["d1"] / 2, g["d2"] / 2
    L1d = pg["gE"] - math.sqrt(r1 ** 2 - (g["db1"] / 2) ** 2)
    L2d = math.sqrt((g["da2"] / 2) ** 2 - (g["db2"] / 2) ** 2) - math.sqrt(r2 ** 2 - (g["db2"] / 2) ** 2)
    return {"none": (0, 0, 0, 0, 1), "linear 82 from HPSTC": (82, Ls, 82, Ls, 1), "parabolic 82 from d": (82, L1d, 82, L2d, 2),
            "parabolic 90 from d": (90, L1d, 90, L2d, 2), "parabolic 100 from d": (100, L1d, 100, L2d, 2)}


def workbook_case():
    """Workbook: the L07-036 pair with an illustrative misalignment budget (no shaft data in L07-036), T_max = 4,000 Nm;
    f_ma,rss and f_ma,wc from S23's combination (S23_standin) of f_Hb 6/6, bore parallelism 5 and bearing tilt 5 um."""
    p = l07036_pair()
    rss, wc = M.S23_standin(6.0, 6.0, 5.0, 5.0)        # f_Hb1, f_Hb2, bore parallelism, bearing tilt (illustrative)
    bd = M.Budget(T_max=L07036["T1"], slopes=[(0.0, 0.0, 0.0), (4000.0, 60.0, 20.0)], tors_um_at_Tmax=4.0,
                  f_ma=rss, f_ma_wc=wc, f_Hb1=6.0, f_Hb2=6.0, f_pt=5.0)
    return p, bd, "L07-036 160 mm test gears with an illustrative budget (slopes 60/20 urad at T_max)"
