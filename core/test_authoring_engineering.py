"""AEGIS-016 source-reviewed overlay intake; no upstream runtime or semantic performance claim."""
import json, tempfile, unittest
from pathlib import Path
from collections import Counter
from unittest.mock import patch
import arsenal
from arsenal import select, load_overlays
from strategy import prompt
from ace import Convergence
from control import prepare
from test_akg_ace import make_contract, q, SCOPE
ROOT=arsenal.ROOT.parent/'aoa'
REVIEW=json.loads((ROOT/'AUTHORING_ENGINEERING_REVIEW.json').read_text(encoding='utf-8'))
ADAPTED={'ADOPT_DISTINCT_STEP','MERGE_DISTINCT_STEP'}
NEW={r['mapping'] for r in REVIEW['records'] if r['decision'] in ADAPTED}
class AuthoringEngineering(unittest.TestCase):
    def test_exact_intake(self):
        rows=REVIEW['records']; self.assertEqual(len(rows),57)
        self.assertEqual(len({r['id'] for r in rows}),57)
        self.assertEqual(Counter(r['provider'] for r in rows),{'anthropics/skills':18,'openai/skills':39})
        self.assertEqual(Counter(r['decision'] for r in rows),REVIEW['counts'])
        self.assertEqual(len(NEW),26)
        provider_rows=json.loads((ROOT/'PORTABLE_SYSTEMS_REVIEW.json').read_text(encoding='utf-8'))['records']
        provider_ids={r['mapping'] for r in provider_rows if r['decision'] in ADAPTED}
        datadog_ids={r['mapping'] for r in [row for name in ('DATADOG_REVIEW.json','DATADOG_CLOSURE_REVIEW.json') for row in json.loads((ROOT/name).read_text(encoding='utf-8'))['records']] if r['decision'] in ADAPTED}
        azure_ids={r['mapping'] for r in json.loads((ROOT/'AZURE_REVIEW.json').read_text(encoding='utf-8'))['records'] if r['decision'] in ADAPTED}
        self.assertEqual(len(load_overlays()),61+len(provider_ids)+len(datadog_ids)+len(azure_ids));self.assertTrue(NEW.isdisjoint(provider_ids|datadog_ids|azure_ids))
        self.assertTrue(NEW<=set(load_overlays()))
    def test_source_pins(self):
        pins={'anthropics/skills':'2c5958ecac7cee2b583967a2c4981d0f4a75c579','openai/skills':'49f948faa9258a0c61caceaf225e179651397431'}
        for r in REVIEW['records']:
            with self.subTest(id=r['id']):
                self.assertEqual(r['revision'],pins[r['provider']]);self.assertRegex(r['blob'],r'^[a-f0-9]{40}$');self.assertTrue(r['reason'] and r['reviewed_lines'])
                if r['decision'] in ADAPTED:
                    self.assertIn(r['license'],('Apache-2.0','MIT'));self.assertRegex(r['license_blob'],r'^[a-f0-9]{40}$');self.assertIn(r['mapping'],NEW)
                if r['decision']=='HOLD_LICENSE_UNVERIFIED': self.assertIsNone(r['license_blob']);self.assertIsNone(r['mapping'])
    def test_all_new_exact_ids(self):
        for id in sorted(NEW):
            with self.subTest(id=id):
                c=select([id])[0];self.assertEqual(c['id'],id);self.assertEqual(c['mode'],'ADVISORY_ONLY');self.assertFalse(c['independent_review']);self.assertTrue(c['offline_arsenal']);self.assertTrue(c['method'] and c['output'] and c['existing_owners'])
    def test_all_new_phase_contracts(self):
        base=make_contract()
        for id in sorted(NEW):
            with self.subTest(id=id):
                c=make_contract(arsenal_requests=[id]);self.assertEqual(c['locked'],base['locked']);self.assertEqual(c['rules'],base['rules']);self.assertEqual(c['owner_lock'],base['owner_lock'])
                card=select([id])[0]
                for phase in ('pre','execute','correct','accept'):
                    p=prompt(c,phase);m=p['arsenal'] if phase in ('pre','execute') else p['phase_methods']
                    self.assertEqual([x['id'] for x in m],[id] if phase in card['phases'] else []);self.assertEqual(p['arsenal_ids'],[id]);self.assertEqual(p['budget'],0)
                self.assertEqual(prompt(c,'accept')['acceptance_checklist'],prompt(base,'accept')['acceptance_checklist'])
    def test_ace_akg_integration(self):
        with tempfile.TemporaryDirectory() as d:
            with Convergence(Path(d)/'state.sqlite') as g:
                base=make_contract();g.start(base,[q()],budget=3)
                for id in sorted(NEW):
                    with self.subTest(id=id):
                        c=make_contract(previous=base,arsenal_requests=[id]);r=prepare(g,c,'execute',SCOPE)
                        self.assertEqual(r['compiled_prompt'],prompt(c,'execute'));self.assertEqual(r['graph_index']['methods'],[id]);self.assertFalse(r['graph_index']['availability_observed']);self.assertEqual(r['research_control']['remaining_units'],3)
    def test_held_or_retained_not_installed(self):
        for row in REVIEW['records']:
            with self.subTest(id=row['id']):
                self.assertNotIn(row['id'],load_overlays())
                if row['decision'].startswith('HOLD'):
                    self.assertNotIn(row['id'],NEW)
    def test_merged_sources_share_single_method(self):
        for id in ('aoa/theme-fidelity','aoa/subject-led-design','aoa/document-evidence','aoa/rendered-state-locator','aoa/audio-output-manifest'):
            self.assertEqual(sum(r['mapping']==id and r['decision'] in ADAPTED for r in REVIEW['records']),2)
            self.assertEqual(len(select([id,id])),1)
    def test_no_upstream_runtime_content(self):
        for id in NEW:
            c=select([id])[0];body=c['method']+' '+c['output']
            for pattern in ('```','https://','~/.claude','danger-full-access','OPENAI_API_KEY','curl ','npm install','pip install'):
                self.assertNotIn(pattern,body)
    def test_shortlist_intents(self):
        # Overlay corpus is exact; base library is separately preserved in the plugin.
        with patch.object(arsenal,'FAMILIES',()):
            for id,query in [('aoa/trigger-contrast','should trigger should not near miss query'),('aoa/desktop-launch-proof','WinUI packaged unpackaged top level window'),('aoa/sprite-atlas-integrity','sprite atlas transparent unused cells'),('aoa/spreadsheet-formula-qa','xlsx formula cache recalculation'),('aoa/audio-output-manifest','STT diarization segment validation'),('aoa/cli-contract','CLI doctor stable JSON discovery resolve'),('aoa/ownership-topology','bus factor cochange sensitive ownership'),('aoa/tracked-edit-integrity','docx tracked changes redline'),('aoa/decision-pre-read','agenda decision owner timebox'),('aoa/qa-claim-matrix','QA user claims control state matrix')]:
                with self.subTest(id=id): self.assertIn(id,[c['id'] for c in arsenal.shortlist(query,limit=4)])
    def test_licenses_present(self):
        self.assertIn('Apache License',(ROOT/'APACHE-2.0.txt').read_text());s=(ROOT/'AUTHORING_LICENSES.txt').read_text()
        for term in ('Copyright 2026 Anthropic, PBC.','Copyright (c) Microsoft Corporation.','Copyright 2025 Notion Labs, Inc.','THE SOFTWARE IS PROVIDED'):
            self.assertIn(term,s)
    def test_shared_breadth(self):
        ids=sorted(NEW); self.assertEqual(len(select(ids[:4]+[ids[0]])),4)
        with self.assertRaises(ValueError):select(ids[:7],limit=6)
if __name__=='__main__':unittest.main(verbosity=2)
