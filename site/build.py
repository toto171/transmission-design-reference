#!/usr/bin/env python3
"""Build the website into site/_build from the repository's own data files. Standard library only.

    python site/build.py [output folder]

Numbers are read from the data, so a new release needs no edits here. The plain-language text for each sheet and
the routes on the home page are in guides.py, the book converter is book.py, and the home page drawing is hero.py.
"""
import csv, glob, html, json, os, re, shutil, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.environ.get("TDR_ROOT") or os.path.dirname(HERE); os.chdir(ROOT)
import book as tex, checkbook, guides, hero
OUT, REPO = (sys.argv[1] if len(sys.argv) > 1 else "site/_build"), "https://github.com/toto171/transmission-design-reference"
SITE = "https://toto171.github.io/transmission-design-reference/"
BLOB = REPO + "/blob/main/"; UP = ""
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.19.8/dist/katex.min"
GROUPS = [("Targets and loads", "S01 S02"), ("Gears, planetaries and final drive", "S03 S04 S05 S08 S14"),
          ("Shafts, bearings, housing and materials", "S06 S07 S22 S23 S24"), ("Clutches, synchronisers and converter", "S09 S10 S11 S12 S13"),
          ("Hydraulics, variator and EV reducer", "S15 S16 S17"), ("Losses, heat, oil and noise", "S18 S19 S20 S21"), ("Validation, cost and roadmap", "S25 S26 S27")]
LADDER = [("B1", "Tremec TR-6060, Camaro SS", "ratios_Camaro_SS_2018_EU"), ("B2", "Honda Civic Type R", "ratios"), ("B5", "Porsche 7-speed PDK", "ratios"),
          ("B5", "Porsche 8-speed PDK, 911", "ratios_8speed_PDK_911_992_2"), ("B3", "ZF 8HP70", "ratios_8HP70_icct"), ("B4", "Ford 10R80", "ratios"), ("B7", "Jatco CVT8, pulleys only", "jf016e_pulley_ratio_range")]
ST = [("PASS", "g", "pass"), ("FAIL", "f", "miss their tolerance"), ("NOT_RUN", "x", "not run yet"), ("INFO", "i", "information only")]

e = lambda s: html.escape(str(s), quote=True)
load = lambda p: json.load(open(p, encoding="utf-8"))
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig", newline="")))
http = lambda u: bool(re.match(r"https?://", u or ""))
num = lambda v: "" if v is None else (f"{v:.4g}" if isinstance(v, float) else e(v))
def val(v):
    if isinstance(v, dict): return "<br>".join(f"{e(k)}: {val(x)}" for k, x in v.items())
    if isinstance(v, list): return "; ".join(val(x) if isinstance(x, (dict, list)) else e(x) for x in v)
    return "not public" if v is None else e(v)

cat = load("03_Sheets/sheets_catalogue.json")["sheets"]; S = {s["id"]: s for s in cat}
meta = load("00_Charter/index.json")["meta"]; runs = load("04_Benchmarks/benchmarks.json")["runs"]
lib = rows("02_Library/manifest_all.csv"); limits = load(os.environ.get("TDR_LIMITS", "known_limits.json")); book = load("site/book_contents.json")
packs = {(d := load(f))["code"]: dict(d, dir=os.path.basename(os.path.dirname(f))) for f in glob.glob("04_Benchmarks/B*/data.json")}
packs = dict(sorted(packs.items(), key=lambda x: int(x[0][1:])))
checks = [dict(c, sheet=r["sheet"], case=r["benchmark"]) for r in runs for c in r.get("checks", [])]
count = lambda cs: {k: sum(c["status"] == k for c in cs) for k, _, _ in ST}
T = count(checks); public = sum(c["status"] == "PASS" and c.get("public") is not None for c in checks)
readme = open("README.md", encoding="utf-8").read(); version = re.search(r"This is version (\S+)\.\s", readme)[1]; m = re.search(r"([\d,]+) pending values", readme); pending = m[1] if m else None
n0 = lambda n: f"{n:,}"


for k, x in enumerate(limits["items"]): x["id"] = "fault-" + tex.slug(x["title"])[:40].strip("-")
bysheet = lambda sid: [x for x in limits["items"] if sid in x["sheets"]]
LOGO = '<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="16" fill="none" stroke="#b3122a" stroke-width="9"/><circle cx="32" cy="32" r="25" fill="none" stroke="#b3122a" stroke-width="8" stroke-dasharray="7.85 7.85"/></svg>'
pages, search = [], []
plain = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r'<span class="m">.*?</span>|<div class="dm".*?</div>|<span class="(?:rc|cal|src|no)".*?</span>|<a class="seq.*?</a>', " ", h, flags=re.S)))).strip()

GREEK = dict(mu="\u03bc", alpha="\u03b1", beta="\u03b2", omega="\u03c9", rho="\u03c1", eta="\u03b7", nu="\u03bd", Delta="\u0394", epsilon="\u03b5", varepsilon="\u03b5", times="\u00d7", Lambda="\u039b", lambda_="\u03bb", gamma="\u03b3", theta="\u03b8")
def flat(h):
    """a heading with its symbols as plain text"""
    def sym(m):
        t = re.sub(r"\\(?:mathrm|text|mathit)\b|\\[,;! ]", "", m[1]); t = re.sub(r"\\([A-Za-z]+)", lambda g: GREEK.get(g[1], g[1]), t)
        return re.sub(r"[\\{}$_]", "", t)
    return plain(re.sub(r'<span class="m">(.*?)</span>', sym, h))

def page(path, title, body, desc, here="", script="", math=False, robots=""):
    up = "../" * path.count("/"); body = body.replace("{UP}", up); desc = re.sub(r"\s+", " ", desc)[:300]
    nav = "".join(f'<a href="{up}{h}"{" aria-current=page" if h == here else ""}>{t}</a>' for h, t in [("book.html", "Book"), ("sheets.html", "Sheets"), ("benchmarks.html", "Benchmarks"), ("sources.html", "Sources"), ("limits.html", "Limits")])
    k = f'<link rel="stylesheet" href="{KATEX}.css" integrity="sha384-Se7Zxd1Bn8rBN7OauHpSpPwjW3Whv2867nTAvv3RoPfTC/u3d6bPh4dMe9HpXi7g" crossorigin="anonymous">' if math else ""
    kj = f'<script defer id="katex" src="{KATEX}.js" integrity="sha384-VVL6UGC6kQ++b9yjM/rz1o3O3gW50Ikpf0jLI0326AjIL9ZJfO6m1jiuXDMkB5he" crossorigin="anonymous"></script>' if math else ""
    sf = f'<form class="sf" role="search" action="{up}search.html"><input name="q" type="search" aria-label="Search the book and sheets" placeholder="Search"><button>Go</button></form>' if path not in ("search.html", "index.html") else ""
    full = title if path == "index.html" else title + " | Transmission design reference"
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(full)}</title><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><link rel="canonical" href="{SITE}{"" if path == "index.html" else path}"><link rel="icon" href="{up}icon.svg"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600&amp;family=Barlow+Semi+Condensed:wght@600;700&amp;family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="{up}style.css">{k}</head><body><a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{up}index.html">{LOGO}Transmission design reference</a><nav aria-label="Main">{nav}<a class="gh" href="{REPO}">GitHub</a></nav>{sf}</header><main id="main">{body}</main>
<footer><p>No engineer has independently signed off any sheet. Check anything you intend to build on. <a href="{up}limits.html">Known faults and limits</a>. <a href="{REPO}/issues">Report an error</a>. <a href="{REPO}">Code and data on GitHub</a>.</p><p>Version {e(version)}. Code and sheets are under Apache 2.0, the book and other prose under CC BY 4.0. Third-party material is not covered by either. <a href="{BLOB}NOTICE">Read the notice</a>.</p></footer>{kj}<script defer src="{up}site.js"></script>{script}</body></html>"""
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(doc); pages.append(path)

def inline(s):
    parts = re.split(r"(`[^`]+`)", s); o = []
    for p in parts:
        if p.startswith("`") and len(p) > 2: o.append(f"<code>{e(p[1:-1])}</code>"); continue
        p = e(p); p = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', p); p = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", p); o.append(p)
    return "".join(o)
def markdown(t):
    o, para, lst = [], [], None
    def flush():
        nonlocal para, lst
        if para: o.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst: o.append(f"</{lst}>"); lst = None
    L = t.split("\n"); i = 0
    while i < len(L):
        l = L[i]; s = l.strip()
        if s.startswith("```"):
            flush(); j = i + 1
            while j < len(L) and not L[j].strip().startswith("```"): j += 1
            o.append('<div class="scroll"><pre><code>' + e("\n".join(L[i+1:j])) + "</code></pre></div>"); i = j + 1; continue
        if h := re.match(r"(#+)\s+(.*)", l): flush(); k = min(4, len(h[1])); o.append(f"<h{k}>{inline(re.sub(r'^[0-9]+ ', '', h[2]))}</h{k}>")
        elif s.startswith("|"):
            flush(); tb = []
            while i < len(L) and L[i].strip().startswith("|"): tb.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", L[i].strip().strip("|"))]); i += 1
            hd = tb[0]; bd = [r for r in tb[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            o.append('<div class="scroll" tabindex="0"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in hd) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in bd) + "</tbody></table></div>"); continue
        elif b := re.match(r"\s*(?:[-*]|(\d+)\.)\s+(.*)", l):
            k = "ol" if b[1] else "ul"
            if para or lst != k: flush(); o.append(f'<ol start="{b[1]}">' if b[1] else "<ul>"); lst = k
            x = [b[2]]
            while i + 1 < len(L) and L[i+1].strip() and not re.match(r"\s*(?:[-*]|\d+\.)\s|\||#|```", L[i+1].lstrip()): i += 1; x.append(L[i].strip())
            o.append("<li>" + inline(" ".join(x)) + "</li>")
        elif not s: flush()
        else:
            if lst: flush()
            para.append(s)
        i += 1
    flush(); return "\n".join(o)

def bar(c):
    lab = ", ".join(f"{c[k]} {t}" for k, _, t in ST if c[k])
    return f'<div class="bar" role="img" aria-label="{lab}" title="{lab}">' + "".join(f'<i class="{k2}" style="flex:{c[k]}"></i>' for k, k2, _ in ST if c[k]) + "</div>"
key = '<ul class="key">' + "".join(f'<li><i class="{c}"></i><b class="num">{T[k]}</b>{t}</li>' for k, c, t in ST) + "</ul>"
names = lambda x: ", ".join(x["sheets"][:-1]) + " and " * (len(x["sheets"]) > 1) + x["sheets"][-1]
limit = lambda x: f'<div class="limit" id="{x["id"]}"><h3>{e(names(x))}: {e(x["title"])}</h3><p class="small">{e(x["status"])}</p><p>{e(x["text"])}</p><p><b>{e(x["until"])}</b></p></div>'
def checktable(cs, sheet=False):
    h = (["Sheet"] if sheet else []) + ["Check", "Ours", "Compared with", "Tolerance", "Result", "Note"]
    nm = {"PASS": "Pass", "FAIL": "Miss", "NOT_RUN": "Not run", "INFO": "Info"}; o = []
    for c in cs:
        r = ([f'<a href="{UP}sheets/{c["sheet"].lower()}.html">{c["sheet"]}</a>'] if sheet else []) + [e(c["case"] + ": " + c["name"]), num(c.get("ours")), num(c.get("public")), e(c.get("tolerance") or ""), nm[c["status"]], e(c.get("note") or "")]
        o.append("<tr>" + "".join(f'<td data-l="{a}">{v}</td>' for a, v in zip(h, r)) + "</tr>")
    return '<div class="scroll" tabindex="0"><table class="stack"><thead><tr>' + "".join(f"<th>{a}</th>" for a in h) + "</tr></thead><tbody>" + "".join(o) + "</tbody></table></div>"


brief = lambda x: f'<div class="limit" id="{x["id"]}"><h3>{e(x["title"])}</h3><p>{e(x["until"])}</p><details><summary>What is wrong</summary><p>{e(x["text"])}</p><p class="small">{e(x["status"])}. Affects {e(names(x))}.</p></details></div>'
os.makedirs(OUT, exist_ok=True)
for x in glob.glob(OUT + "/*"): shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
for x in ("book", "workbooks", "figures"): os.makedirs(f"{OUT}/{x}", exist_ok=True)
for f in ("style.css", "site.js", "home.js", "search.js", "library.js"): shutil.copy(f"{HERE}/{f}", OUT)
for f in glob.glob(HERE + "/figures/*.svg"): shutil.copy(f, OUT + "/figures")
open(OUT + "/.nojekyll", "w").close(); open(OUT + "/icon.svg", "w").write(LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '))
for f in glob.glob("01_Book/RevB/build/*.pdf"): shutil.copy(f, OUT + "/book/" + ("transmission-design-reference.pdf" if os.path.basename(f) == "main.pdf" else os.path.basename(f)))
MAIN = "book/transmission-design-reference.pdf"; mb = lambda p: f"{os.path.getsize(os.path.join(OUT, p))/1e6:.1f} MB"

# Book chapters
faults = {}
for x in limits["items"]:
    for q in x.get("equations", []): faults.setdefault(q, []).append(x)
cited = [r for f in glob.glob("02_Library/*/cited_not_held.csv") for r in rows(f)]; idk = lambda r: r.get("id") or next(iter(r.values()))
B = tex.Book({**{idk(r): dict(id=idk(r), title=r.get("title", ""), url=r.get("official_url", "")) for r in cited}, **{d["id"]: d for d in lib}}, faults, {i: s["name"] for i, s in S.items()}); CH = B.convert()
bad = checkbook.check(B, CH)
if bad: sys.exit("book conversion failed its checks:\n" + "\n".join(map(str, bad[:20])))
chapter = {c["n"]: c for c in CH}; pdfpage = {c["n"]: c["page"] for p in book["parts"] for c in p["chapters"]}
rev = {p["part"]: p for p in meta["parts_review"]}; done = [p for p in rev if rev[p]["review_state"].startswith("reviewed")]
state = lambda p: "Reviewed by an AI reviewer" if p in done else "Draft, review not finished"
for f in {f for c in CH for f in c["figs"]}:
    if not os.path.exists(f"{OUT}/figures/{f}.svg"): sys.exit("figure missing: " + f)
cname = lambda c: f'Chapter {c["n"]}' if c["n"].isdigit() else f'Appendix {c["n"]}'
for k, c in enumerate(CH):
    body = c["body"]
    if c["n"] == "A":
        t = open("03_Sheets/NOTATION.md", encoding="utf-8").read(); body += '<div class="ui spec">' + markdown(t[t.index("## 1 "):]) + "</div>"
    if c["n"] == "D": body += f'<p>The full list, with search and links, is on the <a href="../sources.html">sources page</a>.</p>'
    fl = [x for x in limits["items"] if c["n"] in x.get("chapters", [])]; note = ""
    if fl: note = '<section class="warnbox ui"><h2>Known faults that touch this chapter</h2><ul>' + "".join(f'<li><a href="../limits.html#{x["id"]}">{e(names(x))}: {e(x["title"])}</a>.{" " + e(x["book"][c["n"]]) if c["n"] in x.get("book", {}) else ""}</li>' for x in fl) + "</ul></section>"
    toc = "".join(f'<li class="l{l}"><a href="#{a}">{h}</a></li>' for l, a, n, h in c["toc"])
    sh = sorted(c["sheets"], key=lambda i: -c["sheets"][i])[:6]
    shl = f'<p class="ui small">Sheets used here: {", ".join(f"""<a href="../sheets/{i.lower()}.html">{i} {e(S[i]["name"])}</a>""" for i in sorted(sh))}.</p>' if sh and c["n"].isdigit() else ""
    pn = lambda d, w: f'<a href="{d["url"]}"><span>{w}</span>{cname(d)}: {d["title"]}</a>' if d else "<i></i>"
    mk = '<button id="marks" aria-pressed="false">Show recomputation marks</button>' if c["count"].get("m:rc") else ""
    b = f'<div class="wrap read" style="padding-block:0"><aside class="toc ui">{f"<details open><summary>In this chapter</summary><nav aria-label=Chapter><ol>{toc}</ol></nav></details>" if toc else ""}</aside><article class="prose"><p class="crumb ui"><a href="../book.html#part-{c["part"]}">Part {c["part"]}: {c["ptitle"]}</a>, {cname(c).lower()}</p><h1>{c["title"]}</h1><p class="ui small">{state(c["part"])}. No engineer has signed it off. <a href="transmission-design-reference.pdf#page={pdfpage.get(c["n"], 1)}">Read it in the PDF</a>.</p>{note}{shl}{f"<div class=btns>{mk}</div>" if mk else ""}{body}<div class="pn ui">{pn(CH[k-1] if k else None, "Previous")}{pn(CH[k+1] if k + 1 < len(CH) else None, "Next")}</div></article></div>'
    first = plain(re.search(r"<p>(.*?)</p>", body, re.S)[1]) if "<p>" in body else c["title"]
    page("book/" + c["url"], html.unescape(re.sub("<[^>]+>", "", c["title"])), b, first, "book.html", math=True)
    if c["n"] == "A": body = c["body"]
    cuts = [(m.start(), m[1], flat(re.sub(r"<small>.*?</small>", "", m[2]))) for m in re.finditer(r'<h[23] id="([^"]+)">(.*?)</h[23]>', body, re.S)]
    seg = [(0, "", "")] + cuts; ti = flat(c["title"])
    for j, (at, a, h) in enumerate(seg):
        x = plain(re.sub(r"^<h[23].*?</h[23]>", "", body[at: seg[j+1][0] if j + 1 < len(seg) else None], flags=re.S))
        if len(x) > 40: search.append(dict(t=h or ti, k=f"{cname(c)}: {ti}" if h else cname(c), u=f'book/{c["url"]}' + (f"#{a}" if a else ""), x=x))
bp = ""
for p in B.parts:
    cs = [c for c in CH if c["part"] == p["n"]]; n = sum(c["count"].get("b:workedexample", 0) for c in cs if c["n"].isdigit())
    bp += f'<section class="part" id="part-{p["n"]}"><div><h2>Part {p["n"]}: {p["title"]}</h2><p class="small">{state(p["n"])}.{f" {n} worked examples." if n else ""}<br><a href="book/Part{p["n"]}.pdf">This part as PDF</a>, {mb("book/Part" + p["n"] + ".pdf")}</p></div><ul class="list">' + "".join(f'<li><a href="book/{c["url"]}"><small class="num">{c["n"]}</small><span>{c["title"]}</span></a></li>' for c in cs) + "</ul></section>"
pend = f" Parts VI to IX still carry {pending} pending values, marked in orange." if pending else ""
learn = '<ol class="learn">' + "".join(f'<li><a href="book/{chapter[n]["url"]}"><span class="num">{n}</span><span><b>{chapter[n]["title"]}</b><small>{e(t)}</small></span></a></li>' for n, t in guides.LEARN) + "</ol>"
legend = '<ul class="list"><li><span class="seq">S09.5</span> This equation is built into sheet S09. Follow it to the sheet.</li><li><span class="pend">[S16: pending]</span> A sheet will replace this value. Until then it is a draft.</li><li><span class="cal">[calibrate: S09]</span> A default. Use your own test or supplier data.</li><li><span class="src">[Stockinger 2020, p.248]</span> Where the statement comes from, linked.</li></ul>'
page("book.html", "The book", f'<section class="wrap top"><h1>How transmissions are designed, in {sum(c["n"].isdigit() for c in CH)} chapters</h1><p class="ask">It starts with why a vehicle needs gears and ends with every type compared. Where two sources disagree, you see both.</p><div class="btns"><a class="btn main" href="book/{CH[0]["url"]}">Start at chapter 1</a><a class="btn" href="{MAIN}">Whole book as PDF, {mb(MAIN)}</a></div></section><section class="wrap" style="padding-top:0"><p>Parts {done[0]} to {done[-1]} have been through an AI review. The later parts are drafts.{pend}</p>{bp}</section><section class="wrap panel"><div class="two"><div><h2>New to transmissions?</h2><p>Read these six first. They need no gear theory, and each one stands on its own.</p>{learn}</div><div><h2>Marks in the text</h2>{legend}</div></div></section>', "An open book on transmission design, by part and chapter, to read online or as a PDF.", "book.html")

# Sheets
purpose, short = {}, {}
def spectable(body, n):
    m = re.search(rf"(?m)^## {n} [^\n]*\n(.*?)(?=^## )", body, re.S); L = [l for l in (m[1] if m else "").split("\n") if l.strip().startswith("|")]
    return [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))] for l in L if not re.fullmatch(r"[|\s:-]+", l.strip())]
subs = lambda h: "".join(x if x.startswith("<") else re.sub(r"([A-Za-z\u0370-\u03ff\u0394]{1,3}[\u0300-\u036f\u20d0-\u20ff]?)_((?:k\+1|[A-Za-z0-9\u0370-\u03ff]+|,(?=[A-Za-z0-9\u0370-\u03ff]))+)(?![_\w(])", r"\1<sub>\2</sub>", x) for x in re.split(r"(<code>.*?</code>|<[^>]+>)", h))      # F_t becomes F with a subscript
def iotable(r, want):
    if len(r) < 2: return ""
    ix = [k for k, h in enumerate(r[0]) if h in want]; h = [r[0][k] for k in ix]
    row = lambda c: "<tr>" + "".join(f'<td data-l="{e(r[0][k])}">{(subs if r[0][k] == "Symbol" else str)(inline(c[k])) if k < len(c) else ""}</td>' for k in ix) + "</tr>"
    t = lambda x: f'<table class="stack"><thead><tr>{"".join(f"<th>{e(a)}</th>" for a in h)}</tr></thead><tbody>{"".join(map(row, x))}</tbody></table>'
    return t(r[1:6]) + (f'<details><summary>{len(r) - 6} more</summary>{t(r[6:])}</details>' if len(r) > 6 else "")
def runcase(sid):
    """the benchmark run with the most comparisons against a published value"""
    R = [r for r in runs if r["sheet"] == sid]; n = lambda r: sum(c["status"] == "PASS" and c.get("public") is not None for c in r["checks"])
    R = [r for r in R if n(r)]; 
    if not R: return ""
    r = max(R, key=n); num1 = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    i = [(k, v) for k, v in r["inputs"].items() if isinstance(v, dict) and num1(v.get("value"))][:8]; c = [c for c in r["checks"] if c.get("public") is not None and num1(c.get("ours"))]
    it = "".join(f'<tr><td>{e(k.replace("_", " "))}</td><td class="r num">{num(v["value"])} {e(v.get("unit") or "") if v.get("unit") != "-" else ""}</td></tr>' for k, v in i)
    ct = "".join(f'<tr><td>{e(x["name"])}</td><td class="r num">{num(x["ours"])}</td><td class="r num">{num(x["public"])}</td><td>{ {"PASS": "Pass", "FAIL": "Miss", "INFO": "Info", "NOT_RUN": "Not run"}[x["status"]]}</td></tr>' for x in c[:8])
    return f'<section><h2>A case you can follow</h2><p>{e(r["application"])}{f""" (<a href="../gearboxes/{r["benchmark"].lower()}.html">benchmark {r["benchmark"]}</a>)""" if r["benchmark"] in packs else ""}.</p>' + (f'<h3>What went in</h3><div class="scroll" tabindex="0"><table><tbody>{it}</tbody></table></div>' if it else "") + f'<h3>What came out</h3><div class="scroll" tabindex="0"><table><thead><tr><th>Result</th><th class="r">Sheet</th><th class="r">Published</th><th>Check</th></tr></thead><tbody>{ct}</tbody></table></div></section>'
same = lambda t: re.sub(r"\\begin\{\w+\}|\\end\{\w+\}|\\[,;! ]|[&\s]|[.,;]$", "", re.sub(r"[.,;]\s*(?=\\end|$)", "", t))      # the same equation printed in two chapters
group = {i: g for g, ids in GROUPS for i in ids.split()}; order = [i for _, ids in GROUPS for i in ids.split()] + [i for i in S if i not in group]
for s in cat:
    sid, d = s["id"], "03_Sheets/" + s["folder"]; spec = open(d + "/SPEC.md", encoding="utf-8").read(); body = spec[spec.index("## 1 Purpose"):]; low = sid.lower()
    purpose[sid] = re.search(r"## 1 Purpose\s+(.*?)\n\s*\n", body, re.S)[1].replace("\n", " "); g = guides.SHEETS.get(sid) or (s["name"], purpose[sid], None, None)
    cs = [c for c in checks if c["sheet"] == sid]; xl = glob.glob(d + "/*.xlsx"); bt = ""
    if xl: shutil.copy(xl[0], OUT + "/workbooks"); bt += f'<a class="btn main" href="../workbooks/{e(os.path.basename(xl[0]))}">Download the Excel workbook</a>'
    bt += f'<a class="btn" href="{REPO}/tree/main/{d}">Python code and tests</a>'; F = bysheet(sid)
    steps = [re.sub(r"[.]$", "", re.sub(r"\s*\((?:[A-Z][^()]*\d[^()]*|refinement loop|summary|index, to S26|for S25)\)", "", m[1].replace("`", ""))) for m in re.finditer(r"(?m)^\d+\. \*\*(.{3,110}?)\*\*", body)]
    b = f'<section class="wrap top"><p class="crumb"><a href="../sheets.html">Sheets</a>, {e(group.get(sid, "other")).lower()}</p><h1>{e(s["name"])}</h1><p class="ask">{e(g[0])}</p><div class="btns">{bt}</div></section><div class="wrap shgrid" style="padding-top:10px"><div>'
    if F: b += f'<section class="warnbox" aria-label="Known faults"><h2>{"Known faults in this version" if any("Confirmed" in x["status"] for x in F) else "Open questions in this version"}</h2>{"".join(brief(x) for x in F)}</section>'
    b += f'<section><h2>How it works</h2><p>{e(g[1])}</p>' + (f'<h3>The steps</h3><ol class="steps">{"".join(f"<li><span>{inline(x)}</span></li>" for x in steps)}</ol>' if steps else "") + "</section>"
    # equations: typeset where the book prints them, otherwise in the sheet's own plain text
    eqs = ""
    for q in s["equations"]:
        q = re.match(r"S\d\d\.\d+[a-z]?", q)[0]; E0 = B.eqs.get(q); m = re.search(r"(?m)^[ \t]*(?:- )?\(" + re.escape(q) + r"\)\s*(.*(?:\n(?![ \t]*(?:\(S\d|\d+\.|#|-|\||$)).*)*)", body); t = re.sub(r"\s+", " ", m[1]) if m else ""; 
        if not (E0 or t): continue
        bd = "".join(f'<p class="fault">Known fault: {e(x["title"])}. <a href="#{x["id"]}">What to do</a></p>' for x in faults.get(q, []))
        if E0: x = "".join(f'<div class="eq"><div class="dm" tabindex="0">{e(y["tex"])}</div></div>' for y in {same(y["tex"]): y for y in E0}.values()); w = ", ".join({(y["ch"], y["sec"]): f'<a href="../{y["url"]}">chapter {y["ch"]}{", section " + e(y["sec"]) if y["sec"] else ""}</a>' for y in reversed(E0)}[k] for k in dict.fromkeys((y["ch"], y["sec"]) for y in E0)); x += f'<p class="small">Explained in {w}.</p>'
        else: x = f"<pre>{subs(inline(t))}</pre>"
        eqs += f'<div id="{q}"><span class="id num">{q}</span><div>{x}{bd}</div></div>'
    if eqs: b += f'<section><h2>The equations</h2><div class="eqs">{eqs}</div><p class="small">Symbols are listed under the inputs below and in the <a href="../book/appendix-a-notation.html">notation list</a>.</p></section>'
    I, O = spectable(body, 3), spectable(body, 4)
    if I and sid != "S27": b += f'<section><h2>What you put in</h2>{iotable(I, ("Symbol", "Name", "Unit", "Typical"))}</section>'
    if O and sid != "S27": b += f'<section><h2>What you get</h2>{iotable(O, ("Symbol", "Name", "Unit"))}</section>'
    shown = False
    if g[3] and sid not in guides.NO_EXAMPLE:
        x = [x for x in B.examples if g[3] in plain(x["title"])]
        if len(x) != 1: sys.exit(f"{sid}: worked example '{g[3]}' matches {len(x)}")
        x = x[0]; loc = lambda h: re.sub(r' id="[^"]*"', "", re.sub(r'href="(?!https?:|\.\./|#)', 'href="../book/', re.sub(r'href="#', f'href="../book/{x["url"][5:].split("#")[0]}#', h))); fx = loc(x["body"])
        if not x["ids"] & faults.keys(): shown = True; b += f'<section><h2>A worked example</h2><aside class="box workedexample prose" style="max-width:none"><p class="boxh"><span>From <a href="../{x["url"]}">chapter {x["ch"]}</a></span>{loc(x["title"])}</p>{fx}</aside></section>'
    if not shown and sid not in guides.NO_EXAMPLE: b += runcase(sid)      # never an example that uses an equation with a known fault
    b += '<section><h2>How it has been checked</h2>' + (f'{bar(count(cs))}<p style="margin-top:12px">' + ", ".join(f"{count(cs)[k]} {t}" for k, _, t in ST if count(cs)[k]) + f'. {sum(c["status"] == "PASS" and c.get("public") is not None for c in cs)} of the passes compare with a published value.</p><details><summary>Show all {len(cs)} checks</summary>{checktable(cs)}</details>' if cs else "<p>This is a register, so it has no calculation to check.</p>") + "</section></div>"
    link = lambda ids: "<ul>" + "".join(f'<li><a href="{i.lower()}.html">{i} {e(S[i]["name"])}</a></li>' for i in ids if i in S) + "</ul>" if ids else "<p>Nothing.</p>"
    rd = [c for c in CH if c["n"].isdigit() and sid in c["sheets"]]; rd = sorted(rd, key=lambda c: (-(int(c["n"]) == g[2]), -c["sheets"][sid]))[:4]
    b += f'<aside class="side"><h3>Read about it</h3><ul>{"".join(f"""<li><a href="../book/{c["url"]}">{c["n"]}. {c["title"]}</a></li>""" for c in rd) or "<li>Not covered in the book.</li>"}</ul><h3>Takes results from</h3>{link(s["inputs_from"])}<h3>Passes results to</h3>{link(s["outputs_to"])}<h3>Full method</h3><p><a href="{low}-method.html">The complete specification</a>, with every rule, default and source.</p><p class="small">Sheet {sid}, version {e(s["version"])}</p></aside></div>'
    page(f"sheets/{low}.html", f'{s["name"]} ({sid})', b, g[0] + " " + g[1], "sheets.html", math=bool(eqs))
    page(f"sheets/{low}-method.html", f'{sid} full method', f'<section class="wrap top"><p class="crumb"><a href="{low}.html">{e(s["name"])}</a></p><h1>{e(s["name"])}: the full method</h1><p>This is the sheet\'s specification as written for its developers. Codes such as L07-054 are entries in the <a href="../sources.html">source list</a>, and CAL marks are defaults to replace with your own data.</p>' + (f'<div class="warnbox"><p>This version has known faults or open questions: ' + "; ".join(f'<a href="{low}.html#{x["id"]}">{e(x["title"])}</a>' for x in F) + ".</p></div>" if F else "") + f'</section><section class="wrap spec">{markdown(body[body.index("## 3"):])}</section>', f'The complete specification of sheet {sid}.', "sheets.html")
    search.append(dict(t=s["name"], k="Sheet", u=f"sheets/{low}.html", x=f'{sid}. {g[0]} {g[1]} {purpose[sid]} Steps: {", ".join(steps)}'))
sl = lambda i: f'<li><span class="num">{i}</span><a href="sheets/{i.lower()}.html">{e(S[i]["name"])}</a><p>{e(guides.SHEETS[i][0]) if i in guides.SHEETS else inline(purpose[i])}{" <b class=pend>Known fault</b>" if any("Confirmed" in x["status"] for x in bysheet(i)) else ""}</p>{bar(count([c for c in checks if c["sheet"] == i])) if any(c["sheet"] == i for c in checks) else "<span class=small>register</span>"}</li>'
gl = "".join(f'<section class="wrap" style="padding-block:20px"><h2>{h}</h2><ul class="sheetlist">{"".join(sl(i) for i in ids.split() if i in S)}</ul></section>' for h, ids in GROUPS) + ("".join(f'<section class="wrap"><h2>Other</h2><ul class="sheetlist">{"".join(sl(i) for i in S if i not in group)}</ul></section>') if set(S) - set(group) else "")
page("sheets.html", "Calculation sheets", f'<section class="wrap top"><h1>{len(cat)} calculations, in the order a design needs them</h1><p class="ask">Each sheet answers one question and passes its result to the next. Most come as an Excel workbook with live formulas, and all as Python code with tests.</p>{key}</section>{gl}', f"{len(cat)} transmission calculation sheets with methods, workbooks, code and checks.", "sheets.html")

# Benchmarks
import math
LO, HI = math.log(.33), math.log(6.4); pos = lambda r: f"{100*(math.log(r)-LO)/(HI-LO):.2f}%"; lad = ""
for code, name, k in LADDER:
    r = packs.get(code, {}).get("values", {}).get(k, {}).get("value")
    if not isinstance(r, list): continue
    hi, lo = max(r), min(r)
    dots = (f'<span class="r" style="left:{pos(lo)};right:calc(100% - {pos(hi)})"></span>' if code == "B7" else "") + "".join(f'<span tabindex="0" class="o{" e" if x in (hi, lo) else ""}" style="left:{pos(x)}" data-v="{x:g}" role="img" aria-label="{"gear " + str(n+1) + ", " if code != "B7" else ""}ratio {x:g}"></span>' for n, x in enumerate(r))
    lad += f'<div><a href="gearboxes/{code.lower()}.html">{e(name)}</a><div class="track"><span class="one" style="left:{pos(1)}"></span>{dots}</div><b class="num">{hi/lo:.1f}</b></div>'
for code, d in packs.items():
    src = rows(f'04_Benchmarks/{d["dir"]}/sources.csv')
    v = "".join(f'<tr><td data-l="Item">{e(k.replace("_", " "))}</td><td data-l="Value">{val(x.get("value"))} {e(x.get("unit") or "") if x.get("unit") not in ("-", None) and x.get("value") is not None else ""}</td><td data-l="Source">{e(x.get("source") or "")}</td><td data-l="Confidence">{e(x.get("confidence") or "")}</td><td data-l="Note">{e(x.get("note") or "")}</td></tr>' for k, x in d["values"].items() if isinstance(x, dict))
    sl = "".join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a><span>{e(s["source_id"])}, {e(s["publisher_or_author"])}</span></li>' if http(s["url"]) else f'<li><b>{e(s["title"])}</b><span>{e(s["source_id"])}, {e(s["publisher_or_author"])}</span></li>' for s in src)
    page(f"gearboxes/{code.lower()}.html", d["name"], f'<section class="wrap top"><h1>{e(d["name"])}</h1><p>{e(d["type"][0].upper() + d["type"][1:])}.</p><p class="small">Benchmark pack {code}, {len(d["values"])} entries</p></section><section class="wrap"><h2>Data</h2><table class="stack"><thead><tr><th>Item</th><th>Value</th><th>Source</th><th>Confidence</th><th>Note</th></tr></thead><tbody>{v}</tbody></table></section><section class="wrap panel"><h2>Sources</h2><ul class="list docs">{sl}</ul></section>', f'Published data on the {d["name"]}, with sources.', "benchmarks.html")
pl = "".join(f'<li><a href="gearboxes/{c.lower()}.html"><small>{c}</small>{e(d["name"])}</a></li>' for c, d in packs.items())
miss = [c for c in checks if c["status"] == "FAIL"]
page("benchmarks.html", "Benchmarks", f'<section class="wrap top"><h1>{T["PASS"]} checks pass, {T["FAIL"]} miss, and the misses stay in view</h1><p>The sheets are run against published data, measurements and worked examples. A miss is recorded with its suspected cause. No default is adjusted to make one pass.</p></section><section class="wrap"><h2>All {len(checks)} checks</h2>{bar(T)}<div style="height:16px"></div>{key}<p>Of the {T["PASS"]} passes, {public} compare with a published value or worked example. The other {T["PASS"]-public} test a range, a rule or the sheet\'s own consistency, which is weaker evidence.</p></section><section class="wrap panel"><h2>Gear ratios of seven real gearboxes</h2><p>Each dot is a gear, without the final drive, on a logarithmic scale. Equal gaps mean the same percentage change in engine speed at each shift. The dashed line is direct drive. The number on the right is the spread, first gear divided by top.</p><div class="ladder">{lad}</div></section><section class="wrap"><h2>The {len(packs)} benchmark packs</h2><p>Published data on real transmissions and couplings, each value with its source and how far to trust it.</p><ul class="list">{pl}</ul></section><section class="wrap panel"><h2>The {len(miss)} misses</h2>{checktable(miss, True)}</section>', f'{len(checks)} benchmark checks on transmission calculations, including every miss.', "benchmarks.html")

# Sources
coll = {}
for d in lib: coll[d["collection"]] = coll.get(d["collection"], 0) + 1
nice = lambda c: re.sub(r"^\d+_", "", c).replace("_", " ").replace("-", " ").capitalize().replace("awd", "AWD").replace("Awd", "AWD").replace(" amt", " AMT").replace(" nvh", " NVH").replace(" ais ", " AIS ").replace(" arai", " ARAI").replace("india ", "India ")
OPEN = {"public_domain": "public domain", "self_archived": "author's copy", "open_access": "open access", "free_from_rightsholder": "free from the publisher or maker", "licensed": "licensed", "grey_redistribution": "redistribution unclear"}
json.dump([{"i": d["id"], "t": d["title"], "a": d["authors"][:160], "y": d["year"], "u": d["url"] if http(d["url"]) else "", "o": OPEN.get(d["openness"], ""), "c": d["collection"]} for d in lib], open(OUT + "/library.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
op = "".join(f'<option value="{e(c)}">{e(nice(c))} ({n})</option>' for c, n in coll.items())
page("sources.html", "Sources", f'<section class="wrap top"><h1>{n0(len(lib))} source documents, linked where they live</h1><p>Papers, theses, standards guides, patents and maker data behind the book and sheets. Nothing is copied here: each entry links to its publisher, author or archive.</p></section><section class="wrap"><div class="find ui"><label>Search by title, author, year or ID<input id="q" type="search" placeholder="synchroniser"></label><label>Collection<select id="coll"><option value="">All collections</option>{op}</select></label></div><p id="count" role="status">Loading the list</p><ul id="docs" class="list docs"></ul><p style="margin-top:20px"><button id="more" hidden>Show more</button></p><p class="small">The full list is also a <a href="{BLOB}02_Library/manifest_all.csv">CSV file</a>. {sum(not http(d["url"]) for d in lib)} entries have no link.</p></section>', f"Search the {n0(len(lib))} documents behind the transmission design reference.", "sources.html", '<script src="library.js"></script>')


for c, d in packs.items(): search.append(dict(t=d["name"], k="Real gearbox", u=f"gearboxes/{c.lower()}.html", x=f'{d["type"]}. Published data: ' + ", ".join(k.replace("_", " ") for k in d["values"])))
# Limits
page("limits.html", "Limits", f'<section class="wrap top"><h1>What you should not trust yet</h1><p class="ask">Use this to think with and to check against. It does not replace a qualified engineer\'s judgement on a part that someone will rely on.</p></section>' + (f'<section class="wrap panel"><h2>Known faults and open questions</h2><p>{e(limits["state"])}</p>{"".join(limit(x) for x in limits["items"])}</section>' if limits["items"] else "") + f'<section class="wrap"><div class="cols"><div><h3>No independent sign-off</h3><p>No engineer has independently signed off any sheet. The reviews so far were done by an AI reviewer, and much of the writing and code was produced with AI.</p></div><div><h3>Later parts are drafts</h3><p>Parts {done[0]} to {done[-1]} of the book have been reviewed. The others have not been through a full review.{pend}</p></div><div><h3>Defaults need your data</h3><p>Values marked calibrate, or named CAL in a sheet, are starting points. Replace them with your own test or supplier data.</p></div><div><h3>Some checks miss or have not run</h3><p>{T["FAIL"]} checks miss their tolerance and {T["NOT_RUN"]} have not been run, mostly because the data is not public. <a href="benchmarks.html">See them</a>.</p></div></div></section><section class="wrap panel"><h2>If you find an error</h2><p>Say where it is, what it should be, and which source shows it. If you design transmissions for a living, checking one sheet against a case you know would help more than anything else.</p><div class="btns"><a class="btn main" href="{REPO}/issues/new">Report an error</a><a class="btn" href="{BLOB}CONTRIBUTING.md">How to contribute</a><a class="btn" href="{BLOB}00_Charter/ERRATA.md">Error log</a></div></section>', "Known limits and review state of the transmission design reference.", "limits.html")

# Search
json.dump(search, open(OUT + "/search.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
page("search.html", "Search", '<section class="wrap"><h1>Search</h1><form class="find" role="search"><label>Search the book, sheets and gearboxes<input id="q" name="q" type="search"></label></form><p id="count" role="status"></p><ul id="hits"></ul><p class="small">To find a paper or standard, use the <a href="sources.html">source list</a>.</p></section>', "Search the book, the calculation sheets and the gearbox data.", script='<script defer src="search.js"></script>')

# Home
b1 = packs["B1"]["values"]["ratios_Camaro_SS_2018_EU"]["value"]; tq = next(r["inputs"]["T_max"]["value"] for r in runs if r["benchmark"] == "B1" and "Camaro SS" in r["application"] and r["inputs"].get("T_max"))
parts = [(n, t, s.split(), c.split()) for n, t, s, c in guides.PARTS]
svg = hero.draw(b1, parts, lambda s: f"sheets/{s[0].lower()}.html")
bom = "".join(f'<li data-p="{n}"><a href="sheets/{s[0].lower()}.html"><span class="num">{n}</span>{e(t)}</a></li>' for n, t, s, c in parts)
gb = "".join(f'<button value="{i+1}" aria-pressed="{str(i == 0).lower()}">{i+1}</button>' for i in range(len(b1)))
def route(t, s, c): s, c = s.split(), c.split(); return f'<li><a href="sheets/{s[0].lower()}.html">{e(t)}</a><span><a href="book/{chapter[c[0]]["url"]}">chapter {c[0]}</a></span></li>'
HOMEWARN = lambda x: f'<p class="fault">Known fault: <a href="limits.html#{x["id"]}">{e(x["title"])}</a>.</p>'      # limits with a "home" field also show under that route
routes = "".join(f'<section><h3>{h}</h3><ul>{"".join(route(*x) for x in L)}</ul>{"".join(HOMEWARN(x) for x in limits["items"] if x.get("home") == h)}</section>' for h, L in guides.TASKS)
fs = sorted({s for x in limits["items"] for s in x["sheets"]}); cf = sum("Confirmed" in x["status"] for x in limits["items"])
home = f'''<section class="wrap hero"><div class="lead"><h1>Design a vehicle transmission, with every step shown</h1><div><p>A free, open book and {len(cat)} calculation sheets, checked against real gearboxes.</p><form class="sf" role="search" action="search.html"><input name="q" type="search" aria-label="Search the book and sheets" placeholder="Try: synchroniser cone angle"><button>Search</button></form></div></div>
<div class="dwg"><div data-box="{e(json.dumps({"ratios": b1, "torque": tq}))}">{svg}
<div class="shift"><div class="gears" role="group" aria-label="Choose a gear">{gb}</div><p id="say" role="status"></p></div><p class="small" style="margin:10px 0 0;max-width:none">The red line is the path of the torque. Ratios are those of the <a href="gearboxes/b1.html">Tremec TR-6060</a> in the Camaro SS, and gear sizes follow from them. The layout is a sketch.</p></div><div><h2 style="font-size:22px;margin:0 0 .4em">Pick the part you are working on</h2><ul class="bom">{bom}</ul></div></div></section>
<section class="wrap"><h2>What do you need to do?</h2><div class="routes">{routes}</div><p><a href="sheets.html">All {len(cat)} sheets</a>, each with its method, equations, workbook and checks.</p></section>
<section class="wrap panel"><div class="two"><div><h2>Learning how they work?</h2><p>Start with these six chapters. They read online, with the formulas and worked examples in place.</p>{learn}<p><a href="book.html">All {sum(c["n"].isdigit() for c in CH)} chapters</a></p></div><div><h2>How far can you trust it?</h2><p>The sheets run against published data, measurements and worked examples. {T["PASS"]} checks pass and {T["FAIL"]} miss. The misses stay on show.</p>{bar(T)}<p style="margin-top:12px"><a href="benchmarks.html">See every check</a></p>''' + (f'''<div class="warnbox" style="margin-top:26px"><h3>Read this before you use a number</h3><p>No engineer has independently signed off any sheet. Version {e(version)} has {cf} confirmed faults, and several err on the unsafe side. The sheets with a fault or an open question are {", ".join(fs)}.</p><p><a class="btn main" href="limits.html">See the faults and what to do</a></p></div>''' if limits["items"] else '<p>No engineer has independently signed off any sheet. <a href="limits.html">Read the limits</a>.</p>') + f'''</div></div></section>
<section class="wrap"><div class="cols"><div><h3>Gear ratios and data of {len(packs)} real units</h3><p>From a Tremec six-speed to the Porsche PDK, with the source of every value. <a href="benchmarks.html">Compare them</a></p></div><div><h3>{n0(len(lib))} sources, searchable</h3><p>Papers, theses, patents and maker data, linked where they are published. <a href="sources.html">Search the sources</a></p></div><div><h3>Yours to use and correct</h3><p>Everything is open source. If you know a case that tests a sheet, we want it. <a href="{BLOB}CONTRIBUTING.md">How to contribute</a></p></div></div></section>'''
page("index.html", "Transmission design reference", home, f'Design a vehicle transmission with every step shown: a free, open book, {len(cat)} calculation sheets, and data on real gearboxes.', "index.html", '<script defer src="home.js"></script>')
open(OUT + "/sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in pages) + "</urlset>")
print("built", sum(len(f) for _, _, f in os.walk(OUT)), "files,", sum(os.path.getsize(os.path.join(r, x)) for r, _, f in os.walk(OUT) for x in f) // 10**6, "MB;", dict(T), "public", public)
