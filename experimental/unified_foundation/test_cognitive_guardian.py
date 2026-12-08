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

    def test_guarded_complete_real_compiler_binding(self):
        import json, os
        from pathlib import Path
        import cognitive_guardian, unified_runtime
        from strategy import compile_strategy, prompt
        from test_dynamic_integration import CAPS, OWNER, routing
        root=Path(os.environ['UNIFIED_CANDIDATE'])
        scripts=root/'skills/aegis-entry/scripts'
        self.assertEqual(Path(cognitive_guardian.__file__).parent,scripts)
        self.assertEqual(Path(unified_runtime.__file__).parent,scripts)
        entries=json.loads((root/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())['entries']
        skill='avengers-asamble/ux-accessibility-review'
        entry=next(e for e in entries if e['id']==skill)
        catalog=[dict(id=x['id'],revision='UNKNOWN',description=x['id']) for x in CAPS if x['id']!=skill]
        catalog.append(dict(id=entry['physical_id'],revision=entry['revision'],description=entry['description']))
        r=routing(visible=[x['id'] for x in catalog])
        r.pop('caps')
        r['unified']=dict(registry=[entry],catalog=catalog,proof_kinds={'ux_review':'synthetic-fixture'})
        c=compile_strategy(OWNER,{},[],r,CAPS)
        required={x['id'] for x in prompt(c,'accept')['acceptance_checklist']}|set(c['routing']['route']['assignments'])
        observations={g:dict(revision='r1',status='PASS',source='reviewer',ref='output-'+g,proof_kind='synthetic-fixture',independent=True) for g in required}
        e=dict(gate='ux_review',id=skill,physical_id=entry['physical_id'],revision=entry['revision'],task_revision='r1',attempt='a1',stage='LOADED',ref='load')
        receipts={'ux_review':dict(attempt='a1',events=[e,dict(e,stage='APPLIED',ref='apply')],output=dict(e,ref='output-ux_review',proof_kind='synthetic-fixture'))}
        def done(events,**kw):
            return unified_runtime.guarded_complete(c,observations,['reviewer'],events=events,authorized=True,implementer='author',**kw)
        self.assertEqual(done([])['status'],'BLOCKED')
        self.assertEqual(done([],unified_receipts=receipts)['status'],'READY_FOR_REVIEW')
        u=event(1,'UNCERTAIN',kind='write',effect='unresolved',obligation='ux_review')
        self.assertEqual(done([u],unified_receipts=receipts)['status'],'BLOCKED')

    def test_receipt_reuses_prior_delta(self):
        e=[event(1,'PROGRESS',delta='artifact'),event(2,ref='artifact')]
        self.assertEqual(self.check(e)['control'],'HOLD_INVALID_TRACE')
    def test_interleaved_repeat(self):
        self.assertEqual(self.check([event(1),event(2,strategy='s2'),event(3)])['control'],'PIVOT_OR_HOLD')
    def test_wrong_gate_reconciliation(self):
        from strategy import prompt
        other=next(x['id'] for x in prompt(self.contract,'accept')['acceptance_checklist'])
        e=[event(1,'UNCERTAIN',kind='write',effect='effect'),event(2,'RECONCILED',kind='verify',effect='effect',obligation=other)]
        self.assertEqual(self.check(e)['control'],'HOLD_INVALID_TRACE')
    def evolution_fixture(self):
        from strategy import prompt
        from test_ppe_apm import fixture
        p,r=fixture()
        ap=prompt(self.contract,'accept')
        required=sorted({x['id'] for x in ap['acceptance_checklist']}|{x['id'] for x in ap['route_evidence_checklist']})
        p.update(owner_lock=self.contract['owner_lock'],baseline_hash=digest(prompt(self.contract,'correct')),requirements=required)
        p['plan_id']=digest({k:v for k,v in p.items() if k!='plan_id'})
        for row in r:
            row.update(plan_id=p['plan_id'],owner_lock=p['owner_lock'],prompt_hash=p[row['arm']+'_hash'])
            row['requirements']={g:dict(status='PASS',ref=row['run_receipt']+'/'+g) for g in required}
        rr=r[1]
        return dict(scope=dict(project=self.contract['locked']['project'],version=self.contract['locked']['revision'],task_class='engineering',phase='correct'),problem='repeat',metric='repeats',slot='control',change=p['candidate_hash'],run=digest(rr),receipt=digest(rr['run_receipt']),dependencies=['a'*64],plan=p,runs=r,reviewed=True,evidence_mode='REAL')
    def test_evolution_draft_metadata_only(self):
        from cognitive_guardian import draft_evolution
        # Synthetic rows exercise the declared-REAL metadata path only.
        a=draft_evolution(self.contract,**self.evolution_fixture())
        self.assertEqual(a['status'],'DRAFT_UNTRUSTED')
        self.assertEqual(a['record']['kind'],'evolution')
        self.assertFalse(a['persisted'])
    def test_evolution_synthetic_and_missing_gate_blocked(self):
        from cognitive_guardian import draft_evolution
        args=self.evolution_fixture()
        with self.assertRaises(ValueError):draft_evolution(self.contract,**dict(args,evidence_mode='SYNTHETIC'))
        args['plan']['requirements'].pop()
        with self.assertRaises(ValueError):draft_evolution(self.contract,**args)
    def test_evolution_wrong_metric_holds(self):
        from cognitive_guardian import draft_evolution
        self.assertEqual(draft_evolution(self.contract,**dict(self.evolution_fixture(),metric='actions'))['status'],'HOLD')
    def test_evolution_incomplete_comparison_holds(self):
        from cognitive_guardian import draft_evolution
        args=self.evolution_fixture();args['runs'].pop()
        self.assertEqual(draft_evolution(self.contract,**args)['status'],'HOLD')

if __name__=='__main__': unittest.main(verbosity=2)
