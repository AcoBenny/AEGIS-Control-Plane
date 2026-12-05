"""Frozen ranking comparisons and concrete evidence-output requirements."""
import json
from pathlib import Path
import unittest

import arsenal
from strategy import prompt
from test_edge_intake import make_contract

EVIDENCE = arsenal.BASE / 'evidence/aegis-025'


class EvidenceMaturity(unittest.TestCase):
    def test_scoped_shortlist(self):
        queries = json.loads((EVIDENCE / 'shortlist-fixtures.json').read_text())['queries']
        queries += json.loads((EVIDENCE / 'romanian-variants.json').read_text())
        for q in queries:
            with self.subTest(case=q.get('id',q['text'])):
                got = arsenal.shortlist(q['text'], limit=8)
                self.assertTrue(all(x['status']=='REVIEW_CANDIDATE_ONLY' for x in got))
                ids = [x['id'] for x in got]
                if 'expect' in q:
                    self.assertIn(q['expect'], ids[:q['top']])
                if 'reject' in q:
                    self.assertNotIn(q['reject'], ids[:q['limit']])

    def test_source_dispositions_are_distinct(self):
        card, = arsenal.select(['security/artifact-supply-chain'])
        for requirement in ('absent source', 'unverified grant', 'outside the approved', 'compatible grant', 'do not execute'):
            self.assertIn(requirement, card['method'].lower())
        self.assertIn('hold', card['output'].lower())
        self.assertFalse(card['independent_review'])

    def test_source_anchor_with_same_approval(self):
        base = make_contract()
        trial = make_contract(previous=base, arsenal_requests=['aoa/outbound-audience-delta'])
        for k in ('owner_lock','locked','rules','missing'):
            self.assertEqual(base[k],trial[k])
        a = prompt(trial,'accept')
        self.assertEqual(a['acceptance_checklist'],prompt(base,'accept')['acceptance_checklist'])
        card,=a['phase_methods']
        for requirement in ('exact audience, text and attachments', 'source revision', 'line range', 'unknown'):
            self.assertIn(requirement,card['method'].lower())
        self.assertIn('no send',card['output'].lower())

    def test_cohort_pins_do_not_claim_missing_measurement(self):
        card,=arsenal.select(['aoa/benchmark-cohort-gate'])
        for requirement in ('candidate and comparator', 'commit or package digest', 'unverified', 'not comparable'):
            self.assertIn(requirement,card['method'].lower())
