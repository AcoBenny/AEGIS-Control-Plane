import copy
import unittest
import routing_integrity as ri
from test_ei002 import A,B,G,Q,REV,fixture,event,run

class Edges(unittest.TestCase):
    def test_partial_shared_read_owned_by_future_gate(self):
        c,o,t,k,g=fixture(); s=c['locked']['aaq']; f='R-future-skill'; p=copy.deepcopy(s['chronology']['skills'][g]);
        s['gates'][f]=dict(s['gates'][g]);s['chronology']['skills'][f]=p;s['chronology']['actions'][B]=[f];
        s['tasks']['read'].update(effect='local-draft',depends=[f]);c['rules'].append(dict(id=f,resource=p['physical_id']))
        k['direct_receipts'][f]=[dict(k['direct_receipts'][g][0],gate=f)]
        t[0]['obligation']=f
        r=run(c,o,t,k,False)
        self.assertEqual(r['gaps'],[]);self.assertFalse(r['complete'])
    def test_wrong_shared_read_identity_rejected(self):
        c,o,t,k,g=fixture();s=c['locked']['aaq'];f='R-future-skill';p=copy.deepcopy(s['chronology']['skills'][g]);p['revision']='b'*64
        s['gates'][f]=dict(s['gates'][g]);s['chronology']['skills'][f]=p;s['chronology']['actions'][B]=[f];s['tasks']['read'].update(effect='local-draft',depends=[f]);c['rules'].append(dict(id=f,resource=p['physical_id']))
        k['direct_receipts'][f]=[dict(k['direct_receipts'][g][0],gate=f,revision=p['revision'])];t[0]['obligation']=f
        self.assertEqual(run(c,o,t,k,False)['status'],'HOLD')
    def test_blocked_route_cannot_report_ready(self):
        c,o,t,k,g=fixture('dynamic');c['routing']['route']['blocked']=[g];c['routing']['route']['assignments']={};self.assertEqual(run(c,o,t,k)['status'],'HOLD')
    def test_monitor_reports_proof_kind_and_unknown_cost(self):
        c,o,t,k,g=fixture();r=run(c,o,t,k);self.assertEqual(r['rows'][0]['proof_kind'],'source-verification');self.assertIsNone(r['observed_cost']);self.assertEqual(r['task_revision'],REV)
    def test_preflight_pending_before_effect(self):
        c,o,t,k,g=fixture();r=run(c,o,[],{},False)
        self.assertIn(g,r['pending']);self.assertIn(A,r['pending']);self.assertEqual(r['gaps'],[])
    def test_preflight_ready_before_effect_only(self):
        c,o,t,k,g=fixture();r=run(c,o,t[:3],k,False)
        self.assertNotIn(g,r['pending']);self.assertIn(A,r['pending']);self.assertFalse(r['complete']);self.assertEqual(r['rows'][0]['status'],'METADATA_CHECKED')
    def test_partial_shared_read_cannot_mark_future_gate_ready(self):
        c,o,t,k,g=fixture();s=c['locked']['aaq'];f='R-future-skill';p=copy.deepcopy(s['chronology']['skills'][g]);s['gates'][f]=dict(s['gates'][g]);s['chronology']['skills'][f]=p;s['chronology']['actions'][B]=[f];s['tasks']['read'].update(effect='local-draft',depends=[f]);c['rules'].append(dict(id=f,resource=p['physical_id']));k['direct_receipts'][f]=[dict(k['direct_receipts'][g][0],gate=f)];t[0]['obligation']=f
        r=run(c,o,t,k,False);self.assertNotIn(g,r['pending']);self.assertIn(f,r['pending']);self.assertIn(B,r['pending']);self.assertEqual(r['gaps'],[])
