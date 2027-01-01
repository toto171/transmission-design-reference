"""S27 tests. Expected values are typed from the sources (page cited), not read back from the module."""
import copy
import csv
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
sys.path.insert(0, FOLDER)
import s27_roadmap as R  # noqa: E402


class TestRegister(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = R.load_register()

    def test_validate_clean(self):
        self.assertEqual(R.validate(self.doc), [])

    def test_every_row_has_date_source_confidence(self):
        for r in self.doc["rows"]:
            self.assertTrue(r["date"], r["id"])
            self.assertGreaterEqual(len(r["sources"]), 1, r["id"])
            self.assertIn(r["confidence"], ("High", "Medium", "Low"), r["id"])

    def test_ids_unique(self):
        ids = [r["id"] for r in self.doc["rows"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_all_five_registers_present(self):
        for reg in ("trends", "standards", "regulation", "patents", "open_questions"):
            self.assertGreater(len(self.doc["by_register"][reg]), 0, reg)

    def test_unsourced_row_is_rejected(self):
        bad = copy.deepcopy(self.doc)
        bad["rows"][0]["sources"] = []
        self.assertTrue(any("fewer than 1" in p for p in R.validate(bad, check_library=False)))

    def test_unknown_library_id_is_rejected(self):
        bad = copy.deepcopy(self.doc)
        bad["rows"][0]["sources"] = [{"id": "L12-999", "loc": ""}]
        self.assertTrue(any("L12-999" in p for p in R.validate(bad)))

    def test_bad_confidence_and_date_rejected(self):
        bad = copy.deepcopy(self.doc)
        bad["rows"][0]["confidence"] = "certain"
        bad["rows"][1]["date"] = "yesterday"
        probs = R.validate(bad, check_library=False)
        self.assertTrue(any("certain" in p for p in probs))
        self.assertTrue(any("yesterday" in p for p in probs))

    def test_undefined_gap_rejected(self):
        bad = copy.deepcopy(self.doc)
        bad["rows"][0]["note"] = "see GAP-99"
        self.assertTrue(any("GAP-99" in p for p in R.validate(bad, check_library=False)))

    def test_regulation_history_required(self):
        bad = copy.deepcopy(self.doc)
        for r in bad["rows"]:
            if r["id"] == "REG-EU-001":
                r["history"] = []
        self.assertTrue(any("REG-EU-001" in p and "history" in p for p in R.validate(bad, check_library=False)))


class TestTrendsFromSources(unittest.TestCase):
    """BACKLOG 265 / ch36 erratum: rows are written from sources, not from the SPEC examples."""

    @classmethod
    def setUpClass(cls):
        cls.t = {r["id"]: r for r in R.load_register()["by_register"]["trends"]}

    def test_us_speed_count_row_cites_epa_trends(self):
        r = self.t["TRD-001"]
        self.assertIn("L12-012", [s["id"] for s in r["sources"]])
        for frag in ("33 %", "60 %", "8 %"):  # EPA Trends 2025 printed p. 76
            self.assertIn(frag, r["direction"])

    def test_no_plateau_claim(self):
        for r in self.t.values():
            self.assertNotIn("plateau", (r["direction"] + r.get("leaders", "")).lower())

    def test_dct_share_is_a_declared_gap(self):
        r = self.t["TRD-004"]
        self.assertIn("GAP-01", r["gap"])
        self.assertNotRegex(r["direction"].replace("56 % of the fleet by 2025", ""), r"\d+ ?% of (new )?(vehicles|cars)")

    def test_india_manual_share_not_stated(self):
        r = self.t["TRD-010"]
        self.assertIn("GAP-04", r["gap"])
        self.assertIn("C13-013", [s["id"] for s in r["sources"]])
        self.assertNotIn("dominant", r["direction"])

    def test_two_speed_ev_row(self):
        r = self.t["TRD-006"]
        ids = [s["id"] for s in r["sources"]]
        self.assertTrue({"L12-012", "B10-S01", "B9"} <= set(ids))

    def test_manual_row(self):  # EPA printed p. 79
        r = self.t["TRD-003"]
        self.assertIn("MY2021", r["direction"])
        self.assertIn("MY2012", r["direction"])


class TestTargetsInForce(unittest.TestCase):
    def test_india_cafe_coefficients_per_fy(self):
        # L13-020 Table 1.1: a, c per FY; b = 1229 kg throughout
        a = {2027: 0.00158, 2028: 0.00152, 2029: 0.00148, 2030: 0.00139, 2031: 0.00131}
        c = {2027: 3.9960, 2028: 3.8600, 2029: 3.7585, 2030: 3.5313, 2031: 3.3273}
        for y in a:
            t = R.targets_in_force("India", y)
            self.assertEqual(t["target_id"], "TGT-IN-002")
            co = t["fuel_co2_coefficients"]
            self.assertEqual(co["a"], a[y])
            self.assertEqual(co["b"], 1229)
            self.assertEqual(co["c"], c[y])
            self.assertEqual(t["fuel_co2_metric"]["status"], "draft")

    def test_india_before_cafe_has_midc_and_no_invented_metric(self):
        t = R.targets_in_force("India", 2025)
        self.assertEqual(t["target_id"], "TGT-IN-001")
        self.assertEqual(t["cycle"]["value"], "MIDC")
        self.assertIsNone(t["fuel_co2_metric"]["value"])
        self.assertTrue(t["fuel_co2_metric"]["gap"].startswith("GAP-"))

    def test_india_gradeability_7_degrees_and_noise_90(self):
        t = R.targets_in_force("India", 2026)
        self.assertIn("7 degrees", t["gradeability_rule"]["value"])  # AIS-003 clause 6.2
        self.assertIn("90 dB(A)", t["noise_rule"]["value"])           # AIS-020 clause 10
        self.assertIn("interior", t["noise_rule"]["value"])

    def test_india_after_horizon_is_a_gap(self):
        t = R.targets_in_force("India", 2032)
        self.assertFalse(t["in_force"])
        self.assertIn("GAP-16", t["gap"])

    def test_eu_steps(self):
        self.assertIn("15 %", R.targets_in_force("EU", 2025)["fuel_co2_metric"]["value"])    # Reg 2019/631 Art. 1(4)
        self.assertIn("55 %", R.targets_in_force("EU", 2030)["fuel_co2_metric"]["value"])    # ICCT 2023, Reg 2023/851
        self.assertIn("100 %", R.targets_in_force("EU", 2035)["fuel_co2_metric"]["value"])
        self.assertIn("100 %", R.targets_in_force("EU", 2040)["fuel_co2_metric"]["value"])   # open-ended
        self.assertEqual(R.targets_in_force("EU", 2030)["cycle"]["value"], "WLTP")

    def test_missing_values_are_gaps_not_numbers(self):
        t = R.targets_in_force("EU", 2030)
        for f in ("gradeability_rule", "noise_rule", "ev_test_standards"):
            self.assertIsNone(t[f]["value"])
            self.assertIn("GAP-13", t[f]["gap"])

    def test_unknown_market(self):
        with self.assertRaises(ValueError):
            R.targets_in_force("Mars", 2030)

    def test_file_matches_function(self):
        with open(R.TARGETS_JSON, encoding="utf8") as fh:
            f = json.load(fh)
        self.assertEqual(f["markets"]["India"]["2028"], R.targets_in_force("India", 2028))
        self.assertEqual(sorted(f["markets"]), ["China", "EU", "India", "US"])

    def test_every_held_field_has_a_source(self):
        with open(R.TARGETS_JSON, encoding="utf8") as fh:
            f = json.load(fh)
        for m, years in f["markets"].items():
            for y, e in years.items():
                if not e["in_force"]:
                    continue
                for k in R.TARGET_FIELDS:
                    if e[k]["value"] is not None:
                        self.assertTrue(e[k]["sources"], f"{m} {y} {k}")


class TestRegulationRows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = {r["id"]: r for r in R.load_register()["by_register"]["regulation"]}

    def test_cafe_draft_not_overwritten(self):
        r = self.r["REG-IN-002"]
        self.assertEqual(r["status"], "draft")
        self.assertEqual([h["date"] for h in r["history"]], ["2026-07-16", "2026-10"])
        self.assertIn("2027-04-01", r["effective"])

    def test_eu_2019_631_values(self):
        r = self.r["REG-EU-001"]
        self.assertIn("15 %", r["metric"])
        self.assertIn("37.5 %", r["metric"])
        self.assertIn("superseded", r["status"])

    def test_us_dates(self):
        self.assertIn("2022-07-01", self.r["REG-US-001"]["effective"])
        self.assertIn("2024-06-17", self.r["REG-US-002"]["effective"])


class TestStandardsMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = R.load_register()
        cls.m = R.standards_matrix(cls.doc)

    def test_section5_editions(self):
        # S27 SPEC section 5 step 2
        want = {"ISO 6336-5": "2016", "ISO/TS 6336-20": "2022", "ISO 281": "2007", "DIN 743": "2012",
                "ISO 10300": "2023", "ISO 23509": "2016", "ISO 1328-1": "2013", "VDI 2230-1": "2015"}
        for std, ed in want.items():
            rows = [x for x in self.m if x["standard"] == std]
            self.assertTrue(rows, std)
            self.assertTrue(any(ed in x["edition_implemented"] for x in rows), std)

    def test_completeness_against_specs(self):
        self.assertEqual(R.missing_from_matrix(self.doc), [])

    # Completeness independent of the module's scan and family list (BACKLOG 309(b)): this test
    # carries its own pattern and its own named exclusions, and reads the written CSV.
    _TOKEN = re.compile(r"\b([A-Z]{2,8}(?:[/-][A-Z]{2,8})*)[ -]([A-Z]{0,3}\d[\w\-\.]*)")
    _EXCLUDED = {  # family -> reason (not a standards-body designation)
        "AISI": "steel grade", "NASA": "steel data set", "AT": "speed count", "ATF": "fluid type", "ATF/DCTF": "fluid type",
        "BACKLOG": "log id", "ERRATA": "log id", "BVR": "symbol", "CHD": "symbol", "CVT": "type", "DCT": "type",
        "EDU": "drive unit", "EPA": "dataset", "EU": "label", "EV": "label", "FTP": "drive cycle", "FVA": "research-association procedure",
        "FZG": "rig code", "GR": "symbol", "HRC": "hardness scale", "LLS": "vehicle", "LOW": "label", "LWS": "vehicle",
        "MC": "part code", "NADCA": "library id", "NS": "label", "OD": "label", "RHVF": "chain model", "RP": "suffix",
        "SP": "label", "SR": "symbol", "SS": "symbol", "SSP": "platform", "TBR": "symbol", "TDF": "part code",
        "THS": "model year", "TM": "report number", "TR": "label", "UA": "symbol", "US": "label", "WARN": "flag", "ZF": "model",
    }
    _NOT_STD = {"SAE 4320", "SAE 8620", "SAE 9310", "SAE 2019-01-1303", "SAE 810102"}

    def test_completeness_independent_scan(self):
        def key(s):
            return re.sub(r"[\s\-]+", " ", s).strip().upper()
        with open(R.MATRIX_CSV, encoding="utf8", newline="") as fh:
            matrix = {(r["sheet"], key(r["standard"])) for r in csv.DictReader(fh)}
        alias = {"GL 4": "API GL-4", "GL 5": "API GL-5"}
        missing = []
        for f in sorted(glob.glob(os.path.join(R.ROOT, "03_Sheets", "S[0-2][0-9]_*", "SPEC.md"))):
            sh = os.path.basename(os.path.dirname(f))[:3]
            if sh == "S27":
                continue
            with open(f, encoding="utf8") as fh:
                txt = fh.read()
            for m in self._TOKEN.finditer(txt):
                fam = m.group(1)
                if fam in self._EXCLUDED:
                    continue
                body = re.sub(r"-type$", "", m.group(2).rstrip(".-"))
                des = alias.get(f"{fam.replace('ANSI/', '')} {body}", f"{fam.replace('ANSI/', '')} {body}")
                if des in self._NOT_STD:
                    continue
                if (sh, key(des)) not in matrix:
                    missing.append(f"{sh} {des}")
            if re.search(r"\bAIAG-VDA\b", txt) and (sh, key("AIAG-VDA FMEA handbook")) not in matrix:
                missing.append(f"{sh} AIAG-VDA")
        self.assertEqual(sorted(set(missing)), [])

    def test_added_designations_present(self):
        # BACKLOG 309(a): rows typed from the review, with the sheets that cite them
        want = {"JASO M349": {"S12"}, "MIL-HDBK-338B": {"S25"}, "MIL-STD-1629A": {"S25"},
                "AIAG-VDA FMEA handbook": {"S25"}, "API GL-4": {"S04", "S18", "S19", "S20"}, "API GL-5": {"S08", "S20"}}
        for std, shs in want.items():
            self.assertEqual({x["sheet"] for x in self.m if x["standard"] == std}, shs, std)

    def test_planted_missing_standard_is_found(self):
        doc = copy.deepcopy(self.doc)
        doc["by_register"]["standards"] = [r for r in doc["by_register"]["standards"] if r["standard"] != "ISO 4406"]
        self.assertTrue(any("ISO 4406" in x for x in R.missing_from_matrix(doc)))

    def test_non_standards_are_excluded(self):
        found = R.spec_designations()
        for bad in ("SAE 8620", "SAE 4320", "SAE 810102"):
            self.assertNotIn(bad, found)

    def test_current_edition_not_invented(self):
        for x in self.m:
            self.assertEqual(x["edition_current"], "")
            self.assertIn(x["status"], ("catalogue_not_checked", "edition_unstated"))

    def test_csv_columns(self):
        with open(R.MATRIX_CSV, encoding="utf8", newline="") as fh:
            rd = csv.DictReader(fh)
            self.assertEqual(rd.fieldnames, R.MATRIX_COLUMNS)
            self.assertEqual(len(list(rd)), len(self.m))


class TestDiff(unittest.TestCase):
    def test_planted_change_detected(self):
        old = R.load_register()
        new = copy.deepcopy(old)
        for r in new["rows"]:
            if r["id"] == "REG-IN-002":
                r["status"] = "final"
                r["history"].append({"date": "2026-11-08", "status": "final", "source": "L13-020"})
        new["rows"].append(dict(new["rows"][0], id="TRD-099"))
        new["rows"] = [r for r in new["rows"] if r["id"] != "OQ-008"]
        d = R.diff(old, new)
        self.assertEqual(d["added"], ["TRD-099"])
        self.assertEqual(d["removed"], ["OQ-008"])
        self.assertEqual([c["id"] for c in d["changed"]], ["REG-IN-002"])
        self.assertEqual(set(d["changed"][0]["fields"]), {"status", "history"})
        self.assertEqual(d["changed"][0]["fields"]["status"], {"old": "draft", "new": "final"})

    def test_identical_is_empty(self):
        a = R.load_register()
        self.assertEqual(R.diff(a, copy.deepcopy(a)), {"added": [], "removed": [], "changed": []})

    def test_cli_exit_codes(self):
        old = R.load_register()
        new = copy.deepcopy(old)
        new["rows"][0]["confidence"] = "Low"
        with tempfile.TemporaryDirectory() as td:
            a = os.path.join(td, "a.json")
            b = os.path.join(td, "b.json")
            for p, d in ((a, old), (b, new)):
                with open(p, "w", encoding="utf8") as fh:
                    json.dump({k: v for k, v in d.items() if k != "by_register"}, fh)
            cli = os.path.join(FOLDER, "diff_roadmap.py")
            same = subprocess.run([sys.executable, cli, a, a], capture_output=True, text=True, encoding="utf8")
            chg = subprocess.run([sys.executable, cli, a, b], capture_output=True, text=True, encoding="utf8")
        self.assertEqual(same.returncode, 0)
        self.assertEqual(chg.returncode, 1)
        self.assertIn("~ " + old["rows"][0]["id"], chg.stdout)


class TestOutputsOnDisk(unittest.TestCase):
    def test_roadmap_md_is_current(self):
        with open(R.ROADMAP_MD, encoding="utf8", newline="") as fh:
            self.assertEqual(fh.read(), R.render_md())

    def test_md_lists_every_non_standard_row(self):
        md = R.render_md()
        for r in R.load_register()["rows"]:
            if r["register"] != "standards":
                self.assertIn(f"**{r['id']}**", md)

    def test_md_newest_first(self):
        md = R.render_md()
        sec = md.split("## Technology trends")[1].split("## ")[0]
        years = [int(l[4:8]) for l in sec.splitlines() if l.startswith("### ")]
        self.assertEqual(years, sorted(years, reverse=True))

    def test_schema_rejects_extra_field_in_source(self):
        s = R._load_schema()
        errs = R.check_schema({"id": "L12-012", "loc": "", "x": 1}, {"$ref": "#/$defs/source"}, s)
        self.assertTrue(any("unexpected" in e for e in errs))

    def test_unhandled_schema_keyword_is_reported(self):
        # BACKLOG 309(c): a keyword the checker does not implement is a problem, not silently ignored
        s = R._load_schema()
        errs = R.check_schema("abc", {"type": "string", "maxLength": 1}, s)
        self.assertTrue(any("maxLength" in e and "not handled" in e for e in errs))
        self.assertEqual(R.check_schema("abc", {"type": "string", "title": "t"}, s), [])

    def test_shipped_schema_uses_only_handled_keywords(self):
        s = R._load_schema()
        used = set()

        def walk(n, in_names=False):
            if isinstance(n, dict):
                for k, v in n.items():
                    if not in_names:
                        used.add(k)
                    walk(v, k in ("properties", "$defs") and not in_names)
            elif isinstance(n, list):
                for x in n:
                    walk(x)
        walk(s)
        self.assertEqual(used - R.HANDLED_KEYWORDS - R.ANNOTATION_KEYWORDS, set())


if __name__ == "__main__":
    unittest.main()
