r"""Chapter 36 rows X-36.*. The synthesis reuses rows of Parts VII, IX and X (VII-23.66, VII-23.95, VII-23.104,
IX-31.01, IX-31.07, X-35.*); new arithmetic only here."""
rows = []
def add(i, w, q, v, o, n, p=""): rows.append((f"X-36.{i:02d}", w, q, p, float(v), o, n))
add(1, "36 open", "installed machine power, four-speed vs plain power split, C segment [%]", 100 * 80 / 190, "rc",
    "L04-050 Fig. 10 p.112; p.113 (ch24)")
if __name__ == "__main__":
    for r in rows: print(r[0], r[2], round(r[4], 3))
