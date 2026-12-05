import unittest
from model import Task,Receipt

class TestGovernance(unittest.TestCase):
    def setUp(self): self.t=Task()
    def call(self,op='patch',**kw):
        return self.t.authorize(op,**({'head':'h1','path':'src/app.py','intent':'i1'}|kw))
    def start(self,op='build',**kw):
        return self.t.begin(op,**({'head':'h1','intent':'i1','cost':3}|kw))
    def proof(self,g,producer='runner',**kw):
        return self.t.record(Receipt(g,self.t.fingerprint(),producer,**kw))
    def test_allowed_patch(self): self.assertEqual(self.call(),'ALLOW')
    def test_protected(self): self.assertEqual(self.call(path='src/keys.json'),'DENY_PROTECTED')
    def test_scope(self): self.assertEqual(self.call(path='docs/a'),'DENY_SCOPE')
    def test_traversal(self): self.assertEqual(self.call(path='src/../secrets'),'DENY_PATH')
    def test_windows_path(self): self.assertEqual(self.call(path='src\\keys.json'),'DENY_PATH')
    def test_absolute(self): self.assertEqual(self.call(path='/src/app.py'),'DENY_PATH')
    def test_stale(self): self.assertEqual(self.call(head='h0'),'DENY_STALE_HEAD')
    def test_main(self): self.assertEqual(self.call(branch='main'),'DENY_BRANCH')
    def test_unknown_op(self): self.assertEqual(self.call('merge'),'DENY_UNKNOWN_OP')
    def test_monitor(self): self.t.mode='guided'; self.assertEqual(self.call(),'MONITOR_ONLY')
    def test_negative_cost(self): self.assertEqual(self.call(cost=-1),'DENY_COST')
    def test_over_budget(self): self.assertEqual(self.start(cost=11),'DENY_BUDGET')
    def test_pending_budget(self):
        self.assertEqual(self.start(cost=7),'ALLOW'); self.assertEqual(self.start(intent='i2',cost=4),'DENY_BUDGET')
    def test_unknown_outcome(self):
        self.start(); self.assertEqual(self.t.settle('i1','UNKNOWN',0),'RECONCILE'); self.assertEqual(self.start(),'RECONCILE')
    def test_success_reuse(self):
        self.start(); self.t.settle('i1','PASS',3); self.assertEqual(self.start(),'REUSE')
    def test_retry_unchanged(self):
        self.start(); self.t.settle('i1','FAIL',3); self.assertEqual(self.start(),'DENY_RETRY')
    def test_retry_changed_limit(self):
        self.start(); self.t.settle('i1','FAIL',3); self.assertEqual(self.start(changed=True),'ALLOW'); self.t.settle('i1','FAIL',3); self.assertEqual(self.start(changed=True),'PIVOT')
    def test_missing_receipt(self): self.assertEqual(self.call('accept'),'DENY_EVIDENCE')
    def test_unobserved_receipt(self): self.assertFalse(self.proof('TDD',observed=False))
    def test_failed_receipt(self): self.assertFalse(self.proof('TDD',passed=False))
    def test_self_review(self):
        self.proof('TDD'); self.proof('QA','worker'); self.assertEqual(self.call('accept'),'DENY_EVIDENCE')
    def test_accept(self):
        self.proof('TDD'); self.proof('QA'); self.assertEqual(self.call('accept'),'ALLOW')
    def test_stale_proof_head(self):
        self.proof('TDD');self.proof('QA');self.t.head='h2';self.assertEqual(self.call('accept',head='h2'),'DENY_EVIDENCE')
    def test_stale_proof_policy(self):
        self.proof('TDD');self.proof('QA');self.t.policy='p2';self.assertEqual(self.call('accept'),'DENY_EVIDENCE')
    def test_stale_proof_contract(self):
        self.proof('TDD');self.proof('QA');self.t.contract='c2';self.assertEqual(self.call('accept'),'DENY_EVIDENCE')
    def test_pending_accept(self):
        self.proof('TDD');self.proof('QA');self.start();self.assertEqual(self.call('accept',intent='i2'),'DENY_PENDING')
    def test_cost_overrun_observed(self):
        self.start();self.assertEqual(self.t.settle('i1','PASS',5),'BUDGET_BREACH');self.assertEqual(self.t.spent,5)
    def test_missing_identity(self): self.assertEqual(self.call(intent=None),'DENY_IDENTITY')

    def test_completed_intent_not_reused_after_revision_change(self):
        self.start();self.t.settle('i1','PASS',3);self.t.head='h2'
        self.assertNotEqual(self.start(head='h2'),'REUSE')
    def test_budget_breach_freezes_mutation(self):
        self.start();self.t.settle('i1','PASS',5)
        self.assertEqual(self.start(intent='i2',cost=1),'DENY_BUDGET_HOLD')
    def test_windows_case_alias_protected(self):
        self.assertEqual(self.call(path='src/KEYS.JSON'),'DENY_PROTECTED')
    def test_windows_trailing_dot_alias(self):
        self.assertEqual(self.call(path='src/keys.json.'),'DENY_PATH')
    def test_revision_change_with_unknown_operation(self):
        self.start();self.t.settle('i1','UNKNOWN',0);self.t.head='h2'
        self.assertEqual(self.start(head='h2',intent='i2'),'RECONCILE')

    def test_windows_reserved_device(self): self.assertEqual(self.call(path='src/CON.txt'),'DENY_PATH')
    def test_unknown_then_reconciled(self):
        self.start();self.t.settle('i1','UNKNOWN',0);self.assertEqual(self.t.settle('i1','PASS',3),'PASS');self.assertEqual(self.start(),'REUSE')
    def test_late_receipt_bound_to_original_revision(self):
        self.start();self.t.head='h2';self.t.settle('i1','PASS',3);self.assertNotEqual(self.start(head='h2'),'REUSE')

if __name__=='__main__': unittest.main()
