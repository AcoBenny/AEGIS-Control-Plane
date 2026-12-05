"""Fresh rc.10 tests for byte aliases and advisory packet revalidation."""
import hashlib
import unittest

from strategy import review_followup, specialist_packet
from test_lean_coordination import case, observed, request


class EvidenceBoundFeedback(unittest.TestCase):
    def setUp(self):
        self.c = case()
        self.a = hashlib.sha256(b'first observation').hexdigest()
        self.b = hashlib.sha256(b'genuinely different observation').hexdigest()
        self.p = dict(contract_id=self.c['contract_id'], obligation='R-R', observed_ref='OBS-A',
            gap='One missing pin', impact='Determines comparability', result='Exact check',
            suggestion='specialist')
        self.r = dict(gap_id='pin', evidence_sha256={'OBS-A':self.a,'SRC-1':self.b}, material=True,
            dependencies_ready=True, required=True, independent=True, route='specialist')

    def review(self, expected, *, p=None, r=None, history=None, recheck=False, assignment=None, obs=None):
        opts = dict(history=history,assignment=request() if assignment is None else assignment,
                    observations=observed() if obs is None else obs)
        if recheck:
            opts['recheck']=True
        got=review_followup(self.c,self.p if p is None else p,self.r if r is None else r,**opts)
        self.assertEqual(got['decision'],expected)
        self.assertFalse(got['dispatched'])
        self.assertFalse(got['grants_authority'])
        return got

    def test_exact_bytes_dedup_despite_renamed_ref_and_gap(self):
        first=self.review('PROPOSAL_ONLY')
        alias=self.p | {'observed_ref':'OBS-ALIAS','gap':'Rename only'}
        rev=self.r | {'gap_id':'renamed','evidence_sha256':{'OBS-ALIAS':self.a,'SRC-1':self.b}}
        got=self.review('NO_NEW_EVIDENCE',p=alias,r=rev,history=first['history'])
        self.assertEqual(got['history'],first['history'])
        self.review('PROPOSAL_ONLY',p=alias,r=rev | {'evidence_sha256':{'OBS-ALIAS':self.b,'SRC-1':self.b}},history=first['history'])

    def test_legacy_and_unverified_identity_never_emit_packet(self):
        result=specialist_packet(self.c,request(),observed())
        self.assertEqual(result['decision'],'REVIEW_REQUIRED')
        self.assertNotIn('packet',result)
        self.review('HOLD_REQUIRED',r=self.r | {'evidence_sha256':{}})
        self.review('HOLD_AFFECTED',r=self.r | {'evidence_sha256':{'OBS-A':self.a}})
        with self.assertRaises(ValueError):
            review_followup(self.c,self.p | {'sha256':self.a},self.r)
        with self.assertRaises(ValueError):
            review_followup(self.c,self.p,self.r | {'evidence_sha256':{'OBS-A':'not-a-digest'}})

    def test_recheck_matches_exact_draft_without_a_new_round(self):
        first=self.review('PROPOSAL_ONLY')
        self.assertFalse(first['rechecked'])
        self.assertEqual(first['packet']['ref_sha256'],{'SRC-1':self.b})
        got=self.review('PROPOSAL_ONLY',history=first['history'],recheck=True)
        self.assertEqual(got['history'],first['history'])
        self.assertEqual(got['packet'],first['packet'])
        self.assertTrue(got['rechecked'])
        self.review('RECHECK_SNAPSHOT',recheck=True)
        self.review('RECHECK_SNAPSHOT',history=first['history'],recheck=True,assignment=request(result='new result'))
        self.review('RECHECK_SNAPSHOT',history=first['history'],recheck=True,r=self.r | {'evidence_sha256':{'OBS-A':self.a,'SRC-1':self.a}})
        self.review('RECHECK_SNAPSHOT',history=first['history'],recheck=True,obs=observed(implementer='changed-author'))

    def test_recheck_revalidates_current_scope_and_dependency(self):
        packet=self.review('PROPOSAL_ONLY')
        h=packet['history']
        for opts in (observed(owner_authorized=False),observed(authorized_inputs={'worker-2':[]}),
                     observed(available=[]),observed(implementer='worker-2')):
            self.assertNotIn('packet',self.review('HOLD_AFFECTED',recheck=True,history=h,obs=opts))
        self.review('WAIT_DEPENDENCY',recheck=True,history=h,r=self.r | {'dependencies_ready':False})
        self.c=case({'selected_resources':['review-refresh']})
        self.review('RECHECK_SNAPSHOT',recheck=True,history=h)
        self.review('RECHECK_SNAPSHOT',p=self.p | {'contract_id':self.c['contract_id']},recheck=True,history=h)

    def test_old_history_cannot_silently_reset_budget(self):
        old={'owner_lock':self.c['owner_lock'],'admitted':[['R-R','pin','OBS-A']]}
        self.review('RECHECK_HISTORY',history=old)
