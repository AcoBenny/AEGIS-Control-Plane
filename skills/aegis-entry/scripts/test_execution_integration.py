"""Synthetic integration on real public/packaged ACP compiler, ACE, AKG and APM.
No external model or host calls. Run in an isolated ACP checkout.
"""
import tempfile
import unittest
from pathlib import Path
from strategy import compile_contract,prompt
from ace import Convergence,question
from control import prepare
from execution_advisor import pin
from test_execution_advisor import obs

OWNER={'project':'fixture-aegis','objective':'Test advisory execution','revision':'rev1','milestone':'routing','budget':0,'allowed':['read','test'],'protected':['main'],'requirements':[{'id':'E','instruction':'Run fixture tests','evidence':'unit receipt','resource':'runtime','trigger':'execute'}]}
SCOPE={'project':'fixture-aegis','task_class':'test','version':'rev1','phase':'execute'}
class RealIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.c=compile_contract(OWNER,{},['runtime']);self.path=Path(self.tmp.name)/'state.sqlite';self.guard=Convergence(self.path);self.addCleanup(self.guard.memory.db.close);self.q=question('R-E','routing','fixture/rev1','model route','test receipt',reason='required');self.guard.start(self.c,[self.q],budget=3);self.ob=obs(binding=pin(prompt(self.c,'execute')),role='direct',complexity='simple',write_scope=[])
    def run_prepare(self,**kw):return prepare(self.guard,self.c,'execute',SCOPE,**kw)
    def test_real_compiled_prompt_and_journal_unchanged(self):
        b=self.run_prepare();r=self.run_prepare(execution_observations=self.ob);self.assertEqual(r.pop('execution_advice')['decision'],'DIRECT');self.assertEqual(r,b);self.assertEqual(r['compiled_prompt'],prompt(self.c,'execute'));self.assertEqual(self.guard.status(self.c)['remaining_units'],3)
    def test_web_floor_hold_preserves_compiler_and_journal(self):
        baseline=self.run_prepare()
        ob=dict(self.ob,host='web',native_selection=False,minimum_effort='high',current=dict(id='qualified-A',effort='low',receipt='observed-1'))
        r=self.run_prepare(execution_observations=ob)
        self.assertEqual(r.pop('execution_advice')['decision'],'HOLD_AFFECTED')
        self.assertEqual(r,baseline)
        self.assertEqual(self.guard.status(self.c)['remaining_units'],3)
    def test_real_pending_gate(self):
        self.guard.begin(self.c,self.q['id'],'inspect',relevance_reviewed=True);r=self.run_prepare(execution_observations=self.ob);self.assertEqual(r['execution_advice']['decision'],'HOLD_AFFECTED');self.assertEqual(r['research_control']['decision'],'HOLD_PENDING_EFFECT')
    def test_real_context_gate(self):
        r=self.run_prepare(execution_observations=self.ob,context_observations={'host':'web'});self.assertNotIn('execution_advice',r);self.assertEqual(r['recall_status'],'DEFERRED')
    def test_real_resume_keeps_budget(self):
        a=self.guard.begin(self.c,self.q['id'],'inspect',relevance_reviewed=True)['attempt_id'];self.guard.finish(self.c,a,outcome='FAILED',receipt='fixture/failure',recoverable=True);r=self.run_prepare(execution_observations=self.ob);self.assertEqual(r['research_control']['remaining_units'],2);self.assertEqual(r['execution_advice']['decision'],'DIRECT');
        with Convergence(self.path) as other:self.assertEqual(other.status(self.c)['remaining_units'],2)
if __name__=='__main__':unittest.main()
