"""Azure accession and ACP-only compiler checks."""
from arsenal_batch import registered_batches
import json
import unittest
from collections import Counter
import arsenal
from strategy import compile_contract, prompt
from ace import Convergence, question
from control import prepare
from tempfile import TemporaryDirectory
from pathlib import Path

AOA = arsenal.ROOT.parent / 'aoa'
CASES = (
    ('aoa/capacity-quota-fit','pre','regional capacity quota fit','headroom'),
    ('aoa/component-readiness-matrix','pre','component deployability completeness compile','unknown'),
    ('aoa/typed-inventory-edges','execute','scoped typed inventory edges','inferred'),
    ('aoa/remediation-authority-split','correct','deterministic proposed remediation versus context','unknown'),
)
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
OWNER = {
    'project':'ACP', 'objective':'Verify local capability admission',
    'revision':'fixture-020', 'milestone':'Scoped diagnostic receipt',
    'allowed':['read local observations'], 'protected':['main','stable ACP'], 'budget':0,
    'requirements':[
        dict(id='E',trigger='execute',instruction='Verify diagnostic evidence',
             evidence='local stage receipt',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review for promotion',
             evidence='review receipt',resource='reviewer')]
}
SCOPE = dict(project='ACP',task_class='research',version='fixture-020',phase='execute')
def make_contract(**kwargs):
    return compile_contract(OWNER, {}, ['runtime'], **kwargs)
def q():
    return question('R-E','local-evidence','ACP/fixture-020','diagnostic visibility','local stage receipt',reason='required evidence')

class AzureIntake(unittest.TestCase):
    def test_exact_pins_and_dispositions(self):
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        review = json.loads((AOA / 'AZURE_REVIEW.json').read_text())
        rows = review['records']
        ids = {e['id'] for e in rows}
        self.assertEqual(len(ids),len(rows))
        self.assertEqual(len(rows),35)
        self.assertEqual(Counter(e['decision'] for e in rows),review['counts'])
        matched = {e['id']:e for e in ledger['records'] if e['repo']=='microsoft/azure-skills'}
        self.assertEqual(set(matched),ids)
        self.assertEqual(sum(r['status'].startswith('PENDING') for r in ledger['records']) + len(registered_batches(AOA, after='AZURE_REVIEW.json')),270)
        self.assertEqual({e['mapping'] for e in rows if e['decision'] in ADAPTED},{x[0] for x in CASES})
        for row in rows:
            self.assertEqual(row['revision'],'299b16bf063bdf37c783e08bcae27ca57fface38')
            self.assertEqual(row['revision'], matched[row['id']]['revision'])
            self.assertEqual(row['mapping'], matched[row['id']]['mapping'])
            self.assertFalse(matched[row['id']]['status'].startswith('PENDING'))
            self.assertRegex(row['blob'],r'^[0-9a-f]{40}$')
            if row['source_path'].startswith('skills/appinsights-instrumentation/'):
                self.assertEqual(row['license_path'],'skills/appinsights-instrumentation/LICENSE.txt')
                self.assertEqual(row['license_blob'],'8dfb11f8b3fd235fe83f30d9dbfe1644b584da2e')
            else:
                self.assertEqual(row['license_path'],'LICENSE')
                self.assertEqual(row['license_blob'],'356b112bcc4f07e03b6e57569eedf9d79978d2d5')
            if row['decision'].startswith('HOLD'):
                self.assertIsNone(row['mapping'])
            if row['decision'] in ADAPTED:
                card, = arsenal.select([row['mapping']])
                for indicator in ('https://',' az ', 'Terraform apply','curl '):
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
                        self.assertIn(expected,card['method'])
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
