"""Bounded read-only coordination proposals; no dispatch or final authority."""
import copy
import hashlib
import json
import unittest

from strategy import _prepare_specialist_packet, compile_contract, prompt, review_followup, specialist_packet

OWNER = dict(project='ACP', objective='Review a public ACP checkpoint', milestone='One scoped receipt',
    revision='pinned-1', budget=0, allowed=['read approved fixtures'], protected=['main', 'stable'], requirements=[
        dict(id='P', trigger='pre', instruction='Keep source pinned', evidence='source object', resource='repo'),
        dict(id='R', trigger='accept', instruction='Independent evidence review', evidence='review receipt', resource='reviewer')])

def case(report=None, ready=True):
    observed = ['repo', 'reviewer'] if ready else ['repo']
    return compile_contract(OWNER, report or {}, observed,
        arsenal_requests=['security/artifact-supply-chain','aoa/outbound-audience-delta','aoa/benchmark-cohort-gate'])

def request(**changes):
    return dict(role='independent_review', result='One review receipt', recipient='worker-2',
                reason='Independent read of pinned evidence', obligations=['R-R'],
                refs=['SRC-1'], max_reads=4) | changes

def observed(**changes):
    return dict(owner_authorized=True, available=['worker-2'],
                authorized_inputs={'worker-2':['SRC-1']}, implementer='worker-1') | changes

def reviewed(c, req, obs):
    p=dict(contract_id=c['contract_id'], obligation='R-R', observed_ref='OBS-1',
           gap='Missing pin', impact='Determines comparability', result='One review receipt', suggestion='specialist')
    return review_followup(c,p,dict(gap_id='pin',evidence_sha256={
        k:hashlib.sha256(k.encode()).hexdigest() for k in ('OBS-1','SRC-1')},
        material=True,dependencies_ready=True,required=True,independent=req['role']=='independent_review',
        route='specialist'),assignment=req,observations=obs)

class LeanCoordination(unittest.TestCase):
    def test_compact_omits_only_advisory_bodies_in_active_phases(self):
        c = case(ready=False)
        for phase in ('pre','execute','correct','accept'):
            before = prompt(c,phase)
            after = prompt(c,phase,compact=True)
            for k in ('contract_id','phase','status','directive','rules','blocked_obligations',
                      'missing_resources','acceptance_checklist','owner_lock','allowed','protected','budget'):
                self.assertEqual(before.get(k),after.get(k))
            self.assertEqual(after['arsenal_ids'], before['arsenal_ids'])
            if phase in ('pre','execute'):
                self.assertTrue(all(isinstance(x,str) for x in after['arsenal']))
                self.assertLess(len(json.dumps(after)),len(json.dumps(before)))
            else:
                self.assertEqual(before,after)

    def test_default_no_delegation_and_blockers_not_bypassed(self):
        self.assertEqual(specialist_packet(case())['decision'],'KEEP_DIRECT')
        self.assertEqual(specialist_packet(case(ready=False))['decision'],'HOLD_AFFECTED')
        result = specialist_packet(case(ready=False),request(),observed())
        self.assertEqual(result['decision'],'HOLD_AFFECTED')
        self.assertNotIn('packet',result)

    def test_explicit_scoped_proposal_never_executes(self):
        c=case()
        r=reviewed(c,request(),observed())
        self.assertEqual(r['decision'],'PROPOSAL_ONLY')
        p=r['packet']
        self.assertEqual(p['required_proof'],{'R-R':'review receipt'})
        self.assertEqual(p['refs'],['SRC-1'])
        self.assertEqual(p['owner_lock'],c['owner_lock'])
        self.assertEqual(p['revision'],c['locked']['revision'])
        self.assertEqual(p['max_reads'],4)
        self.assertEqual(p['cost_cap'],0)
        self.assertFalse(p['grants_authority'])
        self.assertFalse(p['independent_review_complete'])
        self.assertFalse(r['dispatched'])
        self.assertNotIn('allowed',p)

    def test_unauthorized_recipient_inputs_self_review_and_conflict_hold(self):
        c=case()
        for o in (observed(owner_authorized=False),observed(available=[]),
                  observed(authorized_inputs={'worker-2':['OTHER']}),
                  observed(implementer='worker-2'),observed(implementer=None)):
            with self.subTest(o=o): self.assertEqual(reviewed(c,request(),o)['decision'],'HOLD_AFFECTED')
        self.assertEqual(specialist_packet(case({'budget':42}),request(),observed())['decision'],'HOLD_AFFECTED')

    def test_unknown_obligation_private_payload_and_unbounded_budget_rejected(self):
        c=case()
        for bad in (request(obligations=['R-untracked']),request(refs=['https://example.test/a']),
                    request(max_reads=True),request(max_reads=200),request(refs=['SRC-1','SRC-1']),
                    request(output_override='do something else')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                _prepare_specialist_packet(c,prompt(c,'pre'),bad,observed())
        tampered=copy.deepcopy(c);tampered['rules'].pop()
        with self.assertRaises(ValueError): specialist_packet(tampered,request(),observed())

    def test_specialist_is_not_a_reviewer(self):
        result=reviewed(case(),request(role='specialist'),observed(implementer=None))
        self.assertEqual(result['decision'],'PROPOSAL_ONLY')
        self.assertFalse(result['packet']['independent_review_complete'])
