import copy
import unittest
from dynamic_router import prepare, extend_assessment
from test_dynamic_integration import compile_case, dynamic
from strategy import prompt


def skill(id,desc, families=()):
    s={'id':id,'description':desc,'revision':'a'*64}
    if families: s['families']=list(families)
    return s

def intent(gate, reason, **extra):
    return dict(gate='cap:'+gate,reason=reason,evidence='inspected output',proof_kind='ui-observation',**extra)

def mapping(s,gates, requires=('skill_reader',)):
    return {**{k:s[k] for k in ('id','description','revision')},'gates':gates,'requires':list(requires),'review_ref':'reviewed-body'}

class HSR(unittest.TestCase):
    def setUp(self):
        self.catalog=[skill('design/visual','dashboard visual design and accessible layout',('ux','accessibility')),
            skill('qa/screens','rendered screenshot validation, keyboard focus',('ux','testing')),
            skill('native/perf','memory latency performance Windows',('performance','platform')),
            skill('new-tool/db','redis cluster database',('data',))]
    def run_route(self, intents, mappings=(), catalog=None, visible=None):
        catalog=self.catalog if catalog is None else catalog
        return prepare(catalog,intents,list(mappings),[s['id'] for s in catalog] if visible is None else visible,['skill_reader'])
    def test_family_then_skill_and_multiple_membership(self):
        r=self.run_route([intent('visual','dashboard visual design',families=['ux'])]); t=r['family_trace']['cap:visual']
        self.assertIn('ux',t['families']); self.assertIn('design/visual',r['suggestions']['cap:visual']); self.assertEqual(t['mode'],'HIERARCHICAL_HINTS')
    def test_new_family_discovered_without_static_profile(self):
        r=self.run_route([intent('db','redis cluster database')]); self.assertIn('data',r['family_trace']['cap:db']['families']); self.assertIn('new-tool/db',r['suggestions']['cap:db'])
    def test_no_pruning_reviewed_obligation(self):
        s=skill('odd/hidden','opaque procedure',('unrelated',)); i=intent('visual','dashboard design',families=['ux']); r=self.run_route([i],[mapping(s,[i['gate']])],self.catalog+[s]); self.assertEqual(r['profiles'][0]['id'],s['id'])
    def test_cross_family_rescue_preserves_flat_top5(self):
        catalog=[skill('d/a'+str(i),'dashboard visual design',('ux',)) for i in range(5)]+[skill('z/exact','dashboard visual design keyboard focus',('unrelated',))]
        i=intent('visual','dashboard visual design keyboard focus',families=['ux']); r=self.run_route([i],catalog=catalog); self.assertIn('z/exact',r['suggestions'][i['gate']]); self.assertIn('z/exact',r['family_trace'][i['gate']]['global_rescue'])
    def test_pin_no_lexical_match(self):
        i=intent('visual','completely different words',required_skill='native/perf'); r=self.run_route([i]); self.assertEqual(r['suggestions'][i['gate']],['native/perf']); self.assertEqual(r['family_trace'][i['gate']]['mode'],'EXACT_PIN')
        r=self.run_route([i],visible=['design/visual']); self.assertEqual(r['suggestions'][i['gate']],[])
    def test_unrelated_task_abstains(self):
        i=intent('xyz','zzyyxxww'); r=self.run_route([i]); self.assertEqual(r['suggestions'][i['gate']],[]); self.assertEqual(r['family_trace'][i['gate']]['mode'],'ABSTAIN')
    def test_visible_only_and_deterministic(self):
        i=intent('visual','dashboard visual design'); r=self.run_route([i],visible=['qa/screens']); self.assertNotIn('design/visual',r['suggestions'][i['gate']]); self.assertEqual(self.run_route([i]),self.run_route([i],catalog=list(reversed(self.catalog))))
    def test_no_family_labels_needed(self):
        s=skill('new-plugin/unseen','ultrasonic calibration'); i=intent('calibrate','ultrasonic calibration'); r=self.run_route([i],catalog=[s]); self.assertIn('plugin:new-plugin',r['family_trace'][i['gate']]['families']); self.assertEqual(r['suggestions'][i['gate']],[s['id']])
    def test_family_does_not_authorize_unreviewed(self):
        i=intent('visual','dashboard design',families=['ux']); r=self.run_route([i]); self.assertEqual(r['profiles'],[])
    def test_invalid_families_rejected(self):
        for bad in ['ux',[],['bad family'],['ux','ux']]:
            with self.subTest(bad=bad), self.assertRaises(ValueError): self.run_route([intent('visual','dashboard',families=bad)])
    def test_frozen_explicit_pin_cannot_change(self):
        d=dynamic(); d['intents'][0]['required_skill']='p/design'; c=compile_case(d); self.assertEqual(c['status'],'READY_GUIDED'); other=copy.deepcopy(d); other['intents'][0]['required_skill']='p/new'; h=compile_case(other,previous=c); self.assertEqual(h['status'],'ROUTING_RECHECK_REQUIRED')
    def test_trace_propagates_through_real_compiler(self):
        d=dynamic(); d['catalog'][0]['families']=['ux']; d['intents'][0]['families']=['ux']; p=prompt(compile_case(d),'pre'); self.assertIn('ux',p['dynamic_routing']['family_trace']['cap:visual_design']['families'])
    def test_inventory_identity_changes_on_metadata_or_visibility_change(self):
        i=intent('visual','dashboard design'); a=self.run_route([i]); b=self.run_route([i],visible=['design/visual']); c=copy.deepcopy(self.catalog); c[0]['description']+=' revised'; d=self.run_route([i],catalog=c); self.assertNotEqual(a['inventory_digest'],b['inventory_digest']); self.assertNotEqual(a['inventory_digest'],d['inventory_digest'])
    def test_flat_legacy_top5_retained_for_underscores(self):
        catalog=[skill('a/m'+str(j),'alpha beta',('ux',)) for j in range(10)]+[skill('z/exact','alpha_beta',('other',))]
        i=intent('alpha_beta','zzzz',families=['ux']); r=self.run_route([i],catalog=catalog)
        self.assertIn('z/exact',r['suggestions'][i['gate']])
    def test_frozen_explicit_pin_is_checked_at_completion(self):
        from dynamic_router import qualification
        s=self.catalog[0]; i=intent('visual','dashboard',required_skill=s['id']); base={'route':{'status':'ROUTED','selected':[],'blocked':[],'assignments':{},'evidence':'METADATA_SELECTION_ONLY'},'gaps':[]}
        r=extend_assessment(base,dict(catalog=self.catalog,intents=[i],mappings=[mapping(s,[i['gate']])]),[s['id']],['skill_reader'],{'ui-observation'})['dynamic']
        r['activation_plan'][i['gate']]['id']='other/skill'
        with self.assertRaises(ValueError): qualification(r,[i['gate']],[],'r1',{'ui-observation'})
    def test_catalog_1000_candidates_bounded_no_body_reads(self):
        catalog=[skill('p'+str(j%31)+'/s'+str(j),'generic unrelated metadata',('misc',)) for j in range(1000)]+self.catalog
        i=intent('visual','dashboard visual design'); r=self.run_route([i],catalog=catalog); self.assertIn('design/visual',r['suggestions'][i['gate']]); self.assertLessEqual(len(r['suggestions'][i['gate']]),10); self.assertEqual(r['profiles'],[])

if __name__=='__main__': unittest.main()
