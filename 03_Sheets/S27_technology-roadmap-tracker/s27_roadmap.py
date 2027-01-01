"""S27 technology roadmap tracker: a dated register, not a calculation.

SPEC: 03_Sheets/S27_technology-roadmap-tracker/SPEC.md (v0.1). Register sheet, no workbook, no
calibration marks (SPEC section 6), no benchmark case (section 7). It is accepted on its JSON/CSV
outputs and schema validation (SPEC_CONVENTIONS, 'Built means').

roadmap.json is the register (the source of truth). Everything else is derived from it:
roadmap.md (render_md), targets_in_force.json (targets_in_force), standards_matrix.csv
(standards_matrix). diff_roadmap.py compares two roadmap.json files with diff().

Every row carries a date, a source list (library L/C ids, pack B ids, or a named log) and a
confidence tag (SPEC section 7). A value that no held source gives is a GAP-nn text in the row,
never a number.
"""
from __future__ import annotations

import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VERSION = "0.1.0"
ROADMAP_JSON = os.path.join(HERE, "roadmap.json")
SCHEMA_JSON = os.path.join(HERE, "schema.json")
ROADMAP_MD = os.path.join(HERE, "roadmap.md")
TARGETS_JSON = os.path.join(HERE, "targets_in_force.json")
MATRIX_CSV = os.path.join(HERE, "standards_matrix.csv")
MATRIX_COLUMNS = ["sheet", "standard", "edition_implemented", "edition_current", "status", "edition_source"]
TARGET_FIELDS = ["cycle", "fuel_co2_metric", "gradeability_rule", "noise_rule", "ev_test_standards"]
TARGET_YEARS = list(range(2024, 2036))
REGISTERS = ["trends", "standards", "regulation", "patents", "open_questions", "target"]


# --------------------------------------------------------------------------- load
def load_register(path: str | None = None) -> dict:
    """Read roadmap.json (S27 SPEC section 4). Returns the document with rows grouped:
    doc['rows'] is the flat list; doc['by_register'][name] the rows of each register."""
    with open(path or ROADMAP_JSON, encoding="utf8") as fh:
        doc = json.load(fh)
    by = {r: [] for r in REGISTERS}
    for row in doc.get("rows", []):
        by.setdefault(row.get("register", "?"), []).append(row)
    doc["by_register"] = by
    return doc


def _load_schema() -> dict:
    with open(SCHEMA_JSON, encoding="utf8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------- mini JSON-Schema checker
def _is_type(v, t) -> bool:
    if t == "string":
        return isinstance(v, str)
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "null":
        return v is None
    if t == "array":
        return isinstance(v, list)
    if t == "object":
        return isinstance(v, dict)
    if t == "boolean":
        return isinstance(v, bool)
    return False


# Keywords this checker acts on, and annotation keywords that carry no constraint. Any other
# keyword in a schema is reported (BACKLOG 309(c)), so a later schema edit cannot be accepted silently.
HANDLED_KEYWORDS = {"$ref", "oneOf", "const", "type", "enum", "pattern", "minLength", "required", "properties",
                    "additionalProperties", "minItems", "items"}
ANNOTATION_KEYWORDS = {"$defs", "$schema", "title", "description"}


def check_schema(value, schema: dict, root: dict, path: str = "$") -> list[str]:
    """Validate `value` against the JSON-Schema subset used by schema.json. Returns problems,
    including one per schema keyword the checker does not handle (HANDLED_KEYWORDS)."""
    errs: list[str] = []
    for kw in sorted(set(schema) - HANDLED_KEYWORDS - ANNOTATION_KEYWORDS):
        errs.append(f"{path}: schema keyword {kw!r} is not handled by this checker")
    if "$ref" in schema:
        ref = schema["$ref"]
        node = root
        for part in ref.lstrip("#/").split("/"):
            node = node[part]
        errs += check_schema(value, node, root, path)
        extra = {k: v for k, v in schema.items() if k not in ("$ref", "$defs", "$schema", "title", "description")}
        if extra:
            errs += check_schema(value, extra, root, path)
        return errs
    if "oneOf" in schema:
        ok = [i for i, s in enumerate(schema["oneOf"]) if not check_schema(value, s, root, path)]
        if len(ok) != 1:
            errs.append(f"{path}: matches {len(ok)} of the oneOf alternatives (need exactly 1)")
            if not ok and isinstance(value, dict):  # report the errors of the alternative named by 'register'
                for s in schema["oneOf"]:
                    node = s
                    if "$ref" in s:
                        node = root
                        for part in s["$ref"].lstrip("#/").split("/"):
                            node = node[part]
                    if node.get("properties", {}).get("register", {}).get("const") == value.get("register"):
                        errs += check_schema(value, node, root, path)
        return errs
    if "const" in schema and value != schema["const"]:
        errs.append(f"{path}: expected {schema['const']!r}, got {value!r}")
        return errs
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_is_type(value, x) for x in types):
            errs.append(f"{path}: type {type(value).__name__} not in {types}")
            return errs
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}: shorter than {schema['minLength']}")
    if isinstance(value, dict):
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}: missing required field {req!r}")
        props = schema.get("properties", {})
        for k, v in value.items():
            if k in props:
                errs += check_schema(v, props[k], root, f"{path}.{k}")
            elif schema.get("additionalProperties") is False:
                errs.append(f"{path}: unexpected field {k!r}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        if "items" in schema:
            for i, v in enumerate(value):
                errs += check_schema(v, schema["items"], root, f"{path}[{i}]")
    return errs


# --------------------------------------------------------------------------- source ids
_SRC_PATTERNS = [
    r"^L\d{2}-\d{3}$", r"^C\d{2}-\d{3}$", r"^B\d{1,2}(-S\d{2})?$", r"^S\d{2} SPEC$",
    r"^BACKLOG \d+$", r"^DECISION_LOG \d{4}-\d{2}-\d{2}$",
]


def _library_ids() -> tuple[set, set, set]:
    """(L ids in manifests, C ids in cited_not_held, B codes / B-S ids from benchmark packs)."""
    held, cited, packs = set(), set(), set()
    for m in glob.glob(os.path.join(ROOT, "02_Library", "*", "manifest.csv")):
        with open(m, encoding="utf8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("id"):
                    held.add(r["id"])
    for m in glob.glob(os.path.join(ROOT, "02_Library", "*", "cited_not_held.csv")):
        with open(m, encoding="utf8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("ref_id"):
                    cited.add(r["ref_id"])
    for d in glob.glob(os.path.join(ROOT, "04_Benchmarks", "B*_*")):
        packs.add(os.path.basename(d).split("_")[0])
        s = os.path.join(d, "sources.csv")
        if os.path.exists(s):
            with open(s, encoding="utf8", newline="") as fh:
                for r in csv.DictReader(fh):
                    if r.get("source_id"):
                        packs.add(r["source_id"])
    return held, cited, packs


def validate(doc: dict | None = None, check_library: bool = True) -> list[str]:
    """Acceptance checks (SPEC sections 7 and 8). Returns a list of problems; empty means valid.

    1. schema.json on every row of roadmap.json (and on targets_in_force.json, standards_matrix.csv
       when they exist);
    2. ids unique; every row has a date, >= 1 source id and a confidence tag;
    3. source ids have a known form and, with check_library, exist in the library manifests,
       the cited-not-held files or the benchmark packs;
    4. every GAP-nn referenced (rows or targets_in_force) is defined in the register's gaps table, and every defined gap is referenced;
    5. regulation rows keep history (pitfall, SPEC section 9)."""
    doc = doc or load_register()
    schema = _load_schema()
    probs: list[str] = []
    for p in check_schema({k: v for k, v in doc.items() if k != "by_register"}, schema, schema):
        probs.append("roadmap.json " + p)
    seen = set()
    held = cited = packs = set()
    if check_library:
        held, cited, packs = _library_ids()
        if not held:
            probs.append("library manifests not found: source ids not checked against the library")
    gap_refs = set()
    for row in doc["rows"]:
        rid = row.get("id", "?")
        if rid in seen:
            probs.append(f"{rid}: duplicate id")
        seen.add(rid)
        for s in row.get("sources", []):
            sid = s.get("id", "")
            if not any(re.match(p, sid) for p in _SRC_PATTERNS):
                probs.append(f"{rid}: source id {sid!r} has no known form")
            elif check_library and held:
                if sid.startswith("L") and sid not in held:
                    probs.append(f"{rid}: {sid} not in a library manifest")
                if sid.startswith("C") and sid not in cited:
                    probs.append(f"{rid}: {sid} not in a cited_not_held file")
                if re.match(r"^B\d", sid) and sid not in packs:
                    probs.append(f"{rid}: {sid} not a benchmark pack or pack source")
        txt = json.dumps(row, ensure_ascii=False)
        gap_refs |= set(re.findall(r"GAP-\d{2}", txt))
        if row.get("register") == "regulation" and not row.get("history") and row.get("status") != "cited, not held":
            probs.append(f"{rid}: regulation row without history")
    gaps = doc.get("gaps", {})
    gap_refs |= set(re.findall(r"GAP-\d{2}", json.dumps(build_targets_json(doc))))
    for g in sorted(gap_refs - set(gaps)):
        probs.append(f"{g} referenced but not defined in the register's gaps table")
    for g in sorted(set(gaps) - gap_refs):
        probs.append(f"{g} defined but never referenced")
    if os.path.exists(TARGETS_JSON):
        with open(TARGETS_JSON, encoding="utf8") as fh:
            tj = json.load(fh)
        for p in check_schema(tj, {"$ref": "#/$defs/targets_in_force_file"}, schema, "targets_in_force.json"):
            probs.append(p)
        for mk, years in tj.get("markets", {}).items():
            for y, entry in years.items():
                for p in check_schema(entry, {"$ref": "#/$defs/targets_in_force_entry"}, schema, f"targets_in_force.json {mk} {y}"):
                    probs.append(p)
    if os.path.exists(MATRIX_CSV):
        with open(MATRIX_CSV, encoding="utf8", newline="") as fh:
            rd = csv.DictReader(fh)
            cols = rd.fieldnames or []
            for p in check_schema(cols, {"$ref": "#/$defs/standards_matrix_columns"}, schema, "standards_matrix.csv header"):
                probs.append(p)
            if set(cols) != set(MATRIX_COLUMNS):
                probs.append(f"standards_matrix.csv header {cols} != {MATRIX_COLUMNS}")
            for i, r in enumerate(rd, 2):
                if not r["sheet"] or not r["standard"]:
                    probs.append(f"standards_matrix.csv line {i}: empty sheet or standard")
    return probs


# --------------------------------------------------------------------------- targets in force
def targets_in_force(market: str, year: int, doc: dict | None = None) -> dict:
    """Targets the market sets for `year` (SPEC section 4; read by S01 and S02).

    Year convention: a calendar year; for India the fiscal year that STARTS in `year`
    (year 2027 = FY2027-28, April 2027 to March 2028), the way CAFE 2027 labels its table 1.1.
    Picks the target row with the latest effective_from <= year whose effective_to is None or >= year.
    Returns {'market','year','in_force':True,'target_id',<five fields>,'caveats'} or
    {'in_force':False,'gap':...} when no held row covers the year. Fields keep their own
    sources and status ('draft' is not 'final'); a field whose value is None names its GAP-nn.
    For a row linked to a regulation row with per-FY coefficients (India CAFE 2027) the entry
    adds 'fuel_co2_coefficients' for that FY."""
    doc = doc or load_register()
    rows = [r for r in doc["by_register"]["target"] if r["market"].lower() == market.lower()]
    if not rows:
        raise ValueError(f"no targets held for market {market!r}; markets: "
                         + ", ".join(sorted({r['market'] for r in doc['by_register']['target']})))
    cand = [r for r in rows if r["effective_from"] <= year and (r["effective_to"] is None or r["effective_to"] >= year)]
    if not cand:
        return {"market": rows[0]["market"], "year": year, "in_force": False,
                "gap": f"GAP-16: no target row for {rows[0]['market']} covers {year} (held rows run "
                       f"{min(r['effective_from'] for r in rows)} to {max((r['effective_to'] or 9999) for r in rows)})"}
    r = max(cand, key=lambda x: x["effective_from"])
    out = {"market": r["market"], "year": year, "in_force": True, "target_id": r["id"]}
    for f in TARGET_FIELDS:
        out[f] = r[f]
    caveats = [f"{f}: {r[f].get('gap') or r[f].get('note')}" for f in TARGET_FIELDS if r[f].get("gap") or r[f].get("note")]
    if any(r[f].get("status") == "draft" for f in TARGET_FIELDS):
        caveats.append("draft instrument: the value may change at final notification")
    out["caveats"] = caveats
    reg_id = r.get("regulation_row")
    if reg_id:
        reg = next((x for x in doc["by_register"]["regulation"] if x["id"] == reg_id), None)
        tbl = (reg or {}).get("table_1_1", {})
        fy = f"FY{year}-{(year + 1) % 100:02d}"
        if fy in tbl:
            out["fuel_co2_coefficients"] = dict(tbl[fy], fy=fy, units=tbl.get("units", ""))
    return out


def build_targets_json(doc: dict | None = None) -> dict:
    """targets_in_force.json content: per market, per year in TARGET_YEARS (SPEC section 4)."""
    doc = doc or load_register()
    markets = sorted({r["market"] for r in doc["by_register"]["target"]})
    return {"register": "S27", "version": VERSION, "years": TARGET_YEARS,
            "year_convention": "calendar year; India: fiscal year starting in that year",
            "markets": {m: {str(y): targets_in_force(m, y, doc) for y in TARGET_YEARS} for m in markets}}


# --------------------------------------------------------------------------- standards matrix
def standards_matrix(doc: dict | None = None) -> list[dict]:
    """Sheet code x standard x edition implemented x edition current x status (SPEC section 4).

    edition_current is blank until a catalogue check is recorded (the catalogues are not
    reachable from the agents); status says so ('catalogue_not_checked') or that the SPEC does
    not state the edition ('edition_unstated')."""
    doc = doc or load_register()
    out = []
    for r in doc["by_register"]["standards"]:
        out.append({"sheet": r["sheet"], "standard": r["standard"], "edition_implemented": r["edition_implemented"],
                    "edition_current": r["edition_current"] or "", "status": r["status"],
                    "edition_source": r.get("edition_source", "")})
    out.sort(key=lambda x: (x["sheet"], x["standard"]))
    return out


# Broad designation scan (BACKLOG 309(b)): an upper-case family of 2-8 letters (joined by '/' or '-'),
# a separator, and a token that starts with up to three letters and a digit. Every family found is
# treated as a standard designation and must be in the matrix UNLESS it is named in
# NON_STANDARD_FAMILIES with the reason; a new family therefore fails the completeness test.
_BROAD = re.compile(r'\b([A-Z]{2,8}(?:[/-][A-Z]{2,8})*)[ -]([A-Z]{0,3}\d[\w\-\.]*)')
_HYPHEN_ACRONYM = re.compile(r'\b([A-Z]{2,8}(?:-[A-Z]{2,8})+)\b(?!-?\d)')   # e.g. AIAG-VDA (no number)
NON_STANDARD_FAMILIES = {
    "AISI": "steel grade", "NASA": "NASA 9310 steel data set", "AT": "automatic transmission speed count",
    "ATF": "fluid type", "ATF/DCTF": "fluid type", "BACKLOG": "log id", "ERRATA": "log id",
    "BVR": "ratio symbol", "CHD": "case-hardening depth symbol", "CVT": "transmission type",
    "DCT": "transmission type", "EDU": "drive-unit name (Tesla EDU 211 ratio)", "EPA": "dataset name (EPA MY2019)",
    "EU": "label", "EV": "label", "FTP": "drive cycle name (FTP 75)", "FVA": "FVA research-association test procedure (FVA 54), not a standards-body publication",
    "FZG": "test rig load-stage code", "GR": "ratio symbol", "HRC": "hardness scale", "LLS": "vehicle name",
    "LOW": "gear label", "LWS": "vehicle name", "MC": "part code", "NADCA": "library id (L07-094)", "NS": "numbering label",
    "OD": "operating-point label", "RHVF": "chain variator model", "RP": "recommended-practice suffix of a designation already listed",
    "SP": "section/part label", "SR": "slide-roll ratio symbol", "SS": "symbol", "SSP": "vehicle platform code",
    "TBR": "ratio symbol", "TDF": "part code", "THS": "Toyota Hybrid System model year", "TM": "report number of a held source",
    "TR": "label inside a designation already listed", "UA": "conductance symbol", "US": "label", "WARN": "flag label",
    "ZF": "transmission model",
}
# Designations written without their body prefix in a SPEC, mapped to the matrix name.
ALIASES = {"GL 4": "API GL-4", "GL 5": "API GL-5", "AIAG-VDA": "AIAG-VDA FMEA handbook"}
NOT_STANDARDS = {"SAE 4320": "steel grade", "SAE 8620": "steel grade", "SAE 9310": "steel grade",
                 "SAE 2019-01-1303": "technical paper number", "SAE 810102": "technical paper number"}


def norm_key(s: str) -> str:
    """Comparison key: separators ' ' and '-' are equivalent ('MIL-STD-1629A' == 'MIL-STD 1629A')."""
    return re.sub(r"[\s\-]+", " ", s).strip().upper()


def spec_designations(sheets_dir: str | None = None) -> dict[str, set[str]]:
    """Standard-like designations found in the SPEC.md of S01-S26 by the broad scan (_BROAD,
    _HYPHEN_ACRONYM), normalised: edition years stripped (the ':' ends the token), trailing '.', '-'
    and '-type' removed, 'ANSI/' dropped, ALIASES applied; families in NON_STANDARD_FAMILIES and
    designations in NOT_STANDARDS dropped. Returns {designation: {sheet codes}}."""
    d = sheets_dir or os.path.join(ROOT, "03_Sheets")
    found: dict[str, set[str]] = {}
    for f in sorted(glob.glob(os.path.join(d, "S[0-2][0-9]_*", "SPEC.md"))):
        sh = os.path.basename(os.path.dirname(f))[:3]
        if sh == "S27":
            continue
        with open(f, encoding="utf8") as fh:
            t = fh.read()
        for m in _BROAD.finditer(t):
            fam = m.group(1)
            if fam in NON_STANDARD_FAMILIES:
                continue
            fam = fam.replace("ANSI/", "")
            body = re.sub(r"-type$", "", m.group(2).rstrip(".-"))
            des = ALIASES.get(f"{fam} {body}", f"{fam} {body}")
            if des not in NOT_STANDARDS:
                found.setdefault(des, set()).add(sh)
        for m in _HYPHEN_ACRONYM.finditer(t):
            found.setdefault(ALIASES.get(m.group(1), m.group(1)), set()).add(sh)
    return found


def missing_from_matrix(doc: dict | None = None, sheets_dir: str | None = None) -> list[str]:
    """Designations found in S01-S26 SPEC text but absent from the matrix for that sheet
    (SPEC section 8 completeness test). Empty list = complete."""
    have = {(r["sheet"], norm_key(r["standard"])) for r in standards_matrix(doc)}
    return sorted(f"{sh} {des}" for des, shs in spec_designations(sheets_dir).items() for sh in shs
                  if (sh, norm_key(des)) not in have)


# --------------------------------------------------------------------------- diff
def diff(old: dict, new: dict) -> dict:
    """Rows added, removed and changed between two register documents (SPEC section 5 step 6).

    Rows are matched on id. 'changed' lists {id, fields:{name:{old,new}}}; list order inside a
    field counts. The history of a regulation row is a field, so a status change shows up as
    a change of 'status' and of 'history'."""
    o = {r["id"]: r for r in old["rows"]}
    n = {r["id"]: r for r in new["rows"]}
    changed = []
    for rid in sorted(set(o) & set(n)):
        if o[rid] != n[rid]:
            keys = sorted(set(o[rid]) | set(n[rid]))
            fields = {k: {"old": o[rid].get(k), "new": n[rid].get(k)} for k in keys if o[rid].get(k) != n[rid].get(k)}
            changed.append({"id": rid, "fields": fields})
    return {"added": sorted(set(n) - set(o)), "removed": sorted(set(o) - set(n)), "changed": changed}


def render_diff(d: dict) -> str:
    lines = [f"added {len(d['added'])}, removed {len(d['removed'])}, changed {len(d['changed'])}"]
    lines += [f"+ {i}" for i in d["added"]] + [f"- {i}" for i in d["removed"]]
    for c in d["changed"]:
        lines.append(f"~ {c['id']}: " + ", ".join(c["fields"]))
        for k, v in c["fields"].items():
            lines.append(f"    {k}: {_short(v['old'])} -> {_short(v['new'])}")
    return "\n".join(lines) + "\n"


def _short(v, n=90) -> str:
    s = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return s if len(s) <= n else s[: n - 3] + "..."


# --------------------------------------------------------------------------- markdown
_TITLES = {"trends": "Technology trends", "regulation": "Regulation calendar", "target": "Targets in force (read by S01 and S02)",
           "standards": "Standards matrix (see standards_matrix.csv)", "patents": "Patent watch", "open_questions": "Open questions"}
_FIELDS = {
    "trends": ["architecture", "metric", "market", "direction", "leaders", "gap", "note"],
    "regulation": ["jurisdiction", "instrument", "effective", "cycle", "metric", "impact", "gap"],
    "target": ["market", "effective_from", "effective_to"],
    "patents": ["assignee", "cpc_classes", "assignees", "queries", "last_checked", "filing", "relevance", "sheet_affected", "note"],
    "open_questions": ["question", "why", "affects", "owner", "review_date", "resolution"],
}


def _srcs(row) -> str:
    return "; ".join(s["id"] + (f" ({s['loc']})" if s.get("loc") else "") for s in row.get("sources", []))


def render_md(doc: dict | None = None) -> str:
    """The human register (SPEC section 4): one section per register, rows newest first by date."""
    doc = doc or load_register()
    L = [f"# S27 technology roadmap register", "",
         f"Version {doc['version']} (SPEC v{doc['spec_version']}), built {doc['built']}. Generated from roadmap.json by "
         f"s27_roadmap.render_md(); edit the JSON, not this file. Each row: date, source IDs, confidence. "
         f"A value no held source gives is a GAP-nn text, not a number.", ""]
    for reg in ["trends", "regulation", "target", "patents", "open_questions", "standards"]:
        rows = sorted(doc["by_register"][reg], key=lambda r: (r["date"], r["id"]), reverse=True)
        L += [f"## {_TITLES[reg]}", ""]
        if reg == "standards":
            L += ["| Sheet | Standard | Edition implemented | Edition current | Status |", "| --- | --- | --- | --- | --- |"]
            for m in standards_matrix(doc):
                L.append(f"| {m['sheet']} | {m['standard']} | {m['edition_implemented'] or '-'} | {m['edition_current'] or '-'} | {m['status']} |")
            L.append("")
            continue
        by_date: dict[str, list] = {}
        for r in rows:
            by_date.setdefault(r["date"], []).append(r)
        for d, rs in by_date.items():
            L += [f"### {d}", ""]
            for r in sorted(rs, key=lambda x: x["id"]):
                head = f"- **{r['id']}** [{r['confidence']}]" + (f" status: {r['status']}" if isinstance(r.get("status"), str) else "")
                L.append(head)
                for f in _FIELDS[reg]:
                    v = r.get(f)
                    if v in (None, "", []):
                        continue
                    if isinstance(v, list):
                        v = "; ".join(v)
                    L.append(f"  - {f.replace('_', ' ')}: {v}")
                if reg == "target":
                    for f in TARGET_FIELDS:
                        t = r[f]
                        val = t["value"] if t["value"] is not None else t.get("gap", "")
                        L.append(f"  - {f.replace('_', ' ')}: {val}" + (f" [{t['status']}]" if t.get("status") and t["status"] != "final" else ""))
                if reg == "regulation":
                    L.append(f"  - status: {r['status']}")
                    for h in r.get("history", []):
                        L.append(f"  - history {h['date']}: {h['status']} ({h['source']})")
                    if r.get("table_1_1"):
                        t = r["table_1_1"]
                        for fy in sorted(k for k in t if k.startswith("FY")):
                            L.append(f"  - {fy}: a = {t[fy]['a']}, b = {t[fy]['b']}, c = {t[fy]['c']}")
                        L.append(f"  - table 1.1 units: {t['units']}")
                if r.get("note"):
                    pass
                L.append(f"  - sources: {_srcs(r)}")
            L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


# --------------------------------------------------------------------------- outputs
def write_outputs(doc: dict | None = None) -> list[str]:
    """Write roadmap.md, targets_in_force.json and standards_matrix.csv from roadmap.json."""
    doc = doc or load_register()
    with open(ROADMAP_MD, "w", encoding="utf8", newline="\n") as fh:
        fh.write(render_md(doc))
    with open(TARGETS_JSON, "w", encoding="utf8", newline="\n") as fh:
        json.dump(build_targets_json(doc), fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(MATRIX_CSV, "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=MATRIX_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(standards_matrix(doc))
    return [ROADMAP_MD, TARGETS_JSON, MATRIX_CSV]


if __name__ == "__main__":
    d = load_register()
    paths = write_outputs(d)
    probs = validate(d)
    print("wrote:", *[os.path.basename(p) for p in paths])
    print("rows:", len(d["rows"]), {k: len(v) for k, v in d["by_register"].items()})
    print("validate:", "OK" if not probs else f"{len(probs)} problem(s)")
    for p in probs:
        print("  ", p)
    miss = missing_from_matrix(d)
    print("matrix completeness:", "OK" if not miss else miss)
    sys.exit(1 if probs or miss else 0)
