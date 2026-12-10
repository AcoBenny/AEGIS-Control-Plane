"""Current release routed EI contract fixtures; never host or independent proof."""
import copy, hashlib, json, unittest
from pathlib import Path
from discovery import assess, completion
from strategy import compile_strategy, prompt
from unified_runtime import guarded_complete, aaq_progress, complete_frozen
from cognitive_guardian import checkpoint
from test_aaq_hardened import observations, event
from test_ei002_integration import owner as direct_owner, A, Q, TRUST, AUTHOR
ROOT=Path(__file__).resolve().parents[3]
REG=json.loads((ROOT/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())['entries']
CAPS=json.loads((ROOT/'skills/aegis-entry/scripts/routes.json').read_text())
VERSIONED=[e for e in REG if 'legacy_id' in e]
G='cap:ei'


def route(entry, *, physical=True, change=None, gate=G, static=False):
    reg=copy.deepcopy(REG)
    rows=[dict(id=e['physical_id'],revision=e['revision'],description=e['description']) for e in reg]
    rows.append(dict(id='ai-psychiatry/all-the-medicine',revision='a'*64,description='fixture control'))
    if entry['physical_id'] not in {x['id'] for x in rows}:
        rows.append(dict(id=entry['physical_id'],revision=entry['revision'],description=entry['description']))
    resources=sorted({x for p in CAPS for x in p['requires']})
    pin=entry['physical_id'] if physical else entry['id']
    d=dict(catalog=rows,intents=[dict(gate=gate,reason='test exact preflight',evidence='fixture',proof_kind='source-verification',required_skill=pin)],mappings=[dict(id=entry['id'],revision=entry['revision'],description=entry['description'],gates=[gate],requires=['skill_reader'],review_ref='INERT-FIXTURE-DCR')])
    r=dict(kind='research',text='research',visible=[x['id'] for x in rows],observed=resources,unified=dict(registry=reg,catalog=rows),dynamic=d)
    if static:
        r.pop('dynamic');r['needs']=['benchmark']
    if change: change(r,reg,rows)
    return r


def case(entry, *, physical=True, change=None, gate=G, static=False):
    r=route(entry,physical=physical,change=change,gate=gate,static=static)
    preliminary=assess(caps=CAPS,**r)
    o=direct_owner(); aa=o['aaq'];old='R-governance'
    o['requirements']=[x for x in o['requirements'] if x['id']!='governance']
    aa['gates'][gate]=aa['gates'].pop(old);aa['strategies'][gate]=aa['strategies'].pop(old)
    for s in aa['strategies'][gate]:s['target']=gate
    aa['tasks']['build']['depends']=[gate]; pin={k:entry[k] for k in ('id','physical_id','revision')};pin['attempt']='attempt-1'
    aa['chronology']=dict(actions={A:[gate]},skills={gate:pin})
    for g in set(preliminary['route']['assignments'])|set(preliminary['route']['blocked']):
        if g==gate:continue
        aa['gates'][g]=dict(kind='source-verification',property='fixture '+g,host='local-fixture',isolation='not-required',independent=False)
        aa['strategies'][g]=[dict(hypothesis='check '+g,target=g,expected_evidence=g,approach='fixture')]
    r['unified']['proof_kinds']={g:'source-verification' for g in preliminary['route']['assignments']}
    c=compile_strategy(o,{},[],r,CAPS);obs=observations(c)
    if gate in preliminary['route']['blocked']:return c,obs,[],[],{}
    t=[event(c,1,gate,0,'PROGRESS',kind='action',ref='load'),event(c,2,gate,1,'PROGRESS',parents=[1],kind='action',ref='apply'),event(c,3,gate,2,'PROGRESS',parents=[2],ref=obs[gate]['ref']),event(c,4,A,0,'PROGRESS',parents=[2,3],kind='write',effect='fixture-file',ref='change'),event(c,5,A,1,'PROGRESS',parents=[4],ref=obs[A]['ref'])]
    d=[dict(gate=gate,id=pin['id'],revision=pin['revision'],description=entry['description'],task_revision='r1',stage=stage,ref=ref) for stage,ref in [('LOADED','load'),('APPLIED','apply')]]
    if static:d=[]
    u={}
    for g,b in c['routing']['unified_routing']['bindings'].items():
        base=dict(b,gate=g,task_revision='r1',attempt='attempt-1')
        u[g]=dict(attempt='attempt-1',events=[dict(base,stage=s,ref=x if g==gate else x+'-'+g) for s,x in [('LOADED','load'),('APPLIED','apply')]],output=dict(base,proof_kind='source-verification',ref=obs[g]['ref']))
    return c,obs,t,d,u


def finish(c,o,t,d,u,**kw):
    kw.setdefault('previous',checkpoint(c,[]))
    return guarded_complete(c,o,TRUST,events=t,activation_events=d,unified_receipts=u,authorized=True,implementer=AUTHOR,**kw)


class VersionedEI(unittest.TestCase):
    def test_exact_five_bodies(self):
        self.assertEqual(len(VERSIONED),5)
        for e in VERSIONED:self.assertEqual(hashlib.sha256((ROOT/e['path']).read_bytes()).hexdigest(),e['revision'])
    def test_current_five_logical_and_physical_pins(self):
        for e in VERSIONED:
            for physical in (True,False):
                with self.subTest(id=e['id'],physical=physical):
                    c,o,t,d,u=case(e,physical=physical);self.assertEqual(prompt(c,'pre')['aaq']['chronology']['skills'][G]['physical_id'],e['physical_id']);x=finish(c,o,t,d,u);self.assertEqual(x['status'],'READY_FOR_REVIEW',x);self.assertTrue(x['execution_integrity']['complete']);self.assertEqual(x['formal_certification'],'NOT_GRANTED')
    def test_stale_physical_revision(self):
        e=VERSIONED[0]
        def stale(r,reg,rows):next(x for x in rows if x['id']==e['physical_id'])['revision']='0'*64
        c,o,t,d,u=case(e,change=stale);self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_missing_review_holds(self):
        e=VERSIONED[0]
        def missing(r,reg,rows):next(x for x in reg if x['id']==e['id'])['review_ref']=None
        c,o,t,d,u=case(e,change=missing);self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_alias_stage_divergence(self):
        c,o,t,d,u=case(VERSIONED[0]);d[1]['ref']='divergent';self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_alias_attempt_divergence(self):
        c,o,t,d,u=case(VERSIONED[0]);u[G]['attempt']='previous';self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_missing_unified_receipts(self):
        c,o,t,d,u=case(VERSIONED[0]);u.pop(G);self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_no_detached_acceptance(self):
        c,o,t,d,u=case(VERSIONED[0]);self.assertEqual(complete_frozen(c,o,TRUST,activation_events=d,unified_receipts=u)['status'],'BLOCKED');self.assertEqual(completion('r1',o.keys(),o,TRUST,[],dynamic=c['routing']['dynamic'])['status'],'BLOCKED')
    def test_preflight_before_effect(self):
        c,o,t,d,u=case(VERSIONED[0]);t[3]['parents']=[];x=finish(c,o,t,d,u);self.assertEqual(x['status'],'BLOCKED');self.assertIn('PRE_ACTION_APPLICATION_MISSING:'+A+':'+G,x['execution_integrity']['gaps'])
    def test_current_progress_pending_and_complete(self):
        c,o,t,d,u=case(VERSIONED[0]);x=aaq_progress(c,o,TRUST,events=[],activation_events=[],unified_receipts={},authorized=True,implementer=AUTHOR,previous=checkpoint(c,[]));self.assertEqual(x['full_acceptance'],'HOLD');self.assertEqual(x['work']['build']['status'],'HOLD')
        x=aaq_progress(c,o,TRUST,events=t,activation_events=d,unified_receipts=u,authorized=True,implementer=AUTHOR,previous=checkpoint(c,[]));self.assertTrue(x['execution_integrity']['complete']);self.assertFalse(x['qualification_granted'])
    def test_independent_gate_preserved(self):
        c,o,t,d,u=case(VERSIONED[0]);o[Q]['source']=AUTHOR;self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')

    def test_current_unaliased_dynamic(self):
        entry=dict(id='fixture/external',physical_id='fixture/external',revision='b'*64,description='fixture external preflight')
        c,o,t,d,u=case(entry);self.assertNotIn(G,u);x=finish(c,o,t,d,u);self.assertEqual(x['status'],'READY_FOR_REVIEW',x);self.assertTrue(x['execution_integrity']['complete'])
    def test_current_versioned_static(self):
        entry=next(e for e in VERSIONED if e['id'].endswith('/red-team-evaluation'))
        c,o,t,d,u=case(entry,gate='routing_evaluation',static=True);self.assertEqual(d,[]);self.assertIn('routing_evaluation',u);x=finish(c,o,t,d,u);self.assertEqual(x['status'],'READY_FOR_REVIEW',x);self.assertTrue(x['execution_integrity']['complete'])
    def test_retired_pins_are_blocked(self):
        for entry in VERSIONED:
            def retired(r,reg,rows):
                r['dynamic']['intents'][0]['required_skill']=entry['legacy_id']
            c,o,t,d,u=case(entry,change=retired);self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')
    def test_mixed_case_ambiguous_pin_holds(self):
        for entry in VERSIONED:
            def ambiguous(r,reg,rows):
                row=next(x for x in rows if x['id']==entry['physical_id']);copyrow=dict(row,id=row['id'].upper());rows.append(copyrow);r['visible'].append(copyrow['id'])
            c,o,t,d,u=case(entry,change=ambiguous);self.assertEqual(finish(c,o,t,d,u)['status'],'BLOCKED')

if __name__=='__main__':unittest.main(verbosity=2)
