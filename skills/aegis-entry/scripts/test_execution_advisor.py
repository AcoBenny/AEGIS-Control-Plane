import copy
import unittest
from execution_advisor import assess, escalation, model_receipt, evolution_observation, pin

P=dict(owner_lock='owner1',contract_id='contract1',revision='rev1',phase='execute',status='READY_GUIDED',blocked_obligations=[])
B=pin(P)
def candidate(**kw):
    c=dict(id='qualified-A',effort='medium',location='local',capabilities=['code'],available=True,authorized=True,fresh=True,receipt='catalog1',cost=2,unit='credits',cost_kind='estimated',independent_identity=None);c.update(kw);return c

def obs(**kw):
    o=dict(schema=1,binding=copy.deepcopy(B),host='local',role='executor',complexity='complex',risk='low',dependencies_ready=True,capabilities=['code'],required_caps=['code'],model_pin=None,minimum_effort='low',write_scope=['module.py'],approved_write_scope=['module.py'],current=dict(id=None,effort=None,receipt=None),native_selection=True,remote_allowed=False,private_input=False,independent_required=False,implementer_identity='writer1',attempt_ref='attempt1',budget=dict(unit='credits',remaining=5,fresh=True,receipt='budget1'),candidates=[candidate()]);o.update(kw);return o

def event(**kw):
    e=dict(binding=copy.deepcopy(B),strategy='strategy1',attempt=1,evidence='receipt1',cause='capability',changed=True,idempotent=True,uncertain_effect=False,spent=2,unit='credits',continuation=True,native_switch=True,handoff_authorized=False,worker_role='coordinator');e.update(kw);return e

def prior(**kw):
    p=dict(binding=copy.deepcopy(B),attempts={},spent=1,unit='credits',seen=[]);p.update(kw);return p

def actual(**kw):
    a=dict(binding=copy.deepcopy(B),attempt_ref='attempt1',id='qualified-A',effort='medium',receipt='actual1',observed=True,independent_identity=None);a.update(kw);return a

class Routing(unittest.TestCase):
    def d(self,o,p=P):return assess(p,o)['decision']
    def test_select(self):self.assertEqual(self.d(obs()),'ROUTE_PROPOSAL')
    def test_direct(self):self.assertEqual(self.d(obs(role='direct',complexity='simple',write_scope=[])),'DIRECT')
    def test_unknown_web(self):self.assertEqual(self.d(obs(host='web',native_selection=False)),'DIRECT')
    def test_guided_explicit_floor_rejects_insufficient_observed_effort(self):
        for host in ('web','unknown','local','api','hybrid'):
            for minimum,effort in (('medium','low'),('high','low'),('high','medium'),('xhigh','high')):
                with self.subTest(host=host,minimum=minimum,effort=effort):
                    o=obs(host=host,native_selection=False,minimum_effort=minimum,current=dict(id='qualified-A',effort=effort,receipt='observed-1'))
                    self.assertEqual(self.d(o),'HOLD_AFFECTED')
    def test_guided_explicit_floor_needs_observation(self):
        for cur in (dict(id=None,effort=None,receipt=None),dict(id='qualified-A',effort='high',receipt=None)):
            with self.subTest(current=cur):
                self.assertEqual(self.d(obs(host='web',native_selection=False,minimum_effort='high',current=cur)),'HOLD_AFFECTED')
    def test_guided_confirmed_floor_pass(self):
        for effort in ('high','xhigh'):
            with self.subTest(effort=effort):
                r=assess(P,obs(host='web',native_selection=False,minimum_effort='high',current=dict(id='qualified-A',effort=effort,receipt='observed-1')))
                self.assertEqual(r['decision'],'DIRECT');self.assertEqual(r['dispatch'],'NOT_RUN');self.assertEqual(r['acceptance'],'NOT_VERIFIED')
    def test_guided_implicit_floor_and_risk(self):
        self.assertEqual(self.d(obs(host='web',native_selection=False,current=dict(id='qualified-A',effort='low',receipt='observed-1'))),'HOLD_AFFECTED')
        self.assertEqual(self.d(obs(host='web',native_selection=False,risk='high')),'HOLD_AFFECTED')
        self.assertEqual(self.d(obs(host='web',native_selection=False,role='direct',complexity='simple',write_scope=[])),'DIRECT')
    def test_web_native_flag_cannot_bypass_floor(self):
        self.assertEqual(self.d(obs(host='web',native_selection=True,minimum_effort='high',current=dict(id='qualified-A',effort='low',receipt='observed-1'),candidates=[candidate(effort='high')])),'HOLD_AFFECTED')
    def test_unknown_pin(self):self.assertEqual(self.d(obs(host='web',model_pin='qualified-A')),'HOLD_AFFECTED')
    def test_unavailable(self):self.assertEqual(self.d(obs(candidates=[candidate(available=False)])),'HOLD_AFFECTED')
    def test_unauthorized(self):self.assertEqual(self.d(obs(candidates=[candidate(authorized=False)])),'HOLD_AFFECTED')
    def test_stale(self):self.assertEqual(self.d(obs(candidates=[candidate(fresh=False)])),'HOLD_AFFECTED')
    def test_unknown_budget(self):self.assertEqual(self.d(obs(budget=dict(unit='credits',remaining=None,fresh=False,receipt=None))),'HOLD_AFFECTED')
    def test_wrong_unit(self):self.assertEqual(self.d(obs(candidates=[candidate(unit='USD')])),'HOLD_AFFECTED')
    def test_excess_cost(self):self.assertEqual(self.d(obs(candidates=[candidate(cost=6)])),'HOLD_AFFECTED')
    def test_unknown_cost(self):self.assertEqual(self.d(obs(candidates=[candidate(cost_kind='unknown',cost=None)])),'HOLD_AFFECTED')
    def test_remote(self):self.assertEqual(self.d(obs(candidates=[candidate(location='remote')])),'HOLD_AFFECTED')
    def test_private(self):self.assertEqual(self.d(obs(remote_allowed=True,private_input=True,candidates=[candidate(location='remote')])),'HOLD_AFFECTED')
    def test_model_pin(self):self.assertEqual(self.d(obs(model_pin='other')),'HOLD_AFFECTED')
    def test_effort_floor(self):self.assertEqual(self.d(obs(risk='high')),'HOLD_AFFECTED')
    def test_high_eligible(self):self.assertEqual(self.d(obs(risk='high',candidates=[candidate(effort='high')])),'ROUTE_PROPOSAL')
    def test_missing_caps(self):self.assertEqual(self.d(obs(required_caps=['native'])),'HOLD_AFFECTED')
    def test_reviewer(self):self.assertEqual(self.d(obs(independent_required=True,role='verifier',write_scope=[],candidates=[candidate(independent_identity='writer1')])),'HOLD_AFFECTED')
    def test_distinct_reviewer(self):self.assertEqual(self.d(obs(independent_required=True,role='verifier',write_scope=[],candidates=[candidate(independent_identity='reviewer1')])),'ROUTE_PROPOSAL')
    def test_planner_no_write(self):self.assertEqual(self.d(obs(role='architect')),'HOLD_AFFECTED')
    def test_executor_scope(self):self.assertEqual(self.d(obs(write_scope=[])),'HOLD_AFFECTED')
    def test_scope_expansion(self):self.assertEqual(self.d(obs(write_scope=['other.py'])),'HOLD_AFFECTED')
    def test_malformed_prompt(self):self.assertEqual(self.d(obs(),None),'HOLD_AFFECTED')
    def test_dependency(self):self.assertEqual(self.d(obs(dependencies_ready=False)),'HOLD_AFFECTED')
    def test_bad_input(self):self.assertEqual(self.d({'schema':1}),'HOLD_AFFECTED')
    def test_duplicate(self):self.assertEqual(self.d(obs(candidates=[candidate(),candidate()])),'HOLD_AFFECTED')
    def test_drift(self):self.assertEqual(self.d(obs(binding={**B,'revision':'other'})),'RECONCILE')
    def test_hold(self):self.assertEqual(self.d(obs(),{**P,'status':'PARTIAL_HOLD'}),'HOLD_AFFECTED')
    def test_blocked_gate(self):self.assertEqual(self.d(obs(),{**P,'blocked_obligations':['proof']}),'HOLD_AFFECTED')
    def test_min_cost(self):self.assertEqual(assess(P,obs(candidates=[candidate(cost=4),candidate(id='B',cost=1)]))['selected']['id'],'B')
    def test_no_mutation(self):
        o=obs();before=copy.deepcopy(o);p=copy.deepcopy(P);r=assess(p,o);self.assertEqual(o,before);self.assertEqual(p,P);self.assertEqual(r['dispatch'],'NOT_RUN');self.assertEqual(r['acceptance'],'NOT_VERIFIED')

class Correction(unittest.TestCase):
    def d(self,e,p=None):return escalation(P,e,p or prior())['decision']
    def test_escalate(self):self.assertEqual(self.d(event()),'ESCALATE_PROPOSAL')
    def test_no_continuity(self):self.assertEqual(self.d(event(continuation=False)),'HOLD_AFFECTED')
    def test_handoff(self):self.assertEqual(self.d(event(native_switch=False,handoff_authorized=True)),'ESCALATE_PROPOSAL')
    def test_no_handoff(self):self.assertEqual(self.d(event(native_switch=False)),'HOLD_AFFECTED')
    def test_uncertain(self):self.assertEqual(self.d(event(uncertain_effect=True)),'RECONCILE')
    def test_retry(self):self.assertEqual(self.d(event(cause='transient')),'RETRY_PROPOSAL')
    def test_nonidempotent(self):self.assertEqual(self.d(event(cause='transient',idempotent=False)),'RECONCILE')
    def test_repair(self):self.assertEqual(self.d(event(cause='implementation')),'REPAIR_PROPOSAL')
    def test_replan(self):self.assertEqual(self.d(event(cause='premise')),'REPLAN_PROPOSAL')
    def test_authority(self):self.assertEqual(self.d(event(cause='authority')),'HOLD_AFFECTED')
    def test_budget(self):self.assertEqual(self.d(event(cause='budget')),'HOLD_AFFECTED')
    def test_spent(self):self.assertEqual(self.d(event(spent=0)),'RECONCILE')
    def test_unit(self):self.assertEqual(self.d(event(unit='USD')),'RECONCILE')
    def test_no_change(self):self.assertEqual(self.d(event(changed=False)),'HOLD_AFFECTED')
    def test_no_nested_worker(self):self.assertEqual(self.d(event(worker_role='executor')),'HOLD_AFFECTED')
    def test_attempt_cap(self):self.assertEqual(self.d(event(attempt=2),prior(attempts={'strategy1':1})),'HOLD_AFFECTED')
    def test_switch_reset(self):self.assertEqual(self.d(event(attempt=1),prior(attempts={'strategy1':1})),'RECONCILE')
    def test_duplicate(self):self.assertEqual(self.d(event(),prior(seen=['receipt1'])),'RECONCILE')
    def test_drift(self):self.assertEqual(self.d(event(binding={**B,'revision':'rev2'})),'RECONCILE')
    def test_receipt(self):self.assertEqual(model_receipt(assess(P,obs()),actual())['decision'],'RESULT_OBSERVED')
    def test_receipt_model(self):self.assertEqual(model_receipt(assess(P,obs()),actual(id='B'))['decision'],'HOLD_AFFECTED')
    def test_receipt_old(self):self.assertEqual(model_receipt(assess(P,obs()),actual(attempt_ref='old'))['decision'],'HOLD_AFFECTED')
    def test_receipt_catalog(self):self.assertEqual(model_receipt(assess(P,obs()),actual(receipt='catalog1'))['decision'],'HOLD_AFFECTED')
    def test_receipt_selfreport(self):self.assertEqual(model_receipt(assess(P,obs()),actual(observed=False))['decision'],'HOLD_AFFECTED')

class Evolution(unittest.TestCase):
    def m(self,**kw):
        d=dict(task_class='code',outcome='complete',time_ms=12,cost=2,cost_unit='credits',cost_receipt='cost1',quality_receipt='qa1',transfer_ms=1,reviewed=True,redacted=True);d.update(kw);return d
    def test_draft_only(self):
        r=evolution_observation(assess(P,obs()),actual(),self.m());self.assertEqual(r['decision'],'DRAFT_UNTRUSTED');self.assertEqual(r['acceptance'],'NOT_VERIFIED')
    def test_not_reviewed(self):self.assertEqual(evolution_observation(assess(P,obs()),actual(),self.m(reviewed=False))['decision'],'HOLD_AFFECTED')
    def test_not_redacted(self):self.assertEqual(evolution_observation(assess(P,obs()),actual(),self.m(redacted=False))['decision'],'HOLD_AFFECTED')
    def test_cost_no_receipt(self):self.assertEqual(evolution_observation(assess(P,obs()),actual(),self.m(cost_receipt=None))['decision'],'HOLD_AFFECTED')
    def test_no_actual(self):self.assertEqual(evolution_observation(assess(P,obs()),actual(id='wrong'),self.m())['decision'],'HOLD_AFFECTED')
if __name__=='__main__':unittest.main()
