#!/usr/bin/env python3
"""Build the website into site/_build from the repository's own data files. Standard library only.

    python site/build.py

Every figure on the site is read from the data, so a new release needs no edits here.
"""
import csv, glob, html, json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT, REPO = "site/_build", "https://github.com/toto171/transmission-design-reference"
BLOB = REPO + "/blob/main/"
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
lib = rows("02_Library/manifest_all.csv"); limits = load("known_limits.json"); book = load("site/book_contents.json")
packs = {(d := load(f))["code"]: dict(d, dir=os.path.basename(os.path.dirname(f))) for f in glob.glob("04_Benchmarks/B*/data.json")}
packs = dict(sorted(packs.items(), key=lambda x: int(x[0][1:])))
checks = [dict(c, sheet=r["sheet"], case=r["benchmark"]) for r in runs for c in r.get("checks", [])]
count = lambda cs: {k: sum(c["status"] == k for c in cs) for k, _, _ in ST}
T = count(checks); public = sum(c["status"] == "PASS" and c.get("public") is not None for c in checks)
readme = open("README.md", encoding="utf-8").read(); version = re.search(r"This is version (\S+)\.\s", readme)[1]; m = re.search(r"([\d,]+) pending values", readme); pending = m[1] if m else None
n0 = lambda n: f"{n:,}"

def page(path, title, body, desc, here="", script=""):
    up = "../" * path.count("/")
    nav = "".join(f'<a href="{up}{h}"{" aria-current=page" if h == here else ""}>{t}</a>' for h, t in
                  [("book.html", "Book"), ("sheets.html", "Sheets"), ("benchmarks.html", "Benchmarks"), ("sources.html", "Sources"), ("limits.html", "Limits")])
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><link rel="icon" href="{up}icon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600&amp;family=Barlow+Semi+Condensed:wght@600;700&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="{up}style.css"></head><body><a class="skip" href="#main">Skip to content</a>
<header><nav aria-label="Main"><b><a href="{up}index.html">Transmission design reference</a></b>{nav}<a href="{REPO}">GitHub</a></nav></header><main id="main">{body}</main>
<footer><p>Version {e(version)}. Code and sheets are under Apache 2.0, the book and other prose under CC BY 4.0. Third-party material is not covered by either. <a href="{BLOB}NOTICE">Read the notice</a>.</p><p>No engineer has independently signed off any sheet. Check anything you intend to build on. <a href="{REPO}/issues">Report an error</a>.</p></footer>{script}</body></html>"""
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="\n").write(doc)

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
limit = lambda x: f'<div class="limit"><h3>{e(", ".join(x["sheets"][:-1]) + " and " * (len(x["sheets"]) > 1) + x["sheets"][-1])}: {e(x["title"])}</h3><p class="small">{e(x["status"])}</p><p>{e(x["text"])}</p><p><b>{e(x["until"])}</b></p></div>'
def checktable(cs, sheet=False):
    h = (["Sheet"] if sheet else []) + ["Check", "Ours", "Compared with", "Tolerance", "Result", "Note"]
    nm = {"PASS": "Pass", "FAIL": "Miss", "NOT_RUN": "Not run", "INFO": "Info"}; o = []
    for c in cs:
        r = ([f'<a href="sheets/{c["sheet"].lower()}.html">{c["sheet"]}</a>'] if sheet else []) + [e(c["case"] + ": " + c["name"]), num(c.get("ours")), num(c.get("public")), e(c.get("tolerance") or ""), nm[c["status"]], e(c.get("note") or "")]
        o.append("<tr>" + "".join(f'<td data-l="{a}">{v}</td>' for a, v in zip(h, r)) + "</tr>")
    return '<div class="scroll" tabindex="0"><table class="stack"><thead><tr>' + "".join(f"<th>{a}</th>" for a in h) + "</tr></thead><tbody>" + "".join(o) + "</tbody></table></div>"

for x in glob.glob(OUT + "/*"): shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
for x in ("book", "workbooks"): os.makedirs(f"{OUT}/{x}", exist_ok=True)
for f in ("style.css", "gearbox.js", "library.js"): shutil.copy("site/" + f, OUT)
open(OUT + "/.nojekyll", "w").close()
open(OUT + "/icon.svg", "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="10" fill="#a80f26"/><circle cx="32" cy="32" r="15" fill="none" stroke="#e9b949" stroke-width="9"/><circle cx="32" cy="32" r="23" fill="none" stroke="#e9b949" stroke-width="7" stroke-dasharray="7.2 7.25"/></svg>')
for f in glob.glob("01_Book/RevB/build/*.pdf"): shutil.copy(f, OUT + "/book/" + ("transmission-design-reference.pdf" if os.path.basename(f) == "main.pdf" else os.path.basename(f)))
MAIN = "book/transmission-design-reference.pdf"; mb = lambda p: f"{os.path.getsize(os.path.join(OUT, p))/1e6:.1f} MB"

# Sheets
purpose, short = {}, {}
for s in cat:
    sid, d = s["id"], "03_Sheets/" + s["folder"]; spec = open(d + "/SPEC.md", encoding="utf-8").read(); body = spec[spec.index("## 1 Purpose"):]
    purpose[sid] = re.search(r"## 1 Purpose\s+(.*?)\n\s*\n", body, re.S)[1].replace("\n", " "); short[sid] = re.split(r"(?<=[a-z)])[:.] ", purpose[sid])[0].rstrip(".") + "."
    cs = [c for c in checks if c["sheet"] == sid]; xl = glob.glob(d + "/*.xlsx"); bt = []
    if xl: shutil.copy(xl[0], OUT + "/workbooks"); bt.append(f'<a class="btn main" href="../workbooks/{e(os.path.basename(xl[0]))}">Download the workbook</a>')
    bt.append(f'<a class="btn" href="{REPO}/tree/main/{d}">Python module and tests</a>')
    link = lambda ids: ", ".join(f'<a href="{i.lower()}.html">{i} {e(S[i]["name"])}</a>' for i in ids if i in S) or "nothing"
    lim = "".join(limit(x) for x in limits["items"] if sid in x["sheets"])
    b = f'<section class="band red"><h1>{e(s["name"])}</h1><p>{inline(purpose[sid])}</p><div class="btns">{"".join(bt)}</div><p class="small">Sheet {sid}, version {e(s["version"])}</p></section>'
    if lim: b += f'<section class="band"><h2>Known faults and open questions</h2><p>{e(limits["state"])}</p>{lim}</section>'
    b += f'<section class="band panel"><div class="cols"><div><h3>Takes from</h3><p>{link(s["inputs_from"])}</p></div><div><h3>Feeds</h3><p>{link(s["outputs_to"])}</p></div></div></section>'
    b += '<section class="band"><h2>Checks</h2>' + (f'{bar(count(cs))}<p style="margin-top:12px">' + ", ".join(f"{count(cs)[k]} {t}" for k, _, t in ST if count(cs)[k]) + f'.</p><details><summary>Show all {len(cs)} checks</summary>{checktable(cs)}</details>' if cs else "<p>This is a register of trends, standards and regulations. It has no benchmark case.</p>") + "</section>"
    b += f'<section class="band spec"><h2 class="top">The method in full</h2><p class="small">From the sheet\'s specification. Codes such as L07-054 are entries in the <a href="../sources.html">source list</a>, and CAL marks are defaults to replace with your own data.</p>{markdown(body[body.index("## 3"):])}</section>'
    page(f"sheets/{sid.lower()}.html", f'{s["name"]} ({sid})', b, short[sid], "sheets.html")
seen = {i for _, g in GROUPS for i in g.split()}; groups = GROUPS + ([("Other", " ".join(i for i in S if i not in seen))] if set(S) - seen else [])
li = lambda i: f'<li><a href="sheets/{i.lower()}.html"><small>{i}</small>{e(S[i]["name"])}</a></li>'
chain = '<div class="cols">' + "".join(f'<div><h3>{g}</h3><ul class="list">{"".join(li(i) for i in ids.split() if i in S)}</ul></div>' for g, ids in groups) + "</div>"
tb = "".join(f'<tr><td data-l="Sheet"><a href="sheets/{i.lower()}.html"><b>{i} {e(S[i]["name"])}</b></a></td><td data-l="What it does">{inline(short[i])}</td><td data-l="Checks">{bar(count([c for c in checks if c["sheet"] == i])) if any(c["sheet"] == i for c in checks) else "register, no case"}</td></tr>' for i in S)
page("sheets.html", "Calculation sheets", f'<section class="band red"><h1>{len(cat)} calculation sheets that hand their results on</h1><p>Each sheet is a written method with its sources, a Python module, tests, and in most cases an Excel workbook with live formulas.</p></section><section class="band">{chain}</section><section class="band panel"><h2>What each one does</h2>{key}<table class="stack"><thead><tr><th>Sheet</th><th>What it does</th><th>Checks</th></tr></thead><tbody>{tb}</tbody></table></section>', f"{len(cat)} transmission calculation sheets with methods, workbooks, code and checks.", "sheets.html")

# Book
rev = {p["part"]: p for p in meta["parts_review"]}; done = [p for p in rev if rev[p]["review_state"].startswith("reviewed")]; bp = ""
for p in book["parts"]:
    state = "Reviewed by an AI reviewer" if p["part"] in done else "Draft, review not finished"
    bp += f'<div><h3>Part {p["part"]}: {e(p["title"])}</h3><p class="small">{state}. <a href="book/Part{p["part"]}.pdf">Part as PDF</a>, {mb("book/Part" + p["part"] + ".pdf")}</p><ul class="list">' + "".join(f'<li><a href="{MAIN}#page={c["page"]}"><small>{e(c["n"])}</small>{e(c["title"])}</a></li>' for c in p["chapters"]) + "</ul></div>"
pend = f" Parts VI to IX still carry {pending} pending values, marked in orange." if pending else ""
page("book.html", "The book", f'<section class="band red"><h1>A {book["pages"]}-page book on how transmissions are designed</h1><p>It starts with what a transmission is for and ends with the architectures compared. Numbers carry their source, and where two sources disagree the book gives both readings.</p><div class="btns"><a class="btn main" href="{MAIN}">Open the whole book</a></div><p class="small">PDF, {mb(MAIN)}. Chapter links below open it at the right page.</p></section><section class="band"><p>Parts {done[0]} to {done[-1]} have been through an AI review. The later parts are drafts.{pend}</p><div class="cols">{bp}</div></section>', f'A {book["pages"]}-page open book on transmission design, by part and chapter.', "book.html")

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
    page(f"gearboxes/{code.lower()}.html", d["name"], f'<section class="band red"><h1>{e(d["name"])}</h1><p>{e(d["type"][0].upper() + d["type"][1:])}.</p><p class="small">Benchmark pack {code}, {len(d["values"])} entries</p></section><section class="band"><h2>Data</h2><table class="stack"><thead><tr><th>Item</th><th>Value</th><th>Source</th><th>Confidence</th><th>Note</th></tr></thead><tbody>{v}</tbody></table></section><section class="band panel"><h2>Sources</h2><ul class="list docs">{sl}</ul></section>', f'Published data on the {d["name"]}, with sources.', "benchmarks.html")
pl = "".join(f'<li><a href="gearboxes/{c.lower()}.html"><small>{c}</small>{e(d["name"])}</a></li>' for c, d in packs.items())
miss = [c for c in checks if c["status"] == "FAIL"]
page("benchmarks.html", "Benchmarks", f'<section class="band red"><h1>{T["PASS"]} checks pass, {T["FAIL"]} miss, and the misses stay in view</h1><p>The sheets are run against published data, measurements and worked examples. A miss is recorded with its suspected cause. No default is adjusted to make one pass.</p></section><section class="band"><h2>All {len(checks)} checks</h2>{bar(T)}<div style="height:16px"></div>{key}<p>Of the {T["PASS"]} passes, {public} compare with a published value or worked example. The other {T["PASS"]-public} test a range, a rule or the sheet\'s own consistency, which is weaker evidence.</p></section><section class="band panel"><h2>Gear ratios of seven real gearboxes</h2><p>Each dot is a gear, without the final drive, on a logarithmic scale. Equal gaps mean the same percentage change in engine speed at each shift. The dashed line is direct drive. The number on the right is the spread, first gear divided by top.</p><div class="ladder">{lad}</div></section><section class="band"><h2>The {len(packs)} benchmark packs</h2><p>Published data on real transmissions and couplings, each value with its source and how far to trust it.</p><ul class="list">{pl}</ul></section><section class="band panel"><h2>The {len(miss)} misses</h2>{checktable(miss, True)}</section>', f'{len(checks)} benchmark checks on transmission calculations, including every miss.', "benchmarks.html")

# Sources
coll = {}
for d in lib: coll[d["collection"]] = coll.get(d["collection"], 0) + 1
nice = lambda c: re.sub(r"^\d+_", "", c).replace("_", " ").replace("-", " ").capitalize().replace("awd", "AWD").replace("Awd", "AWD").replace(" amt", " AMT").replace(" nvh", " NVH").replace(" ais ", " AIS ").replace(" arai", " ARAI").replace("india ", "India ")
OPEN = {"public_domain": "public domain", "self_archived": "author's copy", "open_access": "open access", "free_from_rightsholder": "free from the publisher or maker", "licensed": "licensed", "grey_redistribution": "redistribution unclear"}
json.dump([{"i": d["id"], "t": d["title"], "a": d["authors"][:160], "y": d["year"], "u": d["url"] if http(d["url"]) else "", "o": OPEN.get(d["openness"], ""), "c": d["collection"]} for d in lib], open(OUT + "/library.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
op = "".join(f'<option value="{e(c)}">{e(nice(c))} ({n})</option>' for c, n in coll.items())
page("sources.html", "Sources", f'<section class="band red"><h1>{n0(len(lib))} source documents, linked where they live</h1><p>Papers, theses, standards guides, patents and maker data behind the book and sheets. Nothing is copied here: each entry links to its publisher, author or archive.</p></section><section class="band"><div class="find"><label>Search by title, author, year or ID<input id="q" type="search" placeholder="synchroniser"></label><label>Collection<select id="coll"><option value="">All collections</option>{op}</select></label></div><p id="count" role="status">Loading the list</p><ul id="docs" class="list docs"></ul><p style="margin-top:20px"><button id="more" hidden>Show more</button></p><p class="small">The full list is also a <a href="{BLOB}02_Library/manifest_all.csv">CSV file</a>. {sum(not http(d["url"]) for d in lib)} entries have no link.</p></section>', f"Search the {n0(len(lib))} documents behind the transmission design reference.", "sources.html", '<script src="library.js"></script>')

# Limits
page("limits.html", "Limits", f'<section class="band red"><h1>What you should not trust yet</h1><p>Use this as a reference to think with and to check against. It is not a substitute for a qualified engineer\'s judgement on a part that someone will rely on.</p></section><section class="band"><div class="cols"><div><h3>No independent sign-off</h3><p>No engineer has independently signed off any sheet. The reviews so far were done by an AI reviewer, and much of the writing and code was produced with AI.</p></div><div><h3>Later parts are drafts</h3><p>Parts {done[0]} to {done[-1]} of the book have been reviewed. The others have not been through a full review.{pend}</p></div><div><h3>Defaults need your data</h3><p>Values marked CALIBRATE, or named CAL in a sheet, are starting points. Replace them with your own test or supplier data.</p></div><div><h3>Some checks miss or have not run</h3><p>{T["FAIL"]} checks miss their tolerance and {T["NOT_RUN"]} have not been run, mostly because the data is not public. <a href="benchmarks.html">See them</a>.</p></div></div></section>' + (f'<section class="band panel"><h2>Known faults and open questions</h2><p>{e(limits["state"])}</p>{"".join(limit(x) for x in limits["items"])}</section>' if limits["items"] else "") + f'<section class="band"><h2>If you find an error</h2><p>Say where it is, what it should be, and which source shows it. If you design transmissions for a living, checking one sheet against a case you know would help more than anything else.</p><div class="btns"><a class="btn" href="{REPO}/issues/new">Report an error</a><a class="btn" href="{BLOB}CONTRIBUTING.md">How to contribute</a><a class="btn" href="{BLOB}00_Charter/ERRATA.md">Error log</a></div></section>', "Known limits and review state of the transmission design reference.", "limits.html")

# Home
b1 = packs["B1"]["values"]["ratios_Camaro_SS_2018_EU"]["value"]; tq = next(r["inputs"]["T_max"]["value"] for r in runs if r["benchmark"] == "B1" and "Camaro SS" in r["application"] and r["inputs"].get("T_max"))
box = e(json.dumps({"ratios": b1, "torque": tq}))
hero = f'''<section class="band red hero"><h1>An open reference for designing vehicle transmissions</h1><p>A {book["pages"]}-page book, {len(cat)} calculation sheets, benchmark data and {n0(len(lib))} linked sources, free to read, run and correct.</p>
<canvas id="box" data-box="{box}" role="img" aria-label="Side view of a six-speed layshaft gearbox. The gears carrying torque are shown in brass."></canvas>
<div class="shift"><div class="gears" role="group" aria-label="Choose a gear">{"".join(f'<button value="{i+1}" aria-pressed="{str(i == 0).lower()}">{i+1}</button>' for i in range(len(b1)))}</div><label><span>Input speed: <b id="rpm-v" class="num">3,000 rpm</b></span><input id="rpm" type="range" min="1000" max="6000" step="100" value="3000"></label><button id="run">Pause</button>
<dl class="read num"><div><dt>Ratio</dt><dd id="r-i">{b1[0]:.2f} : 1</dd></div><div><dt>Output speed</dt><dd id="r-n">{3000/b1[0]:,.0f} rpm</dd></div><div><dt>Output torque</dt><dd id="r-t">{tq*b1[0]:,.0f} N m</dd></div></dl></div>
<p id="r-p" style="margin:14px 0 6px" role="status">Torque goes down to the countershaft, along it, and up through the gear 1 pair.</p><p class="small">Ratios of the <a href="gearboxes/b1.html">Tremec TR-6060</a> in the Camaro SS, at {tq} N m input, before losses. Gear sizes follow the ratios, the layout is a sketch, and the motion is slowed down.</p></section>'''
it = lambda h, n, t, p: f'<a href="{h}"><span class="num">{n}</span><span><h3>{t}</h3><p>{p}</p></span></a>'
home = hero + '<section class="band"><div class="parts">' + it("book.html", book["pages"], "The book, in pages", f'{sum(c["n"].isdigit() for p in book["parts"] for c in p["chapters"])} chapters, from ratio selection and gear rating to dual clutches, variators, e-axles and drag racing.') + it("sheets.html", len(cat), "Calculation sheets", "Ratios, gears, shafts, bearings, synchronisers, clutches, hydraulics, losses, noise and cost. Each has its method, code and tests.") + it("benchmarks.html", len(checks), "Checks against data and worked examples", f'{T["PASS"]} pass, {T["FAIL"]} miss, {T["NOT_RUN"]} have not been run and {T["INFO"]} are for information. The misses are listed with their suspected causes.') + it("sources.html", n0(len(lib)), "Source documents", "Searchable, and linked to where each one is published.") + "</div></section>"
home += f'<section class="band panel"><h2>Start from the part you are designing</h2>{chain}</section><section class="band"><h2>Read this before you use a number</h2><p>No engineer has independently signed off any sheet. The reviews so far were done by an AI reviewer, and the later parts of the book are drafts.' + (f' Version {e(version)} has known faults or open questions in sheets {", ".join(sorted({s for x in limits["items"] for s in x["sheets"]}))}, and several err on the unsafe side.' if limits["items"] else "") + '</p><div class="btns"><a class="btn main" href="limits.html">See the known faults and limits</a></div></section>'
page("index.html", "Transmission design reference", home, f'An open reference for designing vehicle transmissions: a {book["pages"]}-page book, {len(cat)} calculation sheets, benchmark data and {n0(len(lib))} linked sources.', "index.html", '<script src="gearbox.js"></script>')
print("built", sum(len(f) for _, _, f in os.walk(OUT)), "files,", sum(os.path.getsize(os.path.join(r, x)) for r, _, f in os.walk(OUT) for x in f) // 10**6, "MB;", dict(T), "public", public)
