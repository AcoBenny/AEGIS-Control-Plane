"""Provider-independent intake and reproducibility guardrails."""
import tempfile
import subprocess
import unittest
from pathlib import Path
from arsenal_batch import inventory, reconcile, audit_sample

class BatchIntake(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.git('init','-q')
        for path,body in {'skills/x/SKILL.md':'---\nname: Fixture\ndescription: Some workflow\n---\n# Main\n## Steps\nA step.\n',
          'skills/x/LICENSE.txt':'MIT License\nPermission is hereby granted\n','LICENSE':'Apache License\nVersion 2.0\n'}.items():
            f=self.root/path
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(body)
        self.git('add','.')
        self.git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
        self.pin=self.git('rev-parse','HEAD').strip()
        self.ledger={'records':[dict(id='x',path='skills/x',repo='test/demo',revision=self.pin,status='PENDING_FIXTURE',mapping=None),
                                dict(id='y',path='not/in/batch',repo='test/other',revision=self.pin,status='PENDING_FIXTURE',mapping=None)]}

    def git(self,*args):
        return subprocess.check_output(['git','-C',str(self.root),*args],text=True)

    def test_pinned_inventory_and_nearest_license(self):
        f=self.root/'skills/x/SKILL.md'
        f.write_text('worktree is not source')
        inv=inventory(self.ledger,'test/demo',self.pin,self.root,['aoa/fixture-workflow'])
        row,=inv['records']
        self.assertEqual(row['license_path'],'skills/x/LICENSE.txt')
        self.assertEqual(row['license'],'MIT')
        self.assertEqual(row['blob'],self.git('rev-parse',self.pin+':skills/x/SKILL.md').strip())
        self.assertEqual(row['line_count'],7)
        self.assertIn('aoa/fixture-workflow',row['overlap_hints'])

    def test_plan_fail_closed(self):
        inv=inventory(self.ledger,'test/demo',self.pin,self.root,[])
        src,=inv['records']
        ok=dict(id='x',blob=src['blob'],reviewed_lines='6-7',decision='ADOPT_DISTINCT_STEP',mapping='aoa/new',reason='distinct decision',group='fixture')
        for bad in ([],[ok,ok],[dict(ok,reviewed_lines='6-8')],[dict(ok,license='MIT')],
                    [dict(ok,blob='0'*40)],[dict(ok,mapping='extra')],[dict(ok,decision='HOLD_EXTERNAL_OR_HOST_RUNTIME')]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                reconcile(self.ledger,inv,bad,set(),{'aoa/new'})
        result,review=reconcile(self.ledger,inv,[ok],set(),{'aoa/new'})
        self.assertEqual(self.ledger['records'][0]['status'],'PENDING_FIXTURE')
        self.assertEqual(result['records'][1],self.ledger['records'][1])
        self.assertEqual(result['records'][0]['status'],'ADAPTED_GUIDED_OFFLINE')
        self.assertEqual(review['counts'],{'ADOPT_DISTINCT_STEP':1})
        self.assertEqual(audit_sample(review['records']),audit_sample(list(reversed(review['records']))))

    def test_unavailable_license_not_inherited_past_override(self):
        (self.root/'skills/x/LICENSE.txt').write_text('Unknown grant')
        self.git('add','.')
        self.git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','changed')
        pin=self.git('rev-parse','HEAD').strip()
        self.ledger['records'][0]['revision']=pin
        inv=inventory(self.ledger,'test/demo',pin,self.root,[])
        row,=inv['records']
        self.assertEqual(row['license'],'UNVERIFIED')
        self.assertEqual(row['license_path'],'skills/x/LICENSE.txt')
        p=dict(id='x',blob=row['blob'],reviewed_lines='6-7',decision='ADOPT_DISTINCT_STEP',mapping='aoa/new',reason='test',group='fixture')
        with self.assertRaises(ValueError):
            reconcile(self.ledger,inv,[p],set(),{'aoa/new'})

    def test_explicit_copyleft_is_not_adopted_from_verified_source(self):
        (self.root/'skills/x/LICENSE.txt').write_text('GNU General Public License, either version 2 of the License or later')
        self.git('add','.')
        self.git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','grant')
        pin=self.git('rev-parse','HEAD').strip()
        self.ledger['records'][0]['revision']=pin
        inv=inventory(self.ledger,'test/demo',pin,self.root,[])
        row,=inv['records']
        self.assertEqual(row['license'],'GPL-2.0-or-later')
        plan=dict(id='x',blob=row['blob'],reviewed_lines='6-7',decision='ADOPT_DISTINCT_STEP',mapping='aoa/new',reason='test',group='fixture')
        with self.assertRaises(ValueError):
            reconcile(self.ledger,inv,[plan],set(),{'aoa/new'})
        plan.update(decision='HOLD_LICENSE_OUTSIDE_APPROVED_SET',mapping=None)
        updated,_=reconcile(self.ledger,inv,[plan],set(),set())
        self.assertEqual(updated['records'][0]['status'],'HOLD_LICENSE_OUTSIDE_APPROVED_SET')
