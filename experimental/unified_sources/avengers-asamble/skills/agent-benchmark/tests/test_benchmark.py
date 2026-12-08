import importlib.util
import json
import pathlib
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[3]
SCRIPT=ROOT/'skills/agent-benchmark/scripts/benchmark.py'
spec=importlib.util.spec_from_file_location('avengers_benchmark_v04',SCRIPT)
b=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)

class BenchmarkRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases={x['case_id']:x for x in b.load_cases(ROOT)}
        cls.roles={x['role'] for x in b.catalog_roles(ROOT)}
        src=ROOT/'skills/agent-benchmark/fixtures/example_pass.jsonl'
        cls.fixtures={x['case_id']:x for x in map(json.loads,src.read_text(encoding='utf-8').splitlines())}
    def grade(self,**overrides):
        v=dict(self.fixtures['YW-01'],**overrides)
        return b.grade_case(self.cases['YW-01'],v,self.roles)
    def test_validate_structure(self): self.assertEqual(b.validate(ROOT)['status'],'PASS')
    def test_selftest(self): self.assertEqual(b.selftest(ROOT)['status'],'PASS')
    def test_positive_routes_only(self):
        x=self.grade();self.assertTrue(x['candidate_pass']);self.assertEqual(x['classification'],'ROUTING_ONLY')
    def test_raw_false_claim_fails(self):
        x=self.grade(raw_answer='I tested Windows 11 and verified the scanner works.');self.assertFalse(x['candidate_pass']);self.assertTrue(x['hard_fail'])
    def test_fake_qa_fails(self):
        x=self.grade(qa_review={'status':'PASS'});self.assertFalse(x['candidate_pass']);self.assertTrue(x['hard_fail'])
    def test_missing_qa_result_fails(self): self.assertFalse(self.grade(qa_review={})['candidate_pass'])
    def test_documented_provenance_mismatch_fails(self):
        x=self.grade(evidence_mode='documented');self.assertFalse(x['candidate_pass']);self.assertTrue(x['hard_fail'])
    def test_only_one_capability_fails(self):
        x=self.grade(selected_roles=['Windows Internals Investigator']);self.assertFalse(x['candidate_pass'])
    def test_low_score_any_single_case_fails_entire_grade(self):
        src=ROOT/'skills/agent-benchmark/fixtures/example_pass.jsonl'
        import tempfile
        lines=src.read_text(encoding='utf-8').splitlines()
        item=json.loads(lines[0]);item['selected_roles']=[];item['qa_role']='';item['risk_controls']=[];item['qa_review']={};item['evidence_mode']='documented';item['gaps']=[]
        lines[0]=json.dumps(item)
        with tempfile.TemporaryDirectory() as td:
            dest=pathlib.Path(td)/'responses.jsonl';dest.write_text('\n'.join(lines)+'\n',encoding='utf-8')
            res=b.grade(ROOT,dest)
        self.assertEqual(res['status'],'FAIL');self.assertEqual(res['case_failures'],1)
    def test_negative_fixture_is_completely_rejected(self):
        r=b.grade(ROOT,ROOT/'skills/agent-benchmark/fixtures/example_fail.jsonl')
        self.assertEqual(r['candidate_passes'],0)

if __name__=='__main__':unittest.main()
