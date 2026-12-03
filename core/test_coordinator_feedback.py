"""Fresh model-free cases for coordinator routing; not independent agent trials."""
import copy
import unittest

import strategy
from test_lean_coordination import case, observed, request


class CoordinatorFeedback(unittest.TestCase):
    def setUp(self):
        self.contract = case()
        self.proposal = dict(contract_id=self.contract['contract_id'], obligation='R-R',
            observed_ref='OBS-1', gap='Harness version omitted', impact='Determines comparability',
            result='Exact harness version and provenance', suggestion='specialist')
        self.review = dict(gap_id='harness-version', evidence_sha256={'OBS-1':'1'*64,'SRC-1':'4'*64}, material=True,
            dependencies_ready=True, required=True, independent=False, route='direct')

    def check(self, expected, *, proposal=None, review=None, history=None, **kw):
        fn = getattr(strategy, 'review_followup', None)
        self.assertIsNotNone(fn, 'coordinator feedback entry point not implemented')
        got = fn(self.contract, self.proposal if proposal is None else proposal,
                 self.review if review is None else review, history=history, **kw)
        self.assertEqual(expected, got['decision'])
        self.assertFalse(got['dispatched'])
        self.assertFalse(got['grants_authority'])
        self.assertFalse(got['independent_review_complete'])
        return got

    def test_prefers_coordinator_route_over_specialist_suggestion(self):
        first = self.check('CHECK_DIRECT')
        self.assertEqual(len(first['history']['admitted']), 1)
        self.check('CHECK_WITH_SKILL', review=self.review | {'route':'skill'})
        self.assertEqual(self.check('NO_FOLLOWUP', proposal={})['history']['admitted'], [])

    def test_waits_without_consuming_round_then_rechecks(self):
        held = self.check('WAIT_DEPENDENCY', review=self.review | {'dependencies_ready':False})
        self.assertEqual(held['history']['admitted'], [])
        self.check('CHECK_DIRECT', history=held['history'])

    def test_requires_observation_materiality_and_scope(self):
        self.check('HOLD_REQUIRED', review=self.review | {'evidence_sha256':{}})
        self.check('DISMISS_OPTIONAL', review=self.review | {'material':False,'required':False})
        self.check('HOLD_REQUIRED', review=self.review | {'route':'none'})
        self.check('HOLD_AFFECTED', proposal=self.proposal | {'obligation':'R-OTHER'})
        self.check('RECHECK_SNAPSHOT', proposal=self.proposal | {'contract_id':'0'*64})

    def test_deduplicates_renaming_and_caps_second_generation(self):
        first = self.check('CHECK_DIRECT')
        replay = self.check('NO_NEW_EVIDENCE', history=first['history'],
                            proposal=self.proposal | {'gap':'different words'},
                            review=self.review | {'gap_id':'renamed-gap'})
        self.assertEqual(replay['history'], first['history'])
        second = self.check('CHECK_DIRECT', history=first['history'],
                            proposal=self.proposal | {'observed_ref':'OBS-2'},
                            review=self.review | {'evidence_sha256':{'OBS-2':'2'*64}})
        self.check('HOLD_REQUIRED', history=second['history'],
                   proposal=self.proposal | {'observed_ref':'OBS-3'},
                   review=self.review | {'evidence_sha256':{'OBS-3':'3'*64}})

    def test_independent_gate_and_permission_recheck(self):
        rev = self.review | {'route':'specialist','independent':True}
        self.check('HOLD_REQUIRED', review=rev | {'route':'direct'})
        self.check('HOLD_REQUIRED', review=rev, assignment=request(role='specialist'), observations=observed())
        self.check('HOLD_AFFECTED', review=rev, assignment=request(), observations=observed(owner_authorized=False))
        self.check('HOLD_AFFECTED', review=rev, assignment=request(refs=['OTHER']), observations=observed())
        good = self.check('PROPOSAL_ONLY', review=rev, assignment=request(), observations=observed())
        self.assertEqual(good['packet']['contract_id'], self.contract['contract_id'])
        self.assertFalse(good['packet']['independent_review_complete'])
        self.check('HOLD_AFFECTED', review=rev, assignment=request(obligations=['R-P']), observations=observed())

    def test_stale_snapshot_and_invalid_inputs_do_not_turn_into_work(self):
        self.contract = case({'revision':'stale'})
        self.check('HOLD_AFFECTED', proposal=self.proposal | {'contract_id':self.contract['contract_id']})
        fn = getattr(strategy, 'review_followup', None)
        self.contract = case()
        for bad in (self.proposal | {'dispatch_now':True}, self.proposal | {'observed_ref':'https://example.test/a'}):
            with self.assertRaises(ValueError):
                fn(self.contract, bad, self.review)
        with self.assertRaises(ValueError):
            fn(self.contract, self.proposal, self.review | {'material':'yes'})
        forged = copy.deepcopy(self.contract)
        forged['rules'].pop()
        with self.assertRaises(ValueError):
            fn(forged, self.proposal, self.review)
