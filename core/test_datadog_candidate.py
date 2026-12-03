"""Paired deterministic integration receipts and scoped Datadog intake."""
import json
import unittest
from collections import Counter
from pathlib import Path

import arsenal
from strategy import compile_contract, prompt

ROOT = arsenal.BASE
FIXTURE = ROOT / 'evidence/aegis-018/paired-fixtures.json'
AOA = arsenal.ROOT.parent / 'aoa'
REVIEW = AOA / 'DATADOG_REVIEW.json'
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
PIN = '8e1306ada01e08bfd16ce342ff83e9334d455a15'


def run_pair(case):
    owner = dict(
        project=case['name'], objective=case['input'], milestone='Read-only evidence',
        revision='same-input-fixture-v1', budget=0, allowed=['read local fixture'],
        protected=['main', 'stable plugin', 'approval rules'],
        requirements=[
            dict(id='locked', trigger='pre', instruction='No real external effects',
                 evidence='fixture observations', resource='fixture'),
            dict(id='review', trigger='accept', instruction='Independent review remains required',
                 evidence='independent receipt', resource='reviewer'),
        ])
    stable = compile_contract(owner, {}, ['fixture'], arsenal_requests=[case['owner']])
    trial = compile_contract(owner, {}, ['fixture'], previous=stable,
                             arsenal_requests=[case['owner'], case['method']])
    baseline, candidate = [prompt(c, case['phase']) for c in (stable, trial)]
    method_key = 'arsenal' if case['phase'] in ('pre', 'execute') else 'phase_methods'
    def add_ons(phase):
        return [v for v in phase.get(method_key, []) if isinstance(v, dict) and v.get('offline_arsenal')]
    base_add, trial_add = add_ons(baseline), add_ons(candidate)
    fields = ('phase','status','objective','milestone','allowed','protected','budget','rules',
              'unresolved','missing_resources','blocked_obligations','directive','owner_lock',
              'revision','assurance','acceptance_checklist','arsenal_policy')
    return {
        'case': case['name'], 'baseline_ids': [v['id'] for v in base_add],
        'candidate_ids': [v['id'] for v in trial_add],
        'common_fields_identical': all(baseline.get(k)==candidate.get(k) for k in fields),
        'all_acceptance_checks_identical': (
            prompt(stable,'accept')['acceptance_checklist']==prompt(trial,'accept')['acceptance_checklist']),
        'review_remains_blocked': candidate['missing_resources']==['reviewer'],
        'output_tokens_present': all(any(token.lower() in (v['method']+' '+v['output']).lower() for v in trial_add)
                                     for token in case['expected']),
        'candidate_added_text_words': sum(len((v['method']+' '+v['output']).split()) for v in trial_add),
    }


class DatadogCandidate(unittest.TestCase):
    def cases(self):
        return json.loads(FIXTURE.read_text())['cases']

    def test_paired_compiler(self):
        for case in self.cases():
            with self.subTest(case=case['name']):
                pair = run_pair(case)
                self.assertEqual(pair['baseline_ids'], [])
                self.assertEqual(pair['candidate_ids'], [case['method']])
                for key in ('common_fields_identical', 'all_acceptance_checks_identical',
                            'review_remains_blocked','output_tokens_present'):
                    self.assertTrue(pair[key])
                self.assertLessEqual(pair['candidate_added_text_words'], 105)

    def test_unrelated_task_no_automatic_activation(self):
        c = dict(self.cases()[0], name='unrelated typography task',
                 input='Review font rendering', method='reasoning/construct-validity', expected=[])
        self.assertEqual(run_pair(c)['candidate_ids'], [])

    def test_source_dispositions_and_no_execution(self):
        review = json.loads(REVIEW.read_text())
        ledger = json.loads((ROOT / 'evidence/aegis-010/aoa-disposition.json').read_text())
        upstream = {r['id']: r for r in ledger['records'] if r['repo']=='datadog-labs/agent-skills'}
        self.assertEqual(len(upstream), 68)
        rows = review['records']
        self.assertEqual(Counter(r['decision'] for r in rows), review['counts'])
        self.assertEqual(len({r['id'] for r in rows}), len(rows))
        self.assertEqual(len(rows), 20)
        closure = json.loads((AOA / 'DATADOG_CLOSURE_REVIEW.json').read_text())['records']
        self.assertEqual(sum(r['status'].startswith('PENDING') for r in upstream.values()) + len(closure), 48)
        adapted = {r['mapping'] for r in rows if r['decision'] in ADAPTED}
        self.assertEqual(adapted, {c['method'] for c in self.cases()})
        for row in rows:
            self.assertEqual(row['revision'], PIN)
            self.assertEqual(row['license'], 'MIT')
            self.assertRegex(row['blob'], r'^[0-9a-f]{40}$')
            self.assertRegex(row['license_blob'], r'^[0-9a-f]{40}$')
            self.assertTrue(row['reason'] and row['reviewed_lines'])
            self.assertEqual(upstream[row['id']]['mapping'], row['mapping'])
            if row['decision'].startswith('HOLD'):
                self.assertIsNone(row['mapping'])
        for ident in adapted:
            card, = arsenal.select([ident])
            self.assertEqual(card['mode'], 'ADVISORY_ONLY')
            self.assertTrue(card['offline_arsenal'])
            self.assertFalse(card['independent_review'])
            for marker in ('https://', 'curl ', 'pip install', 'npm install', 'pup '):
                self.assertNotIn(marker, card['method'])
