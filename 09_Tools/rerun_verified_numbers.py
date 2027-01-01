#!/usr/bin/env python3
"""Rerun the recomputations behind every numerical result in the book and compare with verified_numbers.csv.

Transmission design reference. Owner: lane C (charter section 7: verified_numbers.csv lists every numerical
result in the book and the sheets with the value obtained on recomputation).

Sources now: Revision B Part I to Part X (lane B's tools/recompute_part*.py). Sheet results join the same file
as the sheets are built: add a SOURCES entry that returns rows with the same columns (for the sheets,
04_Benchmarks/benchmarks.json is the place to read them from).

  python3 rerun_verified_numbers.py            compare; exit 1 if any stored value changed
  python3 rerun_verified_numbers.py --update   rewrite verified_numbers.csv from the rerun (after a reviewed change)
  python3 rerun_verified_numbers.py --list     print rows whose printed value deviates from the recomputation

Columns: id, source, where, quantity, printed, recomputed, rel_dev, sheet, inputs, status
  status = "ok" (printed value, where given, within 0.5 % of the recomputation), "deviates" (a documented correction
  or an open question in Revision B; see the chapter's CHANGES file), "source value, corrected in RevB" or "ok (rounding)" (Parts VII
  and VIII, lane B's classes in tools/verified_numbers_classes_r10.md) or "revA, corrected in RevB" (the printed value is
  Revision A's; Revision B prints the recomputed value or boxes the error. Part IV only, BACKLOG 134). The comparison that fails a rerun is recomputed vs stored.
Run with PYTHONDONTWRITEBYTECODE=1 (the scripts run in a scratch directory; nothing is written in T except with --update).
"""
import sys; sys.dont_write_bytecode = True
import csv, os, re, subprocess, tempfile, math
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
OUT = os.path.join(T, '00_Charter', 'verified_numbers.csv')
TOOLS = os.path.join(T, '01_Book', 'RevB', 'tools')
# REVA_WHERE: rows whose 'where' matches carry a Revision A value in 'printed'; Revision B prints the recomputed value or boxes the
# error (lane B's classification, BACKLOG 134 and CHANGES_PartIV.md). Part IV: sections 4.x-7.x. Part V: sections 8.x-10.x and Part I:
# the 22 ids below (lane B, tools/verified_numbers_classes_r7.md, BACKLOG 147). Part VI: sections 11.x-14.x, whose rows VI-NN.01-89 check
# Revision A's printed numbers (recompute_partVI.py docstring); not yet confirmed by lane B in a classes file (BACKLOG row, lane C round 7).
# Parts II and III check published papers, not Revision A, and stay 'deviates' where they deviate.
REVA_IDS_I = set('''I-T2.2-0.2x I-2.30b I-2.44 I-2.45 I-T2.7-mineral I-T2.7-PAOlow I-T2.7-PAOhigh I-T2.7-PGlow I-T2.7-PGhigh I-3.19 I-3.39a I-3.39b
I-1.03 I-2.05b I-2.13b I-2.43 I-1.27 I-2.07 I-2.30 I-2.41 I-2.51 I-3.31'''.split())
# Parts VII and VIII: the 34 rows lane B classified (tools/verified_numbers_classes_r10.md, BACKLOG 231(a)). 'corrected' and 'record' rows
# (16) carry the printed value of the source the row checks, with Revision B's own value beside it; 'rounding' rows (18, incl. VIII) are
# Revision B's recomputation printed at its own precision or as a range. No row is a Revision B error.
SRC_STATUS = 'source value, corrected in RevB'
ROUND_STATUS = 'ok (rounding)'
SRC_IDS_VII = set('''VII-22.86 VII-23.93 VII-23.96 VII-24.23 VII-23.76a VII-23.76b VII-23.76c VII-23.27a VII-23.27b VII-23.108a VII-23.108b VII-23.108c VII-23.111a VII-23.111b VII-23.111c VII-23.123'''.split())
ROUND_IDS = set('''VII-23.16 VII-25.02 VII-25.03 VII-25.04 VII-25.05 VII-25.07 VII-25.08 VII-25.12 VII-25.14 VII-25.15 VII-25.22 VII-25.24 VII-25.26 VII-25.27 VII-25.28 VII-25.29 VIII-28.47 VIII-28.57'''.split())
# BACKLOG 320 / audit F12: lane B's classes for the 65 rows deviating at v1.0 (tools/verified_numbers_deviations_v1.0.md). One id per line (some ids hold spaces).
DEV_A_IDS = set('''II-4.22
II-7.24
II-7.23
III-10.06
II-4.23
II-5.11
III-9.39
II-4.12
III-10.10
II-7.25
II-6.18
II-5.10
II-7.40
III-10.05
II-7.26
II-6.15
III-9.38'''.split(chr(10)))   # register holds the source's or uncorrected figure; RevB prints the recomputed value beside it
DEV_B_IDS = set('''IV-13.126
IV-13.172
IV-13.125
IV-14.121
IV-12.91
IV-13.170
V-17.98
II-5.41
V-16.126
IV-11.98
IV-14.127
IV-14.110
V-16.113
V-16.93
IV-13.193
IV-13.195
II-6.11
V-16.123
V-16.124
V-17.105
V-16.116
II-7.60
II-7.5-duplex-peened 1%
IV-12.90
IV-11.97
V-17.103
V-17.113
V-17.112
V-17.99
IV-14.116
IV-12.81
V-15.109
V-15.129
IV-12.93
IV-14.122
V-15.141
V-16.117
II-5.94
II-4.41
II-4.45'''.split(chr(10)))   # RevB prints the recomputed value at its own digits or as a bound
DEV_C_IDS = set('''V-16.121
IV-14.117'''.split(chr(10)))   # book corrected in round 12 (F1); the rerun below carries the corrected recomputation
DEV_D_IDS = set('''II-5.14
II-5.15
IV-14.107
II-7.21
II-7.22
VI-18.98'''.split(chr(10)))   # row id not printed in the text; the printed value is right
DEV_A_STATUS = 'source value, corrected in RevB'
DEV_C_STATUS = 'ok (corrected in round 12)'
DEV_D_STATUS = 'ok (row id not printed)'
SOURCES = [  # (source label, script, printed-value column in that script's csv, regex on 'where' for Revision A sections or None)
    ('book RevB Part I', os.path.join(TOOLS, 'recompute_partI.py'), 'revA', None, REVA_IDS_I),
    ('book RevB Part II', os.path.join(TOOLS, 'recompute_partII.py'), 'printed', None),
    ('book RevB Part III', os.path.join(TOOLS, 'recompute_partIII.py'), 'printed', None),
    ('book RevB Part IV', os.path.join(TOOLS, 'recompute_partIV.py'), 'printed', r'^[4-7]\.\d'),
    ('book RevB Part V', os.path.join(TOOLS, 'recompute_partV.py'), 'printed', r'^(8|9|10)\.\d'),
    ('book RevB Part VI', os.path.join(TOOLS, 'recompute_partVI.py'), 'printed', r'^1[1-4]\.\d'),
    ('book RevB Part VII', os.path.join(TOOLS, 'recompute_partVII.py'), 'printed', None),
    ('book RevB Part VIII', os.path.join(TOOLS, 'recompute_partVIII.py'), 'printed', None),
    ('book RevB Part IX', os.path.join(TOOLS, 'recompute_partIX.py'), 'printed', None),
    ('book RevB Part X', os.path.join(TOOLS, 'recompute_partX.py'), 'printed', None),
]
REVA_STATUS = 'revA, corrected in RevB'
COLS = ['id', 'source', 'where', 'quantity', 'printed', 'recomputed', 'rel_dev', 'sheet', 'inputs', 'status']
TOL_PRINTED = 0.005

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def run_source(label, script, pcol, reva_where=None, reva_ids=()):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'out.csv')
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        r = subprocess.run([sys.executable, '-B', script, out], cwd=tmp, env=env, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.isfile(out):
            raise SystemExit('FAILED to run %s:\n%s' % (script, r.stderr[-800:]))
        rows = []
        for x in csv.DictReader(open(out, encoding='utf-8')):
            printed = x.get(pcol, '')
            p, v = num(printed), num(x['recomputed'])
            status = 'ok'
            if p is not None and v is not None and p != 0 and abs((v - p) / p) > TOL_PRINTED: status = 'deviates'
            if status == 'deviates' and ((reva_where and re.match(reva_where, x['where'].strip())) or x['id'] in reva_ids): status = REVA_STATUS
            if status == 'deviates' and x['id'] in SRC_IDS_VII: status = SRC_STATUS
            elif status == 'deviates' and x['id'] in ROUND_IDS: status = ROUND_STATUS
            if status == 'deviates':
                if x['id'] in DEV_A_IDS: status = SRC_STATUS
                elif x['id'] in DEV_B_IDS: status = ROUND_STATUS
                elif x['id'] in DEV_C_IDS: status = DEV_C_STATUS
                elif x['id'] in DEV_D_IDS: status = DEV_D_STATUS
            rows.append(dict(id=x['id'], source=label, where=x['where'], quantity=x['quantity'], printed=printed,
                             recomputed=x['recomputed'], rel_dev=x.get('rel_dev', ''), sheet=x['sheet'], inputs=x.get('inputs', ''), status=status))
        return rows

def same(a, b):
    na, nb = num(a), num(b)
    if na is not None and nb is not None: return math.isclose(na, nb, rel_tol=1e-9, abs_tol=1e-12)
    return a == b

def main():
    args = sys.argv[1:]
    new = []
    for s in SOURCES: new += run_source(*s)
    seen = {}
    dup = set()
    for r in new:   # a repeated id in a recompute script gets ~2, ~3 so no row is lost
        seen[r['id']] = seen.get(r['id'], 0) + 1
        if seen[r['id']] > 1: dup.add(r['id']); r['id'] = '%s~%d' % (r['id'], seen[r['id']])
    ids = [r['id'] for r in new]
    if dup: print('NOTE repeated ids in the recompute scripts (kept as ~2, ~3):', sorted(dup))
    if '--list' in args:
        for r in new:
            if r['status'] in ('deviates', REVA_STATUS): print('%-14s %-12s %-50s printed %s now %s (%s)' % (r['id'], r['where'], r['quantity'][:50], r['printed'], r['recomputed'], r['rel_dev']))
        return
    old = {r['id']: r for r in csv.DictReader(open(OUT, encoding='utf-8'))} if os.path.isfile(OUT) else {}
    changed = [(r['id'], old[r['id']]['recomputed'], r['recomputed']) for r in new if r['id'] in old and not same(old[r['id']]['recomputed'], r['recomputed'])]
    added = [r['id'] for r in new if r['id'] not in old]
    gone = [i for i in old if i not in set(ids)]
    dev = sum(1 for r in new if r['status'] == 'deviates')
    reva = sum(1 for r in new if r['status'] == REVA_STATUS)
    nsrc = sum(1 for r in new if r['status'] == SRC_STATUS); nrnd = sum(1 for r in new if r['status'] == ROUND_STATUS)
    print('status: %d source value corrected in RevB, %d ok (rounding)' % (nsrc, nrnd))
    print('%d rows rerun (%d printed values deviate by more than %.1f %%, plus %d Revision A values corrected in Revision B); stored %d: %d changed, %d new, %d no longer produced'
          % (len(new), dev, TOL_PRINTED * 100, reva, len(old), len(changed), len(added), len(gone)))
    for c in changed[:30]: print('  CHANGED %s: stored %s, now %s' % c)
    for i in gone[:30]: print('  GONE', i)
    if '--update' in args:
        with open(OUT, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(new)
        print('wrote', OUT)
        return
    sys.exit(1 if (changed or gone) else 0)

if __name__ == '__main__': main()
