"""Synthetic cross-module regression for typed obligations and read-only AEE."""
import copy
import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path
from strategy import compile_contract, prompt
from discovery import completion, PROOF_KINDS
from ace import Convergence, contract_fields, question
from aee_observer import BatchObserver, observation_record
from ppe import digest
from continuity import Handoff

def owner():
    return dict(project='qualification-fixture',objective='Verify approved artifact',milestone='Typed evidence',
        revision='r8',requirements=[dict(id='A',instruction='Verify artifact',evidence='download hash',
        resource='repo',trigger='accept',proof_kind='artifact-download')],allowed=['read','test'],protected=['main'],budget=0)

def contract(o=None):
    return compile_contract(o or owner(),{},['repo'])

def pin(s):
    return hashlib.sha256(s.encode()).hexdigest()

class PromotionIntegration(unittest.TestCase):
    def test_typed_compiler_journal_and_handoff(self):
        c=contract()
        self.assertEqual(contract_fields(c)['rules'],['R-A'])
        self.assertEqual(prompt(c,'accept')['required_kinds'],{'R-A':'artifact-download'})
        q=question('R-A','artifact','fixture/r8','download','download hash',reason='required evidence')
        with tempfile.TemporaryDirectory() as d:
            a,b=Path(d)/'a.sqlite',Path(d)/'b.sqlite'
            with Convergence(a) as g:
                g.start(c,[q],budget=4)
                aid=g.begin(c,q['id'],'inspect',relevance_reviewed=True)['attempt_id']
                g.finish(c,aid,outcome='FAILED',receipt='fixture/failed',recoverable=True)
            scope={'project':'qualification-fixture','task_class':'test','version':'r8','phase':'accept'}
            with Handoff(a) as h:
                bundle=h.export(c,[scope],reviewed_private=True,source_ref='fixture/r8',seal=True)
            with Handoff(b) as h:
                restored=h.restore(c,bundle,expected_bundle_id=bundle['bundle_id'],reviewed_private=True,single_writer_confirmed=True)
            self.assertEqual(restored['remaining_units'],3)
    def test_all_supported_kinds(self):
        for kind in sorted(PROOF_KINDS):
            with self.subTest(kind=kind):
                o=owner();o['requirements'][0]['proof_kind']=kind
                c=contract(o)
                self.assertEqual(contract_fields(c)['rules'],['R-A'])
                self.assertEqual(prompt(c,'accept')['required_kinds'],{'R-A':kind})
    def test_legacy_contract_unchanged(self):
        o=owner();del o['requirements'][0]['proof_kind']
        c=contract(o)
        self.assertEqual(contract_fields(c)['rules'],['R-A'])
        self.assertNotIn('required_kinds',prompt(c,'accept'))
    def test_tampered_kind(self):
        c=contract()
        for value in (None,'build-compile'):
            x=copy.deepcopy(c)
            if value is None:del x['rules'][0]['proof_kind']
            else:x['rules'][0]['proof_kind']=value
            x['contract_id']=digest({k:v for k,v in x.items() if k!='contract_id'})
            with self.assertRaises(ValueError):contract_fields(x)
    def test_wrong_kind_not_accepted(self):
        c=contract();k=prompt(c,'accept')['required_kinds']
        obs={'R-A':dict(revision='r8',status='PASS',source='fixture',ref='fixture/compile',proof_kind='build-compile')}
        result=completion('r8',['R-A'],obs,['fixture'],[],required_kinds=k)
        self.assertEqual(result['status'],'BLOCKED')
        self.assertEqual(result['kind_mismatch'],['R-A'])
        obs['R-A']['proof_kind']='artifact-download'
        self.assertEqual(completion('r8',['R-A'],obs,['fixture'],[],required_kinds=k)['status'],'READY_FOR_REVIEW')
    def test_aee_observer_read_only(self):
        c=contract()
        q=question('R-A','artifact','fixture/r8','download','download hash',reason='required evidence')
        scope={'project':'qualification-fixture','task_class':'test','version':'r8','phase':'accept'}
        dep=pin('dependency')
        args=dict(scope=scope,problem='repeats',metric='actions',comparison={k:pin(k) for k in ('baseline','candidate','evaluation','conditions')},current_dependencies=[dep])
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'state.sqlite'
            with Convergence(db) as g:
                g.start(c,[q],budget=4)
                for i in range(3):
                    rec=observation_record(scope,problem='repeats',metric='actions',slot=f'slot-{i}',change=pin(f'change-{i}'),run=pin(f'run-{i}'),receipt=pin(f'receipt-{i}'),dependencies=[dep])
                    g.memory.put(rec)
                    g.memory.review(rec['id'],'REVIEWED_HINT',f'fixture/review-{i}',owner_confirmed=True)
            before=db.read_bytes()
            with BatchObserver(db) as ob:
                result=ob.preview(c,**args)
                self.assertEqual(result['status'],'READY_FOR_TRIAL')
                self.assertEqual(result['supported_distinct'],3)
                self.assertEqual(result['validation'],'NOT_RUN')
                self.assertFalse(result['executed'])
                with self.assertRaises(sqlite3.OperationalError):ob.db.execute('CREATE TABLE forbidden(x)')
            self.assertEqual(before,db.read_bytes())
            with BatchObserver(db) as ob:
                self.assertEqual(ob.preview(c,**{**args,'current_dependencies':[]})['status'],'HOLD_INSUFFICIENT')
    def test_aee_missing_database_not_created(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'missing.sqlite'
            with self.assertRaises(ValueError):BatchObserver(db)
            self.assertFalse(db.exists())

if __name__=='__main__':unittest.main()
