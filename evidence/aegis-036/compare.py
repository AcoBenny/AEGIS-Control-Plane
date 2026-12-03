"""Model-free matched proof-boundary probe for two strategy.py entry points."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('baseline',type=Path)
p.add_argument('candidate',type=Path)
a=p.parse_args()
exe=(a.baseline.resolve(),a.candidate.resolve())
caps=json.loads(exe[0].with_name('routes.json').read_text())
assert caps==json.loads(exe[1].with_name('routes.json').read_text())
ids=[s['id'] for s in caps]
resources=sorted({x for c in caps for x in c['requires']})
own=dict(project='Synthetic project',objective='Inspect one pinned milestone',milestone='One result',
         revision='candidate-r1',budget=0,allowed=['read local'],protected=['main','stable'],
         requirements=[dict(id='PIN',trigger='pre',instruction='Verify pinned source',evidence='Exact receipt',resource='repo')])

with tempfile.TemporaryDirectory() as tmp:
    data=Path(tmp)/'contract.json'
    def run(script, value, phase=None):
        data.write_text(json.dumps(value))
        args=[sys.executable,str(script),str(data)]
        if phase:args+=['--phase',phase]
        return json.loads(subprocess.check_output(args,cwd=tmp,text=True))
    def request(kind,domain,needs,available=resources,high=False):
        return dict(owner=own,report={},observed=['repo'],
                    routing=dict(kind=kind,domain=domain,needs=needs,high_risk=high,text='Check the current milestone',
                                 visible=ids,observed=available))
    results={}
    for name,args in dict(windows=('bugfix','windows',[]),android=('build','android',[]),
           anre_content=('research','anre_content',[]),external_skill=('research','generic',['external_skill']),
           ux_design=('design','generic',['ui_change']),evaluation=('research','generic',['benchmark'])).items():
        value=request(*args)
        contracts=[run(e,value) for e in exe]
        out=[run(e,value,'accept') for e in exe]
        archived=out[1]['route_evidence_checklist']
        assert all(x['verification']=='NOT_VERIFIED' for x in archived)
        assert out[0]['acceptance_checklist']==out[1]['acceptance_checklist']
        assert contracts[0]['routing']==contracts[1]['routing']
        results[name]=dict(routed=len(contracts[1]['routing']['route']['assignments']),
                           old_routed_rows=len(out[0].get('route_evidence_checklist',[])),new_routed_rows=len(archived))
    initial=request('bugfix','windows',['external_skill'],high=True)
    prev=[run(e,initial) for e in exe]
    weak=request('bugfix','generic',[],high=False)
    resumed=[run(e,weak|{'previous':prior}) for e,prior in zip(exe,prev)]
    assert resumed[0]['status']=='READY_GUIDED' and resumed[1]['status']=='ROUTING_RECHECK_REQUIRED'
    assert set(resumed[1]['dropped_obligations'])=={'windows_runtime','security','supply_chain'}
    assert run(exe[1],initial|{'previous':resumed[1]})['status']=='READY_GUIDED'
    blocked=run(exe[1],request('build','android',[],available=[x for x in resources if x!='android_runtime']),'accept')
    assert blocked['status']=='PARTIAL_HOLD'
    assert next(x for x in blocked['route_evidence_checklist'] if x['id']=='android_runtime')['availability']=='BLOCKED'
    print(json.dumps(dict(cases=results,weak_resume=dict(before=resumed[0]['status'],
              after=resumed[1]['status'],preserved_checks=resumed[1]['dropped_obligations'],recovery='READY_GUIDED'),
              missing_runtime='PARTIAL_HOLD'),indent=2,sort_keys=True))
