import copy
import json
import unittest
from pathlib import Path
from audit_ledger import audit


class LedgerStructureTests(unittest.TestCase):
    def setUp(self):
        self.d = json.loads(Path(__file__).with_name("example-ledger.json").read_text(encoding="utf-8"))
        self.c = self.d["claims"][0]

    def test_valid(self):
        self.assertEqual(audit(self.d), [])

    def test_unknown_reference(self):
        self.c["support"] = ["missing"]
        self.assertTrue(audit(self.d))

    def test_snippet_not_inspected(self):
        self.d["sources"][0]["access"] = "LEAD"
        self.assertTrue(audit(self.d))

    def test_inaccessible(self):
        self.d["sources"][0]["access"] = "INACCESSIBLE"
        self.assertTrue(audit(self.d))

    def test_syndication(self):
        s = copy.deepcopy(self.d["sources"][0]); s["id"] = "S2"
        self.d["sources"].append(s)
        self.c["support"] = ["S1", "S2"]; self.c["independent_corroboration"] = True
        self.assertTrue(audit(self.d))

    def test_distinct_declared_origins(self):
        s = copy.deepcopy(self.d["sources"][0]); s.update(id="S2", origin="document-B")
        self.d["sources"].append(s)
        self.c["support"] = ["S1", "S2"]; self.c["independent_corroboration"] = True
        self.assertEqual(audit(self.d), [])

    def test_unresolved_conflict(self):
        self.c["unresolved_conflict"] = True
        self.assertTrue(audit(self.d))

    def test_conflicted_missing_counterevidence(self):
        self.c.update(status="CONFLICTED", unresolved_conflict=True)
        self.assertTrue(audit(self.d))

    def test_missing_limitation(self):
        self.c.update(status="BLOCKED", limitation="")
        self.assertTrue(audit(self.d))

    def test_duplicate_source(self):
        self.d["sources"].append(copy.deepcopy(self.d["sources"][0]))
        self.assertTrue(audit(self.d))

    def test_duplicate_claim(self):
        self.d["claims"].append(copy.deepcopy(self.c))
        self.assertTrue(audit(self.d))

    def test_bad_types(self):
        self.c["status"] = []
        self.c["support"] = [{}]
        self.assertTrue(audit(self.d))

    def test_empty_claims(self):
        self.d["claims"] = []
        self.assertTrue(audit(self.d))


if __name__ == "__main__":
    unittest.main()
