import copy
import unittest
from routing_integrity import assess_chronology, check_receipts

G='cap:preflight'; A='R-implementation'
PIN=dict(id='fixture/governance',physical_id='fixture/governance',revision='a'*64,task_revision='r1',attempt='attempt-1')
PLAN={G:dict(PIN,proof_kind='source-inspection',independent=False)}
REQUIRED={G:dict(required_skill=PIN['id'],proof_kind='source-inspection',independent=False)}
ACT=[dict(PIN,gate=G,stage='LOADED',ref='load'),dict(PIN,gate=G,stage='APPLIED',ref='apply')]
OUT=[dict(PIN,gate=G,ref='proof',proof_kind='source-inspection')]
MAP={A:[G]}

def row(seq,obligation,kind,ref,parents=(),outcome='PROGRESS'):
    return dict(seq=seq,obligation=obligation,kind=kind,ref=ref,parents=list(parents),outcome=outcome)

CLEAN=[row(1,G,'action','load'),row(2,G,'action','apply',[1]),row(3,A,'write','change',[2]),row(4,G,'verify','proof',[2])]
LATE=[row(1,A,'write','change'),row(2,G,'action','load'),row(3,G,'action','apply',[2]),row(4,G,'verify','proof',[3])]

def assess(trace=CLEAN,act=ACT,preflight=MAP,plan=PLAN,out=OUT,required=REQUIRED):
    return assess_chronology(plan,act,out,trace,preflight,required=required)

class Chronology(unittest.TestCase):
    def test_baseline_accepts_receipt_shape_without_chronology(self):
        self.assertEqual(check_receipts(PLAN,ACT,OUT,required=REQUIRED),[])
    def test_clean(self): self.assertEqual(assess(),[])
    def test_late(self): self.assertTrue(assess(LATE))
    def test_no_trace(self): self.assertTrue(assess([]))
    def test_missing_action(self): self.assertTrue(assess(CLEAN[:2]+[row(3,G,'verify','proof',[2])]))
    def test_missing_read(self): self.assertTrue(assess([row(1,G,'action','apply'),row(2,A,'write','change',[1]),row(3,G,'verify','proof',[1])]))
    def test_apply_not_causal(self):
        t=copy.deepcopy(CLEAN);t[1]['parents']=[];self.assertTrue(assess(t))
    def test_action_not_causal(self):
        t=copy.deepcopy(CLEAN);t[2]['parents']=[];self.assertTrue(assess(t))
    def test_wrong_gate(self):
        t=copy.deepcopy(CLEAN);t[1]['obligation']='cap:other';self.assertTrue(assess(t))
    def test_wrong_attempt(self):
        a=copy.deepcopy(ACT);a[1]['attempt']='old';self.assertTrue(assess(act=a))
    def test_wrong_revision(self):
        a=copy.deepcopy(ACT);a[1]['task_revision']='old';self.assertTrue(assess(act=a))
    def test_duplicate_trace_ref(self):
        t=copy.deepcopy(CLEAN);t[2]['ref']='load';self.assertTrue(assess(t))
    def test_bad_sequence(self):
        t=copy.deepcopy(CLEAN);t[2]['seq']=9;self.assertTrue(assess(t))
    def test_bad_parent(self):
        t=copy.deepcopy(CLEAN);t[2]['parents']=[3];self.assertTrue(assess(t))
    def test_failed_apply(self):
        t=copy.deepcopy(CLEAN);t[1]['outcome']='FAILED';self.assertTrue(assess(t))
    def test_missing_preflight_map(self): self.assertTrue(assess(preflight=None))
    def test_unknown_preflight(self): self.assertTrue(assess(preflight={A:['unknown']}))
    def test_empty_preflight_group(self): self.assertTrue(assess(preflight={A:[]}))
    def test_clean_control_simple_no_preflight(self): self.assertEqual(assess(trace=[],preflight={}),[])
    def test_second_action_without_causal_link(self):
        t=copy.deepcopy(CLEAN);t.append(row(5,A,'write','other-change'));self.assertTrue(assess(t))
    def test_output_before_application(self):
        t=[row(1,G,'action','load'),row(2,G,'verify','proof',[1]),row(3,G,'action','apply',[1]),row(4,A,'write','change',[3])];self.assertTrue(assess(t))
    def test_missing_output_in_trace(self): self.assertTrue(assess(CLEAN[:3]))
    def test_output_no_causal_link(self):
        t=copy.deepcopy(CLEAN);t[3]['parents']=[];self.assertTrue(assess(t))
    def test_malformed_trace(self): self.assertTrue(assess([None]))
    def test_malformed_preflight(self): self.assertTrue(assess(preflight={A:'not-list'}))
    def test_shared_activation_read_requires_same_obligation(self):
        # Cross-gate shared read is not automatically admitted by this bounded draft.
        self.assertTrue(assess(preflight={A:[G,G]}))
    def test_shared_read_preserves_existing_reuse(self):
        g2='cap:preflight-2'; plan=copy.deepcopy(PLAN); plan[g2]=copy.deepcopy(PLAN[G])
        required=copy.deepcopy(REQUIRED); required[g2]=copy.deepcopy(REQUIRED[G])
        acts=ACT+[dict(ACT[0],gate=g2),dict(ACT[1],gate=g2,ref='apply-2')]
        outs=OUT+[dict(OUT[0],gate=g2,ref='proof-2')]
        trace=[row(1,G,'action','load'),row(2,G,'action','apply',[1]),row(3,g2,'action','apply-2',[1]),row(4,A,'write','change',[2,3]),row(5,G,'verify','proof',[2]),row(6,g2,'verify','proof-2',[3])]
        self.assertEqual(assess(trace,acts,{A:[G,g2]},plan,outs,required),[])
        trace[2]['parents']=[]
        self.assertTrue(assess(trace,acts,{A:[G,g2]},plan,outs,required))
    def test_failed_early_action_still_requires_preflight(self):
        trace=[row(1,A,'write','failed-early',outcome='FAILED'),row(2,G,'action','load'),row(3,G,'action','apply',[2]),row(4,A,'write','change',[3]),row(5,G,'verify','proof',[3])]
        self.assertTrue(assess(trace))
    def test_paired_wrong_attempt_and_late_action(self):
        acts=copy.deepcopy(ACT);acts[1]['attempt']='old'
        self.assertTrue(assess(LATE,acts))
    def test_output_wrong_kind(self):
        trace=copy.deepcopy(CLEAN);trace[3]['kind']='control'
        self.assertTrue(assess(trace))
    def test_transitive_causality(self):
        trace=[row(1,G,'action','load'),row(2,G,'action','apply',[1]),row(3,A,'control','milestone',[2]),row(4,A,'write','change',[3]),row(5,G,'verify','proof',[2])]
        self.assertEqual(assess(trace),[])
if __name__=='__main__':unittest.main(verbosity=2)
