"""Targeted AEGIS-011 regressions; no network, no live model, no independence claim."""
import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import arsenal
from strategy import compile_contract, compile_strategy, prompt

OWNER = dict(project='ACP test fixture', objective='Deliver verified candidate',
    milestone='Test guidance', revision='rev1', allowed=['read','test'],
    protected=['main','answer keys'], budget=0, requirements=[
        dict(id='P',trigger='pre',instruction='Preserve answer keys',evidence='hash',resource='repo'),
        dict(id='E',trigger='execute',instruction='Compare offline behavior',evidence='test trace',resource='runtime'),
        dict(id='C',trigger='correct',instruction='Preserve protected features',evidence='regression',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review',evidence='review receipt',resource='reviewer')])

class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        base=Path(self.tmp.name)
        self.root=base/'arsenal'; self.root.mkdir()
        shutil.copytree(arsenal.ROOT.parent/'aoa',base/'aoa')
        # A small deterministic distractor, not a substitute for the 160-card inventory.
        fixture={'schema':1,'family':'ai','title':'Fixture','existing_owners':['existing-owner'], 'cards':[
            {'id':'ai/memory-envelope','title':'Model memory envelope','trigger':'Fit memory constraints',
             'method':'Estimate weights and KV cache on the target hardware with measured peak VRAM.',
             'output':'Peak memory envelope'}]}
        (self.root/'ai.json').write_text(json.dumps(fixture),encoding='utf-8')
        p=patch.object(arsenal,'ROOT',self.root);p.start();self.addCleanup(p.stop)
        p=patch.object(arsenal,'FAMILIES',('ai',));p.start();self.addCleanup(p.stop)
    def contract(self,ids=(),report=None,observed=('repo','runtime'),previous=None):
        return compile_contract(OWNER,report or {},observed,previous,arsenal_requests=ids)
    def test_existing_base_card(self):
        c=arsenal.select(['ai/memory-envelope'])[0]
        self.assertEqual(c['id'],'ai/memory-envelope'); self.assertEqual(c['mode'],'ADVISORY_ONLY')
    def test_all_six_overlay_bodies(self):
        rows=arsenal.load_overlays();self.assertTrue({'aoa/evaluation-contract','aoa/test-value','aoa/developer-journey','aoa/shared-code-proof','aoa/runaway-prevention','aoa/question-economy'} <= set(rows))
        self.assertTrue(all(c['method'] and c['output'] and c['phases'] and c['existing_owners'] for c in rows.values()))
        self.assertTrue(all(c['offline_arsenal'] and not c['independent_review'] for c in rows.values()))
    def test_mixed_and_duplicate_ids(self):
        ids=['ai/memory-envelope','aoa/developer-journey','aoa/developer-journey']
        self.assertEqual([x['id'] for x in arsenal.select(ids)],ids[:2])
    def test_shared_breadth_limit(self):
        ids=list(arsenal.load_overlays())
        with self.assertRaises(ValueError): arsenal.select(ids[:5])
        self.assertEqual(len(arsenal.select(ids[:6],limit=6)),6)
    def test_unknown_overlay(self):
        for item in ['aoa/unknown','aoa/../secret','../secret']:
            with self.subTest(item=item), self.assertRaises(ValueError): arsenal.select([item])
    def test_offline_shortlist_en(self):
        r=arsenal.shortlist('one click installer time to hello world',limit=3)
        self.assertEqual(r[0]['id'],'aoa/developer-journey')
        self.assertTrue(all(c['status']=='REVIEW_CANDIDATE_ONLY' for c in r))
    def test_offline_shortlist_ro(self):
        r=arsenal.shortlist('buclă repetitivă fără progres',limit=3)
        self.assertEqual(r[0]['id'],'aoa/runaway-prevention')
    def test_body_terms_are_searchable(self):
        r=arsenal.shortlist('uncertain outstanding effect reconcile',limit=3)
        self.assertIn('aoa/runaway-prevention',[x['id'] for x in r])
    def test_no_match(self):
        self.assertEqual(arsenal.shortlist('zzzzzzqwerty'),[])
    def test_shortlist_limit(self):
        for n in [0,13,True]:
            with self.assertRaises(ValueError):arsenal.shortlist('test',limit=n)
    def test_unindexed_body_rejected(self):
        f=self.root.parent/'aoa/OFFLINE_METHODS.md'
        f.write_text(f.read_text()+'\n## aoa/unindexed\nDo not execute. Output: something.\n')
        with self.assertRaises(ValueError):arsenal.load_overlays()
    def test_invalid_overlay_phase_rejected(self):
        f=self.root.parent/'aoa/INDEX.json';j=json.loads(f.read_text());j['cards'][0]['phases']=['install'];f.write_text(json.dumps(j))
        with self.assertRaises(ValueError):arsenal.load_overlays()
    def test_exact_overlay_reads_only_needed_shard(self):
        f=self.root.parent/'aoa/INDEX.json';j=json.loads(f.read_text());r=copy.deepcopy(j['cards'][0]);r['id']='aoa/future-method';r['source']='FUTURE.md';j['cards'].append(r);f.write_text(json.dumps(j))
        self.assertEqual(arsenal.select(['aoa/test-value'])[0]['id'],'aoa/test-value')
        with self.assertRaises(FileNotFoundError):arsenal.load_overlays()
    def test_overlay_source_path_rejected(self):
        f=self.root.parent/'aoa/INDEX.json';j=json.loads(f.read_text());j['cards'][0]['source']='../outside.md';f.write_text(json.dumps(j))
        with self.assertRaises(ValueError):arsenal.select(['aoa/test-value'])
    def test_phase_specific_overlay(self):
        c=self.contract(['aoa/runaway-prevention'])
        self.assertEqual(prompt(c,'pre')['arsenal'],[])
        self.assertEqual(prompt(c,'pre')['arsenal_ids'],['aoa/runaway-prevention'])
        self.assertEqual(prompt(c,'correct')['phase_methods'][0]['id'],'aoa/runaway-prevention')
        self.assertEqual(prompt(c,'accept')['phase_methods'],[])
    def test_acceptance_all_obligations(self):
        c=self.contract();p=prompt(c,'accept')
        self.assertEqual([r['id'] for r in p['acceptance_checklist']],['R-P','R-E','R-C','R-A'])
        self.assertEqual([r['availability'] for r in p['acceptance_checklist']],['AVAILABLE']*3+['BLOCKED'])
        self.assertEqual(len(p['rules']),1)
    def test_approval_and_budget_unchanged(self):
        c=self.contract(['aoa/evaluation-contract']);p=prompt(c,'pre')
        self.assertEqual(p['budget'],0);self.assertEqual(p['allowed'],OWNER['allowed']);self.assertEqual(p['protected'],OWNER['protected'])
        self.assertEqual(p['owner_lock'],c['owner_lock']);self.assertEqual(p['revision'],OWNER['revision'])
        self.assertIn('OFFLINE_ARSENAL',p['arsenal_policy'])
    def test_output_isolated_from_contract(self):
        c=self.contract(['aoa/developer-journey']);p=prompt(c,'pre')
        p['allowed'].append('merge');p['arsenal'][0]['method']='changed';p['protected'].clear()
        self.assertEqual(c['locked']['allowed'],OWNER['allowed']);self.assertTrue(c['locked']['protected'])
        self.assertNotEqual(c['arsenal'][0]['method'],'changed');prompt(c,'accept')
    def test_modified_snapshot_rejected(self):
        c=self.contract();c['rules'].pop(0)
        with self.assertRaises(ValueError):prompt(c,'accept')
    def test_reselection_keeps_owner_lock(self):
        a=self.contract(['aoa/test-value']);b=self.contract(['aoa/question-economy'],previous=a)
        self.assertEqual(a['owner_lock'],b['owner_lock']);self.assertNotEqual(a['contract_id'],b['contract_id'])
        self.assertEqual(a['rules'],b['rules'])
    def test_untrusted_report_cannot_select(self):
        c=self.contract(report={'arsenal_requests':['aoa/evaluation-contract'],'allowed':['merge']})
        self.assertEqual(c['status'],'RECONCILE');self.assertNotIn('arsenal',c);self.assertEqual(c['locked']['allowed'],OWNER['allowed'])
    def test_owner_change_requires_approval(self):
        c=self.contract();changed=copy.deepcopy(OWNER);changed['allowed'].append('merge')
        r=compile_contract(changed,{},['repo','runtime'],c,arsenal_requests=['aoa/evaluation-contract'])
        self.assertEqual(r['status'],'OWNER_CHANGE_REQUIRED')
    def test_real_router_review_hold(self):
        caps=[{'id':'test-owner','obligations':['diagnose','regression','control','resource_selection','acceptance_evidence'],'requires':['skill_reader']},
              {'id':'review-owner','obligations':['review'],'requires':['reviewer']}]
        route={'kind':'bugfix','text':'test','visible':['test-owner','review-owner'],'observed':['skill_reader']}
        c=compile_strategy(OWNER,{},['repo','runtime','reviewer'],route,caps,arsenal_requests=['aoa/evaluation-contract'])
        self.assertEqual(c['status'],'PARTIAL_HOLD');self.assertIn('review',prompt(c,'accept')['blocked_obligations'])
    def test_base_output_compatibility(self):
        c=self.contract(['ai/memory-envelope'])
        self.assertEqual(prompt(c,'pre')['arsenal'][0]['id'],'ai/memory-envelope')
        self.assertEqual(prompt(c,'accept')['arsenal'],['ai/memory-envelope'])
        self.assertNotIn('arsenal',prompt(self.contract(),'pre'))

if __name__=='__main__':unittest.main(verbosity=2)
