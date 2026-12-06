import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from review_delta import impact, pulse
from test_review_delta import diff, row, research

class HardeningTests(unittest.TestCase):
    def test_same_revision_changed_inventory(self):
        d=diff([dict(status='M',paths=['src/a'])]);d['head']=d['base']
        with self.assertRaisesRegex(ValueError,'SAME_REVISION_CHANGE'): impact(d)
    def test_same_revision_empty(self):
        d=diff([]);d['head']=d['base'];self.assertEqual(impact(d)['acceptance'],'NOT_RUN')
    def test_rename_same_path(self):
        with self.assertRaisesRegex(ValueError,'IDENTICAL_ENDPOINTS'): impact(diff([dict(status='R',paths=['src/a','src/a'])]))
    def test_copy_same_path(self):
        with self.assertRaisesRegex(ValueError,'IDENTICAL_ENDPOINTS'): impact(diff([dict(status='C',paths=['src/a','src/a'])]))
    def test_duplicate_change(self):
        x=dict(status='M',paths=['src/a'])
        with self.assertRaisesRegex(ValueError,'DUPLICATE_CHANGE'): impact(diff([x,x]))
    def test_copy_shared_source(self):
        x=impact(diff([dict(status='C',paths=['src/a','src/b']),dict(status='C',paths=['src/a','src/c'])]));self.assertEqual(len(x['entries']),4)
    def test_overlap_rules_union(self):
        d=diff([dict(status='M',paths=['src/ui/a'])]);d['rules'].append(dict(prefix='src',obligations=['R-build','R-extra']));self.assertEqual(impact(d)['affected'],['R-build','R-extra','R-render'])
    def test_blank_source_id(self):
        with self.assertRaisesRegex(ValueError,'TEXT'):pulse(research([],[row('   ')]))
    def test_metadata_change_identical_bytes(self):
        r=pulse(research([row('a',published='2026-10-10')],[row('a')]))['sources'][0];self.assertEqual(r['status'],'METADATA_REVIEW');self.assertEqual(r['publication_recency'],'IN_WINDOW')
    def test_metadata_lost(self):
        r=pulse(research([row('a')],[row('a',published=None)]))['sources'][0];self.assertEqual(r['status'],'METADATA_REVIEW');self.assertEqual(r['publication_recency'],'UNKNOWN')
    def test_content_change_precedence(self):
        r=pulse(research([row('a')],[row('a','b'*64,published=None)]))['sources'][0];self.assertEqual(r['status'],'CHANGED_REVIEW')
    def test_stale_precedence(self):
        r=pulse(research([row('a')],[row('a',published=None,observed='2026-12-01')]))['sources'][0];self.assertEqual(r['status'],'STALE_OBSERVATION')
    def test_fanout_bound(self):
        d=diff([dict(status='M',paths=[f'src/a{i}']) for i in range(101)]);d['rules']=[dict(prefix='src',obligations=[f'R-{i}' for i in range(1000)])]
        with self.assertRaisesRegex(ValueError,'MATCH_LIMIT'):impact(d)
    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'input.json';p.write_text(json.dumps(diff([])).replace('"inventory_complete": true','"inventory_complete": false,"inventory_complete": true'))
            r=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('review_delta.py')),'impact',str(p)],capture_output=True,text=True,timeout=10);self.assertEqual(r.returncode,2);self.assertIn('DUPLICATE_JSON_KEY',r.stderr)
if __name__=='__main__':unittest.main()
