"""Datadog intake closure and ACP-only prompt integration."""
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
    ('aoa/signal-stage-receipt', 'accept', 'producer emits but collector handoff unverified', 'same probe'),
    ('aoa/effective-default-parity', 'pre', 'version changes default privacy sampling', 'previous effective behavior'),
    ('aoa/served-diagnostic-asset', 'execute', 'deployed build sourcemaps asset path', 'served'),
)
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
OWNER = {
    'project':'ACP', 'objective':'Verify local capability admission',
    'revision':'fixture-019', 'milestone':'Scoped diagnostic receipt',
    'allowed':['read local observations'], 'protected':['main','stable ACP'], 'budget':0,
    'requirements':[
        dict(id='E',trigger='execute',instruction='Verify diagnostic evidence',
             evidence='local stage receipt',resource='runtime'),
        dict(id='A',trigger='accept',instruction='Independent review for promotion',
             evidence='review receipt',resource='reviewer')]
}
SCOPE = dict(project='ACP',task_class='research',version='fixture-019',phase='execute')
def make_contract(**kwargs):
    return compile_contract(OWNER, {}, ['runtime'], **kwargs)
def q():
    return question('R-E','local-evidence','ACP/fixture-019','diagnostic visibility','local stage receipt',reason='required evidence')

class DatadogClosure(unittest.TestCase):
    def test_exact_provider_closure(self):
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        old = json.loads((AOA / 'DATADOG_REVIEW.json').read_text())['records']
        review = json.loads((AOA / 'DATADOG_CLOSURE_REVIEW.json').read_text())
        new = review['records']
        upstream = {e['id']: e for e in ledger['records'] if e['repo'] == 'datadog-labs/agent-skills'}
        self.assertEqual(len(upstream), 68)
        self.assertEqual(len(new), 48)
        self.assertEqual({e['id'] for e in new}, set(upstream)-{e['id'] for e in old})
        self.assertFalse(any(e['status'].startswith('PENDING') for e in upstream.values()))
        self.assertEqual(Counter(e['decision'] for e in new), review['counts'])
        for r in new:
            e = upstream[r['id']]
            self.assertEqual((e['revision'],e['mapping']), (r['revision'],r['mapping']))
            self.assertEqual(r['license'], 'MIT')
            self.assertEqual(r['license_blob'], '6c41b10200d76c830da293e10336c1f5ce6ae736')
            self.assertRegex(r['blob'],r'^[0-9a-f]{40}$')
            self.assertTrue(r['reason'] and r['reviewed_lines'])
            if r['decision'].startswith('HOLD'):
                self.assertIsNone(r['mapping'])
        self.assertEqual({e['mapping'] for e in new if e['decision'] in ADAPTED}, {x[0] for x in CASES})
        later = registered_batches(AOA, after='DATADOG_CLOSURE_REVIEW.json')
        self.assertEqual(ledger['counts'].get('PENDING_SOURCE_LICENSE_OVERLAP_REVIEW',0) + len(later),305)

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
