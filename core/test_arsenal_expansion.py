"""AEGIS-015 targeted checks: source disposition, local methods and real compiler integration.
No network, no external agent or claims of semantic superiority.
"""
import json
from pathlib import Path
from collections import Counter
import tempfile
import unittest
from unittest.mock import patch
import arsenal
from arsenal import load_overlays,select
from strategy import prompt
from ace import Convergence
from control import prepare
from test_akg_ace import make_contract, q, SCOPE

AOA=arsenal.ROOT.parent/'aoa'
REVIEW=json.loads((AOA/'GSTACK_REVIEW.json').read_text(encoding='utf-8'))
ADAPTED={'ADOPT_DISTINCT_STEP','MERGE_DISTINCT_STEP'}
NEW={r['mapping'] for r in REVIEW['records'] if r['decision'] in ADAPTED}
FOLLOWUP=json.loads((AOA/'AUTHORING_ENGINEERING_REVIEW.json').read_text(encoding='utf-8'))
FOLLOWUP_IDS={r['mapping'] for r in FOLLOWUP['records'] if r['decision'] in ADAPTED}
PROVIDERS=json.loads((AOA/'PORTABLE_SYSTEMS_REVIEW.json').read_text(encoding='utf-8'))
PROVIDER_IDS={r['mapping'] for r in PROVIDERS['records'] if r['decision'] in ADAPTED}
DATADOG_IDS={r['mapping'] for r in [row for name in ('DATADOG_REVIEW.json','DATADOG_CLOSURE_REVIEW.json') for row in json.loads((AOA/name).read_text(encoding='utf-8'))['records']] if r['decision'] in ADAPTED}
AZURE_IDS={r['mapping'] for r in json.loads((AOA/'AZURE_REVIEW.json').read_text(encoding='utf-8'))['records'] if r['decision'] in ADAPTED}
class ArsenalExpansion(unittest.TestCase):
    def test_inventory(self):
        c=load_overlays()
        self.assertEqual(len(c),35+len(FOLLOWUP_IDS)+len(PROVIDER_IDS)+len(DATADOG_IDS)+len(AZURE_IDS))
        self.assertTrue(DATADOG_IDS.isdisjoint(NEW|FOLLOWUP_IDS|PROVIDER_IDS))
        self.assertEqual(len(NEW),24)
        self.assertEqual(len(REVIEW['records']),62)
        self.assertEqual(len({r['id'] for r in REVIEW['records']}),62)
        self.assertEqual(Counter(r['decision'] for r in REVIEW['records']),REVIEW['counts'])
        self.assertEqual(sum(r['blob'] is not None for r in REVIEW['records']),61)
        self.assertTrue(NEW<=set(c))
    def test_pinned_review(self):
        for r in REVIEW['records']:
            with self.subTest(id=r['id']):
                self.assertEqual(r['revision'],REVIEW['revision']);self.assertEqual(r['license_blob'],REVIEW['license_blob'])
                self.assertTrue(r['reason'])
                if r['decision']!='PENDING_SOURCE_UNAVAILABLE':
                    self.assertRegex(r['blob'],r'^[a-f0-9]{40}$');self.assertTrue(r['reviewed_lines'])
                else:self.assertIsNone(r['blob']);self.assertIsNone(r['mapping'])
    def test_all_new_methods_exact_selection(self):
        for id in sorted(NEW):
            with self.subTest(id=id):
                c=select([id])[0]
                self.assertEqual(c['id'],id);self.assertEqual(c['mode'],'ADVISORY_ONLY');self.assertFalse(c['independent_review']);self.assertTrue(c['offline_arsenal'])
                self.assertTrue(c['existing_owners'] and c['method'] and c['output'])
    def test_all_new_methods_phase_contract(self):
        base=make_contract()
        for id in sorted(NEW):
            with self.subTest(id=id):
                c=make_contract(arsenal_requests=[id]);self.assertEqual(c['locked'],base['locked']);self.assertEqual(c['rules'],base['rules']);self.assertEqual(c['owner_lock'],base['owner_lock'])
                card=select([id])[0]
                for phase in ('pre','execute','correct','accept'):
                    p=prompt(c,phase)
                    methods=p['arsenal'] if phase in ('pre','execute') else p['phase_methods']
                    self.assertEqual([x['id'] for x in methods],[id] if phase in card['phases'] else [])
                    self.assertEqual(p['arsenal_ids'],[id]);self.assertEqual(p['budget'],0)
                self.assertEqual(prompt(c,'accept')['acceptance_checklist'],prompt(base,'accept')['acceptance_checklist'])
    def test_exact_methods_graph_and_guard(self):
        with tempfile.TemporaryDirectory() as d:
            with Convergence(Path(d)/'state.sqlite') as g:
                base=make_contract();g.start(base,[q()],budget=3)
                for id in sorted(NEW):
                    with self.subTest(id=id):
                        c=make_contract(previous=base,arsenal_requests=[id]);r=prepare(g,c,'execute',SCOPE)
                        self.assertEqual(r['compiled_prompt'],prompt(c,'execute'))
                        self.assertEqual(r['graph_index']['methods'],[id]);self.assertFalse(r['graph_index']['availability_observed'])
                        self.assertEqual(r['research_control']['remaining_units'],3)
    def test_nonintegrated_source_ids_not_methods(self):
        for r in REVIEW['records']:
            if r['decision'] not in ADAPTED:
                with self.subTest(id=r['id']):
                    self.assertNotIn(r['id'],load_overlays())
    def test_breadth_and_dedup(self):
        ids=sorted(NEW)
        self.assertEqual(len(select(ids[:4]+[ids[0]])),4)
        with self.assertRaises(ValueError):select(ids[:7],limit=6)
    def test_new_ids_are_disjoint_from_old(self):
        old={'aoa/checkpoint-provenance','aoa/shared-premise','aoa/check-coverage','aoa/lesson-conflict','aoa/debt-followthrough','aoa/evaluation-contract','aoa/test-value','aoa/developer-journey','aoa/shared-code-proof','aoa/runaway-prevention','aoa/question-economy'}
        self.assertTrue(old.isdisjoint(NEW));self.assertTrue((old|NEW).isdisjoint(FOLLOWUP_IDS));self.assertTrue((old|NEW|FOLLOWUP_IDS).isdisjoint(PROVIDER_IDS));self.assertTrue((old|NEW|FOLLOWUP_IDS|PROVIDER_IDS).isdisjoint(DATADOG_IDS));self.assertTrue((old|NEW|FOLLOWUP_IDS|PROVIDER_IDS|DATADOG_IDS).isdisjoint(AZURE_IDS));self.assertEqual(set(load_overlays()),old|NEW|FOLLOWUP_IDS|PROVIDER_IDS|DATADOG_IDS|AZURE_IDS)
    def test_no_upstream_runtime_content(self):
        for id in NEW:
            c=select([id])[0];body=c['method']+' '+c['output']
            self.assertNotIn('```',body);self.assertNotIn('https://',body);self.assertNotIn('~/.claude',body)
    def test_alias_candidate_hints(self):
        # Overlay corpus is exact; base fixture is intentionally not a full base inventory.
        with patch.object(arsenal,'FAMILIES',()):
            for id,query in [('aoa/motion-replay','animation loop seam'),('aoa/branch-intent','old pull request base moved'),('aoa/race-interleaving','forced interleaving atomic primitive'),('aoa/checker-receipt','checker exit code parser false green'),('aoa/index-health','index zero vs unknown')]:
                with self.subTest(id=id):self.assertIn(id,[c['id'] for c in arsenal.shortlist(query,limit=4)])
if __name__=='__main__':unittest.main(verbosity=2)
