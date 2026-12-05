import json, tempfile, unittest, multiprocessing as mp
from pathlib import Path
from governed import Gate, plan_task

KEY=b'k'*32
CONTRACT={'objective':'isolated fixture','revision':'v1','target':'sample','expected':'demo','limit':4,'review':False}

def worker(path, value, q):
    g=Gate(path,KEY)
    try: q.put(g.put('t',value)['status'])
    finally: g.close()

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=str(Path(self.tmp.name)/'state.db'); self.g=Gate(self.path,KEY); self.g.open('t',CONTRACT)
    def tearDown(self): self.g.close();self.tmp.cleanup()
    def test_before_effect(self): self.assertEqual(self.g.accept('t')['status'],'BLOCKED')
    def test_end_to_end(self):
        self.assertEqual(self.g.put('t','demo')['status'],'ALLOW'); self.assertEqual(self.g.accept('t')['status'],'ACCEPTED_FIXTURE'); self.assertEqual(self.g.status('t')['value'],'demo')
    def test_dedup(self):
        a=self.g.put('t','bad');self.assertEqual(a,self.g.put('t','bad'));self.assertEqual(self.g.status('t')['attempts'],1)
    def test_family_limit(self):
        self.g.put('t','bad1');self.g.put('t','bad2');self.assertEqual(self.g.put('t','demo')['status'],'PIVOT');self.assertIsNone(self.g.status('t')['value'])
    def test_restart(self):
        r=self.g.put('t','demo');self.g.close();self.g=Gate(self.path,KEY);self.assertEqual(self.g.put('t','demo'),r);self.assertEqual(self.g.accept('t')['status'],'ACCEPTED_FIXTURE')
    def test_wrong_key(self):
        other=Gate(self.path,b'x'*32)
        try: self.assertRaises(ValueError,other.status,'t')
        finally: other.close()
    def test_modified_state(self):
        self.g.put('t','demo'); self.g.db.execute("UPDATE governed SET body=replace(body,'demo','evil') WHERE id='t'");self.assertRaises(ValueError,self.g.accept,'t')
    def test_contract(self): self.assertRaises(ValueError,self.g.open,'t',dict(CONTRACT,expected='evil'))
    def test_review(self):
        self.g.open('r',dict(CONTRACT,review=True)); self.g.put('r','demo');self.assertEqual(self.g.accept('r')['status'],'BLOCKED_REVIEW')
    def test_scope(self): self.assertRaises(KeyError,self.g.put,'unknown','demo')
    def test_rollback(self):
        self.g.db.execute("CREATE TRIGGER broken BEFORE UPDATE ON governed BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(Exception): self.g.put('t','demo')
        self.assertIsNone(self.g.status('t')['value'])
    def test_receipt_auth(self):
        r=self.g.put('t','demo'); self.assertTrue(self.g.verify_receipt(r));self.assertFalse(self.g.verify_receipt(dict(r,status='DENY')))
    def test_race(self):
        ctx=mp.get_context('spawn');q=ctx.Queue();ps=[ctx.Process(target=worker,args=(self.path,'demo',q)) for _ in range(2)]
        for p in ps:p.start()
        for p in ps:p.join(10);self.assertEqual(p.exitcode,0)
        self.assertEqual(sorted(q.get(timeout=2) for _ in ps),['ALLOW','ALLOW']);self.assertEqual(self.g.status('t')['attempts'],1);self.assertEqual(len(self.g.status('t')['receipts']),1)
    def test_after_accept(self):
        self.g.put('t','demo'); self.g.accept('t');self.assertEqual(self.g.put('t','new')['status'],'CLOSED')
    def test_budget(self):
        self.g.open('b',dict(CONTRACT,limit=1));self.g.put('b','wrong');self.assertEqual(self.g.put('b','demo')['status'],'DENY_BUDGET')
    def test_bad_input(self): self.assertRaises(ValueError,self.g.put,'t',None)
    def test_export(self):
        self.g.put('t','demo'); snapshot=self.g.export('t'); other=Gate(str(Path(self.tmp.name)/'restored.db'),KEY)
        try: other.restore(snapshot);self.assertEqual(other.status('t'),self.g.status('t'));self.assertRaises(ValueError,other.restore,dict(snapshot,body='{}'))
        finally: other.close()
    def test_no_overwrite_restore(self):
        snapshot=self.g.export('t');self.g.put('t','demo');self.assertRaises(ValueError,self.g.restore,snapshot)
    def test_persistent_hold(self):
        self.g.put('t','bad1');self.g.put('t','bad2');r=self.g.put('t','new');self.g.close();self.g=Gate(self.path,KEY);self.assertEqual(self.g.put('t','different'),r);self.assertIn(r,self.g.status('t')['receipts']);self.assertEqual(self.g.status('t')['attempts'],2)
    def test_windows_gate(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('bugfix','windows',caps,{'skill_reader','test_runtime','reviewer'},'windows',True);self.assertIn('windows_runtime',r['blocked']);self.assertIn('security',r['assignments']);self.assertIn('control',r['assignments']);self.assertIn('resource_selection',r['assignments'])
    def test_anre_gate(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('research','anre',caps,{'skill_reader','retrieval','repo_reader','test_runtime','reviewer'},'anre_content');self.assertEqual(r['status'],'ROUTED');self.assertIn('source_scope',r['assignments']);self.assertIn('question_integrity',r['assignments'])
    def test_unknown_domain(self): self.assertRaises(ValueError,plan_task,'bugfix','',[],set(),'invented')
    def test_anre_without_reviewer(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('research','anre',caps,{'skill_reader','retrieval','repo_reader','test_runtime'},'anre_content');self.assertIn('review',r['blocked'])
    def test_windows_research_no_native_gate(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('research','windows',caps,{'skill_reader','retrieval'},'windows');self.assertEqual(r['status'],'ROUTED');self.assertNotIn('windows_runtime',r['assignments'])
if __name__=='__main__': unittest.main()
