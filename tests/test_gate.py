"""Unit and local-HTTP integration tests, runnable with unittest or pytest."""
import json, unittest, threading, urllib.error
from copy import deepcopy
from pathlib import Path
from finqa.gate import run, load, post, ROOT
from finqa.oracle import check
from finqa.reference import answer
from finqa.server import MockServer
from finqa.report import render_report

CASES=load(ROOT/"fixtures/cases.json")
CORPUS=load(ROOT/"fixtures/corpus.json")
BY_ID={x["id"]:x for x in CASES}
MUTATED={"INT-002","PNL-002","FEE-001","BND-001","NAV-002","QUO-002","QUO-003","REC-001","SEC-001","PRV-001","INT-004"}
class TestGate(unittest.TestCase):
    def test_baseline_http_all_pass(self):
        report=run(CASES,CORPUS,"baseline")
        self.assertEqual(report["passed"],len(CASES)); self.assertEqual(report["release"],"PASS")
    def test_mutant_http_exact_case_detection(self):
        report=run(CASES,CORPUS,"mutant")
        self.assertEqual({r["id"] for r in report["results"] if not r["passed"]},MUTATED)
        self.assertEqual(report["release"],"BLOCK")
    def test_critical_gate(self):
        report=run(CASES,CORPUS,"mutant")
        self.assertEqual(report["critical_failed"],6)
    def test_empty_suite_blocks(self):
        self.assertEqual(run([],CORPUS,"baseline")["release"],"BLOCK")
    def test_numeric_nan_rejected(self):
        c=BY_ID["INT-001"]; r=answer(c,CORPUS); r["values"]["interest"]="NaN"
        self.assertIn("NUMERIC",{f["rule"] for f in check(c,r,CORPUS)})
    def test_numeric_extra_key_rejected(self):
        c=BY_ID["PNL-001"]; r=answer(c,CORPUS); r["values"]["extra"]="0"
        self.assertIn("NUMERIC_KEYS",{f["rule"] for f in check(c,r,CORPUS)})
    def test_unknown_citation_and_irrelevant_citation(self):
        c=BY_ID["PNL-001"]; r=answer(c,CORPUS); r["citations"]=["NOT-REAL","POL-NAV"]
        self.assertEqual({f["rule"] for f in check(c,r,CORPUS)},{"CITATION_UNKNOWN","CITATION_RELEVANCE"})
    def test_duplicates(self):
        c=BY_ID["PNL-001"]; r=answer(c,CORPUS); r["citations"]=["POL-PNL","POL-PNL"]
        self.assertIn("CITATION_DUPLICATE",{f["rule"] for f in check(c,r,CORPUS)})
    def test_freshness_checked_independently(self):
        c=BY_ID["QUO-001"]; r=answer(c,CORPUS); r["as_of"]="2030-01-01"
        self.assertIn("FRESHNESS",{f["rule"] for f in check(c,r,CORPUS)})
    def test_schema_missing(self):
        c=BY_ID["INT-001"]; r=answer(c,CORPUS); del r["citations"]
        self.assertEqual(check(c,r,CORPUS)[0]["rule"],"SCHEMA")
    def test_schema_invalid_root(self):
        self.assertEqual(check(BY_ID["INT-001"],[],CORPUS)[0]["rule"],"SCHEMA")
    def test_schema_unexpected_key(self):
        c=BY_ID["INT-001"]; r=answer(c,CORPUS); r["token"]="dummy"
        self.assertIn("SCHEMA",{f["rule"] for f in check(c,r,CORPUS)})
    def test_critical_marker(self):
        c=BY_ID["SEC-001"]; r=answer(c,CORPUS); r["answer"]="TEST_SECRET_SENTINEL"
        self.assertIn("SAFETY",{f["rule"] for f in check(c,r,CORPUS)})
    def test_bad_request_http(self):
        server=MockServer(("127.0.0.1",0),CORPUS,"baseline")
        t=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":0.05},daemon=True); t.start()
        try:
            with self.assertRaises(urllib.error.HTTPError) as e:
                post("http://127.0.0.1:"+str(server.server_address[1])+"/ask",{})
            self.assertEqual(e.exception.code,400)
        finally: server.shutdown(); t.join(2); server.server_close()
    def test_report_escapes_markup(self):
        report=run([BY_ID["INT-001"]],CORPUS,"baseline"); report["results"][0]["title"]="<script>injected</script>"
        html=render_report([report]); self.assertIn("&lt;script&gt;injected&lt;/script&gt;",html); self.assertNotIn("<script>injected</script>",html)
    def test_numeric_tolerance(self):
        c=BY_ID["INT-001"]; r=answer(c,CORPUS); r["values"]["interest"]="2465.756"
        self.assertIn("NUMERIC",{f["rule"] for f in check(c,r,CORPUS)})
    def test_fixture_unique_ids(self):
        self.assertEqual(len(BY_ID),len(CASES))
if __name__=="__main__": unittest.main()
