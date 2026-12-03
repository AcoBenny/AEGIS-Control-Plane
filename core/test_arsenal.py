import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import arsenal
from strategy import compile_contract, compile_strategy, prompt
from test_strategy import J, A, R

class ArsenalTests(unittest.TestCase):
    def test_inventory(self):
        data=[arsenal.load_family(f) for f in arsenal.FAMILIES]
        self.assertEqual(len(data),16)
        self.assertEqual({len(d['cards']) for d in data},{10})
        cards=[c for d in data for c in d['cards']]
        self.assertEqual(len(cards),160)
        for field in ('id','title','trigger','method','output'):
            self.assertEqual(len({c[field].casefold() for c in cards}),160,field)
        self.assertTrue(all(len(c['method'].split())>=15 for c in cards))
    def test_index_matches(self):
        import re
        ids=set(re.findall(r'^- `([^`]+)`:',(arsenal.ROOT/'INDEX.md').read_text(encoding='utf-8'),re.M))
        self.assertEqual(ids,{c['id'] for f in arsenal.FAMILIES for c in arsenal.load_family(f)['cards']})
    def test_empty(self):
        with patch.object(arsenal,'load_family',side_effect=AssertionError('unneeded load')):
            self.assertEqual(arsenal.select(),[])
    def test_lazy_load(self):
        with patch.object(arsenal,'load_family',wraps=arsenal.load_family) as read:
            ids=['ai/memory-envelope','ai/context-growth','voice/stt-locale']
            self.assertEqual([c['id'] for c in arsenal.select(ids)],ids)
            self.assertEqual([x.args[0] for x in read.call_args_list],['ai','voice'])
    def test_duplicate_request(self):
        self.assertEqual(len(arsenal.select(['ai/memory-envelope']*12)),1)
    def test_limit(self):
        ids=[c['id'] for c in arsenal.load_family('creative')['cards']]
        with self.assertRaises(ValueError): arsenal.select(ids[:5])
        self.assertEqual(len(arsenal.select(ids[:6],limit=6)),6)
        with self.assertRaises(ValueError): arsenal.select(ids,limit=10)
        with self.assertRaises(ValueError): arsenal.select([],limit=True)
    def test_unknown_and_path_traversal(self):
        for ids in (['fake/nope'],['ai/unknown'],['../secret'],['ai/../secret'],['ai/'], 'ai/memory-envelope',None):
            with self.subTest(ids=ids), self.assertRaises(ValueError): arsenal.select(ids)
    def test_advisory_only(self):
        c=arsenal.select(['operations/review-separation'])[0]
        self.assertEqual(c['mode'],'ADVISORY_ONLY')
        self.assertFalse(c['independent_review'])
        self.assertIn('ara-protocol/ara',c['existing_owners'])
    def test_jarvis(self):
        ids=['ai/memory-envelope','platform/windows-process-life','architecture/failure-containment']
        c=compile_contract(J,{},['repo','windows'],arsenal_requests=ids)
        self.assertEqual(c['status'],'READY_GUIDED')
        self.assertEqual([r['id'] for r in prompt(c,'pre')['arsenal']],ids)
        self.assertEqual(prompt(c,'accept')['arsenal'],ids)
        self.assertEqual(c['locked'],J)
    def test_anre_hold(self):
        ids=['learning/distractor-quality','learning/spaced-repetition','voice/stt-locale']
        c=compile_contract(A,{'future_resources':['android']},['repo','sources'],arsenal_requests=ids)
        self.assertEqual(c['status'],'PARTIAL_HOLD')
        self.assertEqual(c['missing'],['android'])
        self.assertEqual(c['locked'],A)
    def test_research(self):
        ids=['experiment/energy-accounting','experiment/measurement-chain','reasoning/construct-validity','creative/contradiction-design']
        c=compile_contract(R,{},['retrieval','simulation'],arsenal_requests=ids)
        self.assertEqual([x['id'] for x in c['arsenal']],ids)
        self.assertEqual(c['rules'],compile_contract(R,{},['retrieval','simulation'])['rules'])
    def test_owner_lock_preserved(self):
        old=compile_contract(J,{},['repo','windows'],arsenal_requests=['ai/memory-envelope'])
        new=compile_contract(J,{},['repo','windows'],old,arsenal_requests=['ai/quantization-tradeoff'])
        self.assertEqual(old['owner_lock'],new['owner_lock'])
        self.assertNotEqual(old['contract_id'],new['contract_id'])
        changed=copy.deepcopy(J);changed['allowed'].append('merge')
        self.assertEqual(compile_contract(changed,{},['repo','windows'],old,arsenal_requests=['ai/memory-envelope'])['status'],'OWNER_CHANGE_REQUIRED')
    def test_untrusted_report_cannot_select(self):
        c=compile_contract(J,{'arsenal_requests':['security/authorization-consistency'],'allowed':['merge']},['repo','windows'])
        self.assertEqual(c['status'],'RECONCILE')
        self.assertNotIn('arsenal',c)
        self.assertEqual(c['locked']['allowed'],['read','test'])
    def test_mandatory_review_still_blocked(self):
        caps=json.loads(Path(__file__).with_name('routes.json').read_text())
        routing={'kind':'bugfix','text':'repair','visible':[c['id'] for c in caps],'observed':['skill_reader','test_runtime','repo_reader','retrieval']}
        r=compile_strategy(J,{},['repo','windows'],routing,caps,arsenal_requests=['operations/review-separation'])
        self.assertEqual(r['status'],'PARTIAL_HOLD')
        self.assertIn('review',prompt(r,'accept')['blocked_obligations'])
    def test_no_default_output_change(self):
        c=compile_contract(J,{},['repo','windows'])
        self.assertNotIn('arsenal',c)
        self.assertNotIn('arsenal',prompt(c,'pre'))
    def test_no_tool_grants(self):
        c=compile_contract(J,{},['repo','windows'],arsenal_requests=['integrations/payment-boundary','cloud/canary-strategy'])
        self.assertEqual(c['locked']['budget'],0)
        self.assertEqual(c['locked']['allowed'],['read','test'])
        self.assertNotIn('deploy',c['active'])

if __name__=='__main__': unittest.main(verbosity=2)
