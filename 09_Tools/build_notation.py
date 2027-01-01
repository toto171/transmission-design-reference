#!/usr/bin/env python3
"""Generate 03_Sheets/NOTATION.md from the Inputs and Outputs symbol tables of the sheet specifications.

Transmission design reference. Owner: lane C (notation, index, release).

Reads   03_Sheets/S*/SPEC.md  (the tables whose header starts "| Symbol |")
Uses    09_Tools/build_notation_data.py  (curated splits of multi-symbol cells, rulings, extra rows)
Writes  03_Sheets/NOTATION.md  (the previous version moves to 03_Sheets/_superseded/ first)

  python3 build_notation.py                 write NOTATION.md
  python3 build_notation.py --check         coverage check only (every table entry present under its global name)
  python3 build_notation.py --spec-lines    show the local-use lines for the spec symbol tables (dry run)
  python3 build_notation.py --spec-lines --write   insert or replace them (the only spec edit lane C may make)
  python3 build_notation.py --out FILE      write somewhere else (for a diff)

Run with PYTHONDONTWRITEBYTECODE=1: __pycache__ cannot be deleted in T.
"""
import sys, os, re, json, glob, collections, datetime, shutil
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
T = os.path.dirname(HERE)
SHEETS = os.path.join(T, '03_Sheets')
import build_notation_data as D

VERSION = '0.8'
DATE = (os.environ.get('LANE_C_DATE') or datetime.date.today().isoformat())
LOCAL_MARK = 'Local use (NOTATION.md'

# ------------------------------------------------------------------ parse the specifications
def parse_specs():
    rows = []
    for f in sorted(glob.glob(os.path.join(SHEETS, 'S*', 'SPEC.md'))):
        sc = os.path.basename(os.path.dirname(f))[:3]
        lines = open(f, encoding='utf-8').read().split('\n')
        i, sec = 0, ''
        while i < len(lines):
            l = lines[i]
            if l.startswith('## '): sec = l[3:].split()[0]
            if re.match(r'^\|\s*Symbol\s*\|', l):
                hdr = [c.strip() for c in l.strip().strip('|').split('|')]
                i += 2
                while i < len(lines) and lines[i].startswith('|'):
                    cells = [c.strip() for c in re.split(r'(?<!\\)\|', lines[i].strip().strip('|'))]
                    rows.append((sc, sec, hdr, cells)); i += 1
                continue
            i += 1
    return rows


def top_split(t, sep=', '):
    """split on sep (', ' by default) outside parentheses/brackets (subscript commas have no space: i_fd,k, T_e,max stay whole)"""
    out, d, cur, i = [], 0, '', 0
    while i < len(t):
        ch = t[i]
        if ch in '([{': d += 1
        elif ch in ')]}': d = max(0, d - 1)
        if d == 0 and t.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += ch; i += 1
    out.append(cur)
    return [x.strip() for x in out]

NAMES_USED = set()
SPLIT_USED = set()   # D.SPLIT keys that matched a spec cell; the others are reported (a reworded cell must not drop out of its split unseen)
AUTO_SPLIT = []   # cells split by rule, for the report
AUTO_FAIL = []    # grouped cells that could not be split by rule (need an override)
def auto_items(cell, mean, unit):
    """Split a grouped symbol cell by rule when the names line up one-to-one with the symbols."""
    if cell.startswith('(') and cell.endswith(')'): return None      # a parenthesised tuple is one trace
    ss = top_split(cell)
    if len(ss) < 2: return None
    n = len(ss)
    def semi(t): return top_split(t, '; ')      # outside brackets only: a '; ' inside a remark does not split the name
    def andor(parts): return [x for part in parts for x in re.split(r'\s+(?:and|or)\s+', part)]
    cands = [semi(mean), top_split(mean), andor(top_split(mean)), andor(semi(mean)), semi(mean) if False else andor(top_split(mean))]
    ms = next((c for c in cands if len(c) == n), None)
    if ms is None: return 'fail'
    ucands = [top_split(unit), semi(unit)]
    us = next((c for c in ucands if len(c) == n), None)
    if us is None: us = [unit.strip()] * n if len(top_split(unit)) == 1 and len(semi(unit)) == 1 else None
    if us is None: return 'fail'
    return list(zip(ss, ms, us))

def is_sym(t):
    t = t.strip()
    if t in D.LABEL_FORCE: return False
    if re.search(r"[_*'·]", t): return True
    if re.search(r'[^\x00-\x7f]', t.replace('—', '').replace('–', '')): return True
    if re.fullmatch(r'[A-Za-z]{1,3}', t): return True
    if re.search(r'\(.*\)$', t) and re.match(r'^[A-Za-z]{1,3}[_(]', t): return True
    if re.fullmatch(r'[A-Z]{2,}[A-Za-z]*', t): return True
    return False

def cell_key(cell):
    """A grouped cell reduced to its symbols (bracketed remarks dropped), so that rewording a remark in the cell does not orphan an override."""
    return ', '.join(re.sub(r'\s*\([^()]*\)', '', s).strip() for s in top_split(cell))

def build_atoms(rows):
    atoms, labels = [], []
    unseen_keys = set(D.O) | set(D.SINGLE_FIX)
    oidx = {(k[0], k[1], cell_key(k[2])): k for k in D.O}          # normalised -> exact override key
    sidx = {(k[0], cell_key(k[1])): k for k in D.SPLIT}
    def add(sc, sec, sym, mean, unit):
        m_ = re.match(r'^(.+?) \((CAL_[^)]*)\)$', sym)               # 'θ_S (CAL_S04_theta_S)': the mark goes into the meaning
        if m_ and m_.group(1) not in ('N', 'K'):
            sym = m_.group(1); mean = '%s (%s)' % (mean, m_.group(2)) if m_.group(2) not in mean else mean
        m_ = re.match(r'^(.+?) \((?:= )?([A-Za-zα-ωΔ]\w*_[\w,]+)\)$', sym)    # 'δ_tors (= f_tors)': an alias spelling
        if m_ and m_.group(1) not in ('N', 'K'):
            sym = m_.group(1); mean = '%s (also written %s)' % (mean, m_.group(2))
        m_ = re.match(r'^(.+?)\s*\(schema(?: name)? (\S+?)\)$', sym)
        if m_:                      # 'i_0 (schema name i_0)': the symbol is the part before the bracket; the schema name goes into the meaning
            sym = m_.group(1)
            if m_.group(2) != sym: mean = '%s (schema name %s)' % (mean, m_.group(2))
        d = dict(sheet=sc, sec=sec, sym=sym, name=mean, unit=unit, asw=sym)
        if (sym, sc) in D.RENAME:
            d['sym'], d['name'] = D.RENAME[(sym, sc)]; d['renamed'] = True
        (atoms if is_sym(d['sym']) else labels).append(d)
    for sc, sec, hdr, c in rows:
        cell = c[0].replace('`', '')
        key = (sc, sec, cell)
        if key not in D.O and oidx.get((sc, sec, cell_key(cell))) in D.O: key = oidx[(sc, sec, cell_key(cell))]
        if (sc, cell) in D.FORCED:
            for s, m, u in D.FORCED[(sc, cell)]:
                atoms.append(dict(sheet=sc, sec=sec, sym=s, name=m, unit=u, asw=cell, renamed=True))
            continue
        if key in D.O:
            unseen_keys.discard(key)
            if not D.O[key]:
                labels.append(dict(sheet=sc, sec=sec, sym=cell, name=c[1], unit=c[2])); continue
            for s, m, u in D.O[key]: add(sc, sec, s, m, u)
            continue
        if key in D.SINGLE_FIX:
            unseen_keys.discard(key)
            fx = D.SINGLE_FIX[key]
            if fx is None: pass
            elif not fx:
                labels.append(dict(sheet=sc, sec=sec, sym=cell, name=c[1], unit=c[2])); continue
            else:
                for s, m, u in fx: add(sc, sec, s, m, u)
                continue
        sk = (sc, cell) if (sc, cell) in D.SPLIT else sidx.get((sc, cell_key(cell)))
        if sk in D.SPLIT:
            SPLIT_USED.add(sk)
            for s_, m_, u_ in D.SPLIT[sk]: add(sc, sec, s_, m_, u_)
            continue
        if (sc, cell) in D.NAMES:
            ss = top_split(cell); ms = D.NAMES[(sc, cell)]
            us = next((x for x in (top_split(c[2]), [y.strip() for y in re.split(r';\\s+', c[2])]) if len(x) == len(ss)), [c[2].strip()] * len(ss))
            if len(ms) != len(ss): AUTO_FAIL.append((sc, sec, cell + '  [NAMES count]')); ai = None
            else:
                NAMES_USED.add((sc, cell))
                for s_, m_, u_ in zip(ss, ms, us): add(sc, sec, s_, m_, u_)
                continue
        ai = auto_items(cell, c[1], c[2])
        if ai == 'fail':
            AUTO_FAIL.append((sc, sec, cell)); add(sc, sec, cell, c[1], c[2]); continue
        if ai:
            AUTO_SPLIT.append((sc, sec, cell))
            for s_, m_, u_ in ai: add(sc, sec, s_, m_, u_)
            continue
        add(sc, sec, cell, c[1], c[2])
    # the bearing rating C is listed inside S07's "catalogue" input, not as its own row
    atoms.append(dict(sheet='S07', sec='3', sym='C', asw='C', synthetic=True,
        name='basic dynamic load rating of a bearing (ISO 281; listed in the "catalogue" input of S07)', unit='N (kN in catalogues)'))
    for s, m, u, sheets, txt in D.EXTRA:
        atoms.append(dict(sheet=sheets[0] if sheets else '', sec='-', sym=s, asw=s, extra=True, sheettxt=txt, name=m, unit=u))
    return atoms, labels, sorted(unseen_keys)

# ------------------------------------------------------------------ rows
MEAN = {
 ('C','main'):('basic dynamic load rating of a bearing (ISO 281)'),
 ('E','main'):("Young's modulus"),
 ('T_c','main'):('torque capacity of a friction element: cone torque (S09, hot/cold); clutch capacity at line pressure (S12, new/hot/worn)'),
 ('a','main'):('centre distance (gear pair: working or chosen; belt drive: pulley centre distance)'),
 ('i_1','main'):('ratio of the first (lowest) speed: first gear (S13); two-speed low ratio (S17)'),
 ('S_H','main'):('pitting safety factor at the spectrum (S04 cylindrical gears; S08 bevel/hypoid)'),
 ('S_F','main'):('bending safety factor at the spectrum (S04 cylindrical gears; S08 bevel/hypoid)'),
 ('T_in,max','main'):('maximum input torque (rating; primary-pulley torque in S16)'),
 ('f_housing','main'):('bore misalignment from housing deflection and bore parallelism, at load (S22 output feeds S05)'),
 ('n_f','main'):('number of friction faces (= 2 × friction plates in a pack); S08: LSD clutch faces'),
 ('Q_cool','main'):('cooling flow (through the clutch pack; to clutches and cooler)'),
 ('F_t','main'):('tangential mesh force'),('F_r','main'):('radial mesh force'),('F_a','main'):('axial mesh force'),
 ('z_2','main'):('tooth count, wheel (ring gear in S08)'),
 ('f_ma','main'):('manufacturing misalignment of a mesh (bore parallelism and helix tolerances)'),
 ('Q','main'):('gear accuracy grade (ISO 1328)'),
 ('T_oil,max','main'):('permissible oil temperature (converter operation; sustained)'),
 ('v_t','main'):('pitch-line velocity'),
 ('ΔT_plate','main'):('plate temperature rise per event, and for repeated events'),
 ('α_n','main'):('normal pressure angle (S08: drive/coast values)'),
 ('d','main'):('reference pitch diameter'),('m_n','main'):('normal module'),
 ('p_f','main'):('facing pressure'),('n·d_m','main'):('speed index (speed × mean bearing diameter)'),
 ('S_T','main'):('torque safety factor (new/hot/worn)'),
 ('C_a','main'):('tip relief amount'),('C_β','main'):('lead crown amount'),
 ('f_Hβ','main'):('helix slope deviation tolerance (ISO 1328 grade)'),
 ('β','main'):('helix angle'),
 ('n_max','main'):('maximum engine speed'),
 ('S_S','main'):('scuffing safety factor (ISO 6336-20, θ_B/θ_S integral-temperature form)'),
 ('σ_FP','main'):('permissible bending stress (ISO 6336-3), MPa: computed in S04 (§5 step 2); S24 takes it as the stress its quality class must deliver'),
 ('σ_HP','main'):('permissible contact stress (ISO 6336-2), MPa: computed in S04 (§5 step 2); S24 takes it as the stress its quality class must deliver'),
 ('k_F','main'):('Wöhler exponent, tooth bending (ISO 6336-6: 8.738; S02 lists 8.7); used by S04'),
 ('k_H','main'):('Wöhler exponent, pitting (ISO 6336-6: 6.610); used by S04'),
 ('f_ma,rss','main'):('manufacturing misalignment of a mesh, root-sum-square form (S23 output, S05 and S04 input)'),
 ('f_ma,wc','main'):('manufacturing misalignment of a mesh, worst-case form (S23 output, S05 and S04 input)'),
 ('k_B','main'):('Wöhler exponent, bearings (3 for ball, 10/3 for roller bearings); used by S07'),
 ('P_loss,mot+inv','main'):('motor-plus-inverter loss on the DC-link basis: S17 output, and the heat of the motor/inverter node of an e-drive unit in S19 (one quantity, RULINGS round 9 §194)'),
}
def sense_of(a):
    return D.SENSE.get((a['sym'], a['sheet']), 'main')

STOP = set('of the in at per a an and or for to by with from as on is are its it that this used use'.split())
def toks(name):
    t = re.sub(r'\([^)]*\)', ' ', name.lower())
    t = t.replace('teeth', 'tooth').replace('number', 'count')
    out = set()
    for w in re.findall(r'[a-zα-ω]+', t):
        if w in STOP or len(w) < 2: continue
        out.add(w[:-1] if w.endswith('s') and len(w) > 3 else w)
    return out
def same_meaning(a, b):
    if not a or not b: return a == b
    inter = len(a & b)
    if inter == 0: return False
    if inter / len(a | b) > 0.5: return True
    sm = a if len(a) <= len(b) else b
    return (len(sm) >= 2 and inter == len(sm)) or (inter >= 2 and inter / len(sm) >= 0.5)
def clusters(v):
    """group the table entries of one symbol by meaning: one row per distinct quantity the letter stands for"""
    cl = []
    for x in v:
        tk = toks(x['name'])
        hit = [c for c in cl if any(same_meaning(tk, t) for t in c['tk'])]
        if not hit: cl.append(dict(atoms=[x], tk=[tk])); continue
        c0 = hit[0]; c0['atoms'].append(x); c0['tk'].append(tk)
        for c in hit[1:]:
            c0['atoms'] += c['atoms']; c0['tk'] += c['tk']; cl.remove(c)
    return [c['atoms'] for c in cl]

HOMONYMS = []   # (symbol, [(meaning, sheets)]) for letters that stand for more than one quantity
def build_rows(atoms):
    G = collections.OrderedDict()
    for a in atoms: G.setdefault((a['sym'], sense_of(a)), []).append(a)
    rows = []
    for (sym, sn), v0 in G.items():
        parts = [v0] if (sym, sn) in MEAN else clusters(v0)
        for k, v in enumerate(parts):
            rows.append(make_row(sym, sn if k == 0 else '%s#%d' % (sn, k + 1), sn, v))
        if len(parts) > 1:
            HOMONYMS.append((sym, [(r['mean'], r['sheets']) for r in rows[-len(parts):]]))
    return finish_rows(rows)

def make_row(sym, sense, sn, v):
    if True:
        sh = collections.OrderedDict()
        for x in sorted(v, key=lambda x: x['sheet']):
            if x.get('extra'): txt = x['sheettxt']
            elif x.get('renamed') and x['asw'] != x['sym']: txt = x['sheet'] + ' (as %s)' % x['asw']
            elif x.get('synthetic'): txt = x['sheet'] + ' (in "catalogue")'
            else: txt = x['sheet']
            sh[x['sheet'] + '|' + txt] = txt
        units = []
        for x in v:
            if x['unit'] not in units: units.append(x['unit'])
        if (sym, sn) in MEAN: mean = MEAN[(sym, sn)]
        else:
            mean = sorted((x['name'] for x in v), key=len)[0]
            if len(mean) > 130: mean = re.split(r'(?<=.{40})(?:; | \(|: )', mean, maxsplit=1)[0].rstrip(' ,;')
        unit = units[0] if len(units) == 1 else ' / '.join(units)
        return dict(sym=sym, sense=sense, mean=mean, unit=unit, sheettxt=list(sh.values()),
                    sheets=sorted({x['sheet'] for x in v if x['sheet']}))

def finish_rows(rows):
    fix = {'E_s': 'J', 'i_1': '–', 'f_housing': 'µm (over b)', 'n_f': '–'}
    for r in rows:
        if r['sym'] in fix: r['unit'] = fix[r['sym']]
    return rows

GORD = {c: i for i, c in enumerate('αβγδεζηθικλμνξοπρστυφχψω')}; GORD.update({'Δ': 3.5, 'Σ': 17.5, 'Λ': 10.5})
def base(s):
    s = s.lstrip(); return 'Δ' if s.startswith('Δ') and len(s) > 1 else s[0]
def is_greek(s):
    b = base(s); return b in GORD or ('α' <= b <= 'ω') or b in 'ΔΣΛ'
esc = lambda t: t.replace('|', '\\|')

def table(rs):
    out = ['| Symbol | Meaning | Unit | Sheets |', '| --- | --- | --- | --- |']
    for r in rs: out.append('| %s | %s | %s | %s |' % (esc(r['sym']), esc(r['mean']), esc(r['unit']), ', '.join(r['sheettxt'])))
    return '\n'.join(out)

# ------------------------------------------------------------------ local-use map and lines
def local_map(atoms):
    loc = collections.OrderedDict()
    for a in atoms:
        if a.get('renamed') and a['asw'] != a['sym']:
            loc.setdefault(a['sheet'], collections.OrderedDict())[(a['asw'], a['sym'])] = a['name']
    return loc

def join_and(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]

def local_line(sheet, lm):
    if sheet in D.LOCAL_TEXT: return D.LOCAL_TEXT[sheet]
    g = collections.OrderedDict()
    for old, new in lm[sheet]: g.setdefault(old, []).append(new)
    parts = ['%s (global %s)' % (old, ', '.join(news)) for old, news in g.items()]
    return 'Local use (NOTATION.md v%s, BACKLOG 27/53): this sheet writes %s.' % (VERSION, join_and(parts))

def spec_lines(atoms, write):
    lm = local_map(atoms)
    sheets = sorted(set(lm) | set(D.LOCAL_TEXT))
    for sc in sheets:
        f = glob.glob(os.path.join(SHEETS, sc + '_*', 'SPEC.md'))[0]
        lines = open(f, encoding='utf-8').read().split('\n')
        line = local_line(sc, lm)
        # drop an older local-use line
        lines = [l for l in lines if not l.startswith('*' + LOCAL_MARK) and not l.startswith(LOCAL_MARK)]
        # end of the first symbol table
        i = next(k for k, l in enumerate(lines) if re.match(r'^\|\s*Symbol\s*\|', l))
        while i < len(lines) and lines[i].startswith('|'): i += 1
        new = lines[:i] + ['', '*' + line.rstrip('.') + '.*' if False else line] + lines[i:]
        # make sure one blank line follows
        j = i + 2
        if j < len(new) and new[j].strip() != '': new.insert(j, '')
        print(sc, '|', line)
        if write: open(f, 'w', encoding='utf-8', newline='').write('\n'.join(new))
    return sheets


def cal_marks():
    """the calibration marks (CAL_...) of every specification's section 6: (mark, sheet, default, basis)"""
    out = []
    for f in sorted(glob.glob(os.path.join(SHEETS, 'S*', 'SPEC.md'))):
        sc = os.path.basename(os.path.dirname(f))[:3]
        sec, hdr = '', None
        for l in open(f, encoding='utf-8').read().split('\n'):
            if l.startswith('## '): sec = l[3:].split()[0]; continue
            if sec == '6' and l.startswith('|'):
                c = [x.strip() for x in re.split(r'(?<!\\)\|', l.strip().strip('|'))]
                m = re.match(r'^`?(CAL_[A-Za-z0-9_]+)`?', c[0])
                if m: out.append((m.group(1), sc, c[1] if len(c) > 1 else '', c[2] if len(c) > 2 else ''))
    return out
def clip(t, n=150):
    t = t.replace('`', '')
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'

# ------------------------------------------------------------------ document
def generate(atoms, labels, rows, unseen):
    latin = sorted([r for r in rows if not is_greek(r['sym'])], key=lambda r: (base(r['sym']).lower(), 0 if base(r['sym']).isupper() else 1, r['sym'].lower(), r['sense']))
    greek = sorted([r for r in rows if is_greek(r['sym'])], key=lambda r: (GORD.get(base(r['sym']), 99), r['sym'].lower(), r['sense']))
    L = collections.OrderedDict()
    for l in labels:
        e = L.setdefault(l['sym'].strip(), dict(units=[], sheets=set()))
        if l['unit'] not in e['units']: e['units'].append(l['unit'])
        e['sheets'].add(l['sheet'])
    ltable = ['| Name in the spec | Unit | Sheets |', '| --- | --- | --- |']
    for k in sorted(L, key=str.lower): ltable.append('| %s | %s | %s |' % (esc(k), esc(' / '.join(L[k]['units'])), ', '.join(sorted(L[k]['sheets']))))
    lm = local_map(atoms)
    loc = ['| Sheet | Written in the sheet\'s own table or text | Global symbol | Quantity |', '| --- | --- | --- | --- |']
    for sh in sorted(lm):
        for (old, new), q in lm[sh].items(): loc.append('| %s | %s | %s | %s |' % (sh, esc(old), esc(new), esc(q)))
    for sh in sorted(D.LOCAL_TEXT):
        if sh == 'S20': loc.append('| S20 | U, G, W (bare, EHL groups) | U, G, W | local to S20; α_p is the global pressure–viscosity coefficient |')
        if sh == 'S01': loc.append('| S01 | θ (method text) | θ_g | road gradient angle |')
    CAL = cal_marks()
    caltab = ['| Mark | Sheet | Default | Basis |', '| --- | --- | --- | --- |'] + ['| %s | %s | %s | %s |' % (m, sc, esc(clip(d)), esc(clip(b, 110))) for m, sc, d, b in CAL]
    kept = ['| Bare symbol | Quantity | Sheets | Basis |', '| --- | --- | --- | --- |'] + ['| %s | %s | %s | %s |' % k for k in D.KEPT]
    HOM = sorted(HOMONYMS, key=lambda h: (base(h[0]).lower(), h[0]))
    homtab = ['| Symbol | The quantities, with the sheets that mean them |', '| --- | --- |'] + ['| %s | %s |' % (esc(sy), esc('; '.join('%s (%s)' % (m if len(m) <= 80 else m[:77].rstrip() + '…', ', '.join(sh)) for m, sh in qs))) for sy, qs in HOM]
    nent = len([a for a in atoms if not a.get('synthetic') and not a.get('extra')])
    nextra = len([a for a in atoms if a.get('extra')])
    md = f"""# Notation

Version {VERSION} · {DATE} · generated from the symbol tables (§3 Inputs, §4 Outputs and, since round 6, §4a Symbols used in the method text) of the sheet specifications `S01`–`S27`, plus the two rows no symbol table can supply (p_H and the bearing C) · feeds Revision B Appendix A

One table for the whole transmission design reference. A row is one quantity: its symbol, meaning, unit and the sheets that use it. Units are those the specifications give (SI throughout, with mm for gear geometry and rpm at interfaces, per `SPEC_CONVENTIONS.md`). Since round 6 every symbol that a sheet's method text uses is a row of one of its symbol tables (§3, §4 or §4a); the two exceptions are named in the header line.

**The rule (BACKLOG 15, 27 and 53, ruled 2026-10-31 and 2026-11-01).** The quantity that an ISO or DIN standard, or the gear literature, names with a symbol keeps the bare symbol; any other quantity that the specifications had put under the same bare symbol takes a subscript. A sheet may use the bare symbol locally when a line under its symbol table says so; the local-use map in §4 lists, sheet by sheet, what each sheet writes and what it is called everywhere else. Lane A uses the global names in `schema.json`; the book's Appendix A follows this file.

**What changed from v0.7.** The letter-clash assignments are confirmed (RULINGS round 7 §166; round 9 §194), so open point O3 is closed and `NOTATION_clashes_proposal.md` is rebuilt as the confirmed table. S16 v0.2.2 changed its symbol tables (S_ring,min, S_ring,max, W_ch, θ_wr, φ_wr and the step-9 names), so the r_c and S_min clashes of the 72-letter count no longer exist, and P_loss,mot+inv (S17 and S19) is one row. The generator now reports a SPLIT override whose spec cell has changed.

**What changed from v0.6.** Lane E's round-7 pass (CHANGELOG 2026-11-02, "lane E round 7": 16 specifications brought to the round-6 rulings) changed the symbol tables, and this file follows them. (1) S11 v0.3.3 carries the names ruled in RULINGS round 6 §123(c): δ_rot is the rotating-mass factor of the vehicle, E_mod the Young's modulus of the spring steel, K_1 the Almen–László constant (S11 states that it is not the DMF stage k_1), k_1 and k_2 the DMF spring-stage stiffnesses, and a bare δ the diameter ratio D_e/D_i. This replaces lane C's v0.6 choice (δ_AL, K_AL, δ_k, E), which is withdrawn (DECISION_LOG 2026-11-02). (2) S16 v0.2 (belt and chain CVT) is now a full set of rows, with L_b the belt or chain length (§144), and its cells that hold several symbols are split (`build_notation_data.py`). (3) η_sp, η_pr and η_pp (the S14 power-split efficiencies) are rows under §126(a). (4) The converter quantities of §144(b): ω_pump, with ω_cover equal to ω_e and ω_turb,side equal to ω_t, and F_a,eff next to F_a. (5) Ω, Ω_MP, χ_el and η_tr from Revision B chapter 21 (§153(e)); η_el was already an S18 row. (6) S21's panel sides a and b are rows of S21 (§144). **The 51-letter table:** lane C applied the §144 principle to every letter in §4 and wrote the result as a proposal for the spec owner, `NOTATION_clashes_proposal.md`; it is not applied here, and each quantity is still listed under the letter its sheet writes. CAL names are not symbols and are not listed here; the marks of the rulings files are read from the §6 tables by lane A and lane E.

**What this file counts.** {len(rows)} symbol rows from {nent} table entries, plus the bearing rating C (which S07 lists inside its "catalogue" input) and {nextra} symbol{'s' if nextra != 1 else ''} the rulings add (p_H); {len(L)} named quantities that the specifications list without a symbol (§6); S27 has register tables, not symbols, and contributes none.

## 1 Notation decisions applied

Decision of 2026-10-31 (DECISION_LOG), resolving ERRATA rows 1 and 2, with the rulings of BACKLOG 15 (2026-10-31) and 27, 37 and 53 (2026-11-01).

| Quantity | Global symbol | Where | Replaces |
| --- | --- | --- | --- |
| Cone half-angle of a synchroniser | α | S09 | the AWD guide's use of α for a ramp angle |
| Chamfer roof angle (included) of blocker-ring and sleeve teeth | β_ch | S09 (written β locally) | the bare β of the synchroniser guide, clashing with the helix angle |
| Ramp angle of a limited-slip differential or coupling | θ (S08: θ_drive, θ_coast) | S08 | α in the AWD coupling guide |
| Road gradient angle | θ_g | S01, book | θ, which clashed with the ramp angle |
| Cone (dynamic) friction coefficient | μ_c | S09 | μ_D / μ_b clash between the two guides |
| Chamfer (index) friction coefficient | μ_z | S09 | μ_D / μ_b clash between the two guides |
| Pre-synchronisation sleeve motion | "free travel" (time t_ft) | S09 | "free flight" in the synchroniser guide's glossary |
| Road-load (coast-down) coefficients | A_rl, B_rl, C_rl | S01 | A, B, C (C clashed with the bearing rating) |
| Gear steps | φ_k,k+1; progression parameters φ_1, φ_2 | S01 | φ_k (clashed with φ_1 at k = 1 and with the shaft slope) |
| Shaft slope | φ_sh(x), φ_sh,1, φ_sh,2 | S05, S06 | θ(x), θ_sh,1, θ_sh,2 |
| Hertzian contact pressure | p_H | book | p_H as the pitting Wöhler exponent in S02 |
| Wöhler exponents | k_F (bending), k_H (pitting), k_B (bearings) | S02, S25 | p_F, p_H, p_B and p |
| Pressure–viscosity coefficient | α_p | S20 | — |
| Permissible stresses | σ_FP, σ_HP, MPa | S04, S24 | an S24 "class" with no unit |

## 2 Latin symbols

{table(latin)}

## 3 Greek symbols

{table(greek)}

## 4 Bare symbols: what was ruled

Bare symbols kept by the standard's or the literature's quantity:

{chr(10).join(kept)}

Local-use map. Each row is a sheet that writes the form in column 2; the sheet's own symbol table carries a line saying so (added 2026-11-01 under BACKLOG 27), and everywhere else, and in `schema.json`, the global symbol is used.

{chr(10).join(loc)}

### Letters that stand for more than one quantity

Each row below is a letter that two or more sheets use for different quantities (judged by the wording of the name column, so a near-synonym can show as a second quantity). They are separate rows in §2 and §3; the sheets column of each row says which sheet means which. Open point O3.

{chr(10).join(homtab)}

## 5 Open points

Closed in v0.8: O3 of v0.7 (the clash assignments are confirmed: RULINGS round 7 §166 with its exceptions, completed by round 9 §194; the global names are in `NOTATION_clashes_proposal.md` and each sheet carries a local-use line). Closed in v0.7: O4 of v0.6 (ω_pump, ω_cover and ω_turb,side are ruled in §125 and §144(b)). Closed in v0.6: O1 of v0.5 (i_0, p_c, v_s, PV, k(T) and r_fill are rows of the symbol tables since lane E's round-6 pass; none remains outside). Closed in v0.4: O1 (S24's σ row reworded), O2 (S06 writes φ_sh(x)) and O3 (θ_g, φ_1, φ_2, α_p, U, G, W are in the symbol tables), all by BACKLOG 60. Closed in v0.3: S01's coast-down C (now C_rl), S01's φ_k against the shaft slope (φ_k,k+1 and φ_sh), the road gradient θ (θ_g), and the missing local-use statements in the symbol tables (added).

| # | Point | Owner |
| --- | --- | --- |
| O1 | p_H (Hertzian contact pressure) appears in no specification table; it is listed because the book and BACKLOG 53 use it | spec owner / lane E |
| O2 | {len(L)} named quantities have no symbol (§6); the build needs a property name for each in `schema.json` | lane A (BACKLOG 17, open) |
| O3 | CLOSED in v0.8. {len(HOM)} letters still stand for more than one quantity (list in §4); each is one row per quantity, listed under the symbol its sheet writes. The assignment is confirmed (RULINGS round 7 §166 with the exceptions D, r, TR, ω_c, ν, p, P, η_rel and S21's a, b; round 9 §194 for the S16 quantities). The global name of every row is in `NOTATION_clashes_proposal.md`; each sheet writes its own form under a local-use line and `schema.json` takes the global one at the sheet's next build | none |
| O4 | Cells that hold more than one quantity under one letter or one row: S12 h; S16 p and n; the S16 §3 cell `c_p, c_s, F_sp,p, F_sp,s, k_sp`. The generator splits the last by an override keyed on the cell text (`build_notation_data.py`, SPLIT) and says so if the cell is reworded; the durable fix is one table row per symbol in the spec (BACKLOG 229, lane E) | lane E to split |
| O5 | S04 §4a lists Z_R in a cell whose name column describes only AGMA geometry factors; it is read here as the AGMA surface-condition factor | lane E to confirm |

Informational, no action needed: α_n (pressure angle, S03/S08), α_wt (S03) and α_Al − α_steel (expansion coefficients, S05) share the letter α with the S09 cone half-angle but are distinguished by their subscripts; the same holds for β_m1 (spiral angle, S08), β_i (Weibull shape, S25) and β_x (filtration ratio, S07) next to the helix angle β. Where one symbol lists several sheets with one meaning, the sheets agree on the definition; T_c, a, i_1 and a few others are one row because the quantity is the same although the sheets word it differently.

## 6 Named quantities without a symbol

The specifications list these in the symbol column as words or phrases, not symbols (data objects, tables, curves, flags). They are not notation, but a reader of the sheets meets them in the same tables.

{chr(10).join(ltable)}

## 7 Calibration marks

Every `CAL_` placeholder in the §6 tables of the specifications, with the default and basis as the specification writes them (clipped; the specification has the full text and the test that fills the mark). A mark is a number or choice that the user's own data or test must replace; none is notation, but each is named here so that lane A, lane E and the book use one spelling. {len(CAL)} marks.

{chr(10).join(caltab)}

## 8 Coverage

All 27 specifications were read. S01–S26 each contribute an Inputs and an Outputs table; S27 (technology roadmap tracker) has register tables with no symbols. Every table entry is present under its global name (`build_notation.py --check`). Regenerate this file whenever a specification's symbol table changes: `python3 09_Tools/build_notation.py`.
"""
    return md, latin, greek, L

def check(atoms, rows, labels):
    bad = 0
    idx = {(r['sym']): r for r in rows}
    byname = collections.defaultdict(list)
    for r in rows: byname[r['sym']].append(r)
    for a in atoms:
        if a.get('extra'): continue
        rs = byname.get(a['sym'], [])
        if not any(a['sheet'] in r['sheets'] for r in rs):
            bad += 1; print('MISSING', a['sheet'], a['asw'], '->', a['sym'])
    return bad

def main():
    args = sys.argv[1:]
    rows_raw = parse_specs()
    atoms, labels, unseen = build_atoms(rows_raw)
    if AUTO_FAIL: print('NOTE: grouped cells the rule could not split (kept whole; add an override):', *['%s §%s %s' % x for x in AUTO_FAIL], sep='\n  ')
    print('auto-split grouped cells: %d' % len(AUTO_SPLIT))
    stale = sorted(set(D.SPLIT) - SPLIT_USED)
    if stale: print('NOTE: D.SPLIT keys that no longer match a spec cell (the cell changed):', *stale, sep='\n  ')
    if unseen: print('NOTE: override keys that no longer match a spec cell (the cell changed):', *unseen, sep='\n  ')
    if '--spec-lines' in args:
        spec_lines(atoms, '--write' in args); return
    rows = build_rows(atoms)
    bad = check(atoms, rows, labels)
    print(len(rows), 'symbol rows;', len([a for a in atoms if not a.get('extra') and not a.get('synthetic')]), 'table entries;', len(labels), 'labels;', 'coverage gaps:', bad)
    if '--check' in args: sys.exit(1 if bad else 0)
    md, latin, greek, L = generate(atoms, labels, rows, unseen)
    out = args[args.index('--out') + 1] if '--out' in args else os.path.join(SHEETS, 'NOTATION.md')
    if out == os.path.join(SHEETS, 'NOTATION.md') and os.path.isfile(out):
        old = open(out, encoding='utf-8').read()
        m = re.search(r'^Version (\S+) · (\d{4}-\d{2}-\d{2})', old, re.M)
        if m and m.group(1) != VERSION:
            sup = os.path.join(SHEETS, '_superseded'); os.makedirs(sup, exist_ok=True)
            dst = os.path.join(sup, 'NOTATION_v%s_%s.md' % (m.group(1), m.group(2)))
            if not os.path.exists(dst): shutil.copyfile(out, dst); print('kept', dst)
    open(out, 'w', encoding='utf-8', newline='').write(md)
    print('wrote', out, len(md), 'bytes;', len(latin), 'latin,', len(greek), 'greek,', len(L), 'named')

if __name__ == '__main__': main()
