"""Final source census and ACP-only compiler checks."""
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
    ('aoa/executable-example-provenance','accept','documentation snippet test region provenance','same source'),
    ('aoa/native-binding-regeneration','execute','generated native ffi bindings header','abi'),
    ('aoa/constraint-headroom-diff','pre','dependency currently locked resolvable latest','declared bounds'),
    ('aoa/retrieval-budget-receipt','correct','retrieval budget per source chunk cutoff','absence'),
    ('aoa/benchmark-cohort-gate','pre','benchmark cohort dataset split benchmark exact','harness'),
)
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
OWNER = {
    'project':'ACP', 'objective':'Verify local capability admission',
    'revision':'fixture-023', 'milestone':'Scoped diagnostic receipt',
    'allowed':['read local observations'], 'protected':['main','stable ACP'], 'budget':0,
    'requirements':[
        dict(id='E',trigger='execute',instruction='Verify diagnostic evidence',
             evidence='local stage receipt',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review for promotion',
             evidence='review receipt',resource='reviewer')]
}
SCOPE = dict(project='ACP',task_class='research',version='fixture-023',phase='execute')
def make_contract(**kwargs):
    return compile_contract(OWNER, {}, ['runtime'], **kwargs)
def q():
    return question('R-E','local-evidence','ACP/fixture-023','diagnostic visibility','local stage receipt',reason='required evidence')

class FinalIntake(unittest.TestCase):
    def test_provider_closure_and_holds(self):
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        review = json.loads((AOA / 'CATALOG_CLOSURE_REVIEW.json').read_text())
        rows = review['records']
        self.assertEqual(len({e['id'] for e in ledger['records']}),598)
        self.assertFalse(any(e['status'].startswith('PENDING') for e in ledger['records']))
        self.assertEqual(len({e['id'] for e in rows}),124)
        self.assertEqual(Counter(e['decision'] for e in rows),review['counts'])
        self.assertEqual(Counter(e['provider'] for e in rows),review['provider_counts'])
        self.assertEqual(audit_sample([r for r in rows if r['reviewed_lines']]),review['audit_sample'])
        matched = {e['id']:e for e in ledger['records']}
        self.assertEqual({e['mapping'] for e in rows if e['decision'] in ADAPTED},{x[0] for x in CASES})
        for row in rows:
            self.assertEqual(row['revision'], matched[row['id']]['revision'])
            self.assertEqual(row['mapping'], matched[row['id']]['mapping'])
            if row['decision'].startswith('HOLD'):
                self.assertIsNone(row['mapping'])
            if row['decision']=='HOLD_SOURCE_UNAVAILABLE':
                self.assertIsNone(row['blob'])
                self.assertIsNone(row['reviewed_lines'])
            else:
                self.assertRegex(row['blob'],r'^[0-9a-f]{40}$')
            if row['decision'] in ADAPTED:
                self.assertIn(row['license'],('Apache-2.0','MIT','BSD-3-Clause'))
                card, = arsenal.select([row['mapping']])
                for indicator in ('https://',' download --','curl '):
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
