import json, shutil, sqlite3, tempfile, unittest, multiprocessing as mp
from pathlib import Path
from runtime import AnchoredGate, route_with_observations
from governed import plan_task

KEY=b'f'*32
CONTRACT={'objective':'isolated fixture','revision':'v1','target':'sample','expected':'demo','limit':4,'review':False}

def writer(state,anchor,q):
    g=AnchoredGate(state,anchor,KEY)
    try:q.put(g.put('t','demo')['status'])
    finally:g.close()

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.state=self.root/'state.db'; self.anchor=self.root/'anchor.db'
        self.g=AnchoredGate(self.state,self.anchor,KEY,create=True); self.g.open('t',CONTRACT)
    def tearDown(self): self.g.close();self.tmp.cleanup()
    def restart(self): self.g.close();self.g=AnchoredGate(self.state,self.anchor,KEY)
    def test_provenance(self):
        r=self.g.put('t','demo');self.assertEqual(r['provenance']['adapter'],'aegis.local.sqlite');self.assertTrue(self.g.verify_receipt(r));self.assertFalse(self.g.verify_receipt(dict(r,provenance={})));self.assertEqual(self.g.accept('t')['status'],'ACCEPTED_FIXTURE')
    def test_state_rollback(self):
        old=self.root/'old.db';self.g.close();shutil.copyfile(self.state,old);self.g=AnchoredGate(self.state,self.anchor,KEY);self.g.put('t','demo');self.g.close();shutil.copyfile(old,self.state);self.g=AnchoredGate(self.state,self.anchor,KEY);self.assertRaises(ValueError,self.g.status,'t');self.assertRaises(ValueError,self.g.put,'t','demo')
    def test_both_rollback_with_external_checkpoint(self):
        a=self.root/'a.old';b=self.root/'b.old';self.g.close();shutil.copyfile(self.state,a);shutil.copyfile(self.anchor,b);self.g=AnchoredGate(self.state,self.anchor,KEY);self.g.put('t','demo');cp=self.g.checkpoint();self.g.close();shutil.copyfile(a,self.state);shutil.copyfile(b,self.anchor);self.g=AnchoredGate(self.state,self.anchor,KEY);self.assertRaises(ValueError,self.g.require_checkpoint,cp)
    def test_anchor_tamper(self):
        self.g.db.execute("UPDATE anchor.heads SET generation=99 WHERE id='t'");self.assertRaises(ValueError,self.g.status,'t')
    def test_missing_anchor(self):
        self.g.close();self.anchor.unlink();self.assertRaises(ValueError,AnchoredGate,self.state,self.anchor,KEY)
    def test_missing_state_row(self):
        self.g.db.execute("DELETE FROM governed WHERE id='t'");self.assertRaises(ValueError,self.g.open,'t',CONTRACT)
    def test_atomic_anchor_failure(self):
        cp=self.g.checkpoint();self.g.db.execute("CREATE TRIGGER anchor.broken BEFORE UPDATE ON heads BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(sqlite3.DatabaseError):self.g.put('t','demo')
        self.assertEqual(self.g.checkpoint(),cp);self.assertIsNone(self.g.status('t')['value'])
    def test_retry_after_restart(self):
        r=self.g.put('t','demo');cp=self.g.checkpoint();self.restart();self.assertEqual(self.g.put('t','demo'),r);self.assertEqual(self.g.checkpoint(),cp);self.assertEqual(self.g.status('t')['attempts'],1)
    def test_legacy_restore_denied(self): self.assertRaises(ValueError,self.g.restore,self.g.export('t'))
    def test_review_block(self):
        self.g.open('r',dict(CONTRACT,review=True));self.g.put('r','demo');self.assertEqual(self.g.accept('r')['status'],'BLOCKED_REVIEW')
    def test_source_pinning(self):
        r=self.g.put('t','demo');self.assertEqual(r['provenance']['runtime'],self.g.runtime_id);self.assertEqual(set(self.g.runtime_info['sources']),{'core.py','governed.py','runtime.py'});self.assertTrue(self.g.require_checkpoint(self.g.checkpoint()))
    def test_capability_hints_not_proof(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=route_with_observations('bugfix','windows',caps,{'skill_reader','reviewer','windows_runtime','test_runtime'},'windows');self.assertIn('review',r['blocked']);self.assertIn('windows_runtime',r['blocked']);self.assertEqual(r['assurance'],'LOCAL_RUNTIME_OBSERVATION_ONLY')
    def test_needs_are_explicit(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('research','benchmark',caps,{'skill_reader','retrieval','test_runtime'},needs=['benchmark']);self.assertIn('routing_evaluation',r['assignments']);self.assertRaises(ValueError,plan_task,'research','',caps,set(),needs=['unknown'])
    def test_same_intent_concurrent_writers(self):
        ctx=mp.get_context('spawn');q=ctx.Queue();ps=[ctx.Process(target=writer,args=(self.state,self.anchor,q)) for _ in range(2)]
        for p in ps:p.start()
        for p in ps:p.join(10);self.assertEqual(p.exitcode,0)
        self.assertEqual(sorted(q.get(timeout=2) for _ in ps),['ALLOW','ALLOW']);self.assertEqual(self.g.status('t')['attempts'],1);self.assertEqual(len(self.g.status('t')['receipts']),1)
    def test_pair_alias(self): self.assertRaises(ValueError,AnchoredGate,self.state,self.state,KEY)
    def test_persistent_pivot(self):
        self.g.put('t','x');self.g.put('t','y');r=self.g.put('t','demo');self.restart();self.assertEqual(r,self.g.put('t','z'));self.assertEqual(r['status'],'PIVOT');self.assertEqual(self.g.status('t')['attempts'],2)
    def test_runtime_mismatch(self):
        self.g.runtime_id='wrong';self.assertRaises(ValueError,self.g.status,'t')
    def test_anchor_generation_advances_only_on_change(self):
        a=self.g.checkpoint();self.g.status('t');self.assertEqual(a,self.g.checkpoint());self.g.put('t','demo');b=self.g.checkpoint();self.assertNotEqual(a,b);self.g.accept('t');self.assertNotEqual(b,self.g.checkpoint())
    def test_explicit_need_unavailable(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text());r=plan_task('design','interface',caps,{'skill_reader'},needs=['ui_change']);self.assertIn('ux_review',r['blocked']);self.assertIn('review',r['blocked'])
    def test_external_checkpoint_guards_mutation(self):
        a=self.root/'a.old';b=self.root/'b.old';self.g.close();shutil.copyfile(self.state,a);shutil.copyfile(self.anchor,b);self.g=AnchoredGate(self.state,self.anchor,KEY);self.g.put('t','demo');cp=self.g.checkpoint();self.g.close();shutil.copyfile(a,self.state);shutil.copyfile(b,self.anchor);self.g=AnchoredGate(self.state,self.anchor,KEY,expected_checkpoint=cp);self.assertRaises(ValueError,self.g.put,'t','demo')
    def test_checkpoint_guard_advances(self):
        cp=self.g.checkpoint();self.g.close();self.g=AnchoredGate(self.state,self.anchor,KEY,expected_checkpoint=cp);self.g.put('t','demo');self.assertNotEqual(self.g.checkpoint(),cp);self.assertEqual(self.g.accept('t')['status'],'ACCEPTED_FIXTURE')
if __name__=='__main__':unittest.main()
