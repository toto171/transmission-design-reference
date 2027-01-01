"""S07 · digitise the held maker a_ISO charts at kappa = 1, e_C C_u/P = 0.1 (SPEC v0.3 §8, chart check).

Source: L07-054 NTN 'Ball and Roller Bearings' CAT. No. 2203/E, Fig. 3.3 (radial ball, PDF page 16) and Fig. 3.4
(radial roller, PDF page 17). The charts are vector drawings: each kappa curve is one cubic Bezier path. The script
reads the path, the grid lines (log axes, interpolated piecewise between neighbouring grid lines) and returns the
chart value. The kappa = 1 curve is identified by its top end point under the '1' of the 'kappa = 4 2 1 0.8' label.
Requires pdfplumber. Result cached in aiso_chart_points.json (so tests run without the library PDF).
"""
import glob, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_GLOB = os.path.join(HERE, "..", "..", "02_Library", "07_*", "L07-054_*.pdf")
CACHE = os.path.join(HERE, "aiso_chart_points.json")

CHARTS = {
    "ball": dict(fig="Fig. 3.3 (radial ball bearing)", page=16, box=(645, 279, 780, 437), kappa1_top_x=734.10,
                 xgrid=[(0.005, 649.71), (0.01, 662.6), (0.02, 675.2), (0.05, 692.3), (0.1, 705.0), (0.2, 717.7),
                        (0.5, 734.4), (1, 747.2), (2, 759.8), (5, 777.06)],
                 ygrid=[(50, 280.12), (20, 300.5), (10, 316.2), (5, 332.1), (2, 352.8), (1, 368.4), (0.5, 384.0),
                        (0.2, 405.0), (0.1, 420.6), (0.05, 436.5)]),
    "roller": dict(fig="Fig. 3.4 (radial roller bearing)", page=17, box=(44, 92, 172, 250), kappa1_top_x=156.03,
                   xgrid=[(0.005, 45.82), (0.01, 57.86), (0.02, 70.19), (0.05, 87.24), (0.1, 99.7), (0.2, 112.65),
                          (0.5, 128.79), (1, 141.65), (2, 154.2), (5, 170.9)],
                   ygrid=[(50, 93.12), (20, 113.55), (10, 129.18), (5, 145.07), (2, 165.78), (1, 181.38), (0.5, 196.99),
                          (0.2, 217.95), (0.1, 233.59), (0.05, 249.47)]),
}


def _to_coord(v, grid):
    lv = math.log10(v)
    for (a, ca), (b, cb) in zip(grid, grid[1:]):
        if min(a, b) <= v <= max(a, b):
            return ca + (lv - math.log10(a)) * (cb - ca) / (math.log10(b) - math.log10(a))
    raise ValueError(v)


def _to_value(c, grid):
    for (a, ca), (b, cb) in zip(grid, grid[1:]):
        if min(ca, cb) <= c <= max(ca, cb):
            return 10 ** (math.log10(a) + (c - ca) * (math.log10(b) - math.log10(a)) / (cb - ca))
    raise ValueError(c)


def _bez(P, t):
    return tuple((1 - t) ** 3 * P[0][i] + 3 * (1 - t) ** 2 * t * P[1][i] + 3 * (1 - t) * t ** 2 * P[2][i] + t ** 3 * P[3][i]
                 for i in (0, 1))


def _ctrl(path):
    m, seg = path[0][1], path[1]
    return [m, seg[1], seg[2], seg[3]] if seg[0] == "c" else [m, m, seg[1], seg[2]]   # 'v': first control = start


def digitise(x=0.1, extra=(0.01, 0.04, 0.2, 0.5)):
    import pdfplumber
    pdf_path = glob.glob(PDF_GLOB)[0]
    out = {"source": "L07-054 NTN CAT. No. 2203/E", "kappa": 1.0, "eCCu_P": x, "charts": {}}
    with pdfplumber.open(pdf_path) as pdf:
        for name, c in CHARTS.items():
            p = pdf.pages[c["page"] - 1]
            x0, y0, x1, y1 = c["box"]
            cv = [k for k in p.curves if k["x0"] >= x0 and k["x1"] <= x1 and k["top"] >= y0 and k["bottom"] <= y1
                  and abs(k["path"][0][1][0] - c["kappa1_top_x"]) < 0.05][0]
            P = _ctrl(cv["path"])
            xc = _to_coord(x, c["xgrid"])
            lo, hi = 0.0, 1.0
            for _ in range(100):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if _bez(P, m)[0] > xc else (lo, m)
            a = _to_value(_bez(P, (lo + hi) / 2)[1], c["ygrid"])
            more = {}
            for xe in extra:
                xc2 = _to_coord(xe, c["xgrid"])
                lo2, hi2 = 0.0, 1.0
                for _ in range(100):
                    m2 = (lo2 + hi2) / 2
                    lo2, hi2 = (m2, hi2) if _bez(P, m2)[0] > xc2 else (lo2, m2)
                yv = _bez(P, (lo2 + hi2) / 2)[1]
                more[str(xe)] = round(_to_value(min(max(yv, c["ygrid"][0][1]), c["ygrid"][-1][1]), c["ygrid"]), 3)
            out["charts"][name] = {"figure": c["fig"], "pdf_page": c["page"], "a_ISO_chart": round(a, 3), "kappa1_other_points": more,
                                   "kappa1_curve_bezier": [[round(u, 2) for u in q] for q in P]}
    return out


if __name__ == "__main__":
    res = digitise()
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
