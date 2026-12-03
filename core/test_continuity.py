"""Synthetic portable handoff tests; no native host or external service assertions."""
import copy
from pathlib import Path
import tempfile
import unittest
from ace import Convergence
from apm import record, Memory
from continuity import Handoff
from ppe import digest
from test_akg_ace import make_contract, q, finding, SCOPE
from strategy import prompt
from arsenal import select, load_overlays

class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.a=Path(self.tmp.name)/'a.sqlite';self.b=Path(self.tmp.name)/'b.sqlite';self.c=make_contract();self.q=q()
        self.r=record('procedural',SCOPE,'Use measured trace',['fixture/trace'],privacy='redacted')
        self.ret=record('semantic',SCOPE,'Old trace',['fixture/old'],privacy='private')
        with Convergence(self.a) as g:
            g.start(self.c,[self.q],budget=4)
            g.memory.put(self.r);g.memory.review(self.r['id'],'REVIEWED_HINT','review/fixture',owner_confirmed=True)
            g.memory.put(self.ret);g.memory.review(self.ret['id'],'RETIRED','review/retire',owner_confirmed=True)
    def begin(self,strategy='inspect'):
        with Convergence(self.a) as g:return g.begin(self.c,self.q['id'],strategy,relevance_reviewed=True)['attempt_id']
    def completed_step(self):
        aid=self.begin()
        with Convergence(self.a) as g:g.finish(self.c,aid,outcome='FAILED',receipt='fixture/failed',recoverable=True)
        return aid
    def export(self,**kwargs):
        opts={'reviewed_private':True,'source_ref':'fixture/source-revision','seal':True};opts.update(kwargs)
        with Handoff(self.a) as h:return h.export(self.c,[SCOPE],**opts)
    def restore(self,bundle,**kwargs):
        opts={'expected_bundle_id':bundle['bundle_id'],'reviewed_private':True,'single_writer_confirmed':True};opts.update(kwargs)
        with Handoff(self.b) as h:return h.restore(self.c,bundle,**opts)
    def test_exact_budget_and_retry_recovered(self):
        self.completed_step();b=self.export();r=self.restore(b);self.assertEqual(r['remaining_units'],3)
        with Convergence(self.b) as g:
            self.assertEqual(g.snapshot(self.c),b['journal'])
            with self.assertRaisesRegex(ValueError,'changed condition'):g.begin(self.c,self.q['id'],'inspect',relevance_reviewed=True)
            a=g.begin(self.c,self.q['id'],'inspect',change_ref='fixture/new trace',relevance_reviewed=True)
            self.assertEqual(a['remaining'],2)
    def test_source_persistently_sealed(self):
        self.export()
        with Convergence(self.a) as g:
            self.assertEqual(g.status(self.c)['decision'],'HANDOFF_SEALED')
            with self.assertRaisesRegex(ValueError,'sealed'):g.begin(self.c,self.q['id'],'inspect',relevance_reviewed=True)
            self.assertEqual(g.status(self.c)['remaining_units'],4)
    def test_outbox_recovers_exact_bundle(self):
        b=self.export();self.assertEqual(self.export(),b)
        with self.assertRaises(ValueError):self.export(source_ref='other')
    def test_explicit_export_required(self):
        with self.assertRaises(ValueError):self.export(reviewed_private=False)
        with Convergence(self.a) as g:self.assertEqual(g.status(self.c)['decision'],'CONTINUE')
    def test_explicit_seal_required(self):
        with self.assertRaises(ValueError):self.export(seal=False)
    def test_pending_preserved_and_reconciled(self):
        aid=self.begin();b=self.export();self.restore(b)
        with Convergence(self.b) as g:
            self.assertEqual(g.status(self.c)['decision'],'HOLD_PENDING_EFFECT')
            with self.assertRaises(ValueError):g.begin(self.c,self.q['id'],'new',relevance_reviewed=True)
            g.finish(self.c,aid,outcome='INSPECTED',receipt='fixture/recovered',findings=[finding()],resolved=True,reconciled=True)
            self.assertEqual(g.status(self.c)['decision'],'CONVERGE_RESEARCH_REVIEW')
    def test_uncertain_reconciliation_same_receipt_valid(self):
        aid=self.begin()
        with Convergence(self.a) as g:
            g.finish(self.c,aid,outcome='UNCERTAIN',receipt='fixture/r')
            g.finish(self.c,aid,outcome='INSPECTED',receipt='fixture/r',findings=[finding()],resolved=True,reconciled=True)
        b=self.export();self.assertEqual(self.restore(b)['decision'],'CONVERGE_RESEARCH_REVIEW')
    def test_no_review_approval_imported_and_retirement_preserved(self):
        b=self.export();r=self.restore(b);self.assertFalse(r['imported_approval']);self.assertEqual(r['retired'],1)
        with Memory(self.b) as m:
            self.assertEqual(m.status(self.r['id'])['status'],'DRAFT');self.assertEqual(m.status(self.ret['id'])['status'],'RETIRED')
            self.assertEqual(m.find(SCOPE,reviewed_only=True),[])
    def test_modified_rehashed_bundle_refused_with_old_pin(self):
        b=self.export();pin=b['bundle_id'];b['source_ref']='replacement';b['bundle_id']=digest({k:v for k,v in b.items() if k!='bundle_id'})
        with self.assertRaisesRegex(ValueError,'pin mismatch'):self.restore(b,expected_bundle_id=pin)
    def test_missing_pin_refused(self):
        with self.assertRaises(ValueError):self.restore(self.export(),expected_bundle_id='')
    def test_writer_confirmation_required(self):
        with self.assertRaises(ValueError):self.restore(self.export(),single_writer_confirmed=False)
    def test_import_idempotent_before_progress(self):
        b=self.export();self.restore(b);self.assertEqual(self.restore(b)['status'],'ALREADY_RESTORED')
    def test_restore_cannot_rollback_advanced_destination(self):
        b=self.export();self.restore(b)
        with Convergence(self.b) as g:g.begin(self.c,self.q['id'],'new',relevance_reviewed=True)
        with self.assertRaisesRegex(ValueError,'diverged'):self.restore(b)
    def test_existing_scope_refuses_merge_atomically(self):
        b=self.export()
        with Memory(self.b) as m:m.put(self.r)
        with self.assertRaisesRegex(ValueError,'scope already exists'):self.restore(b)
        with Convergence(self.b) as g:
            self.assertEqual(g.db.execute('SELECT COUNT(*) FROM ace_journal').fetchone()[0],0)
            self.assertEqual(g.db.execute('SELECT COUNT(*) FROM records').fetchone()[0],1)
    def test_other_project_refused(self):
        b=self.export();from strategy import compile_contract
        owner=copy.deepcopy(self.c['locked']);owner['project']='other';other=compile_contract(owner,{},[])
        with Handoff(self.b) as h:
            with self.assertRaises(ValueError):h.restore(other,b,expected_bundle_id=b['bundle_id'],reviewed_private=True,single_writer_confirmed=True)
    def test_rehashed_missing_frontier_refused_even_if_pinned(self):
        b=self.export();b['journal']['questions']={};b['bundle_id']=digest({k:v for k,v in b.items() if k!='bundle_id'})
        with self.assertRaises(ValueError):self.restore(b)
    def test_cross_scope_export_refused(self):
        with Handoff(self.a) as h:
            with self.assertRaises(ValueError):h.export(self.c,[dict(SCOPE,version='wrong')],reviewed_private=True,source_ref='fixture',seal=True)
    def test_prompt_unchanged(self):
        before=prompt(self.c,'accept');self.restore(self.export());self.assertEqual(prompt(self.c,'accept'),before)
    def test_second_handoff_preserves_spent_units(self):
        self.completed_step();b=self.export();self.restore(b)
        with Handoff(self.b) as h:b2=h.export(self.c,[SCOPE],reviewed_private=True,source_ref='fixture/second',seal=True)
        c=Path(self.tmp.name)/'third.sqlite'
        with Handoff(c) as h:r=h.restore(self.c,b2,expected_bundle_id=b2['bundle_id'],reviewed_private=True,single_writer_confirmed=True)
        self.assertEqual(r['remaining_units'],3)

class IntakeTests(unittest.TestCase):
    def test_new_shard_all_advisory(self):
        ids=['aoa/checkpoint-provenance','aoa/shared-premise','aoa/check-coverage','aoa/lesson-conflict','aoa/debt-followthrough']
        cards=select(ids,limit=6);self.assertEqual([x['id'] for x in cards],ids)
        self.assertTrue(all(c['mode']=='ADVISORY_ONLY' and not c['independent_review'] for c in cards))
        self.assertTrue(set(ids + ['aoa/evaluation-contract','aoa/test-value','aoa/developer-journey','aoa/shared-code-proof','aoa/runaway-prevention','aoa/question-economy']) <= set(load_overlays()))
    def test_new_phase_integration(self):
        c=make_contract(arsenal_requests=['aoa/checkpoint-provenance','aoa/check-coverage']);self.assertEqual(c['owner_lock'],make_contract()['owner_lock'])
        self.assertEqual([m['id'] for m in prompt(c,'accept')['phase_methods']],['aoa/check-coverage'])
        self.assertEqual(len(prompt(c,'accept')['acceptance_checklist']),3)
