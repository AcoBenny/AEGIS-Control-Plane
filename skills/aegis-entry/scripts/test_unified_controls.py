"""Integrated deterministic tests of real HSR, Guardian, ACE and SLC helpers."""
import tempfile
import unittest
from pathlib import Path
from ace import Convergence, question
from control import prepare
from strategy import prompt
from context_guardian import seal, integrity, compact
from test_dynamic_integration import compile_case, dynamic, OWNER, G

class UnifiedControls(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.journal=Convergence(Path(self.tmp.name)/'state.sqlite'); self.addCleanup(self.journal.memory.db.close)
        self.c=compile_case(dynamic())
        q=question('R-base','scope','r1','preserve approved scope','diff',reason='required evidence')
        self.journal.start(self.c,[q],budget=3)
    def scope(self,phase):
        return {'project':OWNER['project'],'task_class':'design','version':OWNER['revision'],'phase':phase}
    def test_pressure_keeps_all_three_phase_outputs(self):
        for phase in ('pre','execute','accept'):
            with self.subTest(phase=phase):
                out=prepare(self.journal,self.c,phase,self.scope(phase),context_observations={'host':'web','warning':True})
                self.assertEqual(out['compiled_prompt'],prompt(self.c,phase))
                self.assertEqual(out['recall_status'],'DEFERRED')
                self.assertIn(G,out['compiled_prompt']['dynamic_routing']['requirements'])
                self.assertEqual(out['research_control'],self.journal.status(self.c))
    def test_local_keeps_route_and_recall(self):
        out=prepare(self.journal,self.c,'execute',self.scope('execute'),context_observations={'host':'local'})
        self.assertEqual(out['compiled_prompt'],prompt(self.c,'execute'))
        self.assertEqual(out['recall_status'],'AVAILABLE')
    def test_semantic_compaction_cannot_alter_route(self):
        frozen=prompt(self.c,'accept'); pin=seal(frozen)
        block=dict(kind='advisory',id='note',scope='fixture',revision='r1',text='Repeated optional explanation')
        self.assertEqual(compact([block,block])['removed'],1)
        self.assertTrue(integrity(frozen,prompt(self.c,'accept'),pin))
        edited=prompt(self.c,'accept'); edited['dynamic_routing']['requirements'].pop(G)
        self.assertFalse(integrity(frozen,edited,pin))
