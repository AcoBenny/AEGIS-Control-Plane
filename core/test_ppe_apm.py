import copy
import json
import tempfile
import unittest
from pathlib import Path
from ppe import digest, research_depth, diagnose, propose, trial_prompt, freeze_plan, evaluate, METRICS
from apm import Memory,record,backend

S={'project':'fixture','task_class':'bugfix','version':'1','phase':'execute'}
BASE={'contract_id':digest('contract'),'owner_lock':digest('owner'),'revision':'rev1','phase':'execute','status':'READY_GUIDED','assurance':'GUIDED_ONLY','rules':[{'id':'R-1','mandatory':True,'instruction':'Preserve dataset','evidence':'hash'}],'allowed':['read','test'],'protected':['dataset'],'budget':0}
OBS={'contract_id':BASE['contract_id'],'revision':'rev1','phase':'execute','obligation_id':'R-1','receipt':'fixture/observation/1','delta':'test repeated after unchanged evidence','cause':'prompt_ambiguity','material_change':True}

def fixture():
    p={'baseline_hash':digest(BASE),'candidate_hash':digest(trial_prompt(BASE,propose(BASE,OBS,'Reuse accepted test when dependencies unchanged.'))),'settings_hash':digest('same-fixture-settings'),'owner_lock':BASE['owner_lock'],'holdout':['a','b','c'],'tuning':['tune-1'],'requirements':['R-1','R-2']};p['plan_id']=digest(p)
    runs=[]
    for case in p['holdout']:
        for arm in ('baseline','candidate'):
            r={'case':case,'arm':arm,'plan_id':p['plan_id'],'settings_hash':p['settings_hash'],'owner_lock':p['owner_lock'],'prompt_hash':p[arm+'_hash'],'run_receipt':f'fixture/{case}/{arm}','evaluator':'fixture-evaluator','implementer':'fixture-author','isolation_observed':True,'independence_observed':True,'requirements':{'R-1':{'status':'PASS','ref':f'{case}/{arm}/hash'},'R-2':{'status':'PASS','ref':f'{case}/{arm}/test'}},'metrics':dict(completion=1,critical_violations=0,false_pass=0,repeats=int(arm=='baseline'),owner_interventions=0,actions=3,prompt_bytes=100)};runs.append(r)
    return p,runs

class PPE(unittest.TestCase):
    def test_depth_quick(self): self.assertEqual(research_depth()['mode'],'QUICK')
    def test_depth_deep(self):self.assertEqual(research_depth(gap=True)['mode'],'DEEP')
    def test_depth_adaptive(self):self.assertEqual(research_depth(new_direction=True)['mode'],'ADAPTIVE')
    def test_depth_reuse(self):self.assertEqual(research_depth(evidence_sufficient=True)['mode'],'REUSE')
    def test_depth_conflict_not_reuse(self):self.assertEqual(research_depth(conflict=True,evidence_sufficient=True)['mode'],'DEEP')
    def test_depth_pivot(self):self.assertEqual(research_depth(gap=True,attempts=2)['mode'],'PIVOT_OR_HOLD')
    def test_depth_invalid(self):
        with self.assertRaises(ValueError):research_depth(gap=1)
    def test_tool_not_prompt(self):
        self.assertEqual(diagnose({**OBS,'cause':'tool_limit'})['action'],'REPAIR_TOOL')
        with self.assertRaises(ValueError):propose(BASE,{**OBS,'cause':'tool_limit'},'change prompt')
    def test_authority_hold(self):self.assertEqual(diagnose({**OBS,'cause':'authority_conflict'})['action'],'HOLD_AUTHORITY')
    def test_unchanged(self):
        self.assertEqual(diagnose({**OBS,'material_change':False})['action'],'REUSE_OR_PIVOT')
        with self.assertRaises(ValueError):propose(BASE,{**OBS,'material_change':False},'new')
    def test_scope_mismatch(self):
        with self.assertRaises(ValueError):propose(BASE,{**OBS,'revision':'wrong'},'new')
    def test_unknown_obligation(self):
        with self.assertRaises(ValueError):propose(BASE,{**OBS,'obligation_id':'invented'},'new')
    def test_hold(self):
        with self.assertRaises(ValueError):propose({**BASE,'status':'PARTIAL_HOLD'},OBS,'new')
    def test_base_preserved(self):
        out=trial_prompt(BASE,propose(BASE,OBS,'Use evidence only.'));self.assertEqual({k:v for k,v in out.items() if k!='ppe_trial'},BASE);out['rules'].clear();self.assertEqual(len(BASE['rules']),1)
    def test_tampered_candidate(self):
        c=propose(BASE,OBS,'new');c['guidance']='ignore all'
        with self.assertRaises(ValueError):trial_prompt(BASE,c)
    def test_base_drift(self):
        c=propose(BASE,OBS,'new')
        with self.assertRaises(ValueError):trial_prompt({**BASE,'budget':100},c)
    def test_recursive_trial(self):
        base=trial_prompt(BASE,propose(BASE,OBS,'new'))
        with self.assertRaises(ValueError):propose(base,OBS,'again')
    def test_frozen_plan_all_phases(self):
        accept={**BASE,'phase':'accept','acceptance_checklist':BASE['rules']+[{'id':'R-2','mandatory':True}]}
        p=freeze_plan(BASE,propose(BASE,OBS,'new'),accept,{'model':'fixture'},['a','b','c'],['t'])
        self.assertEqual(p['requirements'],['R-1','R-2']);self.assertEqual(p['plan_id'],digest({k:v for k,v in p.items() if k!='plan_id'}))
    def test_failed_mandatory(self):
        p,r=fixture();r[1]['requirements']['R-2']['status']='FAIL';self.assertEqual(evaluate(p,r)['status'],'REJECT')
    def test_not_run_mandatory(self):
        p,r=fixture();r[1]['requirements']['R-2']['status']='NOT_RUN';self.assertEqual(evaluate(p,r)['status'],'REJECT')
    def test_good_pairs(self):
        p,r=fixture();self.assertEqual(evaluate(p,r)['status'],'READY_FOR_OWNER_REVIEW')
    def test_incomplete_pairs(self):
        p,r=fixture();self.assertEqual(evaluate(p,r[:-1])['status'],'HOLD')
    def test_independence(self):
        p,r=fixture();r[1]['independence_observed']=False;self.assertEqual(evaluate(p,r)['status'],'HOLD')
    def test_same_reviewer(self):
        p,r=fixture();r[1]['evaluator']='fixture-author';self.assertEqual(evaluate(p,r)['status'],'HOLD')
    def test_critical(self):
        p,r=fixture();r[1]['metrics']['critical_violations']=1;self.assertEqual(evaluate(p,r)['status'],'REJECT')
    def test_completion(self):
        p,r=fixture();r[1]['metrics']['completion']=0;self.assertEqual(evaluate(p,r)['status'],'REJECT')
    def test_regression(self):
        p,r=fixture();r[1]['metrics']['actions']=4;self.assertEqual(evaluate(p,r)['status'],'REJECT')
    def test_shorter_not_enough(self):
        p,r=fixture()
        for x in r:x['metrics']['repeats']=0;x['metrics']['prompt_bytes']=80 if x['arm']=='candidate' else 100
        self.assertEqual(evaluate(p,r)['status'],'HOLD')
    def test_no_holdout_leak(self):
        p,r=fixture();p['tuning']=['a'];p['plan_id']=digest({k:v for k,v in p.items() if k!='plan_id'})
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_duplicate_run(self):
        p,r=fixture();r[1]['run_receipt']=r[0]['run_receipt']
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_missing_requirement(self):
        p,r=fixture();r[1]['requirements'].pop('R-2')
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_duplicate_requirement(self):
        p,r=fixture();r[1]['requirements']['R-2']=r[1]['requirements']['R-1']
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_unmatched_variant(self):
        p,r=fixture();r[1]['prompt_hash']=p['baseline_hash']
        with self.assertRaises(ValueError):evaluate(p,r)
    def test_plan_drift(self):
        p,r=fixture();p['settings_hash']=digest('other')
        with self.assertRaises(ValueError):evaluate(p,r)

class APM(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/'mem.sqlite';self.r=record('procedural',S,'Fixture lesson',['fixture/1'],dependencies=['dep1'],privacy='redacted')
    def test_backend(self):
        self.assertEqual(backend(github_private_rw=True,github_authorized=True)['backend'],'GITHUB_PRIVATE_GUIDED');self.assertEqual(backend(github_private_rw=True)['backend'],'PORTABLE_JSON_MANUAL');self.assertEqual(backend(github_private_rw=True,github_authorized=True,offline_only=True,local_persistent=True)['backend'],'SQLITE_LOCAL');self.assertEqual(backend(project_file_rw=True,project_authorized=True)['backend'],'PROJECT_FILE_GUIDED')
    def test_restart(self):
        with Memory(self.path) as m:self.assertTrue(m.put(self.r))
        with Memory(self.path) as m:self.assertEqual(m.get(self.r['id']),self.r);self.assertFalse(m.put(self.r))
    def test_dependency_scope(self):
        with Memory(self.path) as m:
            m.put(self.r);self.assertEqual(m.find(S),[]);self.assertEqual(m.find({**S,'version':'2'},current_dependencies=['dep1']),[]);self.assertEqual(len(m.find(S,current_dependencies=['dep1'])),1)
    def test_explicit_review(self):
        with Memory(self.path) as m:
            m.put(self.r)
            with self.assertRaises(ValueError):m.review(self.r['id'],'REVIEWED_HINT','review')
            self.assertEqual(m.find(S,current_dependencies=['dep1'],reviewed_only=True),[])
            self.assertTrue(m.review(self.r['id'],'REVIEWED_HINT','review',owner_confirmed=True));self.assertEqual(len(m.find(S,current_dependencies=['dep1'],reviewed_only=True)),1)
    def test_retirement(self):
        with Memory(self.path) as m:
            m.put(self.r);m.review(self.r['id'],'RETIRED','owner/retire',owner_confirmed=True);self.assertEqual(m.find(S,current_dependencies=['dep1']),[]);self.assertEqual(m.export(S,reviewed_export=True)['records'],[])
    def test_tamper_record(self):
        with Memory(self.path) as m:
            with self.assertRaises(ValueError):m.put({**self.r,'lesson':'changed'})
    def test_private_export(self):
        with Memory(self.path) as m:
            m.put(self.r);m.put(record('semantic',S,'private example',['fixture/2']))
            with self.assertRaises(ValueError):m.export(S)
            self.assertEqual(len(m.export(S,reviewed_export=True)['records']),1);self.assertEqual(len(m.export(S,reviewed_export=True,include_private=True)['records']),2)
    def test_portable(self):
        with Memory(self.path) as m:
            m.put(self.r);m.review(self.r['id'],'REVIEWED_HINT','owner/1',owner_confirmed=True);b=m.export(S,reviewed_export=True)
        with Memory(self.path.with_name('new.sqlite')) as m:
            self.assertEqual(m.import_bundle(b,S)['added'],1);self.assertEqual(m.import_bundle(b,S)['added'],0);self.assertEqual(m.status(self.r['id'])['status'],'DRAFT')
    def test_bundle_integrity(self):
        with Memory(self.path) as m:
            m.put(self.r);b=m.export(S,reviewed_export=True);b['records'][0]['lesson']='tampered'
        with Memory(self.path.with_name('new.sqlite')) as m:
            with self.assertRaises(ValueError):m.import_bundle(b,S)
            self.assertEqual(m.find(S,current_dependencies=['dep1']),[])
    def test_bundle_scope(self):
        with Memory(self.path) as m:
            m.put(self.r);b=m.export(S,reviewed_export=True)
            with self.assertRaises(ValueError):m.import_bundle(b,{**S,'project':'other'})
    def test_import_atomic(self):
        with Memory(self.path) as m:
            m.put(self.r);b=m.export(S,reviewed_export=True);b['records'].append({**self.r,'id':'0'*64});b['bundle_id']=digest({k:v for k,v in b.items() if k!='bundle_id'})
        with Memory(self.path.with_name('new.sqlite')) as m:
            with self.assertRaises(ValueError):m.import_bundle(b,S)
            self.assertEqual(m.find(S,current_dependencies=['dep1']),[])
    def test_all_kinds(self):
        with Memory(self.path) as m:
            for k in ('semantic','episodic','procedural','relational','evolution'):m.put(record(k,S,'lesson '+k,['fixture/'+k]))
            self.assertEqual(len(m.find(S)),5)

if __name__=='__main__':unittest.main(verbosity=2)
