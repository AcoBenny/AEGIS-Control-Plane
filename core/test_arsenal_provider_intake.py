"""AEGIS-017 advisory-only intake and existing compiler integration."""
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import arsenal
from ace import Convergence
from control import prepare
from strategy import prompt
from test_akg_ace import SCOPE, make_contract, q

AOA = arsenal.ROOT.parent / 'aoa'
REVIEW = AOA / 'PORTABLE_SYSTEMS_REVIEW.json'
ADAPTED = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
SUITES = {'expo/skills': 23, 'redis/agent-skills': 14,
          'neondatabase/agent-skills': 7, 'apollographql/skills': 15}


class ProviderIntake(unittest.TestCase):
    def setUp(self):
        self.review = json.loads(REVIEW.read_text(encoding='utf-8'))
        self.new = {r['mapping'] for r in self.review['records'] if r['decision'] in ADAPTED}

    def test_pins_dispositions_and_catalog_totals(self):
        rows = self.review['records']
        self.assertEqual(len({r['id'] for r in rows}), 59)
        self.assertEqual(Counter(r['provider'] for r in rows), SUITES)
        self.assertEqual(Counter(r['decision'] for r in rows), self.review['counts'])
        ledger = json.loads((arsenal.BASE / 'evidence/aegis-010/aoa-disposition.json').read_text())
        self.assertEqual(len(ledger['records']), 598)
        datadog_rows = [r for fn in ('DATADOG_REVIEW.json', 'DATADOG_CLOSURE_REVIEW.json')
                        for r in json.loads((AOA / fn).read_text(encoding='utf-8'))['records']]
        azure_rows = json.loads((AOA / 'AZURE_REVIEW.json').read_text(encoding='utf-8'))['records']
        self.assertEqual(ledger['counts']['PENDING_SOURCE_LICENSE_OVERLAP_REVIEW'], 373 - len(datadog_rows) - len(azure_rows))
        index = {x['id']: x for x in ledger['records']}
        overlays = arsenal.load_overlays()
        for row in rows:
            with self.subTest(id=row['id']):
                self.assertEqual(index[row['id']]['mapping'], row['mapping'])
                self.assertFalse(index[row['id']]['status'].startswith('PENDING_'))
                self.assertEqual(index[row['id']]['revision'], row['revision'])
                self.assertRegex(row['blob'], r'^[0-9a-f]{40}$')
                self.assertRegex(row['license_blob'], r'^[0-9a-f]{40}$')
                self.assertTrue(row['reviewed_lines'] and row['reason'])
                self.assertNotIn(row['id'], overlays)
                if row['decision'].startswith('HOLD'):
                    self.assertIsNone(row['mapping'])

    def test_no_authority_or_new_runtime(self):
        self.assertEqual(len(self.new), 12)
        known = {x['id'] for f in arsenal.FAMILIES for x in arsenal.load_family(f)['cards']}
        baseline = make_contract()
        with tempfile.TemporaryDirectory() as d:
            with Convergence(Path(d) / 'state.sqlite') as g:
                g.start(baseline, [q()], budget=3)
                for ident in sorted(self.new):
                    with self.subTest(id=ident):
                        card, = arsenal.select([ident, ident])
                        self.assertTrue(set(card['existing_owners']) <= known)
                        self.assertEqual(card['mode'], 'ADVISORY_ONLY')
                        self.assertFalse(card['independent_review'])
                        self.assertTrue(card['offline_arsenal'])
                        for token in ('https://', 'curl ', 'pip install', 'npm install', chr(96)*3):
                            self.assertNotIn(token, card['method'])
                        selected = make_contract(previous=baseline, arsenal_requests=[ident])
                        for key in ('rules', 'locked', 'owner_lock'):
                            self.assertEqual(selected[key], baseline[key])
                        for phase in ('pre', 'execute', 'correct', 'accept'):
                            p = prompt(selected, phase)
                            key = 'arsenal' if phase in ('pre', 'execute') else 'phase_methods'
                            self.assertEqual([x['id'] for x in p[key]], [ident] if phase in card['phases'] else [])
                            self.assertEqual(p['budget'], 0)
                        receipt = prepare(g, selected, 'execute', SCOPE)
                        self.assertEqual(receipt['graph_index']['methods'], [ident])
                        self.assertFalse(receipt['graph_index']['availability_observed'])
                        self.assertEqual(receipt['research_control']['remaining_units'], 3)
                        self.assertEqual(prompt(selected, 'accept')['acceptance_checklist'],
                                         prompt(baseline, 'accept')['acceptance_checklist'])

    def test_scoped_shortlist(self):
        with patch.object(arsenal, 'FAMILIES', ()):
            for ident, search in (
                ('aoa/native-host-handoff', 'native host embedded feature reopen release'),
                ('aoa/update-eligibility-matrix', 'OTA runtime compatibility channel branch'),
                ('aoa/shard-atomicity', 'cross shard invariant hot partition'),
                ('aoa/turn-trace-receipt', 'turn trace retrieved used context'),
                ('aoa/subscription-session-fence', 'subscription renewal session fence'),
                ('aoa/federation-composition-gate', 'federation composed schema entity ownership'),
            ):
                with self.subTest(id=ident):
                    self.assertIn(ident, [x['id'] for x in arsenal.shortlist(search)])
