import json, unittest
from pathlib import Path
from discovery import assess, candidate_decision, completion

CAPS=json.loads(Path(__file__).with_name('routes.json').read_text())
VISIBLE={c['id'] for c in CAPS}
OBS={'skill_reader','test_runtime','repo_reader','retrieval','reviewer'}

class Tests(unittest.TestCase):
    def test_existing(self):
        r=assess('bugfix','repair',CAPS,VISIBLE,OBS)
        self.assertEqual(r['gaps'],[])
        self.assertEqual(r['route']['status'],'ROUTED')
    def test_missing_runtime_not_missing_skill(self):
        r=assess('bugfix','repair',CAPS,VISIBLE,OBS-{'reviewer'})
        g=next(g for g in r['gaps'] if g['obligation']=='review')
        self.assertTrue(all(a['visible'] for a in g['alternatives']))
        self.assertTrue(all(a['missing']==['reviewer'] for a in g['alternatives']))
    def test_unknown_inventory(self):
        r=assess('bugfix','repair',CAPS,[],OBS)
        self.assertEqual(r['route']['status'],'BLOCKED')
        self.assertFalse(r['gaps'][0]['alternatives'][0]['visible'])
    def test_hints_not_observations(self):
        r=assess('bugfix','windows',CAPS,VISIBLE,OBS,domain='windows',hints=['windows_runtime'])
        self.assertIn('windows_runtime',r['route']['blocked'])
    def test_no_catalog_needed(self):
        self.assertEqual(candidate_decision([],{},[]) ,'NO_GAP')
    def test_candidate_duplicate(self):
        self.assertEqual(candidate_decision(['reviewer'],{'id':'p','covers':['reviewer'],'state':'AVAILABLE'},[]),'USE_EXISTING')
    def test_candidate_disconnected(self):
        self.assertEqual(candidate_decision(['reviewer'],{'id':'p','covers':['reviewer'],'state':'INSTALLED_NOT_CONNECTED'},[]),'CHECK_CONNECTION')
    def test_candidate_uncertain(self):
        self.assertEqual(candidate_decision(['reviewer'],{'id':'p','covers':['reviewer'],'state':'NOT_INSTALLED'},[]),'RESEARCH_ONLY')
    def test_candidate_eligible(self):
        c={'id':'p','covers':['reviewer'],'state':'NOT_INSTALLED','catalog_ref':'catalog:p','evidence_ref':'review:p','compatible':True,'permissions_reviewed':True,'cost_reviewed':True,'risk_reviewed':True,'installation_available':True,'cost_allowed':True}
        self.assertEqual(candidate_decision(['reviewer'],c,[]),'SUGGEST_ONLY')
        self.assertEqual(candidate_decision(['reviewer'],c,['p']),'ALREADY_SUGGESTED')
    def test_candidate_not_available(self):
        c={'id':'p','covers':['reviewer'],'state':'NOT_INSTALLED','catalog_ref':'catalog:p','evidence_ref':'review:p','compatible':True,'permissions_reviewed':True,'cost_reviewed':True,'risk_reviewed':True,'installation_available':False,'cost_allowed':True}
        self.assertEqual(candidate_decision(['reviewer'],c,[]),'RESEARCH_ONLY')
    def test_candidate_cost_not_allowed(self):
        c={'id':'p','covers':['reviewer'],'state':'NOT_INSTALLED','catalog_ref':'catalog:p','evidence_ref':'review:p','compatible':True,'permissions_reviewed':True,'cost_reviewed':True,'risk_reviewed':True,'installation_available':True,'cost_allowed':False}
        self.assertEqual(candidate_decision(['reviewer'],c,[]),'RESEARCH_ONLY')
    def test_no_overlap(self):
        self.assertEqual(candidate_decision(['reviewer'],{'id':'p','covers':['build_runtime'],'state':'AVAILABLE'},[]),'IRRELEVANT')
    def test_unverified_completion(self):
        self.assertEqual(completion('rev1',['test'],{},[],[])['status'],'BLOCKED')
    def test_completion_receipt(self):
        obs={'test':{'revision':'rev1','status':'PASS','ref':'run:1','source':'runner'}}
        self.assertEqual(completion('rev1',['test'],obs,['runner'],[])['status'],'READY_FOR_REVIEW')
        self.assertEqual(completion('rev2',['test'],obs,['runner'],[])['status'],'BLOCKED')
        self.assertEqual(completion('rev1',['test'],obs,[],[])['status'],'BLOCKED')
        self.assertEqual(completion('rev1',['test'],obs,['runner'],['test'])['status'],'BLOCKED')
    def test_independent_gate(self):
        obs={'review':{'revision':'rev1','status':'PASS','ref':'review:1','source':'reviewer','independent':True}}
        self.assertEqual(completion('rev1',['review'],obs,['reviewer'],[],independent=['review'],implementer='reviewer')['status'],'BLOCKED')
        self.assertEqual(completion('rev1',['review'],obs,['reviewer'],[],independent=['review'],implementer='author')['status'],'READY_FOR_REVIEW')
        obs['review']['independent']=False
        self.assertEqual(completion('rev1',['review'],obs,['reviewer'],[],independent=['review'],implementer='author')['status'],'BLOCKED')
    def test_empty_contract(self):
        with self.assertRaises(ValueError): completion('rev1',[],{},[],[])
    def test_required_review_cannot_disappear(self):
        with self.assertRaises(ValueError): completion('rev1',['test'],{},[],[],independent=['review'])
if __name__=='__main__': unittest.main()
