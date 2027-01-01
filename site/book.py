"""Convert the book's LaTeX source to HTML. Standard library only.

The book uses a small, fixed set of commands (revb.sty). Anything this file does not know stops the build,
so a new command cannot slip through as raw text. Formulas are left in TeX for KaTeX to draw in the browser.
"""
import csv, glob, html, os, re, unicodedata
SRC = "01_Book/RevB/"
E = lambda s: html.escape(s, quote=True)
ACC = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302", "~": "\u0303", "c": "\u0327", "v": "\u030c", "k": "\u0328", "=": "\u0304"}
SYM = {"textdegree": "°", "textmu": "µ", "texteuro": "€", "ldots": "…", "dots": "…", "S": "§", "quad": "\u2003", "qquad": "\u2003", "textasciitilde": "~",
       "ie": "that is", "o": "ø", "O": "Ø", "ss": "ß", "l": "ł", "aa": "å", "ae": "æ", "i": "ı", "mu": "µ", "textbackslash": "\\", "cdot": "·"}
SKIP0 = {"centering", "small", "footnotesize", "scriptsize", "raggedright", "arraybackslash", "noindent", "smallskip", "medskip", "bigskip", "toprule", "bottomrule",
         "normalfont", "sffamily", "itshape", "bfseries", "revbstricttrue", "clearpage", "newpage", "endhead", "endfirsthead", "endfoot", "endlastfoot", "hfill", "relax", "normalsize", "protect", "sloppy", "upshape", "hline"}
SKIPARG = {"addcontentsline": 3, "markboth": 2, "setlength": 2, "vspace": 1, "setcounter": 2, "hspace": 1, "vspace*": 1, "pagestyle": 1, "thispagestyle": 1, "renewcommand": 2, "addtocounter": 2, "phantomsection": 0, "cmidrule": 1, "color": 1}
BOX = {"keyidea": "Key idea", "workedexample": "Worked example", "conflict": "Where the sources disagree", "erratum": "Erratum", "caution": "Note"}
MATHENV = ("equation", "align", "gather")
MARKS = ("rc", "sheq", "pend", "calib", "src", "srcs", "nosrc", "std", "sheet")
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")[:60]

def strip_comments(t):
    out = []
    for l in t.split("\n"):
        m = re.search(r"(?<!\\)(?:\\\\)*%", l)
        if m:
            c = l[:m.end() - 1]
            if not c.strip(): continue
            out.append(c + "\x00")          # a comment also swallows the line end
        else: out.append(l)
    return "\n".join(out).replace("\x00\n", "").replace("\x00", "")

def group(t, i):
    """t[i] is '{': return the content and the index after the matching brace."""
    d, j = 0, i
    while j < len(t):
        c = t[j]
        if c == "\\": j += 2; continue
        if c == "{": d += 1
        elif c == "}":
            d -= 1
            if not d: return t[i+1:j], j + 1
        j += 1
    raise ValueError("unbalanced brace: " + t[i:i+80])
def ws(t, i):
    while i < len(t) and t[i] in " \t\n": i += 1
    return i
def arg(t, i):
    i = ws(t, i)
    if t[i] == "{": return group(t, i)
    if t[i] == "\\": m = re.match(r"\\([a-zA-Z]+|.)", t[i:]); return m[0], i + len(m[0])
    return t[i], i + 1
def opt(t, i):
    j = ws(t, i)
    if j < len(t) and t[j] == "[":
        d = 0
        for k in range(j, len(t)):
            if t[k] in "{[": d += 1
            elif t[k] in "}]":
                d -= 1
                if not d: return t[j+1:k], k + 1
    return None, i
def env_end(t, name, i):
    d = 1
    for m in re.finditer(r"\\(begin|end)\{" + re.escape(name) + r"\}", t[i:]):
        d += 1 if m[1] == "begin" else -1
        if not d: return i + m.start(), i + m.end()
    raise ValueError("no end for " + name)
def split_top(t, sep):
    """Split at sep ('&' or '\\\\') outside braces, environments and math."""
    parts, d, e, last, i = [], 0, 0, 0, 0
    while i < len(t):
        if t.startswith("\\begin{", i): e += 1; i += 7; d += 1; continue
        if t.startswith("\\end{", i): e -= 1; i += 5; d += 1; continue
        if sep == "\\\\" and t.startswith("\\\\", i) and not d and not e:
            parts.append(t[last:i]); i += 2
            m = re.match(r"\*?\s*\[[^\]]*\]", t[i:]); i += len(m[0]) if m else 0; last = i; continue
        c = t[i]
        if c == "\\": i += 2; continue
        if c == "{": d += 1
        elif c == "}": d -= 1
        elif c == sep and not d and not e: parts.append(t[last:i]); last = i + 1
        i += 1
    parts.append(t[last:]); return parts

def svgsize(f):
    """width and height of a figure, so the page does not jump when it loads"""
    try: m = re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ([\d.]+)"', open(f"{os.path.dirname(os.path.abspath(__file__))}/figures/{f}.svg", encoding="utf-8").read(900))
    except OSError: return ""
    return f' width="{float(m[1]):.0f}" height="{float(m[2]):.0f}"' if m else ""
class Book:
    def __init__(s, lib, faults, sheetname):
        s.lib, s.faults, s.sheetname = lib, faults, sheetname       # library id -> row; equation id -> notice; sheet id -> name
        s.srcs = dict(re.findall(r"\\defsrc\{((?:[^{}]|\{[^{}]*\})*)\}\{([^}]*)\}", open(SRC + "citations.tex", encoding="utf-8").read()))
        s.labels, s.eqs, s.examples, s.index, s.used = {}, {}, [], [], {}
        s.stats = {}
        s.parts = []
        for p in sorted(glob.glob(SRC + "parts/p*.tex")):
            t = strip_comments(open(p, encoding="utf-8").read()); title = re.search(r"\\part\{(.*?)\}", t)[1]; lab = re.search(r"\\label\{(part:\w+)\}", t)
            s.parts.append(dict(n=(lab[1][5:] if lab else ""), title=title, files=re.findall(r"\\input\{([^}]+)\}", t), raw=t))
    # ---- marks
    def src(s, key, loc):
        i = s.srcs.get(key); d = s.lib.get(i or "")
        lab = s.inl(key) + (", " + s.inl(loc) if loc.strip() else "")
        if not i: return f'{lab} <b class="warn">source not identified</b>'
        u = d and re.match(r"https?://", d["url"] or "") and d["url"]
        to = u or (f"{s.up}gearboxes/{i.split('-')[0].lower()}.html" if re.match(r"B\d+-S", i) else f"{s.up}sources.html?q={i}")
        return f'<a href="{E(to)}" title="{E(i + (": " + d["title"] if d else ""))}">{lab}</a>'
    def mark(s, c, a):
        s.count["m:" + c] = s.count.get("m:" + c, 0) + 1
        if c == "src": return f' <span class="src">[{s.src(*a)}]</span>'
        if c == "srcs":
            o, i, t = [], 0, a[0]
            for m in re.finditer(r"\\one(?=\{)", t):
                o.append(s.inl(t[i:m.start()])); k, j = group(t, m.end()); l, i = group(t, j); o.append(s.src(k, l))
            return f' <span class="src">[{"".join(o) + s.inl(t[i:])}]</span>'
        if c == "nosrc": return ' <span class="src warn">[source? none given in the earlier edition]</span>'
        if c == "std": return ' <span class="src">[standard practice, no source held]</span>'
        if c == "rc": return f' <span class="rc" title="Recomputed for this book, row {E(a[0])}">[recomputed, {E(a[0])}]</span>'
        if c == "pend": return f'{s.inl(a[1])} <span class="pend" title="Waiting for sheet {a[0]}">[{a[0]}: pending]</span>'
        if c == "calib": return f' <span class="cal" title="A default to replace with your own data">[calibrate: {a[0]}{", " + E(a[1].replace(chr(92) + "_", "_")) if a[1].strip() else ""}]</span>'
        if c == "sheet": return s.sheetlink(a[0], a[0])
        if c == "sheq":
            f = s.faults.get(a[0]); return f' <a class="seq{" bad" if f else ""}" href="{s.up}sheets/{a[0][:3].lower()}.html"{" title=" + chr(34) + E("Known fault in this version: " + f[0]["title"]) + chr(34) if f else ""}>{E(a[0])}</a>'
    def sheetlink(s, sid, text):
        m = re.match(r"S\d\d", sid)
        if not m or m[0] not in s.sheetname: return E(text)
        s.here.setdefault(m[0], 0); s.here[m[0]] += 1
        return f'<a class="sh" href="{s.up}sheets/{m[0].lower()}.html" title="{E(s.sheetname[m[0]])}">{E(text)}</a>'
    NARG = {"src": 2, "srcs": 1, "rc": 1, "sheq": 1, "pend": 2, "calib": 2, "nosrc": 0, "std": 0, "sheet": 1}
    def pull(s, t):
        """Take the book's marks out of a formula; return the clean TeX and the marks as HTML."""
        o, marks, i = [], [], 0
        for m in iter(lambda: re.compile(r"\\(" + "|".join(MARKS) + r")(?![a-zA-Z])").search(t, i), None):
            o.append(t[i:m.start()]); i = m.end(); a = []
            for _ in range(s.NARG[m[1]]): x, i = group(t, ws(t, i)); a.append(x)
            if m[1] == "pend": o.append(a[1].strip("$")); a = [a[0], ""]
            marks.append((m[1], a))
        o.append(t[i:]); r = "".join(o)
        r = re.sub(r"\\(?:text|mbox)\{\s*\}", "", r); r = re.sub(r"(?:\\[,;!]|\\q?quad|~|\s)+(?=[.,;]?\s*$)", "", r)
        r = re.sub(r"\\ensuremath\b", "", r)
        return r.strip(), "".join(s.mark(c, a) for c, a in marks)
    def math(s, t):
        x, mk = s.pull(t)
        if not x: return mk
        if re.fullmatch(r"[\d.,]+", x): return x + mk
        s.count["math"] = s.count.get("math", 0) + 1
        return f'<span class="m">{E(x)}</span>{mk}'
    def display(s, env, t):
        star = env.endswith("*"); base = env.rstrip("*")
        own = []; labs = re.findall(r"\\label\{([^}]*)\}", t); ids = re.findall(r"\\sheq\{([^}]*)\}", t); idattr, nos = "", []
        if base == "equation" or env == "[":
            x, mk = s.pull(re.sub(r"\\label\{[^}]*\}", "", t)); x = x.replace("\\notag", "").rstrip(" .,") + ("" if not re.search(r"[.,]$", x) else x[-1])
            if not star and env != "[": s.neq += 1; nos = [f"{s.ch}.{s.neq}"]
            for l in labs: s.lab(l, nos[0] if nos else "", "eq-" + (nos[0] if nos else l))
        else:
            rows = split_top(t, "\\\\"); o, mk, grp, gid = [], "", [], []
            for r in rows:
                if not r.strip(): continue
                ls = re.findall(r"\\label\{([^}]*)\}", r); nt = star or "\\notag" in r or "\\nonumber" in r
                x, k = s.pull(re.sub(r"\\label\{[^}]*\}|\\notag|\\nonumber", "", r)); mk += k; grp.append(x); gid += re.findall(r"\\sheq\{([^}]*)\}", r)
                if not nt: own.append((grp, gid)); grp, gid = [], []      # the rows up to a number belong together
                if not nt: s.neq += 1; n = f"{s.ch}.{s.neq}"; nos.append(n); x += f" \\tag{{{n}}}"; [s.lab(l, n, "eq-" + nos[0]) for l in ls]
                else: x += " \\notag"
                o.append(x)
            own.append((grp, gid)); x = f"\\begin{{{base}}}" + "\\\\ ".join(o) + f"\\end{{{base}}}"
        s.count["display"] = s.count.get("display", 0) + 1
        i = f' id="eq-{nos[0]}"' if nos else ""; no = f'<span class="no">({nos[0]})</span>' if nos and base == "equation" else ""
        f = list({k["id"]: k for q in ids for k in s.faults.get(q, [])}.values())
        inner = {"align": "aligned", "gather": "gathered"}.get(base)
        row = {q: (f"\\begin{{{inner}}}" + "\\\\ ".join(g) + f"\\end{{{inner}}}") for g, qs in own for q in qs} if inner else {}
        for q in ids: s.eqs.setdefault(q, []).append(dict(tex=row.get(q, x), no=nos[0] if nos else "", url=f"book/{s.url}" + (f"#eq-{nos[0]}" if nos else ""), ch=s.ch, sec=s.sect))
        nt = "".join(f'<p class="fault"><b>Known fault in this version.</b> {E(k["title"])}. <a href="{s.up}limits.html#{k["id"]}">What to do</a></p>' for k in f)
        return f'<div class="eq"{i}><div class="dm" tabindex="0">{E(x)}</div>{no}{"<div class=marks>" + mk + "</div>" if mk.strip() else ""}</div>{nt}'
    def lab(s, l, text, anchor): s.labels[l] = (text, f"{s.url}#{anchor}" if anchor else s.url)
    def ref(s, l):
        if l in s.labels:
            x, u = s.labels[l]; return f'<a href="{s.up if 0 else ""}{u if not u.startswith(s.url + "#") else u[len(s.url):]}">{x or "this section"}</a>'
        s.missing.add(l); return "??"
    # ---- inline text
    def inl(s, t): return s.run(t, True)
    def run(s, t, inline=False):
        o, i, para = [], 0, []
        buf = []
        def text(x):
            x = E(x).replace("---", "\u2014").replace("--", "\u2013").replace("``", "\u201c").replace("&#x27;&#x27;", "\u201d").replace("&#x27;", "\u2019").replace("`", "\u2018").replace("~", "\u00a0")
            return x
        def endp():
            x = "".join(buf).strip(); buf.clear()
            if x: o.append(x if inline else f"<p>{x}</p>")
        block = lambda h: (endp(), o.append(h)) if not inline else buf.append(h)
        n = len(t)
        while i < n:
            m = re.compile(r"[\\${}]|\n[ \t]*\n").search(t, i)
            if not m: buf.append(text(t[i:])); break
            buf.append(text(t[i:m.start()])); i = m.start(); c = t[i]
            if c == "\n":
                i = m.end()
                if inline: buf.append(" ")
                else: endp()
                continue
            if c in "{}":
                if c == "{":
                    g, j = group(t, i); k = re.match(r"\s*\\color\{(\w+)\}", g)
                    cls = {"pendOrange": "pend", "calViolet": "cal", "srcGrey": "src"}.get(k[1]) if k else None
                    x = s.run(g[k.end():] if k else g, True) if "\\begin{" not in g else (endp() or s.run(g, False))
                    buf.append(f'<span class="{cls}">{x}</span>' if cls else x); i = j
                else: raise ValueError("stray } near " + t[max(0, i-60):i+20])
                continue
            if c == "$":
                j = i + 1
                while t[j] != "$" or t[j-1] == "\\": j += 1
                buf.append(s.math(t[i+1:j])); i = j + 1; continue
            m = re.match(r"\\([a-zA-Z]+\*?|.|\n)", t[i:], re.S); c = m[1]; i += len(m[0])
            if c == "begin": name, i = group(t, i); a, b = env_end(t, name, i); h = s.env(name, t[i:a]); i = b; block(h); continue
            if c == "[": j = t.index("\\]", i); block(s.display("[", t[i:j])); i = j + 2; continue
            if c == "(": j = t.index("\\)", i); buf.append(s.math(t[i:j])); i = j + 2; continue
            if c in ("%", "&", "$", "#", "_", "{", "}"): buf.append(E(c)); continue
            if c == ",": buf.append("\u202f"); continue
            if c in (" ", "\n", ";", ":"): buf.append(" "); continue
            if c in ("-", "/", "!"): continue
            if c == "\\":
                k, i = opt(t, i); buf.append("<br>"); continue
            if c in MARKS:
                a = []
                for _ in range(s.NARG[c]): x, i = group(t, ws(t, i)); a.append(x)
                h = s.mark(c, a)
                if c == "sheet" or (c == "sheq"): h = h.strip()
                elif buf and buf[-1].endswith("\u202f"): buf[-1] = buf[-1][:-1]
                buf.append(h); continue
            if c in ACC and not (c.isalpha() and i < n and t[i] not in "{ "):
                x, i = arg(t, i); x = {"\\i": "i", "\\j": "j"}.get(x, x); buf.append(E(unicodedata.normalize("NFC", x[:1] + ACC[c] + x[1:]))); continue
            if c.isalpha() or c[:-1].isalpha():
                if c in SKIPARG:
                    if c == "renewcommand": _, i = arg(t, i); _, i = arg(t, i); continue
                    for _ in range(SKIPARG[c]): _, i = arg(t, i)
                    continue
                if c in ("emph", "textit"): x, i = arg(t, i); buf.append(f"<em>{s.inl(x)}</em>"); continue
                if c == "textbf": x, i = arg(t, i); buf.append(f"<strong>{s.inl(x)}</strong>"); continue
                if c == "texttt": x, i = arg(t, i); buf.append(f"<code>{s.inl(x)}</code>"); continue
                if c == "textsuperscript": x, i = arg(t, i); buf.append(f"<sup>{s.inl(x)}</sup>"); continue
                if c in ("text", "mbox", "textrm", "textsf"): x, i = arg(t, i); buf.append(s.inl(x)); continue
                if c == "textcolor": k, i = arg(t, i); x, i = arg(t, i); buf.append(f'<span class="src">{s.inl(x)}</span>'); continue
                if c == "verb": d = t[i]; j = t.index(d, i + 1); buf.append(f"<code>{E(t[i+1:j])}</code>"); i = j + 1; continue
                if c == "unit": x, i = arg(t, i); buf.append("\u202f" + (E(x) if re.fullmatch(r"[A-Za-z/%]+", x) else s.math(f"\\mathrm{{{x}}}"))); continue
                if c == "ensuremath": x, i = arg(t, i); buf.append("·" if x == "\\cdot" else s.math(x)); continue
                if c == "texorpdfstring": x, i = arg(t, i); _, i = arg(t, i); buf.append(s.inl(x)); continue
                if c == "partref": x, i = arg(t, i); buf.append(f"Part\u00a0{s.inl(x)}"); continue
                if c in ("ref", "eqref"): x, i = arg(t, i); r = s.ref(x); buf.append(f"({r})" if c == "eqref" else r); continue
                if c == "label":
                    x, i = arg(t, i); s.lab(x, s.cur[0], s.cur[1]); continue
                if c in ("section", "subsection", "section*", "subsection*", "chapter", "chapter*", "subsubsection*"):
                    _, i = opt(t, i); x, i = arg(t, i); endp(); o.append(s.head(c, x)); continue
                if c == "revAfig":
                    f, i = arg(t, i); w, i = arg(t, i); f = os.path.splitext(f)[0]; s.figs.add(f); block(f'<img src="{s.up}figures/{f}.svg" alt="@@ALT@@" loading="lazy"{svgsize(f)}>'); continue
                if c == "caption": _, i = opt(t, i); x, i = arg(t, i); s.capt = x; continue
                if c == "captionof": k, i = arg(t, i); x, i = arg(t, i); s.ntab += 1; s.cur = (f"{s.ch}.{s.ntab}", f"tab-{s.ch}.{s.ntab}"); block(f'<p class="cap" id="{s.cur[1]}"><b>Table {s.cur[0]}</b> {s.inl(x)}</p>'); continue
                if c == "let": m = re.compile(r"\s*\\\w+\s*=?\s*\\\w+").match(t, i); i = m.end(); continue
                if c == "item": raise ValueError("item outside list")
                if c in SKIP0: m = re.compile(r"\{\}").match(t, i); i = m.end() if m else i; continue
                if c == "newline" or c == "par":
                    if inline: buf.append("<br>" if c == "newline" else " ")
                    else: endp()
                    continue
                if c in SYM:
                    buf.append(SYM[c]); m = re.compile(r"\{\}|[ \t]*\n?[ \t]*" if c not in ("quad", "qquad") else r"").match(t, i); i = m.end(); continue
            raise ValueError(f"unknown command \\{c} in {s.url}: " + t[max(0, i-60):i+40].replace("\n", " "))
        endp(); return ("" if inline else "\n").join(o)
    def head(s, c, x):
        star = c.endswith("*"); c = c.rstrip("*"); h = s.inl(x)
        if c == "chapter": s.title = h; s.cur = (s.ch, ""); return ""
        if c == "section":
            s.nsub = 0
            if star: n = ""
            else: s.nsec += 1; n = f"{s.ch}.{s.nsec}"
        else:
            if star: n = ""
            else: s.nsub += 1; n = f"{s.ch}.{s.nsec}.{s.nsub}"
        p = re.sub("<[^>]+>", "", h); a = f"s{n}" if n else slug(p); k = a; q = 2
        while k in s.anchors: k = f"{a}-{q}"; q += 1
        s.anchors.add(k); s.cur = (n, k); s.sect = (n + " " if n else "") + html.unescape(p)
        s.toc.append((2 if c == "section" else 3, k, n, h)); l = 2 if c == "section" else 3
        return f'<h{l} id="{k}">{"<small>" + n + "</small> " if n else ""}{h}</h{l}>'
    def env(s, name, t):
        b = name.rstrip("*")
        if b in MATHENV: return s.display(name, t)
        if b in ("itemize", "enumerate"):
            _, i = opt(t, 0); t = t[i:]; items, d, last = [], 0, None
            for m in re.finditer(r"\\begin\{|\\end\{|\\item(?![a-zA-Z])", t):
                if m[0] == "\\begin{": d += 1
                elif m[0] == "\\end{": d -= 1
                elif not d:
                    if last is not None: items.append(t[last:m.start()])
                    last = m.end()
            items.append(t[last:]); g = "ul" if b == "itemize" else "ol"; o = []
            for x in items:
                lb, j = opt(x, 0); body = s.run(x[j:]); body = re.sub(r"^<p>(.*?)</p>", r"\1", body, count=1, flags=re.S); o.append(f"<li>{'<b>' + s.inl(lb) + '</b> ' if lb else ''}{body}</li>")
            return f"<{g}>{''.join(o)}</{g}>"
        if b in BOX:
            i = 0; who = None
            if b == "erratum": who, i = opt(t, 0)
            ti, i = arg(t, i); s.count["b:" + b] = s.count.get("b:" + b, 0) + 1; s.nbox += 1; a = f"box-{s.nbox}"; body0 = t[i:]; h = s.inl(ti); body = s.run(body0)
            lab = BOX[b] if b != "erratum" else "Erratum in " + (s.inl(who) if who else "the literature")
            if b == "workedexample": s.examples.append(dict(title=h, body=body, url=f"book/{s.url}#{a}", ch=s.ch, sec=s.sect, ids=set(re.findall(r"S\d\d\.\d+[a-z]?", body0)), sheets=re.findall(r"\\(?:sheet|sheq)\{(S\d\d)", body0)))
            return f'<aside class="box {b}" id="{a}"><p class="boxh"><span>{lab}</span>{h[:1].upper() + h[1:]}</p>{body}</aside>'
        if b in ("table", "figure", "center", "minipage", "quote"):
            _, i = opt(t, 0)
            if b == "minipage": _, i = arg(t, i)
            t = t[i:]
            if b == "quote": return f"<blockquote>{s.run(t)}</blockquote>"
            if b in ("center", "minipage"): return s.run(t)
            # number first, so labels inside the float resolve
            if b == "table": s.ntab += 1; n, w = s.ntab, "Table"
            else: s.nfig += 1; n, w = s.nfig, "Figure"
            s.cur = (f"{s.ch}.{n}", f"{w[:3].lower()}-{s.ch}.{n}"); keep = s.cur; s.capt = ""; body = s.run(t); cap = s.inl(s.capt); s.count["f:" + b] = s.count.get("f:" + b, 0) + 1
            alt = E(html.unescape(re.sub("<[^>]+>", "", cap)))[:400]; cp = f'<figcaption><b>{w} {keep[0]}</b> {cap}</figcaption>'; body = body.replace("@@ALT@@", alt)
            return f'<figure id="{keep[1]}" class="{b}">{cp if b == "table" else ""}{body}{cp if b == "figure" else ""}</figure>'
        if b in ("tabular", "tabularx", "longtable"): return s.table(b, t)
        raise ValueError(f"unknown environment {name} in {s.url}")
    def table(s, b, t):
        i = 0
        if b == "tabularx": _, i = arg(t, 0)
        _, i = opt(t, i); spec, i = arg(t, i); t = t[i:]; pre = ""
        al = []; j = 0                                                 # column alignment
        def cols(x):
            r, k = [], 0
            while k < len(x):
                if x[k] in "lcrX": r.append(x[k])
                elif x[k] in "pmb" and k + 1 < len(x) and x[k+1] == "{": r.append("l"); _, k = group(x, k + 1); continue
                elif x[k] in "@><!": _, k = group(x, ws(x, k + 1)); continue
                elif x[k] == "*": m, k = group(x, k + 1); y, k = group(x, k); r += cols(y) * int(m); continue
                k += 1
            return r
        al = cols(spec)
        if b == "longtable":
            m = re.search(r"\\caption\{", t)
            if m:
                x, j = group(t, m.end() - 1); rest = t[j:]; l = re.match(r"\s*\\label\{([^}]*)\}", rest); s.ntab += 1; a = f"tab-{s.ch}.{s.ntab}"
                if l: s.lab(l[1], f"{s.ch}.{s.ntab}", a); rest = rest[l.end():]
                pre = f'<p class="cap" id="{a}"><b>Table {s.ch}.{s.ntab}</b> {s.inl(x)}</p>'; t = t[:m.start()] + re.sub(r"^\s*\\\\", "", rest)
            if "\\endfirsthead" in t: h, rest = t.split("\\endfirsthead", 1); t = h + "\\midrule " * ("\\midrule" not in h) + rest.split("\\endhead", 1)[-1]
            else: t = t.replace("\\endhead", "")
            t = re.sub(r"\\end(last)?foot", "", t)
        m = re.search(r"\\midrule", t); hd, bd = (t[:m.start()], t[m.end():]) if m else ("", t)
        def rows(x, tag):
            o = []
            for r in split_top(x, "\\\\"):
                sep = "\\midrule" in r
                r = re.sub(r"\\(toprule|midrule|bottomrule|hline)|\\cmidrule(\([^)]*\))?\{[^}]*\}", "", r)
                r = re.sub(r"^\s*\\(small|medskip|smallskip)\b", "", r)
                if not r.strip(): continue
                cs, c = [], 0
                for cell in split_top(r, "&"):
                    sp = 1; m = re.match(r"\s*\\multicolumn\{(\d+)\}", cell); a = al[c] if c < len(al) else "l"
                    if m: sp = int(m[1]); q, k = group(cell, m.end()); cell, _ = group(cell, k); a = (cols(q) or ["l"])[0]
                    k = {"r": ' class="r"', "c": ' class="c"'}.get(a, ""); cs.append(f"<{tag}{k}{f' colspan={sp}' if sp > 1 else ''}{' scope=col' if tag == 'th' else ''}>{s.inl(cell.strip())}</{tag}>"); c += sp
                o.append(f"<tr{' class=sep' if sep else ''}>" + "".join(cs) + "</tr>")
            return "".join(o)
        s.count["t"] = s.count.get("t", 0) + 1
        return pre + '<div class="scroll" tabindex="0"><table>' + (f"<thead>{rows(hd, 'th')}</thead>" if hd.strip() else "") + f"<tbody>{rows(bd, 'td')}</tbody></table></div>"
    # ---- chapters
    def chapter(s, n, url, tex):
        s.ch, s.url, s.up, s.title, s.sect = n, url, "../", "", ""; s.neq = s.nfig = s.ntab = s.nsec = s.nsub = s.nbox = 0
        s.toc, s.anchors, s.count, s.here, s.figs, s.cur, s.missing = [], set(), {}, {}, set(), (n, ""), set()
        body = s.run(tex)
        return dict(n=n, url=url, title=s.title, body=body, toc=s.toc, count=s.count, sheets=s.here, figs=s.figs, missing=s.missing)
    def convert(s):
        jobs, k = [], 0
        for p in s.parts:
            for f in p["files"]:
                b = os.path.basename(f); k += 1; m = re.match(r"ch(\d+)_(.*)", b); ap = re.match(r"app([A-G])_(.*)", b)
                n = str(int(m[1])) if m else ap[1]; url = f"{n.zfill(2) if m else 'appendix-' + n.lower()}-{m[2] if m else ap[2]}.html"
                jobs.append((p, n, url, strip_comments(open(SRC + f + ".tex", encoding="utf-8").read())))
        for p in s.parts: s.labels["part:" + p["n"]] = (p["n"], "../book.html#part-" + p["n"])
        out = []
        for rnd in (0, 1):                                             # first pass collects labels, second pass links them
            s.eqs, s.examples, out = {}, [], []
            for p, n, url, t in jobs:
                if n in ("A", "D"): t = re.sub(r"\\input\{[^}]*\}|\\begin\{longtable\}.*?\\end\{longtable\}", "", t, flags=re.S)
                c = s.chapter(n, url, t); c["body"] = re.sub(r'[\s\u2009\u202f\xa0]+(<span class="rc"[^>]*>)', r"\1 ", c["body"]); c["part"] = p["n"]; c["ptitle"] = p["title"]; c["tex"] = t; out.append(c)
        return out
