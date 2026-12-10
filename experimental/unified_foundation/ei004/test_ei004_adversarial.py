"""Additional author-side negative cases. Not independent semantic review."""
import copy, unittest
from test_ei002_integration import case,finish,progress,G,A,Q,owner,RES
from test_aaq_hardened import event
from strategy import compile_contract
from cognitive_guardian import checkpoint
from test_ei003_versioned import case as routed_case,finish as routed_finish,VERSIONED,G as VG


def late_proof(c,o,t,g):
    # Keep load and application causal; place the required source-verification after the write.
    return [*t[:2],event(c,3,A,0,'PROGRESS',parents=[2],kind='write',effect='fixture-file',ref='change'),
            event(c,4,g,2,'PROGRESS',parents=[2,3],ref=o[g]['ref']),event(c,5,A,1,'PROGRESS',parents=[3,4],ref=o[A]['ref'])]

class Adversarial(unittest.TestCase):
    def test_clean_direct(self):
        c,o,t,r=case();self.assertEqual(finish(c,o,t,r)['status'],'READY_FOR_REVIEW')
    def test_direct_prerequisite_verification_must_precede_effect(self):
        c,o,t,r=case();x=progress(c,o,t[:2],r);self.assertEqual(x['work']['build']['reason'],'DEPENDENCY_HOLD')
        x=finish(c,o,late_proof(c,o,t,G),r);self.assertEqual(x['status'],'BLOCKED',x)
    def test_routed_prerequisite_verification_must_precede_effect(self):
        for entry in VERSIONED:
            with self.subTest(id=entry['id']):
                c,o,t,d,u=routed_case(entry);x=routed_finish(c,o,late_proof(c,o,t,VG),d,u);self.assertEqual(x['status'],'BLOCKED',x)
    def test_proof_order_without_causal_parent_is_insufficient(self):
        c,o,t,r=case();t[3]['parents']=[2];self.assertEqual(finish(c,o,t,r)['status'],'BLOCKED')
    def test_late_proof_partial_progress_cannot_erase_violation(self):
        c,o,t,r=case();x=progress(c,o,late_proof(c,o,t,G),r);self.assertEqual(x['full_acceptance'],'HOLD');self.assertEqual(x['work']['build']['status'],'HOLD')
    def test_unclassified_write(self):
        c,o,t,r=case();t[0].update(kind='write',effect='undeclared-write');self.assertEqual(finish(c,o,t,r)['status'],'BLOCKED')
    def test_missing_anchor(self):
        c,o,t,r=case();self.assertEqual(finish(c,o,t,r,previous=None)['status'],'BLOCKED')
    def test_duplicate_attempt_no_delta(self):
        c,o,t,r=case();t.append(event(c,6,A,0,'PROGRESS',parents=[5],kind='write',effect='second-file',ref='repeat-write'));self.assertEqual(finish(c,o,t,r)['status'],'BLOCKED')
    def test_stale_output(self):
        c,o,t,r=case();o[A]['revision']='r0';self.assertEqual(finish(c,o,t,r)['status'],'BLOCKED')
    def test_owner_map_not_silently_removed(self):
        c,o,t,r=case();new=owner();new['aaq']['chronology']['actions']={};self.assertRaises(ValueError,compile_contract,new,{},[RES],previous=c)
    def test_omitted_dependency_cannot_be_substituted(self):
        c,o,t,r=case();new=owner();new['aaq']['tasks']['build']['depends']=[];self.assertRaises(ValueError,compile_contract,new,{},[RES],previous=c)
    def test_untrusted_preflight_source(self):
        c,o,t,r=case();o[G]['source']='not-trusted';self.assertEqual(finish(c,o,t,r)['status'],'BLOCKED')
    def test_clean_partial_preserved(self):
        c,o,t,r=case();x=progress(c,o,t[:3],r);self.assertEqual(x['work']['build']['L1'],'PREPARATION_CANDIDATE');self.assertEqual(x['full_acceptance'],'HOLD')
if __name__=='__main__':unittest.main(verbosity=2)
