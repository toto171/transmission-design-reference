"""S14 benchmark cases (SPEC v0.4.1 §7, ruling §100).
6HP26 / Lepelletier: L01-037 (Xue & Li 2023) — tooth counts p. 10 (37/71/17; 38/85/23; 31/85, long 23, short 28),
  Table 3 ratio formulas, Table 4 ratios, Table 5 speeds at 4,500 rpm, Table 6 torques at 400 Nm, Table 7
  efficiencies (eqs. 9-12, eta_w 0.97 external, eta_n 0.99 internal); the paper computes with the rounded parameters
  alpha_1 = 1.92, alpha_2 = 2.24, alpha_3 = 2.74 (p. 11), so Tables 4-7 are reproduced with those, and the exact tooth
  counts are reported beside. Engagement (Table 2's dots are lost in the text layer) follows from Table 3's formulas:
  1 A+D, 2 A+C, 3 A+B, 4 A+E, 5 B+E, 6 C+E, R B+D, with A = 'C1,2,3,4' (C1 to the small sun), B = 'C3,5,R' (C1 to the
  large sun), E = 'C4,5,6' (input to the carrier), C = 'B2,6' (large sun brake), D = 'B1,R' (carrier brake).
8HP: US 7,789,792 (B3-S05), description of Fig. 1 (text via Google Patents, retrieved 2026-11-02): shafts 1 = ST4 +
  input, 2 = ST3 + output, 3 = SO1 + SO4, 4 = HO1, 5 = HO2 + SO3, 6 = ST1 + HO3, 7 = SO2 + HO4, 8 = ST2; A brake on 3,
  B brake on 4, C clutch 5-1, D clutch 8-2, E clutch 7-5; example stationary ratios -2.10, -1.60, -3.70, -2.00; pack B3
  holds the Fig. 2 engagement table and the example ratios 4.700 ... 0.667, R 3.28.
THS: pack B8 (B8-S01). Lenco CS2: pack B12 (B12-S03). Series-parallel DHT: L10-071 p. 17 (driven gear 19 from Fig. 2-15; the text prints 39,
  and only 19 gives the printed 8.38 and 2.75). MM-DHT with two PGS: L04-050 Fig. 6, Table 3 (basic ratios illustrative: the paper prints none)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import s14_planetary as M  # noqa: E402
BENCH = os.path.join(HERE, "..", "..", "04_Benchmarks")

L01037_TABLE4 = {"1": 4.167, "2": 2.338, "3": 1.521, "4": 1.143, "5": 0.867, "6": 0.691, "R": -3.407}
L01037_TABLE5 = {  # S1 R1 C1 S2 R2 C2 S3 R3 C3 (r/min) at 4,500 rpm
    "1": [0, 4500, 2959, -2419, 1080, 0, 2959, 1080, 0], "2": [0, 4500, 2959, 0, 1925, 1331, 2959, 1925, 1331],
    "3": [0, 4500, 2959, 2959, 2959, 2959, 2959, 2959, 2959], "4": [0, 4500, 2959, 5760, 3938, 4500, 2959, 3938, 4500],
    "5": [0, 4500, 2959, 2959, 5188, 4500, 6385, 5188, 4500], "6": [0, 4500, 2959, 0, 6509, 4500, 10004, 6509, 4500],
    "R": [0, 4500, 2959, 2959, -1321, 0, -3619, -1321, 0]}
L01037_TABLE6 = {  # S1 R1 C1 S2 R2 C2 S3 R3 C3 (N m) at 400 N m
    "1": [208.3, 400, -608.3, 0, 0, 0, 608.3, -1666.8, 1058.5], "2": [208.3, 400, -608.3, 326.7, 731.8, -1058.5, 608.3, -1666.8, 1058.5],
    "3": [208.3, 400, -608.3, 212.6, 476.1, -688.7, 395.8, -1084.5, 688.7], "4": [57.14, 109.7, -166.84, 0, 0, 0, 166.84, -457.14, 290.3],
    "5": [-53.04, -101.85, 154.89, -154.89, -346.96, 501.85, 0, 0, 0], "6": [0, 0, 0, -123.46, -276.54, 400, 0, 0, 0],
    "R": [208.3, 400, -608.3, 608.3, 1362.7, -1971, 0, 0, 0]}
L01037_TABLE7 = {"1": 0.9188, "2": 0.9407, "3": 0.9864, "4": 0.9869, "5": 0.9909, "6": 0.9874, "R": 0.9472}
GEARS_6HP = {"1": "AD", "2": "AC", "3": "AB", "4": "AE", "5": "BE", "6": "CE", "R": "BD"}
ZF_6HP26_PUBLISHED = None   # no production ratio list held in the library or packs for the 6HP26 itself


# The Ravigneaux long pinion is one body: P2's planet and P3's planet 2 (L01-035 Fig. 1a; L01-037 6HP26; Fable-3 §266)
LONG_PINION = (("P2", "p"), ("P3", "p2"))


def lepelletier_6hp26(rounded=True):
    """Front simple set P1 (sun grounded, ring = input) + Ravigneaux as two sets sharing ring R (output) and carrier C:
    P2 single-star large sun 38 / long planet 23 / ring 85, P3 double-star small sun 31 / short 28 / long 23 / ring 85."""
    a = {"P1": -1.92, "P2": -2.24, "P3": 2.74} if rounded else {"P1": None, "P2": None, "P3": None}
    sets = [M.PSet("P1", "S1", "R1", "C1", "single", 37, 71, 17, i0_given=a["P1"]),
            M.PSet("P2", "S2", "R", "C", "single", 38, 85, 23, i0_given=a["P2"]),
            M.PSet("P3", "S3", "R", "C", "double", 31, 85, z_p1=28, z_p2=23, i0_given=a["P3"])]
    el = {"A": ("clutch", "C1", "S3"), "B": ("clutch", "C1", "S2"), "C": ("brake", "S2"), "D": ("brake", "C"),
          "E": ("clutch", "R1", "C")}
    return M.Architecture("6HP26 (Lepelletier, L01-037)" + (" alpha rounded" if rounded else " exact teeth"), sets, el, "R1", "R",
                          grounded=("S1",), engagement=GEARS_6HP, shared_planets=(LONG_PINION,))


TABLE_COLS = [("P1", "s"), ("P1", "r"), ("P1", "c"), ("P2", "s"), ("P2", "r"), ("P2", "c"), ("P3", "s"), ("P3", "r"), ("P3", "c")]
NODE_COLS = ["S1", "R1", "C1", "S2", "R", "C", "S3", "R", "C"]

US7789792_I0 = {"RS1": -2.10, "RS2": -1.60, "RS3": -3.70, "RS4": -2.00}
GEARS_8HP = {"1": "ABC", "2": "ABE", "3": "BCE", "4": "BDE", "5": "BCD", "6": "CDE", "7": "ACD", "8": "ADE", "R": "ABD"}


def b3():
    return json.load(open(os.path.join(BENCH, "B3_zf-8hp", "data.json"), encoding="utf-8"))["values"]


def zf8hp(i0=None):
    i0 = i0 or US7789792_I0
    sets = [M.PSet("RS1", "3", "4", "6", i0_given=i0["RS1"]), M.PSet("RS2", "7", "5", "8", i0_given=i0["RS2"]),
            M.PSet("RS3", "5", "6", "2", i0_given=i0["RS3"]), M.PSet("RS4", "3", "7", "1", i0_given=i0["RS4"])]
    el = {"A": ("brake", "3"), "B": ("brake", "4"), "C": ("clutch", "5", "1"), "D": ("clutch", "8", "2"), "E": ("clutch", "7", "5")}
    return M.Architecture("ZF 8HP (US 7,789,792 Fig. 1)", sets, el, "1", "2", engagement=GEARS_8HP)


def simpson():
    """Classic Simpson 3-speed (book ch. 6 style): two single-star sets with a common sun; input clutches to the front
    ring (forward) or the sun (direct/reverse); output = front carrier = rear ring; rear carrier brake. Illustrative
    counts for the balance tests."""
    sets = [M.PSet("F", "SUN", "RF", "OUT", "single", 30, 72, 21), M.PSet("Rr", "SUN", "OUT", "CR", "single", 30, 72, 21)]
    el = {"Cf": ("clutch", "IN", "RF"), "Cd": ("clutch", "IN", "SUN"), "Bs": ("brake", "SUN"), "Br": ("brake", "CR")}
    return M.Architecture("Simpson 3-speed (illustrative)", sets, el, "IN", "OUT"), {"1": ("Br", "Cf"), "2": ("Bs", "Cf"), "3": ("Cd", "Cf"), "R": ("Br", "Cd")}


def ravigneaux_6hp26():
    """L01-037's 6HP26 Ravigneaux set (P2 large sun 38 / long 23 / ring 85; P3 small sun 31 / short 28 / long 23) on its
    own, ring output, with input clutches to the small sun, large sun and carrier and brakes on the large sun and the
    carrier: the five cases of book ch 13 eq. plnrav (ruling round 6 §143(c))."""
    sets = [M.PSet("P2", "S2", "R", "C", "single", 38, 85, 23), M.PSet("P3", "S3", "R", "C", "double", 31, 85, z_p1=28, z_p2=23)]
    el = {"Ks": ("clutch", "IN", "S3"), "Kl": ("clutch", "IN", "S2"), "Kc": ("clutch", "IN", "C"),
          "Bl": ("brake", "S2"), "Bc": ("brake", "C")}
    return M.Architecture("6HP26 Ravigneaux set (L01-037)", sets, el, "IN", "R", shared_planets=(LONG_PINION,)), \
        {"1": ("Bc", "Ks"), "2": ("Bl", "Ks"), "3": ("Kc", "Ks"), "4": ("Bl", "Kc"), "R": ("Bc", "Kl")}


def ravigneaux_4():
    """Ravigneaux 4-speed (illustrative): small sun S1 input-clutched (forward), large sun S2 (reverse / brake),
    shared carrier, ring output."""
    sets = [M.PSet("Ld", "S1", "RG", "CC", "double", 30, 78, z_p1=19, z_p2=21), M.PSet("Ls", "S2", "RG", "CC", "single", 36, 78, 21)]
    el = {"K1": ("clutch", "IN", "S1"), "K2": ("clutch", "IN", "S2"), "K3": ("clutch", "IN", "CC"),
          "B1": ("brake", "S2"), "B2": ("brake", "CC")}
    return M.Architecture("Ravigneaux 4-speed (illustrative)", sets, el, "IN", "RG"), {"1": ("B2", "K1"), "2": ("B1", "K1"), "3": ("K1", "K3"), "4": ("B1", "K3"), "R": ("B2", "K2")}


def b8():
    return json.load(open(os.path.join(BENCH, "B8_toyota-ths-transaxles", "data.json"), encoding="utf-8"))["values"]


def b12():
    return json.load(open(os.path.join(BENCH, "B12_lenco-cs2-cs3", "data.json"), encoding="utf-8"))["values"]


THS_TEETH = {"sun": 30, "ring": 78, "pinion": 23, "n_planets": 4}      # pack B8; the test reads the pack and compares
ACCORD = {"z_mot": 20, "z_drive": 49, "z_driven": 19, "z_diff": 65, "z_eng_out": 61, "z_eng_in": 66, "z_gen": 34}
# S14.4 hand case: ERRATA 2026-11-07 and review 2026-11-07_batch8b.md D-S14-3 (Lenco CS2 22/[21, 36]/79, n_p 3, 1,000 Nm, module 2)
# F_tan 6,681 N is the ERRATA bearing load, the tangential-only reading. SPEC v0.5.0 (Fable-2 §236(a)) adds F_r = F_t tan alpha_wt per mesh:
# at alpha_wt 20 deg on both meshes (alpha_n 20 deg, spur, standard centres; S03 §3, step 3) the separating sum is (4,219 - 2,461) tan 20 deg
# = 639.9 N and the bearing load hypot(6,681, 639.9) = 6,711.6 N (hand, from the ERRATA's printed forces).
CS2_HAND = {"z_s": 22, "z_a": 36, "z_b": 21, "z_r": 79, "n_p": 3, "m_n": 2.0, "T_r": 1000.0, "F_sp": 2461.0, "F_pr": 4219.0,
            "F_tan": 6681.0, "alpha": 20.0, "F_b": 6711.6}
# 6HP26 P3 double-star set (L01-037 31/[28, 23]/85), n_p 3, module 2, T_s 100 Nm, alpha_wt 20 deg on all three meshes, no centrifugal
# load: hand values from the triangle 29.5/25.5/31 modules (law of cosines), the normal forces F/cos 20 deg along each line of action
# (review scratch, independent of the module). Tangential-only (v0.4.0): p1 2 F sin(A_1/2) = 1,205.2 N, p2 2 F cos(A_2/2) = 1,842.9 N.
P3_HAND = {"F": 1075.27, "tangential_only": {"p1": 1205.2, "p2": 1842.9},
           "full": {"+": {"p1": 556.9, "p2": 1439.4}, "-": {"p1": 1853.5, "p2": 2246.3}}}
MM_DHT_TABLE3 = [("eCVT", ("B",)), ("fixed", ("B", "C")), ("eCVT", ("C",)), ("electric", ("B", "OWC"))]   # L04-050 Table 3; 'parallel mode' = fixed


def ths():
    v = b8()
    t, m = v["power_split_planetary_teeth"]["value"], v["mg2_reduction_planetary_teeth"]["value"]
    return M.ths_single_mode(t["sun"], t["pinion"], t["ring"], t["n_planets"], (m["sun"], m["pinion"], m["ring"], m["n_planets"]))


def accord():
    return M.dht_series_parallel(**ACCORD)


def mm_dht_two_pgs():
    """L04-050 Fig. 6: engine on the first ring (one-way clutch OWC to the housing), EM1 and EM2 on the suns, common carrier output, clutch C
    between the suns, brake B on the second ring. Basic ratios illustrative; the mode labels do not depend on them."""
    sets = [M.PSet("G1", "EM1", "ICE", "OUT", i0_given=-2.4), M.PSet("G2", "EM2", "R2", "OUT", i0_given=-2.8)]
    el = {"OWC": ("brake", "ICE"), "B": ("brake", "R2"), "C": ("clutch", "EM1", "EM2")}
    return M.Architecture("MM-DHT two PGS (L04-050 Fig. 6)", sets, el, "ICE", "OUT", machines=("EM1", "EM2"))


def lenco_cs2_section(m_n=None):
    """One CS2 section 22/[21, 36]/79, ring in, carrier out (hand case). Pack bracket [z_b, z_a]: second listed meshes the sun."""
    h = CS2_HAND
    return M.lenco_n_section([dict(z_s=h["z_s"], z_r=h["z_r"], z_a=h["z_a"], z_b=h["z_b"], n_p=h["n_p"], m_n=m_n or h["m_n"])])


def lenco_example():
    """Lenco's example of three sections 1.37, 1.37, 1.31 (B12-S01/S04, gear_ratio_rule)."""
    return M.lenco_n_section([{"i": 1.37}, {"i": 1.37}, {"i": 1.31}])


def workbook_case():
    """6HP26 with an illustrative module 2 mm and planet mass 0.25 kg so that F_t and the bearing loads show: L01-037 prints neither.
    n_p 3 is the module default; L01-037 prints no planet count either."""
    a = lepelletier_6hp26(rounded=True)
    for s in a.sets:
        s.m_n, s.m_planet_kg = 2.0, 0.25
    return a, GEARS_6HP, 400.0, 4500.0, "6HP26 (L01-037), alpha rounded as the paper computes; 400 N m at 4,500 rpm; module 2 mm, planet 0.25 kg, n_p 3 illustrative"
