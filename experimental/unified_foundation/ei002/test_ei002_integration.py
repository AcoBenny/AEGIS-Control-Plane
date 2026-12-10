"""Run on exact unpacked AU candidate, not on the isolated helper alone."""
import copy
import unittest
from strategy import compile_contract, prompt, aaq_contract
from cognitive_guardian import checkpoint
from unified_runtime import guarded_complete, aaq_progress
from test_aaq_hardened import observations, event

G='R-governance'; A='R-build'; Q='R-review'; RES='fixture/governance'
PIN=dict(id=RES,physical_id=RES,revision='a'*64,attempt='attempt-1')
TRUST=['executor','reviewer']; AUTHOR='author'


def owner(ei=True):
    reqs=[dict(id=g[2:],trigger='pre' if g==G else 'accept',instruction='verify '+g,
               evidence='exact '+g,resource=RES if g==G else '',
               proof_kind='independent-semantic-review' if g==Q else 'source-verification') for g in (G,A,Q)]
    specs={g:dict(kind=r['proof_kind'],property='exact '+g,host='local-fixture',isolation='not-required',independent=g==Q) for g,r in zip((G,A,Q),reqs)}
    strategies={g:[dict(hypothesis='check '+stage,target=g,expected_evidence=stage,approach='inspect exact trace') for stage in stages]
                for g,stages in [(G,['load','apply','verify']),(A,['write','verify']),(Q,['review'])]}
    aaq=dict(policy='AAQ-HARDENED-1-EI1' if ei else 'AAQ-HARDENED-1',approval_ref='fixture-owner',impact_ref='fixture-impact',
             changes=[dict(ref='fixture-diff',impacts=['routing'],paths=['skills/aegis-entry/scripts/unified_runtime.py'])],
             implementers=[AUTHOR],gates=specs,common=[],tasks={'build':dict(effect='local-draft',depends=[G],dependency_ref='fixture-dependency',known=True,completion_gate=A)},strategies=strategies)
    if ei: aaq['chronology']=dict(actions={A:[G]},skills={G:copy.deepcopy(PIN)})
    return dict(project='fixture',objective='isolated draft',milestone='EI fixture',revision='r1',requirements=reqs,allowed=['read','test'],protected=['main'],budget=0,aaq=aaq)


def case():
    c=compile_contract(owner(),{},[RES]);o=observations(c)
    t=[event(c,1,G,0,'PROGRESS',kind='action',ref='load'),
       event(c,2,G,1,'PROGRESS',parents=[1],kind='action',ref='apply'),
       event(c,3,G,2,'PROGRESS',parents=[2],ref=o[G]['ref']),
       event(c,4,A,0,'PROGRESS',parents=[2,3],kind='write',effect='fixture-file',ref='change'),
       event(c,5,A,1,'PROGRESS',parents=[4],ref=o[A]['ref'])]
    r={G:[dict(PIN,gate=G,task_revision='r1',stage=s,ref=x) for s,x in [('LOADED','load'),('APPLIED','apply')]]}
    return c,o,t,r


def finish(c,o,t,r,**kw):
    kw.setdefault('previous',checkpoint(c,[]))
    return guarded_complete(c,o,TRUST,events=t,authorized=True,implementer=AUTHOR,direct_receipts=r,**kw)


def progress(c,o,t,r):
    return aaq_progress(c,o,TRUST,events=t,authorized=True,implementer=AUTHOR,direct_receipts=r,previous=checkpoint(c,[]))


class EIIntegration(unittest.TestCase):
    def test_owner_lock_and_prompt(self):
        c,*_=case();self.assertEqual(prompt(c,'pre')['aaq']['chronology'],owner()['aaq']['chronology']);self.assertEqual(aaq_contract(c)['risk'],'CRITICAL_OR_UNKNOWN')
        self.assertEqual(compile_contract(owner(False),{},[RES],previous=c)['status'],'OWNER_CHANGE_REQUIRED')
    def test_missing_map_is_not_legacy(self):
        o=owner();o['aaq'].pop('chronology');self.assertRaises(ValueError,compile_contract,o,{},[RES])
    def test_guarded_complete_clean(self):
        c,o,t,r=case();x=finish(c,o,t,r);self.assertEqual(x['status'],'READY_FOR_REVIEW');self.assertEqual(x['formal_certification'],'NOT_GRANTED');self.assertTrue(x['execution_integrity']['complete'])
    def test_guarded_complete_retrospective(self):
        c,o,t,r=case();t=[event(c,1,A,0,'PROGRESS',kind='write',effect='fixture-file',ref='change'),event(c,2,G,0,'PROGRESS',kind='action',ref='load'),event(c,3,G,1,'PROGRESS',parents=[2],kind='action',ref='apply'),event(c,4,G,2,'PROGRESS',parents=[3],ref=o[G]['ref']),event(c,5,A,1,'PROGRESS',parents=[1],ref=o[A]['ref'])]
        x=finish(c,o,t,r);self.assertEqual(x['status'],'BLOCKED');self.assertIn('PRE_ACTION_APPLICATION_MISSING:'+A+':'+G,x['execution_integrity']['gaps'])
    def test_missing_direct_receipts(self):
        c,o,t,r=case();self.assertEqual(finish(c,o,t,None)['status'],'BLOCKED')
    def test_prior_anchor_preserved(self):
        c,o,t,r=case();a=checkpoint(c,t[:3]);t[0]['ref']='replaced';self.assertEqual(finish(c,o,t,r,previous=a)['status'],'BLOCKED')
    def test_preflight_pending_scoped(self):
        c,o,t,r=case();x=progress(c,o,[],None);self.assertEqual(x['full_acceptance'],'HOLD');self.assertIn(G,x['unresolved']);self.assertEqual(x['work']['build']['reason'],'DEPENDENCY_HOLD')
    def test_preflight_ready_but_not_completed(self):
        c,o,t,r=case();x=progress(c,o,t[:3],r);self.assertNotIn(G,x['unresolved']);self.assertIn(A,x['unresolved']);self.assertEqual(x['full_acceptance'],'HOLD');self.assertEqual(x['work']['build']['L2'],'HOLD')
    def test_no_self_review_or_promotion(self):
        c,o,t,r=case();o[Q]['source']=AUTHOR;x=finish(c,o,t,r);self.assertEqual(x['status'],'BLOCKED')
    def test_legacy_unchanged(self):
        c=compile_contract(owner(False),{},[RES]);o=observations(c);x=guarded_complete(c,o,TRUST,events=[],authorized=True,implementer=AUTHOR,previous=checkpoint(c,[]));self.assertEqual(x['status'],'READY_FOR_REVIEW');self.assertNotIn('execution_integrity',x)
if __name__=='__main__':unittest.main(verbosity=2)
