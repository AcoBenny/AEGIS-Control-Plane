"""Edge/platform accession and ACP-only compiler checks."""
import json
import unittest
from arsenal_batch import audit_sample, registered_batches
from collections import Counter
import arsenal
from strategy import compile_contract, prompt
from ace import Convergence, question
from control import prepare
from tempfile import TemporaryDirectory
from pathlib import Path

AOA = arsenal.ROOT.parent / 'aoa'
CASES = (
    ('aoa/binding-mode-proof','execute','local resource binding mode proof','first meaningful request'),
    ('aoa/route-precedence-receipt','pre','overlapping route normalization precedence','first match'),
    ('aoa/shared-cache-eligibility','correct','shared cache eligibility personalization negative','not proof'),
    ('aoa/async-process-contract','accept','wait timeout process lifecycle started','still running'),
)
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
OWNER = {
    'project':'ACP', 'objective':'Verify local capability admission',
    'revision':'fixture-022', 'milestone':'Scoped diagnostic receipt',
    'allowed':['read local observations'], 'protected':['main','stable ACP'], 'budget':0,
    'requirements':[
        dict(id='E',trigger='execute',instruction='Verify diagnostic evidence',
             evidence='local stage receipt',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review for promotion',
             evidence='review receipt',resource='reviewer')]
}
SCOPE = dict(project='ACP',task_class='research',version='fixture-022',phase='execute')
def make_contract(**kwargs):
    return compile_contract(OWNER, {}, ['runtime'], **kwargs)
def q():
    return question('R-E','local-evidence','ACP/fixture-022','diagnostic visibility','local stage receipt',reason='required evidence')

class EdgeIntake(unittest.TestCase):
    def test_exact_pins_dispositions_and_sample(self):
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        review = json.loads((AOA / 'EDGE_REVIEW.json').read_text())
        rows = review['records']
        providers = {'cloudflare/skills':(22,'6eb6c781aa9b6438e0c7307bd102788a75fe1a6d','7a4a3ea2424c09fbe48d455aed1eaa94d9124835'),
                     'netlify/context-and-tools':(15,'c7ef2139a502274bd205fdef037509034c0b1baf','eaed6e916ace9f5df29459c00541df6631c8d07a'),
                     'firebase/agent-skills':(14,'b76be96aaf5f152a5fb3112dde85c723c45539e7','d645695673349e3947e8e5ae42332d0ac3164cd7')}
        self.assertEqual(len({e['id'] for e in rows}),51)
        self.assertEqual(Counter(e['provider'] for e in rows),{p:v[0] for p,v in providers.items()})
        self.assertEqual(Counter(e['decision'] for e in rows),review['counts'])
        matched = {e['id']:e for e in ledger['records'] if e['repo'] in providers}
        self.assertEqual(set(matched),{e['id'] for e in rows})
        self.assertEqual(sum(r['status'].startswith('PENDING') for r in ledger['records']) + len(registered_batches(AOA,after='EDGE_REVIEW.json')),124)
        self.assertEqual(audit_sample(rows),review['audit_sample'])
        self.assertEqual({e['mapping'] for e in rows if e['decision'] in ADAPTED},{x[0] for x in CASES})
        for row in rows:
            _,pin,license_blob=providers[row['provider']]
            self.assertEqual(row['revision'],pin)
            self.assertEqual(row['revision'], matched[row['id']]['revision'])
            self.assertEqual(row['mapping'], matched[row['id']]['mapping'])
            self.assertFalse(matched[row['id']]['status'].startswith('PENDING'))
            self.assertRegex(row['blob'],r'^[0-9a-f]{40}$')
            self.assertEqual(row['license_path'],'LICENSE')
            self.assertEqual(row['license_blob'],license_blob)
            if row['decision'].startswith('HOLD'):
                self.assertIsNone(row['mapping'])
            if row['decision'] in ADAPTED:
                card, = arsenal.select([row['mapping']])
                for indicator in ('https://',' deploy --','curl '):
                    self.assertNotIn(indicator,card['method'])

    def test_acp_phases_only_no_new_authority(self):
        base = make_contract()
        with TemporaryDirectory() as d:
            with Convergence(Path(d) / 'ace.db') as journal:
                journal.start(base,[q()],budget=3)
                for ident, phase, terms, expected in CASES:
                    with self.subTest(method=ident):
                        card, = arsenal.select([ident])
                        self.assertEqual(card['mode'],'ADVISORY_ONLY')
                        self.assertFalse(card['independent_review'])
                        self.assertIn(expected,card['method'].lower())
                        self.assertIn(ident,[x['id'] for x in arsenal.shortlist(terms)])
                        trial = make_contract(previous=base,arsenal_requests=[ident])
                        for key in ('rules','locked','owner_lock','missing'):
                            self.assertEqual(base[key],trial[key])
                        phase_prompt = prompt(trial,phase)
                        selected = phase_prompt['arsenal'] if phase in ('pre','execute') else phase_prompt['phase_methods']
                        self.assertEqual([x['id'] for x in selected],[ident])
                        self.assertEqual(prompt(trial,'accept')['acceptance_checklist'],prompt(base,'accept')['acceptance_checklist'])
                        receipt = prepare(journal,trial,'execute',SCOPE)
                        self.assertEqual(receipt['graph_index']['methods'],[ident])
                        self.assertEqual(receipt['research_control']['remaining_units'],3)
                        self.assertIn('reviewer',trial['missing'])
