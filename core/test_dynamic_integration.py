"""Real compiler integration fixtures; no model, host, or independent QA claim."""
import copy
import json
from pathlib import Path
import unittest
from discovery import assess, completion
from strategy import compile_strategy, prompt
from test_dynamic_router import C, I, M

CAPS=json.loads(Path(__file__).with_name('routes.json').read_text(encoding='utf-8'))
VIS=[x['id'] for x in CAPS]+['p/design','p/new']
ALL=sorted({r for x in CAPS for r in x['requires']}|{'visual_runtime'})
G='cap:visual_design'
OWNER=dict(project='fixture',objective='Build a usable visual interface',milestone='Candidate',revision='r1',
    requirements=[dict(id='base',trigger='pre',instruction='Preserve approved scope',evidence='diff',resource='')],
    allowed=['read','test'],protected=['main'],budget=0)

def dynamic():
    return copy.deepcopy(dict(catalog=C,intents=I,mappings=M))

def routing(d=None, **kw):
    r=dict(kind='design',text=OWNER['objective'],caps=CAPS,visible=VIS,observed=ALL,needs=['ui_change'])
    if d is not None: r['dynamic']=d
    r.update(kw)
    return r

def compile_case(d=None, previous=None, **kw):
    r=routing(d,**kw); r.pop('caps')
    return compile_strategy(OWNER,{},[],r,CAPS,previous=previous)

class DynamicIntegration(unittest.TestCase):
    def test_legacy_parity(self):
        self.assertEqual(assess(**routing()),assess(**routing(dynamic=None)))
    def test_dynamic_gate_with_legacy_ux(self):
        old=assess(**routing()); new=assess(**routing(dynamic()))
        self.assertEqual(new['route']['assignments'][G],'p/design')
        for k,v in old['route']['assignments'].items():
            self.assertEqual(new['route']['assignments'][k],v)
        self.assertIn('ux_review',new['route']['assignments'])
    def test_prompt_has_frozen_activation_plan(self):
        c=compile_case(dynamic())
        for phase in ('pre','execute','accept'):
            p=prompt(c,phase); self.assertEqual(p['dynamic_routing']['activation_plan'][G]['status'],'SELECTED')
        self.assertEqual({x['id']:x for x in prompt(c,'accept')['route_evidence_checklist']}[G]['verification'],'NOT_VERIFIED')
    def test_resume_drop_and_changed_proof_hold(self):
        c=compile_case(dynamic())
        self.assertEqual(compile_case(previous=c)['status'],'ROUTING_RECHECK_REQUIRED')
        d=dynamic(); d['intents'][0]['proof_kind']='build-compile'
        h=compile_case(d,previous=c)
        self.assertEqual(h['status'],'ROUTING_RECHECK_REQUIRED')
        self.assertEqual(prompt(h,'accept')['changed_obligations'],[G])
        self.assertEqual(compile_case(dynamic(),previous=h)['status'],'READY_GUIDED')
    def test_missing_runtime_hold(self):
        c=compile_case(dynamic(),observed=[x for x in ALL if x!='visual_runtime'])
        self.assertEqual(c['status'],'PARTIAL_HOLD')
        self.assertIn(G,prompt(c,'accept')['blocked_obligations'])
    def test_completion_requires_application_and_typed_output(self):
        d=assess(**routing(dynamic()))['dynamic']; p=d['activation_plan'][G]
        proof={G:dict(revision='r1',status='PASS',source='reviewer',ref='output-verified',proof_kind='ui-observation')}
        event=dict(gate=G,id=p['id'],revision=p['revision'],description=C[0]['description'],task_revision='r1',stage='LOADED',ref='body-read')
        events=[event,dict(event,stage='APPLIED',ref='applied-output')]
        def run(**kw): return completion('r1',[G],proof,['reviewer'],[],**kw)
        self.assertEqual(run()['status'],'BLOCKED')
        self.assertEqual(run(dynamic=d)['status'],'BLOCKED')
        self.assertEqual(run(dynamic=d,activation_events=events)['status'],'READY_FOR_REVIEW')
        proof[G]['proof_kind']='build-compile'
        self.assertEqual(run(dynamic=d,activation_events=events)['kind_mismatch'],[G])
        self.assertEqual(run(dynamic=d,activation_events=events)['status'],'BLOCKED')
        with self.assertRaises(ValueError): run(dynamic=d,activation_events=events,required_kinds={G:'build-compile'})
    def test_old_independent_gate_not_weakened(self):
        d=assess(**routing(dynamic()))['dynamic']
        proof={'review':dict(revision='r1',status='PASS',source='author',ref='self')}
        r=completion('r1',['review',G],proof,['author'],[],independent=['review'],implementer='author',dynamic=d)
        self.assertEqual(r['status'],'BLOCKED')
        self.assertIn('review',r['missing'])

if __name__=='__main__': unittest.main()
