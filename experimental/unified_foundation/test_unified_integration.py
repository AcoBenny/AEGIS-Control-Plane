"""Integration fixtures against actual staged discovery/compiler."""
import copy,json,os,unittest
from pathlib import Path
from discovery import assess,completion
from strategy import compile_strategy,prompt
from test_dynamic_integration import CAPS,ALL,OWNER,G,routing
from test_dynamic_router import C,I,M

class Unified(unittest.TestCase):
    def setUp(self):
        self.old=C[0]['id'];self.new='aegis-unified/design'
        self.entry=dict(id=self.old,physical_id=self.new,revision=C[0]['revision'],description=C[0]['description'],review_ref='fixture-review')
        self.catalog=[dict(C[0],id=self.new),copy.deepcopy(C[1])]
        for c in CAPS:
            self.catalog.append(dict(id=c['id'],revision='UNKNOWN',description=c['id']))
        self.catalog.append(dict(id='external/visual',revision='UNKNOWN',description='external visual'))
        self.d=dict(catalog=self.catalog,intents=[dict(I[0],required_skill=self.old)],mappings=copy.deepcopy(M))
    def route(self,entry=None):
        return dict(routing(self.d,visible=[c['id'] for c in self.catalog]),unified=dict(registry=[self.entry if entry is None else entry],catalog=self.catalog))
    def compile(self,route,previous=None):
        r=dict(route);r.pop('caps');return compile_strategy(OWNER,{},[],r,CAPS,previous=previous)
    def test_real_discovery_wires_canonical_alias(self):
        a=assess(**self.route())
        self.assertEqual(a['route']['assignments'][G],self.old)
        self.assertEqual(a['unified_routing']['bindings'][G]['physical_id'],self.new)
        self.assertIn('external/visual',a['unprofiled_visible'])
    def test_unreviewed_alias_holds(self):
        a=assess(**self.route(dict(self.entry,review_ref=None)))
        self.assertIn(G,a['route']['blocked'])
    def test_stale_alias_holds(self):
        a=assess(**self.route(dict(self.entry,revision='b'*64)))
        self.assertIn(G,a['route']['blocked'])
    def test_missing_registry_rejected(self):
        r=self.route();r.pop('unified')
        with self.assertRaises(ValueError):assess(**r)
    def test_compile_prompt_carries_binding(self):
        a=self.compile(self.route())
        self.assertEqual(prompt(a,'accept')['unified_routing']['bindings'][G]['physical_id'],self.new)
    def test_resume_rejects_lost_binding(self):
        a=self.compile(self.route())
        self.catalog[0]['id']=self.old
        b=self.compile(self.route(),previous=a)
        self.assertEqual(b['status'],'ROUTING_RECHECK_REQUIRED')
    def test_receipts_required_and_distinct(self):
        a=assess(**self.route());d=a['dynamic'];u=a['unified_routing'];p=d['activation_plan'][G]
        proof={G:dict(revision='r1',status='PASS',source='reviewer',ref='output-verified',proof_kind='ui-observation')}
        old=dict(gate=G,id=p['id'],revision=p['revision'],description=C[0]['description'],task_revision='r1',stage='LOADED',ref='body-read')
        events=[old,dict(old,stage='APPLIED',ref='applied-output')]
        def run(**kw):return completion('r1',[G],proof,['reviewer'],[],dynamic=d,activation_events=events,**kw)
        self.assertEqual(run()['status'],'BLOCKED')
        self.assertEqual(run(unified_routing=u)['status'],'BLOCKED')
        event=dict(gate=G,id=self.old,physical_id=self.new,revision=p['revision'],task_revision='r1',attempt='a1',stage='LOADED',ref='physical-load')
        row=dict(attempt='a1',events=[event,dict(event,stage='APPLIED',ref='physical-apply')],output=dict(event,ref='output-verified',proof_kind='ui-observation'))
        self.assertEqual(run(unified_routing=u,unified_receipts={G:row})['status'],'READY_FOR_REVIEW')
        row['events'][1]['physical_id']='wrong/skill'
        self.assertEqual(run(unified_routing=u,unified_receipts={G:row})['status'],'BLOCKED')
    def test_physical_pin_resolves_exact_copy(self):
        r=self.route();r['dynamic']['intents'][0]['required_skill']=self.new
        a=assess(**r)
        self.assertEqual(a['route']['assignments'][G],self.old)
        self.assertEqual(a['unified_routing']['physical_pins'][G],self.new)
        self.assertEqual(a['unified_routing']['bindings'][G]['physical_id'],self.new)
    def test_physical_pin_not_silently_substituted(self):
        r=self.route();r['dynamic']['intents'][0]['required_skill']=self.new
        self.catalog.append(copy.deepcopy(C[0]))
        r['visible']=[c['id'] for c in self.catalog]
        a=assess(**r)
        self.assertIn(G,a['route']['blocked'])
    def test_actual_registry_alias_coverage(self):
        from routing_integrity import canonical_catalog
        root=Path(os.environ['UNIFIED_CANDIDATE'])
        r=json.loads((root/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())
        rows=r['entries']; catalog=[dict(id=e['physical_id'],revision=e['revision'],description=e['description']) for e in rows]
        result=canonical_catalog(rows,catalog,[c['id'] for c in catalog])
        reviewed={e['id'] for e in rows if e['review_ref']}
        self.assertEqual(len(reviewed),32)
        self.assertEqual(set(result['visible']),reviewed)
        self.assertEqual(set(result['holds']),{'aegis-control-plane/aegis-entry'})
        internal_profiles=set(r['static_profiles'])&{e['id'] for e in rows}
        self.assertTrue(internal_profiles<=reviewed)
        self.assertTrue(internal_profiles<=set(result['physical']))
    def test_frozen_static_alias_acceptance_requires_receipts(self):
        from unified_runtime import complete_frozen
        root=Path(os.environ['UNIFIED_CANDIDATE'])
        rows=json.loads((root/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())['entries']
        skill='avengers-asamble/ux-accessibility-review'; entry=next(e for e in rows if e['id']==skill)
        catalog=[dict(id=x['id'],revision='UNKNOWN',description=x['id']) for x in CAPS if x['id']!=skill]
        catalog.append(dict(id=entry['physical_id'],revision=entry['revision'],description=entry['description']))
        r=routing(visible=[c['id'] for c in catalog]);r['unified']=dict(registry=[entry],catalog=catalog,proof_kinds={'ux_review':'synthetic-fixture'})
        c=self.compile(r);u=c['routing']['unified_routing']
        self.assertEqual(c['status'],'READY_GUIDED')
        self.assertEqual(u['bindings']['ux_review']['physical_id'],entry['physical_id'])
        required={x['id'] for x in prompt(c,'accept')['acceptance_checklist']}|set(c['routing']['route']['assignments'])
        observations={g:dict(revision='r1',status='PASS',source='reviewer',ref='output-'+g,proof_kind='synthetic-fixture',independent=True) for g in required}
        self.assertEqual(complete_frozen(c,observations,['reviewer'],implementer='author')['status'],'BLOCKED')
        e=dict(gate='ux_review',id=skill,physical_id=entry['physical_id'],revision=entry['revision'],task_revision='r1',attempt='a1',stage='LOADED',ref='load')
        receipts={'ux_review':dict(attempt='a1',events=[e,dict(e,stage='APPLIED',ref='apply')],output=dict(e,ref='output-ux_review',proof_kind='synthetic-fixture'))}
        self.assertEqual(complete_frozen(c,observations,['reviewer'],implementer='author',unified_receipts=receipts)['status'],'READY_FOR_REVIEW')
        del observations['ux_review']
        self.assertEqual(complete_frozen(c,observations,['reviewer'],implementer='author',unified_receipts=receipts)['status'],'BLOCKED')
    def test_resume_rejects_physical_pin_downgrade(self):
        r=self.route();r['dynamic']['intents'][0]['required_skill']=self.new
        a=self.compile(r)
        r['dynamic']['intents'][0]['required_skill']=self.old
        self.assertEqual(self.compile(r,previous=a)['status'],'ROUTING_RECHECK_REQUIRED')
    def test_registry_preserves_all_bodies(self):
        root=Path(os.environ['UNIFIED_CANDIDATE'])
        r=json.loads((root/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text())
        self.assertEqual(len(r['entries']),33)
        self.assertEqual(len(r['static_profiles']),28)
        self.assertEqual(len({x['id'] for x in r['entries']}),33)
        self.assertEqual(len(list((root/'skills').glob('*/SKILL.md'))),33)
if __name__=='__main__':unittest.main(verbosity=2)
