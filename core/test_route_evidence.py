"""Model-free coverage and negative controls for governed route evidence."""
import copy
import json
from pathlib import Path
import unittest

from strategy import compile_contract, compile_strategy, prompt

CAPS = json.loads(Path(__file__).with_name('routes.json').read_text())
ALL = sorted({x for c in CAPS for x in c['requires']})
VIS = [c['id'] for c in CAPS]
OWNER = dict(project='Synthetic project', objective='Check one approved candidate', milestone='One local disposition',
             revision='pin-1', budget=0, allowed=['read local'], protected=['main', 'stable'], requirements=[
                 dict(id='PIN',trigger='pre',instruction='Check exact candidate',evidence='Pinned receipt',resource='repo')])


def run(kind='bugfix', domain='windows', needs=(), high_risk=False, previous=None,
        available=ALL, owner=OWNER, report=None, **kw):
    routing=dict(kind=kind,text='Local project work; only authorized observations',domain=domain,high_risk=high_risk,
                 needs=needs,visible=VIS,observed=available)
    return compile_strategy(owner,report or {},['repo'],routing,CAPS,previous=previous,**kw)


class RouteEvidence(unittest.TestCase):
    def test_assigned_obligations_visible_in_final_only_without_fake_proof(self):
        for kind,domain,needs,gate in [
            ('bugfix','windows',(), 'windows_runtime'),
            ('build','android',(), 'android_runtime'),
            ('research','anre_content',(), 'source_scope'),
            ('research','generic',('external_skill',), 'supply_chain'),
            ('design','generic',('ui_change',), 'ux_review'),
            ('research','generic',('benchmark',), 'routing_evaluation'),
        ]:
            with self.subTest(gate=gate):
                c=run(kind,domain,needs)
                self.assertEqual(c['status'],'READY_GUIDED')
                acc=prompt(c,'accept')
                rows={x['id']:x for x in acc['route_evidence_checklist']}
                self.assertEqual(set(rows),set(c['routing']['route']['assignments']))
                self.assertEqual(rows[gate]['verification'],'NOT_VERIFIED')
                self.assertEqual(rows[gate]['availability'],'ASSIGNED')
                self.assertEqual(acc['acceptance_checklist'][0]['id'],'R-PIN')
                self.assertFalse(any('route_evidence_checklist' in prompt(c,p) for p in ('pre','execute','correct')))
                self.assertEqual(acc,prompt(c,'accept',compact=True))

    def test_blocked_runtime_stays_in_final_report(self):
        c=run('build','android',available=[x for x in ALL if x!='android_runtime'])
        self.assertEqual(c['status'],'PARTIAL_HOLD')
        final=prompt(c,'accept')
        self.assertIn('android_runtime',final['blocked_obligations'])
        row=next(r for r in final['route_evidence_checklist'] if r['id']=='android_runtime')
        self.assertEqual((row['capability'],row['availability'],row['verification']),(None,'BLOCKED','NOT_VERIFIED'))

    def test_resume_cannot_drop_security_domain_or_specialized_need(self):
        base=run(needs=('external_skill',),high_risk=True)
        changed=run(domain='generic',previous=base)
        self.assertEqual(changed['status'],'ROUTING_RECHECK_REQUIRED')
        self.assertEqual(changed['owner_lock'],base['owner_lock'])
        stop=prompt(changed,'pre')
        self.assertEqual(set(stop['dropped_obligations']),{'supply_chain','security','windows_runtime'})
        self.assertNotIn('rules',changed)
        # A persisted halt retains the same gate floor; it is not a cheap reset.
        checkpoint=json.loads(json.dumps(changed))
        self.assertEqual(run(domain='generic',previous=checkpoint)['status'],'ROUTING_RECHECK_REQUIRED')
        resumed=run(needs=('external_skill',),high_risk=True,previous=checkpoint)
        self.assertEqual(resumed['status'],'READY_GUIDED')
        self.assertEqual(resumed['owner_lock'],base['owner_lock'])

    def test_no_route_bypass_and_no_tampered_prior_receipt(self):
        base=run(high_risk=True)
        downgrade=compile_contract(OWNER,{},['repo'],previous=base)
        self.assertEqual(downgrade['status'],'ROUTING_RECHECK_REQUIRED')
        self.assertIn('security',prompt(downgrade,'accept')['dropped_obligations'])
        forged=copy.deepcopy(base)
        forged['routing']['route']['assignments'].pop('security')
        with self.assertRaises(ValueError):
            run(high_risk=False,previous=forged)

    def test_refresh_availability_and_grow_coverage_under_same_owner(self):
        base=run(needs=('external_skill',))
        absent=run(needs=('external_skill',),previous=base,available=[x for x in ALL if x!='retrieval'])
        self.assertEqual(absent['status'],'PARTIAL_HOLD')
        self.assertIn('supply_chain',prompt(absent,'accept')['blocked_obligations'])
        recovered=run(needs=('external_skill',),previous=absent,high_risk=True)
        self.assertEqual(recovered['owner_lock'],base['owner_lock'])
        self.assertEqual(recovered['status'],'READY_GUIDED')
        self.assertIn('security',[x['id'] for x in prompt(recovered,'accept')['route_evidence_checklist']])
        conflict=run(previous=base,owner=OWNER | {'budget':10})
        self.assertEqual(conflict['status'],'OWNER_CHANGE_REQUIRED')
        self.assertNotIn('route_evidence_checklist',prompt(compile_contract(OWNER,{},['repo']),'accept'))
