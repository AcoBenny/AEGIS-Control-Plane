"""Compare RC1 and SDA candidate without model or host execution claims."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import unittest


def snapshot(root):
    script = r'''
import json
import sys
sys.path.append(sys.argv[1])
from strategy import prompt
from test_dynamic_integration import compile_case, dynamic, ALL
from test_unified_integration import Unified
u=Unified(); u.setUp()
ready=u.compile(u.route())
old=u.route(); old['dynamic']['intents'][0]['required_skill']=u.new
pinned=u.compile(old)
blocked=u.compile(u.route(dict(u.entry, review_ref=None)))
ordinary=compile_case(dynamic())
result={}
for name,c in [('ready',ready),('pinned',pinned),('blocked',blocked),('ordinary',ordinary)]:
    result[name]={'contract':c,'prompts':{p:prompt(c,p) for p in ('pre','execute','correct','accept')}}
print(json.dumps(result,sort_keys=True))
'''
    return json.loads(subprocess.check_output([sys.executable, '-c', script, str(Path(__file__).resolve().parent)],
                      cwd=root/'skills/aegis-entry/scripts', text=True))


class Ownership(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=snapshot(BASE); cls.b=snapshot(CANDIDATE)
        cls.ra=json.loads((BASE/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())
        cls.rb=json.loads((CANDIDATE/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())

    def test_contract_unchanged(self):
        for k in self.a:
            self.assertEqual(self.a[k]['contract'],self.b[k]['contract'])

    def test_acceptance_unchanged(self):
        for k in self.a:
            self.assertEqual(self.a[k]['prompts']['accept'],self.b[k]['prompts']['accept'])

    def test_guidance_only_in_unified_route(self):
        for k in ('ready','pinned','blocked','ordinary'):
            for phase in ('pre','execute','correct'):
                before=self.a[k]['prompts'][phase]; after=dict(self.b[k]['prompts'][phase])
                if 'unified_routing' in before:
                    self.assertEqual(after.pop('ownership_policy'),'references/SDA_OWNERSHIP.md')
                    self.assertTrue(after['directive'].startswith(before['directive']))
                    after['directive']=before['directive']
                self.assertEqual(before,after)

    def test_all_legacy_ids_and_profiles(self):
        self.assertEqual(self.ra['static_profiles'],self.rb['static_profiles'])
        self.assertEqual(len(self.rb['static_profiles']),28)
        a={e['id']:e for e in self.ra['entries']}; b={e['id']:e for e in self.rb['entries']}
        self.assertEqual(set(a),set(b)); self.assertEqual(len(b),33)
        for k in a:
            if k!='aegis-control-plane/aegis-entry':
                self.assertEqual(a[k],b[k])
                self.assertEqual((BASE/a[k]['path']).read_bytes(),(CANDIDATE/b[k]['path']).read_bytes())
        self.assertIsNone(b['aegis-control-plane/aegis-entry']['review_ref'])

    def test_six_owners_and_safeguards(self):
        p=(CANDIDATE/'skills/aegis-entry/references/SDA_OWNERSHIP.md').read_text()
        for name in ('agent-router','context-budget-optimizer','project-handoff','research-evidence-triangulation','task-contract-planner','qa-evidence-gate'):
            self.assertIn('avengers-asamble/'+name,p)
        for term in ('mandatory gate','exact user pin','independent reviewer','physical activation receipt','HOLD'):
            self.assertIn(term,p)
        self.assertFalse(self.rb['ownership_boundary']['auto_suppression'])
        self.assertEqual(self.rb['ownership_boundary']['performance'],'NOT_RUN')


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--baseline',required=True); p.add_argument('--candidate',required=True)
    a=p.parse_args(); BASE=Path(a.baseline).resolve(); CANDIDATE=Path(a.candidate).resolve()
    unittest.main(argv=[sys.argv[0]],verbosity=2)
