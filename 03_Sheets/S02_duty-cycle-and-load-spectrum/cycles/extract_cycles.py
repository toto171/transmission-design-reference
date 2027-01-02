"""Builds the speed-time cycle files shipped with S02 from the library documents.

WLTC class 3b: GTR 15 (L11-023) Annex 1, Tables A1/7 (Low3), A1/9 (Medium3-2), A1/11 (High3-2),
A1/12 (Extra High3), parsed from the PDF text (pdftotext -layout).
The MIDC is not shipped: AIS-137 reserves its reproduction. Take Tables 2 and 3 from the official document (L13-001) and save them as cycles/MIDC.csv.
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
