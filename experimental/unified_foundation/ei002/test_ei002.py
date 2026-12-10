import copy
import unittest
import routing_integrity as ri

G='R-governance'; A='R-build'; B='R-other'; Q='R-review'; REV='r1'
PIN=dict(id='fixture/governance',physical_id='fixture/governance',revision='a'*64,attempt='attempt-1')

def contract(mode='direct'):
    specs={g:dict(kind='source-verification',independent=g==Q) for g in (G,A,B,Q)}
    p=copy.deepcopy(PIN)
    g=G
    if mode=='dynamic': g='cap:governance'
    if mode=='alias': g='cap:governance'; p['physical_id']='fixture/alias'
    if mode!='direct': specs[g]=specs.pop(G)
    aaq=dict(policy='AAQ-HARDENED-1-EI1',gates=specs,common=[],tasks={
        'build':dict(completion_gate=A,effect='local-draft',depends=[g]),
        'read':dict(completion_gate=B,effect='read-only',depends=[])},
        chronology=dict(actions={A:[g]},skills={g:p}))
    c=dict(locked=dict(aaq=aaq,revision=REV),rules=[dict(id=g,resource=p['physical_id'])])
    if mode!='direct':
        c['routing']=dict(route=dict(assignments={g:p['id']},blocked=[]),dynamic=dict(activation_plan={g:dict(id=p['id'],revision=p['revision'])}),unified_routing=dict(physical={p['id']:p['physical_id']},bindings={}))
        if mode=='alias': c['routing']['unified_routing']['bindings'][g]={k:p[k] for k in ('id','physical_id','revision')}
    return c,g,p

def event(n,g,kind,ref,parents=(),outcome='PROGRESS',effect=None):
    return dict(seq=n,obligation=g,kind=kind,ref=ref,parents=list(parents),outcome=outcome,effect=effect)

def fixture(mode='direct'):
    c,g,p=contract(mode)
    obs={g:dict(status='PASS',revision=REV,proof_kind='source-verification',ref='proof-skill'),A:dict(status='PASS',revision=REV,proof_kind='source-verification',ref='proof-build')}
    t=[event(1,g,'action','load'),event(2,g,'action','apply',[1]),event(3,g,'verify','proof-skill',[2]),event(4,A,'write','change',[2,3],effect='file'),event(5,A,'verify','proof-build',[4])]
    act=[dict(p,gate=g,task_revision=REV,stage=s,ref=r) for s,r in [('LOADED','load'),('APPLIED','apply')]]
    kw={}
    if mode=='direct': kw['direct_receipts']={g:act}
    else:
        kw['activation_events']=[dict(gate=g,id=p['id'],revision=p['revision'],task_revision=REV,description='fixture',stage=e['stage'],ref=e['ref']) for e in act]
        if mode=='alias': kw['unified_receipts']={g:dict(attempt=p['attempt'],events=act,output=dict(p,gate=g,task_revision=REV,proof_kind='source-verification',ref='proof-skill'))}
    return c,obs,t,kw,g

def run(c,o,t,k,complete=True):return ri.ei_chronology_report(c,o,t,complete=complete,**k)

class EI(unittest.TestCase):
    def test_clean_direct_dynamic_alias(self):
        for mode in ('direct','dynamic','alias'):
            with self.subTest(mode=mode):
                c,o,t,k,g=fixture(mode); r=run(c,o,t,k); self.assertEqual(r['status'],'METADATA_READY');self.assertTrue(r['complete']);self.assertFalse(r['authority_granted']);self.assertEqual(r['rows'][0]['action_refs'],['change'])
    def test_missing_map(self):
        c,*_=fixture(); c['locked']['aaq'].pop('chronology'); self.assertRaises(ValueError,ri.validate_ei_plan,c['locked']['aaq'])
    def test_empty_map(self):
        c,*_=fixture();c['locked']['aaq']['chronology']['actions']={};self.assertRaises(ValueError,ri.validate_ei_plan,c['locked']['aaq'])
    def test_missing_dependency(self):
        c,*_=fixture();c['locked']['aaq']['tasks']['build']['depends']=[];self.assertRaises(ValueError,ri.validate_ei_plan,c['locked']['aaq'])
    def test_independent_preflight_rejected(self):
        c,*_=fixture();c['locked']['aaq']['gates'][G]['independent']=True;self.assertRaises(ValueError,ri.validate_ei_plan,c['locked']['aaq'])
    def test_unmapped_nonread_task(self):
        c,*_=fixture();c['locked']['aaq']['tasks']['read']['effect']='isolated-fixture';self.assertRaises(ValueError,ri.validate_ei_plan,c['locked']['aaq'])
    def test_bad_route_pin(self):
        for mode in ('dynamic','alias'):
            c,o,t,k,g=fixture(mode);c['locked']['aaq']['chronology']['skills'][g]['revision']='b'*64;self.assertRaises(ValueError,ri.validate_ei_route,c)
    def test_direct_wrong_resource(self):
        c,*_=fixture();c['rules'][0]['resource']='fixture/other';self.assertRaises(ValueError,ri.validate_ei_route,c)
    def test_reserved_direct_alias_not_admitted(self):
        c,*_=fixture();p=c['locked']['aaq']['chronology']['skills'][G];p.update(id='aegis-unified/red-team-security',physical_id='aegis-unified/red-team-security');c['rules'][0]['resource']=p['id'];self.assertRaises(ValueError,ri.validate_ei_route,c)
    def test_missing_receipts(self):
        c,o,t,k,g=fixture();self.assertEqual(run(c,o,t,{})['status'],'HOLD')
    def test_retrospective_activation(self):
        c,o,t,k,g=fixture();t=[event(1,A,'write','change',effect='file'),event(2,g,'action','load'),event(3,g,'action','apply',[2]),event(4,g,'verify','proof-skill',[3]),event(5,A,'verify','proof-build',[1])];self.assertIn('PRE_ACTION_APPLICATION_MISSING:'+A+':'+g,run(c,o,t,k)['gaps'])
    def test_action_output_prior(self):
        c,o,t,k,g=fixture();t=[*t[:3],event(4,A,'verify','proof-build',[3]),event(5,A,'write','change',[3],effect='file')];self.assertIn('EI_ACTION_OUTPUT_NOT_CAUSAL:'+A,run(c,o,t,k)['gaps'])
    def test_action_output_stale_revision(self):
        c,o,t,k,g=fixture();o[A]['revision']='old';self.assertIn('EI_ACTION_OUTPUT_NOT_CAUSAL:'+A,run(c,o,t,k)['gaps'])
    def test_unclassified_write(self):
        c,o,t,k,g=fixture();t.append(event(6,B,'write','other',[5],effect='file2'));self.assertIn('EI_UNCLASSIFIED_EFFECT:'+B,run(c,o,t,k)['gaps'])
    def test_read_only_action(self):
        c,o,t,k,g=fixture();t.append(event(6,B,'action','read',[5]));self.assertTrue(run(c,o,t,k)['complete'])
    def test_read_only_action_with_effect(self):
        c,o,t,k,g=fixture();t.append(event(6,B,'action','read',[5],effect='file'));self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_unbound_action_on_skill(self):
        c,o,t,k,g=fixture();t.append(event(6,g,'action','other',[5]));self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_launder_write_as_load(self):
        c,o,t,k,g=fixture();t[0].update(kind='write',effect='file');self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_wrong_attempt(self):
        c,o,t,k,g=fixture();k['direct_receipts'][g][0]['attempt']='old';self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_alias_dynamic_divergence(self):
        c,o,t,k,g=fixture('alias');k['activation_events'][1]['ref']='other';self.assertIn('EI_DYNAMIC_ALIAS_DIVERGENCE:'+g,run(c,o,t,k)['gaps'])
    def test_alias_output_divergence(self):
        c,o,t,k,g=fixture('alias');k['unified_receipts'][g]['output']['ref']='other';self.assertIn('EI_ALIAS_OUTPUT_DIVERGENCE:'+g,run(c,o,t,k)['gaps'])
    def test_unexpected_direct_alias_receipt(self):
        c,o,t,k,g=fixture('alias');k['direct_receipts']={g:[]};self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_progress_no_effect_yet(self):
        c,o,t,k,g=fixture();r=run(c,{},[],{},False);self.assertEqual(r['status'],'NOT_RUN');self.assertFalse(r['complete']);self.assertEqual(r['gaps'],[])
    def test_progress_missing_action_output(self):
        c,o,t,k,g=fixture();o.pop(A);r=run(c,o,t[:4],k,False);self.assertFalse(r['complete']);self.assertEqual(r['gaps'],[])
    def test_progress_late_action_still_holds(self):
        c,o,t,k,g=fixture();r=run(c,o,[event(1,A,'write','change',effect='file')],{},False);self.assertEqual(r['status'],'HOLD')
    def test_missing_action_at_complete(self):
        c,o,t,k,g=fixture();self.assertEqual(run(c,o,t[:3],k)['status'],'HOLD')
    def test_legacy_unchanged(self):
        c,o,t,k,g=fixture();c['locked']['aaq']['policy']='AAQ-HARDENED-1';c['locked']['aaq'].pop('chronology');self.assertIsNone(run(c,o,t,{}));self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_no_invented_activity_ref(self):
        c,o,t,k,g=fixture();r=run(c,{},[],{},False);self.assertIsNone(r['rows'][0]['loaded_ref']);self.assertIsNone(r['rows'][0]['applied_ref']);self.assertIsNone(r['rows'][0]['output_ref']);self.assertEqual(r['rows'][0]['status'],'UNVERIFIED')
    def test_malformed_input_hold(self):
        c,o,t,k,g=fixture();self.assertEqual(run(c,o,[None],k)['status'],'HOLD')
if __name__=='__main__': unittest.main(verbosity=2)
