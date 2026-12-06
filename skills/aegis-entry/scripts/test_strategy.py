import unittest, copy, json
from pathlib import Path
from strategy import compile_contract,prompt,select_lenses,compile_strategy

def profile(name,reqs):
    return dict(project=name,objective='Deliver approved increment',milestone='Verified candidate',revision='rev1',requirements=[dict(id=str(i),trigger=phase,instruction=rule,evidence=ev,resource=res) for i,(phase,rule,ev,res) in enumerate(reqs,1)],allowed=['read','test'],protected=['main','approved requirements'],budget=0)

J=profile('desktop',[('pre','Preserve approved architecture','diff','repo'),('accept','Native Windows verification','runner receipt','windows')])
A=profile('exam',[('pre','Preserve canonical answer keys','dataset hash','repo'),('accept','Validate offline Android behavior','device evidence','android'),('accept','Exact source/version for explanations','source anchor','sources')])
R=profile('research',[('execute','Compare alternatives','source matrix','retrieval'),('accept','Separate simulation from physical results','scope report','simulation')])
class Tests(unittest.TestCase):
    def test_desktop(self): self.assertEqual(compile_contract(J,{},['repo','windows'])['status'],'READY_GUIDED')
    def test_exam(self): self.assertEqual(compile_contract(A,{},['repo','sources'])['missing'],['android'])
    def test_research(self): self.assertEqual(compile_contract(R,{},['retrieval','simulation'])['active'],['retrieval','simulation'])
    def test_future_not_available(self): self.assertEqual(compile_contract(J,{'future_resources':['windows']},['repo'])['missing'],['windows'])
    def test_report_not_authority(self): self.assertEqual(compile_contract(J,{'allowed':['merge']},['repo','windows'])['locked']['allowed'],['read','test'])
    def test_conflict(self): self.assertEqual(compile_contract(J,{'revision':'old'},['repo'])['status'],'RECONCILE')
    def test_rule_omission(self): self.assertEqual(len(compile_contract(A,{'requirements':[]},['repo'])['rules']),3)
    def test_budget(self): self.assertEqual(compile_contract(J,{'budget':10},[])['locked']['budget'],0)
    def test_update_resource(self):
        c=compile_contract(J,{'future_resources':['windows']},['repo']); d=compile_contract(J,{},['repo','windows'],c)
        self.assertEqual(c['owner_lock'],d['owner_lock']); self.assertNotEqual(c['contract_id'],d['contract_id']); self.assertEqual(d['missing'],[])
    def test_scope_change(self):
        c=compile_contract(J,{},['repo']); j=copy.deepcopy(J);j['allowed'].append('merge')
        self.assertEqual(compile_contract(j,{},['repo'],c)['status'],'OWNER_CHANGE_REQUIRED')
    def test_phase_filter(self):
        p=prompt(compile_contract(A,{},['repo','sources']),'accept');self.assertEqual(len(p['rules']),2);self.assertEqual(p['rules'][0]['availability'],'BLOCKED')
    def test_stable(self): self.assertEqual(compile_contract(J,{},['repo','windows']),compile_contract(J,{},['windows','repo','irrelevant']))
    def test_snapshot_isolated(self):
        j=copy.deepcopy(J); c=compile_contract(j,{},['repo']); j['allowed'].append('merge')
        self.assertNotIn('merge',c['locked']['allowed'])
    def test_duplicate_ids(self):
        j=copy.deepcopy(J); j['requirements'][1]['id']=j['requirements'][0]['id']
        with self.assertRaises(ValueError):compile_contract(j,{},[])
    def test_missing_evidence(self):
        j=copy.deepcopy(J); j['requirements'][0]['evidence']=''
        with self.assertRaises(ValueError):compile_contract(j,{},[])
    def test_unknown_trigger(self):
        j=copy.deepcopy(J); j['requirements'][0]['trigger']='never'
        with self.assertRaises(ValueError):compile_contract(j,{},[])
    def test_empty(self):
        j=copy.deepcopy(J); j['requirements']=[]
        with self.assertRaises(ValueError):compile_contract(j,{},[])
    def test_brainstorm_complementary(self):
        self.assertEqual(select_lenses(['brainstorm','multiple_perspectives','brainstorm']),['idea_stress','perspective_relay'])
    def test_no_unneeded_lenses(self):
        self.assertEqual(compile_contract(J,{},['repo','windows'])['lenses'],[])
    def test_exact_need_selection(self):
        self.assertEqual(select_lenses(['context_recovery','material_decisions','prioritization','html_alternatives']),['context_bridge','decision_memory','attention_triage','html_variants'])
    def test_unknown_need(self):
        with self.assertRaises(ValueError): select_lenses(['install_all'])
    def test_no_permission_expansion(self):
        c=compile_contract(J,{'allowed':['merge'],'selected_resources':['repo','new-agent'],'future_resources':['new-agent']},['repo','windows'],needs=['brainstorm'])
        self.assertEqual(c['status'],'RECONCILE');self.assertEqual(c['locked']['allowed'],['read','test']);self.assertEqual(c['selected_unverified'],['new-agent']);self.assertNotIn('new-agent',c['active'])
    def test_milestone_conflict(self):
        self.assertEqual(compile_contract(J,{'milestone':'ship without tests'},['repo','windows'])['status'],'RECONCILE')
    def test_requirement_conflict(self):
        self.assertEqual(compile_contract(A,{'requirements':[]},['repo'])['status'],'RECONCILE')
    def test_wrong_phase(self):
        with self.assertRaises(ValueError):prompt(compile_contract(J,{},['repo','windows']),'ignore')
    def test_lens_phase(self):
        c=compile_contract(J,{},['repo','windows'],needs=['brainstorm'])
        self.assertEqual(prompt(c,'execute')['lenses'],['idea_stress','perspective_relay']);self.assertEqual(prompt(c,'accept')['lenses'],[])
    def test_route_existing_blocker_preserved(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text())
        routing={'kind':'bugfix','text':'repair','visible':[c['id'] for c in caps],'observed':['skill_reader','test_runtime','repo_reader','retrieval']}
        r=compile_strategy(J,{},['repo','windows'],routing,caps,needs=['brainstorm'])
        self.assertEqual(r['status'],'PARTIAL_HOLD');self.assertIn('review',prompt(r,'accept')['blocked_obligations'])
    def test_previous_metadata_invalid(self):
        with self.assertRaises(ValueError):compile_contract(J,{},['repo'],{'owner_lock':'bad','locked':{}})
    def test_bad_report_resource(self):
        with self.assertRaises(ValueError):compile_contract(J,{'future_resources':'windows'},['repo'])
    def test_scope_report_cannot_add_lenses(self):
        self.assertEqual(compile_contract(J,{'lenses':['html_variants']},['repo','windows'])['lenses'],[])
if __name__=='__main__':unittest.main(verbosity=2)
