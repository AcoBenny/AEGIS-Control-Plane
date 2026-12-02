import json, tempfile, unittest, subprocess, sys
from pathlib import Path
from core import Kernel, compile_route, fingerprint

CAPS=[{'id':'debug','obligations':['diagnose'],'tags':['bug'],'requires':[],'priority':1}, {'id':'tdd','obligations':['regression'],'tags':['test'],'requires':[],'priority':1}, {'id':'qa','obligations':['review'],'tags':[],'requires':['reviewer'],'priority':1}, {'id':'duplicate','obligations':['diagnose'],'tags':[],'requires':[],'priority':2}]
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.db=Path(self.tmp.name)/'state.db'; self.k=Kernel(self.db)
        self.k.open('t',{'objective':'fixture','revision':'h1','allowed':['put'],'protected':['locked'],'budget':2})
    def tearDown(self): self.k.close(); self.tmp.cleanup()
    def runop(self,i='a',key='item',value='x'): return self.k.put('t',i,key,value)
    def test_route(self):
        r=compile_route('bugfix','bug test',CAPS,{'reviewer'}); self.assertEqual(r['selected'],['debug','tdd','qa']); self.assertFalse(r['blocked'])
    def test_missing(self): self.assertEqual(compile_route('bugfix','',CAPS,set())['blocked'],['review'])
    def test_unknown_task_class(self): self.assertRaises(ValueError,compile_route,'unknown','',CAPS,set())
    def test_duplicate_registry(self): self.assertRaises(ValueError,compile_route,'bugfix','',CAPS+[CAPS[0]],set())
    def test_put(self): self.assertEqual(self.runop()['status'],'ALLOW'); self.assertEqual(self.k.value('t','item'),'x')
    def test_denial(self): self.assertEqual(self.runop(key='LOCKED')['status'],'DENY_PROTECTED'); self.assertIsNone(self.k.value('t','LOCKED'))
    def test_invalid_key(self): self.assertEqual(self.runop(key='../x')['status'],'DENY_INPUT')
    def test_duplicate(self): self.assertEqual(self.runop(),self.runop()); self.assertEqual(len(self.k.receipts('t')),1)
    def test_id_collision(self): self.runop(); self.assertRaises(ValueError,self.runop,value='y')
    def test_semantic_duplicate(self): self.assertEqual(self.runop(),self.runop(i='b')); self.assertEqual(len(self.k.receipts('t')),1)
    def test_budget(self): self.runop(); self.runop('b','second'); self.assertEqual(self.runop('c','third')['status'],'DENY_BUDGET')
    def test_contract_lock(self): self.assertRaises(ValueError,self.k.open,'t',{'objective':'changed'})
    def test_restart(self):
        r=self.runop(); self.k.close(); self.k=Kernel(self.db); self.assertEqual(self.k.receipts('t'),[r]); self.assertEqual(self.k.value('t','item'),'x')
    def test_cross_process(self):
        r=self.runop(); out=subprocess.check_output([sys.executable,str(Path(__file__).with_name('core.py')),str(self.db),'t'],text=True); self.assertEqual(json.loads(out),[r])
    def test_rollback(self):
        self.k.db.execute("CREATE TRIGGER broken BEFORE INSERT ON receipts BEGIN SELECT RAISE(ABORT,'fixture'); END")
        with self.assertRaises(Exception): self.runop()
        self.assertIsNone(self.k.value('t','item')); self.assertEqual(self.k.receipts('t'),[])
    def test_denial_persistent(self):
        r=self.runop(key='locked');self.k.close();self.k=Kernel(self.db);self.assertEqual(self.k.receipts('t'),[r])
    def test_scope(self): self.assertRaises(KeyError,self.k.put,'unknown','a','item','x')
    def test_no_fake_qa(self): self.assertFalse(self.runop()['independent_review'])
    def test_fingerprint(self): self.assertEqual(fingerprint({'b':2,'a':1}),fingerprint({'a':1,'b':2}))
    def test_no_optional_when_blocked(self): self.assertEqual(compile_route('bugfix','bug',CAPS,set())['status'],'BLOCKED')
    def test_alias_collision(self): self.runop(key='Item'); self.assertEqual(self.k.value('t','item'),'x')
    def test_invalid_budget(self): self.assertRaises(ValueError,self.k.open,'bad',{'objective':'x','revision':'h','allowed':['put'],'protected':[],'budget':-1})
    def test_alias_binding(self):
        self.runop();self.runop(i='b');self.assertRaises(ValueError,self.runop,i='b',key='other')
    def test_immutable_effect(self):
        self.runop();self.assertEqual(self.runop(i='b',value='y')['status'],'DENY_IMMUTABLE');self.assertEqual(self.k.value('t','item'),'x')
    def test_budget_boolean(self):
        self.assertRaises(ValueError,self.k.open,'bad',{'objective':'x','revision':'h','allowed':['put'],'protected':[],'budget':True})
    def test_denied_action(self):
        self.k.open('other',{'objective':'x','revision':'h','allowed':[],'protected':[],'budget':1});self.assertEqual(self.k.put('other','a','item','x')['status'],'DENY_ACTION')
    def test_cross_task(self):
        self.runop();self.k.open('other',self.k.contract('t'));self.assertEqual(self.k.receipts('other'),[]);self.assertIsNone(self.k.value('other','item'))
    def test_two_connections(self):
        other=Kernel(self.db)
        try:
            self.runop();self.assertEqual(other.put('t','b','second','x')['status'],'ALLOW');self.assertEqual(self.runop('c','third')['status'],'DENY_BUDGET')
        finally: other.close()
if __name__=='__main__': unittest.main()
