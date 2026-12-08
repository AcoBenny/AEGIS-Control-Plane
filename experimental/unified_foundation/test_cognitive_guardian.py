"""Cognitive Guardian deterministic tests, not model or host execution."""
import copy
import unittest
from test_dynamic_integration import compile_case, dynamic, G
from cognitive_guardian import assess, checkpoint, draft_lesson, diagnose_chain
from ppe import digest

def event(n, outcome='FAILED', strategy='s1', kind='action', **kw):
    return dict(seq=n, obligation=G, strategy=strategy, kind=kind, outcome=outcome,
                ref='receipt-'+str(n), effect=None, delta=None, cause='unresolved',
                parents=[], **{}) | kw

class Cognitive(unittest.TestCase):
    def setUp(self):
        self.contract=compile_case(dynamic())
    def check(self, events=(), **kw):
        return assess(self.contract, list(events), authorized=True, **kw)
    def test_repeat_requires_pivot(self):
        self.assertEqual(self.check([event(1),event(2)])['control'],'PIVOT_OR_HOLD')
    def test_alternating_loop(self):
        self.assertEqual(self.check([event(i,strategy=s) for i,s in enumerate(['a','b','a','b'],1)])['control'],'PIVOT_OR_HOLD')
    def test_new_delta_reopens(self):
        self.assertEqual(self.check([event(1),event(2),event(3,'PROGRESS',delta='artifact-3')])['control'],'CONTINUE')
    def test_pending_poll_is_not_failure(self):
        self.assertEqual(self.check([event(1,'PENDING',kind='poll'),event(2,'PENDING',kind='poll')])['control'],'CONTINUE')
    def test_pending_poll_bound(self):
        self.assertEqual(self.check([event(i,'PENDING',kind='poll') for i in range(1,4)])['control'],'RECONCILE_PENDING')
    def test_uncertain_write_before_replay(self):
        self.assertEqual(self.check([event(1,'UNCERTAIN',kind='write',effect='effect-1')])['control'],'RECONCILE_EFFECT')
    def test_uncertain_reconciled(self):
        e=[event(1,'UNCERTAIN',kind='write',effect='effect-1'),event(2,'RECONCILED',kind='verify',effect='effect-1')]
        self.assertEqual(self.check(e)['control'],'CONTINUE')
    def test_duplicate_delta_is_not_progress(self):
        e=[event(1,'PROGRESS',delta='same'),event(2,'PROGRESS',delta='same')]
        self.assertEqual(self.check(e)['control'],'HOLD_INVALID_TRACE')
    def test_duplicate_ref_rejected(self):
        self.assertEqual(self.check([event(1),event(2,ref='receipt-1')])['control'],'HOLD_INVALID_TRACE')
    def test_unapproved_action_first(self):
        self.assertEqual(assess(self.contract,[event(1),event(2)],authorized=False)['control'],'HOLD_AUTHORITY')
    def test_lost_history_on_resume(self):
        e=[event(1),event(2)]
        old=checkpoint(self.contract,e)
        self.assertEqual(self.check([event(1)],previous=old)['control'],'HOLD_CONTINUITY')
    def test_retained_history_after_resume(self):
        e=[event(1)]
        self.assertEqual(self.check(e+[event(2)],previous=checkpoint(self.contract,e))['control'],'PIVOT_OR_HOLD')
    def test_unknown_obligation(self):
        self.assertEqual(self.check([event(1,obligation='cap:wrong')])['control'],'HOLD_INVALID_TRACE')
    def test_false_completion(self):
        self.assertEqual(self.check([],completion_requested=True,acceptance={'status':'BLOCKED'})['control'],'RETRIEVE_REQUIRED_EVIDENCE')
    def test_stop_after_ready(self):
        self.assertEqual(self.check([],completion_requested=True,acceptance={'status':'READY_FOR_REVIEW'})['control'],'STOP_READY_FOR_REVIEW')
    def test_uncertain_effect_preempts_ready(self):
        self.assertEqual(self.check([event(1,'UNCERTAIN',kind='write',effect='x')],completion_requested=True,acceptance={'status':'READY_FOR_REVIEW'})['control'],'RECONCILE_EFFECT')
    def test_causal_chain_candidates_not_proven(self):
        e=[event(1,cause='tool_limit'),event(2,parents=[1],cause='implementation_defect')]
        a=diagnose_chain(self.contract,e,2)
        self.assertEqual(a['earliest_candidate'],1)
        self.assertEqual(a['assurance'],'CALLER_OBSERVED_CANDIDATE_ONLY')
    def test_synthetic_lesson_refused(self):
        with self.assertRaises(ValueError):
            draft_lesson(self.contract,[event(1,cause='tool_limit')],1,task_class='engineering',phase='correct',dependencies=['a'*64],reviewed=True,evidence_mode='SYNTHETIC')
    def test_real_reviewed_lesson_is_draft(self):
        a=draft_lesson(self.contract,[event(1,cause='tool_limit')],1,task_class='engineering',phase='correct',dependencies=['a'*64],reviewed=True,evidence_mode='REAL')
        self.assertEqual(a['status'],'DRAFT_UNTRUSTED')
        self.assertEqual(a['record']['privacy'],'private')
        self.assertEqual(a['diagnosis']['action'],'REUSE_OR_PIVOT')
        self.assertFalse(a['persisted'])
    def test_unreviewed_lesson_refused(self):
        with self.assertRaises(ValueError):
            draft_lesson(self.contract,[event(1)],1,task_class='engineering',phase='correct',dependencies=['a'*64],reviewed=False,evidence_mode='REAL')
    def test_changed_contract_requires_reconciliation(self):
        old=checkpoint(self.contract,[event(1)])
        old['contract_id']='a'*64
        self.assertEqual(self.check([event(1)],previous=old)['control'],'HOLD_CONTINUITY')
    def test_guard_does_not_replace_acceptance(self):
        from unified_runtime import guarded_complete
        r=guarded_complete(self.contract,{},[],events=[],authorized=True)
        self.assertEqual(r['status'],'BLOCKED')
        self.assertNotEqual(r['cognitive']['control'],'STOP_READY_FOR_REVIEW')

if __name__=='__main__': unittest.main(verbosity=2)
