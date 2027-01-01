"""Builds the speed-time cycle files shipped with S02 from the library documents.

WLTC class 3b: GTR 15 (L11-023) Annex 1, Tables A1/7 (Low3), A1/9 (Medium3-2), A1/11 (High3-2),
A1/12 (Extra High3), parsed from the PDF text (pdftotext -layout).
MIDC: AIS-137 Part 3 (L13-001) Table 2 (elementary urban cycle, run four times) and Table 3
(extra-urban part), pp. 68-69 of 296; the operation tables are transcribed as speed-time knots and
sampled at 1 s by linear interpolation.
EPA FTP-75, HWFET, US06: not in the library (C11-020); not shipped (BACKLOG).
"""
import csv, glob, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "..", "..", "02_Library")


def wltc_class3b():
    pdf = glob.glob(os.path.join(LIB, "*", "L11-023*.pdf"))[0]
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    lines = txt.split("\n")
    want = {"Table A1/7": "Low3", "Table A1/9": "Medium3-2", "Table A1/11": "High3-2", "Table A1/12": "Extra High3"}
    data, cur = {}, None
    pair = re.compile(r"(\d+)\s+(\d+\.\d)")
    for ln in lines:
        s = ln.strip()
        m = re.match(r"^Table A1/(\d+)$", s)
        if m:
            cur = f"Table A1/{m.group(1)}" if f"Table A1/{m.group(1)}" in want else None
            continue
        if cur and ("WLTC" in s or "Time in s" in s):
            continue
        if cur:
            pairs = pair.findall(ln)
            if pairs and len(pairs) >= 1 and all(len(p[0]) <= 4 for p in pairs):
                for t, v in pairs:
                    data[int(t)] = float(v)
    # keep 0..1800 contiguous; Medium3-1 / High3-1 share time stamps with 3-2 tables, so rebuild per table order
    return data


def wltc_by_tables():
    pdf = glob.glob(os.path.join(LIB, "*", "L11-023*.pdf"))[0]
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    order = ["7", "9", "11", "12"]
    out = {}
    blocks = re.split(r"\n\s*Table A1/(\d+)\s*\n", txt)
    # blocks: [pre, num, body, num, body, ...]
    for i in range(1, len(blocks) - 1, 2):
        num, body = blocks[i], blocks[i + 1]
        if num not in order or num in out:
            continue
        body = body.split("Table A1/")[0]
        vals = {}
        for ln in body.split("\n"):
            tok = ln.split()
            if not tok or len(tok) % 2 or len(tok) > 8:
                continue
            if not all(re.fullmatch(r"\d{1,4}", tok[i]) and re.fullmatch(r"\d{1,3}(\.\d)?", tok[i + 1])
                       for i in range(0, len(tok), 2)):
                continue
            ts_ = [int(tok[i]) for i in range(0, len(tok), 2)]
            if any(b <= a for a, b in zip(ts_, ts_[1:])):
                continue
            for i in range(0, len(tok), 2):
                vals.setdefault(int(tok[i]), float(tok[i + 1]))
        out[num] = vals
    trace = {}
    for num in order:
        trace.update(out[num])
    return trace


def midc():
    urban = [(0, 0), (11, 0), (15, 15), (23, 15), (25, 10), (28, 0), (49, 0), (54, 15), (56, 15), (61, 32),
             (85, 32), (93, 10), (96, 0), (117, 0), (122, 15), (124, 15), (133, 35), (135, 35), (143, 50),
             (155, 50), (163, 35), (176, 35), (178, 35), (185, 10), (188, 0), (195, 0)]
    eudc = [(0, 0), (20, 0), (25, 15), (27, 15), (36, 35), (38, 35), (46, 50), (48, 50), (61, 70), (111, 70),
            (119, 50), (188, 50), (201, 70), (251, 70), (275, 90), (358, 90), (362, 80), (370, 50), (380, 0),
            (400, 0)]
    knots = []
    for r in range(4):
        knots += [(t + 195 * r, v) for t, v in (urban if r == 0 else urban[1:])]
    knots += [(t + 780, v) for t, v in eudc[1:]]
    trace = {}
    for (t0, v0), (t1, v1) in zip(knots[:-1], knots[1:]):
        for t in range(t0, t1 + 1):
            trace[t] = v0 + (v1 - v0) * (t - t0) / (t1 - t0) if t1 > t0 else v1
    return trace


def write(name, trace, source):
    ts = sorted(trace)
    assert ts == list(range(ts[0], ts[-1] + 1)), f"{name}: gaps in time"
    with open(os.path.join(HERE, f"{name}.csv"), "w", newline="") as f:
        f.write(f"# {name}; source {source}; time s, speed km/h, 1 s steps\n")
        w = csv.writer(f)
        w.writerow(["t_s", "v_kmh"])
        for t in ts:
            w.writerow([t, round(trace[t], 4)])
    d = sum((trace[t] + trace[t + 1]) / 2 / 3.6 for t in ts[:-1]) / 1000
    return len(ts), d


if __name__ == "__main__":
    print("WLTC_class3b", write("WLTC_class3b", wltc_by_tables(), "L11-023 GTR 15 Annex 1 Tables A1/7, A1/9, A1/11, A1/12"))
    print("MIDC", write("MIDC", midc(), "L13-001 AIS-137 Part 3 Tables 2 and 3 (pp. 68-69/296)"))
