"""Compare the converter's numbers with LaTeX's own, and count marks and boxes in source and page."""
import re, glob, sys
def check(b, cs, aux=None):
    bad = []
    for c in cs:
        t = re.sub(r"\\verb(.).*?\1", "", c["tex"])
        for k in ("rc", "src", "srcs", "pend", "calib", "nosrc", "std", "sheq"):
            n = len(re.findall(r"\\" + k + r"(?![a-zA-Z])", t)); h = c["count"].get("m:" + k, 0)
            if n != h: bad.append((c["n"], k, n, h))
        for k in ("keyidea", "workedexample", "conflict", "erratum", "caution"):
            n = t.count("\\begin{" + k + "}"); h = c["count"].get("b:" + k, 0)
            if n != h: bad.append((c["n"], k, n, h))
        for k in ("table", "figure"):
            n = t.count("\\begin{" + k + "}"); h = c["count"].get("f:" + k, 0)
            if n != h: bad.append((c["n"], k, n, h))
        vis = re.sub(r'<span class="m">.*?</span>|<div class="dm"[^>]*>.*?</div>|<code>.*?</code>', "", c["body"], flags=re.S)
        for m in re.findall(r"\\[a-zA-Z]+|@@", re.sub("<[^>]+>", "", vis)): bad.append((c["n"], "raw", m))
        if c["missing"]: bad.append((c["n"], "missing label", c["missing"]))
    if aux:
        L = {}
        for f in aux:
            for l, v in re.findall(r"\\newlabel\{([^}]+)\}\{\{((?:[^{}]|\{[^{}]*\})*)\}", open(f, encoding="utf-8", errors="replace").read()): L[l] = re.sub(r"[{}]|\\relax ?", "", v)
        same = diff = 0
        for l, (v, u) in b.labels.items():
            if l in L and l[:4] != "part":
                if L[l] == v: same += 1
                else: diff += 1; bad.append(("label", l, L[l], v))
        print("labels compared with LaTeX:", same, "same", diff, "different;", len(set(b.labels) - set(L)), "not in aux")
    return bad
