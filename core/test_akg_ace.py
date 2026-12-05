"""Synthetic scenario tests using the real compiled contracts, overlay bodies and SQLite."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from strategy import compile_contract, compile_strategy, prompt
from ppe import digest, trial_prompt, freeze_plan, evaluate
from apm import record, Memory
from ace import Convergence, question, contract_fields
from akg import Graph, build, relation
from control import prepare

OWNER={'project':'fixture-ANRE','objective':'Improve hands-free speech reliability','revision':'rev1','milestone':'verified offline behavior','budget':0,'allowed':['read','test'],'protected':['canonical answer keys','main'],'requirements':[
    {'id':'P','instruction':'Keep approved answers unchanged','evidence':'dataset hash','resource':'repo','trigger':'pre'},
    {'id':'E','instruction':'Test voice recovery and progression','evidence':'runtime trace','resource':'runtime','trigger':'execute'},
    {'id':'A','instruction':'Independent acceptance','evidence':'review receipt','resource':'reviewer','trigger':'accept'}]}
SCOPE={'project':OWNER['project'],'task_class':'bugfix','version':OWNER['revision'],'phase':'execute'}
OBSERVED=['repo','runtime','reviewer']

def make_contract(**kwargs):return compile_contract(OWNER,kwargs.pop('report',{}),kwargs.pop('observed',OBSERVED),**kwargs)
def q(obligation='R-E',name='voice recovery',need='test trace',**kwargs):
    return question(obligation,'speech','android/rev1',name,need,reason='needed for approved offline behavior',**kwargs)
def finding(origin='device fixture',fact='failure on interruption'):
    return {'origin':origin,'finding':fact,'locator':'synthetic trace#1'}

class ACE(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'state.sqlite';self.c=make_contract();self.q=q();self.guard=Convergence(self.path);self.addCleanup(self.guard.memory.db.close)
    def init(self,budget=5,qs=None,reserve=1):return self.guard.start(self.c,qs or [self.q],budget=budget,reserve=reserve)
    def begin(self,strategy='inspect',qid=None,**kwargs):return self.guard.begin(self.c,qid or self.q['id'],strategy,relevance_reviewed=True,**kwargs)['attempt_id']
    def finish(self,aid,receipt='receipt/1',**kwargs):return self.guard.finish(self.c,aid,receipt=receipt,**kwargs)
    def test_exact_contract(self):self.assertEqual(contract_fields(self.c)['rules'],['R-P','R-E','R-A'])
    def test_tampered_contract(self):
        bad=copy.deepcopy(self.c);bad['locked']['allowed'].append('merge')
        with self.assertRaises(ValueError):contract_fields(bad)
    def test_rehashed_rule_omission(self):
        bad=copy.deepcopy(self.c);bad['rules'].pop();bad['contract_id']=digest({k:v for k,v in bad.items() if k!='contract_id'})
        with self.assertRaises(ValueError):contract_fields(bad)
    def test_no_unanchored_question(self):
        with self.assertRaises(ValueError):self.init(qs=[q(obligation='unknown')])
    def test_no_optional_as_required(self):
        with self.assertRaises(ValueError):q(kind='EXPLORE')
    def test_budget_resume(self):
        self.init(3);a=self.begin();self.finish(a,outcome='FAILED',recoverable=True)
        with Convergence(self.path) as other:
            self.assertEqual(other.status(self.c)['remaining_units'],2);self.assertEqual(other.start(self.c,[self.q],budget=3)['remaining_units'],2)
            with self.assertRaises(ValueError):other.start(self.c,[self.q],budget=6)
    def test_route_change_does_not_reset_budget(self):
        self.init(3);a=self.begin();self.finish(a,outcome='FAILED',recoverable=True)
        changed=make_contract(previous=self.c,arsenal_requests=['aoa/test-value']);self.assertNotEqual(changed['contract_id'],self.c['contract_id']);self.assertEqual(self.guard.status(changed)['remaining_units'],2)
    def test_cross_contract_does_not_reuse(self):
        self.init();other=copy.deepcopy(OWNER);other['objective']='Unrelated goal';c=compile_contract(other,{},OBSERVED)
        with self.assertRaises(ValueError):self.guard.status(c)
    def test_contract_conflict_refocus(self):
        self.init();c=make_contract(report={'objective':'other'});self.assertEqual(self.guard.status(c)['decision'],'REFOCUS')
        with self.assertRaises(ValueError):self.guard.begin(c,self.q['id'],'x',relevance_reviewed=True)
    def test_relevance_required(self):
        self.init()
        with self.assertRaises(ValueError):self.guard.begin(self.c,self.q['id'],'x')
    def test_pending_reconciled(self):
        self.init();a=self.begin();self.assertEqual(self.guard.status(self.c)['decision'],'HOLD_PENDING_EFFECT')
        with self.assertRaises(ValueError):self.begin('other')
        self.finish(a,outcome='UNCERTAIN')
        with self.assertRaises(ValueError):self.finish(a,'receipt/2',outcome='FAILED')
        self.finish(a,'receipt/2',outcome='FAILED',reconciled=True,recoverable=True);self.assertEqual(self.guard.status(self.c)['remaining_units'],4)
    def test_changed_route_pending_needs_reconciliation(self):
        self.init();a=self.begin();changed=make_contract(previous=self.c,arsenal_requests=['aoa/test-value'])
        with self.assertRaises(ValueError):self.guard.finish(changed,a,outcome='FAILED',receipt='x')
        self.guard.finish(changed,a,outcome='FAILED',receipt='x',reconciled=True)
    def test_retry_limit_and_changed_condition(self):
        self.init();a=self.begin();self.finish(a,outcome='FAILED',recoverable=True)
        with self.assertRaises(ValueError):self.begin('INSPECT')
        a=self.begin('INSPECT',change_ref='new-input');self.finish(a,'receipt/2',outcome='FAILED',recoverable=True)
        with self.assertRaises(ValueError):self.begin(change_ref='yet-new')
    def test_blocked_strategy(self):
        self.init();a=self.begin();self.finish(a,outcome='BLOCKED',recoverable=True)
        with self.assertRaises(ValueError):self.begin(change_ref='new')
    def test_canonical_alias_shares_attempts(self):
        self.init();alias=q(name='STT interruption recovery');self.guard.alias(self.c,alias,self.q['id'],review_ref='review/alias')
        a=self.begin(qid=alias['id']);self.finish(a,outcome='FAILED',recoverable=True)
        with self.assertRaises(ValueError):self.begin()
    def test_alias_distinct_need_rejected(self):
        self.init()
        with self.assertRaises(ValueError):self.guard.alias(self.c,q(name='second',need='different evidence'),self.q['id'],review_ref='review')
    def test_duplicate_source_finding_not_progress(self):
        self.init();a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);a=self.begin('second');s=self.finish(a,'receipt/2',outcome='INSPECTED',findings=[finding('DEVICE FIXTURE')]);self.assertEqual(s['distinct_findings'],1)
    def test_duplicate_cannot_resolve(self):
        self.init();a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);a=self.begin('second')
        with self.assertRaises(ValueError):self.finish(a,'receipt/2',outcome='INSPECTED',findings=[finding()],resolved=True)
        self.assertEqual(self.guard.status(self.c)['decision'],'HOLD_PENDING_EFFECT')
    def test_no_proof_from_failed(self):
        self.init();a=self.begin()
        with self.assertRaises(ValueError):self.finish(a,outcome='FAILED',findings=[finding()],resolved=True)
    def test_plateau_pivot_not_saturation(self):
        self.init();a=self.begin();self.finish(a,outcome='INSPECTED');a=self.begin('different');s=self.finish(a,'receipt/2',outcome='INSPECTED');self.assertEqual(s['decision'],'PIVOT_OR_PARTIAL')
        with self.assertRaises(ValueError):self.begin('cosmetic-new')
        self.begin('actual-different',change_ref='reviewed new trace')
    def test_budget_partial(self):
        self.init(1);a=self.begin();s=self.finish(a,outcome='FAILED');self.assertEqual(s['decision'],'BUDGET_LIMIT_PARTIAL');self.assertTrue(s['missing_required'])
        with self.assertRaises(ValueError):self.begin('other')
    def test_shared_budget_across_lanes(self):
        p=q(name='prompt precision',lane='ppe');self.init(2,[self.q,p]);a=self.begin();self.finish(a,outcome='FAILED');a=self.begin('evaluate',qid=p['id']);s=self.finish(a,'receipt/2',outcome='FAILED');self.assertEqual(s['remaining_units'],0)
        with self.assertRaises(ValueError):self.begin('third')
    def test_recursive_ppe_refused(self):
        self.init()
        with self.assertRaises(ValueError):self.begin(ppe_depth=1)
    def test_unrelated_exploration_rejected(self):
        self.init();direction=q(name='related direction',required=False,kind='EXPLORE',parent_ref='nonexistent')
        with self.assertRaises(ValueError):self.guard.add_direction(self.c,direction)
    def test_optional_frontier_budget_reserved(self):
        self.init(2);a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);direction=q(name='related direction',required=False,kind='EXPLORE',parent_ref='receipt/1');self.guard.add_direction(self.c,direction)
        with self.assertRaises(ValueError):self.begin('explore',qid=direction['id'])
    def test_valid_exploration_not_mandatory(self):
        self.init(4);a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);direction=q(name='related direction',required=False,kind='EXPLORE',parent_ref='receipt/1');self.assertTrue(self.guard.add_direction(self.c,direction));a=self.begin('explore',qid=direction['id']);self.finish(a,'receipt/2',outcome='INSPECTED',findings=[finding(fact='new idea')]);a=self.begin('verify');s=self.finish(a,'receipt/3',outcome='INSPECTED',findings=[finding(fact='verified answer')],resolved=True);self.assertEqual(s['decision'],'CONVERGE_RESEARCH_REVIEW');self.assertIn(direction['id'],s['optional_deferred'])
        with self.assertRaises(ValueError):self.begin('unneeded',qid=direction['id'])
    def test_convergence_not_acceptance(self):
        self.init();a=self.begin();s=self.finish(a,outcome='INSPECTED',findings=[finding()],resolved=True);self.assertFalse(s['final_acceptance']);self.assertEqual(s['decision'],'CONVERGE_RESEARCH_REVIEW');self.assertEqual(len(prompt(self.c,'accept')['acceptance_checklist']),3)
    def test_blocked_resource_preserved(self):
        self.c=make_contract(observed=['repo','runtime']);self.init();a=self.begin();s=self.finish(a,outcome='INSPECTED',findings=[finding()],resolved=True);self.assertEqual(s['contract_status'],'PARTIAL_HOLD');self.assertEqual(s['missing_resources'],['reviewer']);self.assertFalse(s['final_acceptance'])
    def test_duplicate_receipt_rejected(self):
        self.init();a=self.begin();self.finish(a,outcome='FAILED');a=self.begin('second')
        with self.assertRaises(ValueError):self.finish(a,outcome='FAILED')
    def test_journal_integrity(self):
        self.init();self.guard.db.execute('UPDATE ace_journal SET body=?',('{}',));self.guard.db.commit()
        with self.assertRaises(ValueError):self.guard.status(self.c)
    def test_reopen_new_contradiction_no_budget_reset(self):
        self.init(3);a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()],resolved=True)
        with self.assertRaises(ValueError):self.guard.reopen(self.c,self.q['id'],evidence=finding(),receipt='new/receipt',reviewed=True)
        s=self.guard.reopen(self.c,self.q['id'],evidence=finding(fact='new contrary device trace'),receipt='new/receipt',reviewed=True)
        self.assertEqual(s['decision'],'CONTINUE');self.assertEqual(s['remaining_units'],2);self.assertEqual(s['reopenings'],1)
        self.assertEqual(self.guard.snapshot(self.c)['invalidations'][0]['prior_resolution']['attempt'],a)
    def test_reopen_when_exhausted_is_partial(self):
        self.init(1);a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()],resolved=True)
        s=self.guard.reopen(self.c,self.q['id'],evidence=finding(fact='counterexample'),receipt='new/receipt',reviewed=True)
        self.assertEqual(s['decision'],'BUDGET_LIMIT_PARTIAL');self.assertFalse(s['final_acceptance'])
    def test_reopening_evidence_cannot_be_recounted(self):
        self.init(3);a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()],resolved=True)
        changed=finding(fact='counterexample');self.guard.reopen(self.c,self.q['id'],evidence=changed,receipt='new/receipt',reviewed=True)
        a=self.begin('verify');s=self.finish(a,'receipt/2',outcome='INSPECTED',findings=[changed]);self.assertEqual(s['distinct_findings'],2);self.assertEqual(s['missing_required'],[self.q['id']])
    def test_ppe_actual_compiler_and_gate(self):
        self.q=q(lane='ppe',name='clarify prompt');self.init();a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);obs={'contract_id':self.c['contract_id'],'revision':'rev1','phase':'execute','obligation_id':'R-E','receipt':'receipt/1','delta':'observed repeated test','cause':'prompt_ambiguity','material_change':True};base=prompt(self.c,'execute');candidate=self.guard.propose_candidate(self.c,a,obs,'Reuse verified traces for unchanged dependencies.')
        self.assertEqual(candidate['base_hash'],digest(base));self.assertEqual(candidate['status'],'DRAFT_UNTRUSTED');self.assertEqual(self.guard.propose_candidate(self.c,a,obs,candidate['guidance']),candidate)
        with self.assertRaises(ValueError):self.guard.propose_candidate(self.c,a,obs,'Different variant')
        p=freeze_plan(base,candidate,prompt(self.c,'accept'),{'model':'synthetic'},['a','b','c'],['t']);self.assertEqual(p['requirements'],['R-P','R-E','R-A']);self.assertEqual(evaluate(p,[])['status'],'HOLD');self.assertEqual({k:v for k,v in trial_prompt(base,candidate).items() if k!='ppe_trial'},base)
    def test_ppe_wrong_lane(self):
        self.init();a=self.begin();self.finish(a,outcome='INSPECTED',findings=[finding()]);obs={'obligation_id':'R-E','receipt':'receipt/1'}
        with self.assertRaises(ValueError):self.guard.propose_candidate(self.c,a,obs,'text')

class AKG(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'mem.sqlite';self.c=make_contract(arsenal_requests=['aoa/runaway-prevention']);self.guard=Convergence(self.path);self.addCleanup(self.guard.memory.db.close);self.m=self.guard.memory
        self.r=record('procedural',SCOPE,'Speech recovery reuses verified evidence.',['synthetic/source'],dependencies=['android-rev1'],privacy='redacted');self.m.put(self.r);self.m.review(self.r['id'],'REVIEWED_HINT','owner/synthetic-review',owner_confirmed=True)
    def graph(self,**kwargs):return build(self.m,SCOPE,current_dependencies=['android-rev1'],method_ids=['aoa/runaway-prevention'],**kwargs)[0]
    def test_real_admitted_method_owner(self):
        g=self.graph();r=g.recall(seeds=['method:aoa/runaway-prevention'],max_hops=1);self.assertIn('workflow_owner',{n['kind'] for n in r['nodes']});self.assertFalse(r['authority_granted']);self.assertTrue(all(e['basis']=='EXTRACTED' for e in r['edges']))
    def test_memory_evidence_path(self):
        g=self.graph();r=g.recall(seeds=['memory:'+self.r['id']],max_hops=1);self.assertIn('evidence:'+digest('synthetic/source'),{n['id'] for n in r['nodes']});self.assertTrue(all(n['weakest']=='EXTRACTED' for n in r['nodes']))
    def test_scope_and_dependency(self):
        g,_=build(self.m,SCOPE,method_ids=['aoa/runaway-prevention']);self.assertNotIn('memory:'+self.r['id'],g.nodes)
        g,_=build(self.m,{**SCOPE,'project':'other'},current_dependencies=['android-rev1']);self.assertFalse(g.nodes)
    def test_drafts_and_retirement(self):
        r=record('semantic',SCOPE,'Draft context',['fixture/draft']);self.m.put(r);self.assertNotIn('memory:'+r['id'],self.graph().nodes);self.assertIn('memory:'+r['id'],self.graph(include_drafts=True).nodes)
        self.m.review(self.r['id'],'RETIRED','owner/retire',owner_confirmed=True);self.assertNotIn('memory:'+self.r['id'],self.graph().nodes)
    def test_relation_provenance(self):
        key='memory:'+self.r['id'];r=relation(SCOPE,key,'method:aoa/runaway-prevention','related_to',['fixture/relation']);self.m.put(r);self.m.review(r['id'],'REVIEWED_HINT','review/relation',owner_confirmed=True);g=self.graph();a=g.recall(seeds=[key],max_hops=1);self.assertNotIn('method:aoa/runaway-prevention',{n['id'] for n in a['nodes']});b=g.recall(seeds=[key],max_hops=1,include_inferred=True);node=next(n for n in b['nodes'] if n['id']=='method:aoa/runaway-prevention');self.assertEqual(node['weakest'],'INFERRED')
    def test_forged_extracted_relation_skipped(self):
        r=record('relational',SCOPE,json.dumps({'schema':1,'source':'memory:'+self.r['id'],'target':'method:aoa/runaway-prevention','relation':'related_to','basis':'EXTRACTED'}),['fixture/bad']);self.m.put(r);self.m.review(r['id'],'REVIEWED_HINT','review/bad',owner_confirmed=True);g,meta=build(self.m,SCOPE,current_dependencies=['android-rev1'],method_ids=['aoa/runaway-prevention']);self.assertIn(r['id'],meta['skipped_relations'])
    def test_ambiguity_explicit(self):
        key='memory:'+self.r['id'];r=relation(SCOPE,key,'method:aoa/runaway-prevention','contradicts',['fixture/ambiguous'],ambiguous=True);self.m.put(r);self.m.review(r['id'],'REVIEWED_HINT','review/ambiguous',owner_confirmed=True);g=self.graph();a=g.recall(seeds=[key],max_hops=1,include_inferred=True);self.assertNotIn('method:aoa/runaway-prevention',{n['id'] for n in a['nodes']});b=g.recall(seeds=[key],max_hops=1,include_ambiguous=True);self.assertEqual(next(n for n in b['nodes'] if n['id']=='method:aoa/runaway-prevention')['weakest'],'AMBIGUOUS')
    def test_dependency_impact(self):
        g=self.graph();r=g.impact('dependency:'+digest('android-rev1'));self.assertEqual([x['id'] for x in r['affected_candidates']],['memory:'+self.r['id']]);self.assertFalse(r['auto_invalidated'])
    def test_cycle_and_bounds(self):
        g=Graph();[g.node(str(i),'concept',str(i),'fixture') for i in range(8)]
        for i in range(8):g.edge(str(i),str((i+1)%8),'related_to','EXTRACTED','fixture')
        r=g.recall(seeds=['0'],max_nodes=4,max_hops=4,max_edges=7);self.assertLessEqual(len(r['nodes']),4);self.assertEqual(len({n['id'] for n in r['nodes']}),len(r['nodes']));self.assertLessEqual(r['examined_edges'],7);self.assertTrue(r['truncated'])
    def test_exact_seeds_not_silently_truncated(self):
        g=self.graph()
        with self.assertRaises(ValueError):g.recall(seeds=list(g.nodes)[:3],max_nodes=1)
    def test_unknown_method_refused(self):
        with self.assertRaises(ValueError):build(self.m,SCOPE,method_ids=['aoa/unknown'])
    def test_compiler_graph_and_ace_integration(self):
        question_=q();self.guard.start(self.c,[question_],budget=3);a=self.guard.begin(self.c,question_['id'],'inspect',relevance_reviewed=True)['attempt_id'];self.guard.finish(self.c,a,outcome='INSPECTED',receipt='fixture/trace',findings=[finding()]);out=prepare(self.guard,self.c,'execute',SCOPE,current_dependencies=['android-rev1'],method_ids=['aoa/runaway-prevention'],recall_options={'seeds':['obligation:R-E'],'max_hops':3,'max_nodes':32,'max_edges':64});self.assertEqual(out['compiled_prompt'],prompt(self.c,'execute'));self.assertIn('question:'+question_['id'],{n['id'] for n in out['recall']['nodes']});self.assertIn('attempt:'+a,{n['id'] for n in out['recall']['nodes']});self.assertEqual(out['research_control']['remaining_units'],2)
    def test_candidate_graph_trace(self):
        x=q(lane='ppe',name='prompt diagnosis');self.guard.start(self.c,[x],budget=3);a=self.guard.begin(self.c,x['id'],'inspect',relevance_reviewed=True)['attempt_id'];self.guard.finish(self.c,a,outcome='INSPECTED',receipt='fixture/trace',findings=[finding()]);obs={'contract_id':self.c['contract_id'],'revision':'rev1','phase':'execute','obligation_id':'R-E','receipt':'fixture/trace','delta':'observed repeated test','cause':'prompt_ambiguity','material_change':True};candidate=self.guard.propose_candidate(self.c,a,obs,'Reuse verified traces.');g=self.graph(contract=self.c,convergence=self.guard);r=g.recall(seeds=['attempt:'+a],max_hops=1);node=next(n for n in r['nodes'] if n['id']=='candidate:'+candidate['candidate_id']);self.assertIn('DRAFT_UNTRUSTED',node['label']);self.assertFalse(r['authority_granted'])
    def test_transitive_memory_dependency(self):
        downstream=record('procedural',SCOPE,'Downstream lesson',['synthetic/downstream'],dependencies=[self.r['id']]);self.m.put(downstream);self.m.review(downstream['id'],'REVIEWED_HINT','owner/review2',owner_confirmed=True)
        deps=['android-rev1',self.r['id']];g,_=build(self.m,SCOPE,current_dependencies=deps);result=g.impact('dependency:'+digest('android-rev1'));self.assertEqual({x['id'] for x in result['affected_candidates']},{'memory:'+self.r['id'],'memory:'+downstream['id']})
        self.m.review(self.r['id'],'RETIRED','owner/retire',owner_confirmed=True);g,meta=build(self.m,SCOPE,current_dependencies=deps);self.assertNotIn('memory:'+downstream['id'],g.nodes);self.assertIn(downstream['id'],meta['excluded_memory_dependencies'])
    def test_body_recall(self):
        g=self.graph();r=g.recall('reconcile pending operation',max_hops=0);self.assertIn('method:aoa/runaway-prevention',r['seeds'])
    def test_control_defaults_to_selected_methods(self):
        self.guard.start(self.c,[q()],budget=3);out=prepare(self.guard,self.c,'execute',SCOPE,current_dependencies=['android-rev1']);self.assertEqual(out['graph_index']['methods'],['aoa/runaway-prevention'])
    def test_context_pressure_preserves_real_ace_contract(self):
        self.guard.start(self.c,[q()],budget=3)
        normal=prepare(self.guard,self.c,'execute',SCOPE,current_dependencies=['android-rev1'])
        for obs in [{'host':'web'}, {'host':'web','workload_bytes':10,'workload_limit':100,'upcoming_bytes':90}, {'host':'local','warning':True}]:
            out=prepare(self.guard,self.c,'execute',SCOPE,context_observations=obs)
            self.assertEqual(out['compiled_prompt'],normal['compiled_prompt'])
            self.assertEqual(out['research_control'],normal['research_control'])
            self.assertEqual(out['recall_status'],'DEFERRED')
            self.assertIsNone(out['graph_index'])
            self.assertIsNone(out['recall'])
        resumed=prepare(self.guard,self.c,'execute',SCOPE,current_dependencies=['android-rev1'],context_observations={'host':'local'})
        self.assertEqual(resumed['compiled_prompt'],normal['compiled_prompt'])
        self.assertEqual(resumed['research_control'],normal['research_control'])
        self.assertEqual(resumed['recall'],normal['recall'])
        self.assertEqual(resumed['recall_status'],'AVAILABLE')

    def test_scope_phase_guard(self):
        self.guard.start(self.c,[q()],budget=3)
        with self.assertRaises(ValueError):prepare(self.guard,self.c,'accept',SCOPE)
    def test_reopened_graph_reconstructs(self):
        with Convergence(self.path) as other:
            g,_=build(other.memory,SCOPE,current_dependencies=['android-rev1'],method_ids=['aoa/runaway-prevention']);self.assertIn('memory:'+self.r['id'],g.nodes)

if __name__=='__main__':unittest.main(verbosity=2)
