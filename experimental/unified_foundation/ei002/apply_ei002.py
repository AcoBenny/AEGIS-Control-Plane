"""Offline prospective AU overlay. Exact 0.3.1 file pins, never deploys.
Usage: python -B apply_ei002.py --base /private/unpacked --out /new/private/candidate
The full package and output stay private; only original delta is public.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
PINS={
 'routing_integrity.py':'fd777b12e67729e0abfd384376a3a37b4d2a817bdeed84e3ca98090bfc7d1938',
 'strategy.py':'d0013ee0565402e41cc549be952be9b1b17f7305931de95b0f56a3ebafded5b3',
 'unified_runtime.py':'f840e0bf544c2e6521fb1de4e3ddb7b1701f0afd58a042e88c95ca1043c194c8',
 'cognitive_guardian.py':'e3244c12b56ed764078bef2f9124b789f9a244c881dbe4117d7b070523f5f303',
 'discovery.py':'47da4ec85f44eabebe5a7432f108bf6f18d6b0dff186bff742ed57b1c7d021b3',
}
def sha(data): return hashlib.sha256(data).hexdigest()
def once(s,old,new):
    if s.count(old)!=1: raise ValueError('EI source anchor missing/ambiguous: '+old[:100])
    return s.replace(old,new,1)

def patch_routing(s, prior, delta):
    s=s+'\n\n'+prior.strip()+'\n'
    s=once(s,'preflight, *, required):','preflight, *, required, shared_loads=(), activation_only=False):')
    a='        def bind(receipt, gates, kinds):'
    s=once(s,a,"""        for extra in shared_loads:
            keys=('id','physical_id','revision','task_revision','attempt','ref')
            if extra.get('gate') in plan or extra.get('stage')!='LOADED' or not any(e['stage']=='LOADED' and all(e.get(k)==extra.get(k) for k in keys) for e in activations):
                return ['SHARED_READ_IDENTITY_MISMATCH']
            read_gates[extra['ref']].add(extra['gate'])
"""+a)
    a='        for action_gate, gates in preflight.items():'
    s=once(s,a,"""        if activation_only:
            if preflight: return ['ACTIVATION_ONLY_SCOPE_INVALID']
            for g in plan:
                loaded_receipt=rows[(g,'LOADED')]
                loaded=bind(loaded_receipt,read_gates[loaded_receipt['ref']],('action','verify','control'))
                applied=bind(rows[(g,'APPLIED')],{g},('action','verify','control'))
                output=bind(proofs[g],{g},('verify',))
                if not loaded or not applied or not output:
                    gaps.append('UNBOUND_CHRONOLOGY_RECEIPT:'+g); continue
                if loaded['seq'] not in ancestors[applied['seq']] or applied['seq'] not in ancestors[output['seq']]:
                    gaps.append('ACTIVATION_CAUSALITY_MISSING:'+g)
            return sorted(set(gaps))
"""+a)
    return s+delta

def patch_strategy(s):
    s=once(s,'from arsenal import select as select_arsenal','from arsenal import select as select_arsenal\nfrom routing_integrity import EI_POLICY, validate_ei_plan, validate_ei_route')
    s=once(s,"    if not isinstance(plan,dict) or set(plan)!=fields or plan['policy']!=AAQ_POLICY:","    if isinstance(plan,dict) and plan.get('policy')==EI_POLICY: fields.add('chronology')\n    if not isinstance(plan,dict) or set(plan)!=fields or plan['policy'] not in (AAQ_POLICY,EI_POLICY):")
    a="    return {'risk':'CRITICAL_OR_UNKNOWN' if critical else 'LOW_DECLARED_REVIEW_REQUIRED'"
    s=once(s,a,'    validate_ei_plan(plan)\n'+a)
    s=once(s,"    if not baseline<=set(info['independent']): raise ValueError('AAQ independent floor changed')\n    return info", "    if not baseline<=set(info['independent']): raise ValueError('AAQ independent floor changed')\n    validate_ei_route(contract)\n    return info")
    s=once(s,"return {'policy':AAQ_POLICY,'risk':info['risk']", "return {'policy':plan['policy'],'risk':info['risk']")
    a="        output['aaq']['canonical_strategies']=aaq['strategies']"
    s=once(s,a,a+"\n        if contract['locked']['aaq']['policy']==EI_POLICY:\n            output['aaq']['chronology']=copy.deepcopy(contract['locked']['aaq']['chronology'])\n            output['directive']+=' EI: before each declared effect, inspect exact prerequisite skill and causal activation in the existing trace. Use direct_receipts only for static/direct activation. Preserve the retained anchor and guarded-complete; no host enforcement or authority.'")
    return s

REPORT="ei_chronology_report(contract, observations, events, direct_receipts=direct_receipts, activation_events=activation_events, unified_receipts=unified_receipts"

def patch_runtime(s):
    s=once(s,'from routing_integrity import canonical_catalog, check_receipts','from routing_integrity import canonical_catalog, check_receipts, ei_chronology_report')
    for name in ('aaq_progress','guarded_complete'):
        a=f'def {name}(contract, observations, trusted_sources, *, events, authorized=False, previous=None, implementer=None, activation_events=(), unified_receipts=None, revalidations=None):'
        s=once(s,a,a[:-2]+', direct_receipts=None):')
    a='        base=_evaluate_frozen(contract,observations,trusted_sources,implementer=implementer,activation_events=activation_events,unified_receipts=unified_receipts,planning=True)'
    s=once(s,a,a+'\n        ei='+REPORT+', complete=False)')
    a='    if base.get(\'reason\') or (base[\'status\']==\'BLOCKED\' and not missing):'
    s=once(s,a,"    if ei is not None and ei['gaps']:\n        global_gap=True; missing|=all_gates\n"+a)
    a='    out=aaq_work(contract,missing,authorized=True,uncertain=bool(uncertain),global_hold=global_gap)'
    s=once(s,a,"    if ei is not None: missing|=set(ei['pending'])\n"+a)
    a="    return out\n\ndef guarded_complete("
    # tolerate the exact source's blank-line count, not arbitrary drift
    if a not in s: a="    return out\n\n\ndef guarded_complete("
    s=once(s,a,"    if ei is not None:\n        out['execution_integrity']=ei\n        if not ei['complete']: out['full_acceptance']='HOLD'\n    return out\n\n\ndef guarded_complete(")
    a='    control=assess(contract,events,authorized=authorized,previous=previous,completion_requested=True,acceptance=base,observations=observations,revalidations=revalidations)'
    s=once(s,a,'    ei='+REPORT+')\n    if ei is not None:\n        base[\'execution_integrity\']=ei\n        if not ei[\'complete\']: base[\'status\']=\'BLOCKED\'\n'+a)
    return s

def prepare(base, out):
    base=Path(base).resolve();out=Path(out).resolve()
    if out.exists() or base==out or base in out.parents or out in base.parents: raise ValueError('fresh separate output required')
    if any(p.is_symlink() for p in base.rglob('*')): raise ValueError('symlink not permitted')
    manifest=json.loads((base/'plugin.json').read_text(encoding='utf-8'))
    if manifest.get('name')!='aegis-unified' or manifest.get('version')!='0.3.1': raise ValueError('wrong base manifest')
    scripts=base/'skills/aegis-entry/scripts'; source={}
    for name,expected in PINS.items():
        data=(scripts/name).read_bytes()
        if sha(data)!=expected: raise ValueError('base source mismatch: '+name)
        source[name]=data.decode('utf-8')
    prior=(HERE/'original_chronology_delta.py.txt').read_text(encoding='utf-8')
    delta=(HERE/'ei002_delta.py.txt').read_text(encoding='utf-8')
    changed={'routing_integrity.py':patch_routing(source['routing_integrity.py'],prior,delta),'strategy.py':patch_strategy(source['strategy.py']),'unified_runtime.py':patch_runtime(source['unified_runtime.py'])}
    for name,body in changed.items(): compile(body,name,'exec')
    shutil.copytree(base,out)
    target=out/'skills/aegis-entry/scripts'
    for name,body in changed.items(): (target/name).write_bytes(body.encode('utf-8'))
    for name in ('test_execution_integrity.py','test_ei002.py','test_ei002_edges.py','test_ei002_integration.py'):
        if (target/name).exists(): raise ValueError('unexpected test collision')
        shutil.copyfile(HERE/name,target/name)
    print(json.dumps({'status':'ISOLATED_DRAFT_ONLY','changed':{n:sha(b.encode('utf-8')) for n,b in changed.items()},'qualification':'NOT_GRANTED'},sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',required=True);p.add_argument('--out',required=True);a=p.parse_args();prepare(a.base,a.out)
