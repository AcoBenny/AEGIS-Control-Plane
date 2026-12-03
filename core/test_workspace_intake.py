"""Workspace accession and ACP-only compiler checks."""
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
    ('aoa/outbound-audience-delta','pre','reply all recipient diff','original attachments'),
    ('aoa/access-notice-separation','accept','share grant then notify','independently'),
    ('aoa/derived-context-transfer','execute','message to task context transfer','destination audience'),
    ('aoa/row-to-effect-reconciliation','correct','row-wise effect reconciliation','uncertain outcomes'),
)
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
OWNER = {
    'project':'ACP', 'objective':'Verify local capability admission',
    'revision':'fixture-021', 'milestone':'Scoped diagnostic receipt',
    'allowed':['read local observations'], 'protected':['main','stable ACP'], 'budget':0,
    'requirements':[
        dict(id='E',trigger='execute',instruction='Verify diagnostic evidence',
             evidence='local stage receipt',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review for promotion',
             evidence='review receipt',resource='reviewer')]
}
SCOPE = dict(project='ACP',task_class='research',version='fixture-021',phase='execute')
def make_contract(**kwargs):
    return compile_contract(OWNER, {}, ['runtime'], **kwargs)
def q():
    return question('R-E','local-evidence','ACP/fixture-021','diagnostic visibility','local stage receipt',reason='required evidence')

class WorkspaceIntake(unittest.TestCase):
    def test_exact_pins_dispositions_and_sample(self):
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        review = json.loads((AOA / 'WORKSPACE_REVIEW.json').read_text())
        rows = review['records']
        ids = {e['id'] for e in rows}
        self.assertEqual(len(ids),len(rows))
        self.assertEqual(len(rows),95)
        self.assertEqual(Counter(e['decision'] for e in rows),review['counts'])
        matched = {e['id']:e for e in ledger['records'] if e['repo']=='googleworkspace/cli'}
        self.assertEqual(set(matched),ids)
        self.assertEqual(sum(r['status'].startswith('PENDING') for r in ledger['records']) + len(registered_batches(AOA,after='WORKSPACE_REVIEW.json')),175)
        self.assertEqual(audit_sample(rows),review['audit_sample'])
        self.assertEqual(len(review['audit_sample']),12)
        self.assertEqual({e['mapping'] for e in rows if e['decision'] in ADAPTED},{x[0] for x in CASES})
        for row in rows:
            self.assertEqual(row['revision'],'cd3697e07eb520056dcf142d0c7439bbb9ba32e9')
            self.assertEqual(row['revision'], matched[row['id']]['revision'])
            self.assertEqual(row['mapping'], matched[row['id']]['mapping'])
            self.assertFalse(matched[row['id']]['status'].startswith('PENDING'))
            self.assertRegex(row['blob'],r'^[0-9a-f]{40}$')
            self.assertEqual(row['license_path'],'LICENSE')
            self.assertEqual(row['license_blob'],'d645695673349e3947e8e5ae42332d0ac3164cd7')
            if row['decision'].startswith('HOLD'):
                self.assertIsNone(row['mapping'])
            if row['decision'] in ADAPTED:
                card, = arsenal.select([row['mapping']])
                for indicator in ('https://',' gws ', 'curl '):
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
