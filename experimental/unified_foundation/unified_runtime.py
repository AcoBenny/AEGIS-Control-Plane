"""Adapter for one ACP coordinator. Observations and receipts are caller data."""
import copy
from routing_integrity import canonical_catalog, check_receipts

def normalize(visible, dynamic, unified):
    if not isinstance(unified,dict) or not {'registry','catalog'}<=set(unified)<={'registry','catalog','proof_kinds','independent'}:
        raise ValueError('reviewed unified registry and observed catalog required')
    normalized=canonical_catalog(unified['registry'],unified['catalog'],visible)
    kinds=unified.get('proof_kinds',{}); independent=unified.get('independent',[])
    if not isinstance(kinds,dict) or not all(isinstance(k,str) and isinstance(v,str) for k,v in kinds.items()): raise ValueError('invalid frozen proof kinds')
    if not isinstance(independent,list) or not all(isinstance(g,str) and g for g in independent): raise ValueError('invalid independent gates')
    normalized['proof_kinds']=copy.deepcopy(kinds); normalized['independent']=sorted(set(independent))
    d=copy.deepcopy(dynamic)
    if d is not None:
        d['catalog']=normalized['catalog']
        # A physical pin may resolve only to that observed copy. If the host
        # selected another copy or the alias is unreviewed, keep the exact pin
        # unresolved; the existing DCR then blocks the obligation.
        inverse={p:c for c,p in normalized['physical'].items()}
        for intent in d['intents']:
            pin=intent.get('required_skill')
            if pin in inverse and pin!=inverse[pin]:
                intent['required_skill']=inverse[pin]
                intent['_physical_pin']=pin
        # Keep the original requested physical identity in the frozen binding;
        # DCR accepts only its established schema.
        normalized['physical_pins']={i['gate']:i.pop('_physical_pin') for i in d['intents'] if '_physical_pin' in i}
    return normalized,d

def bind(result, normalized, registry):
    entries={e['id']:e for e in registry}
    bindings={}
    for gate,skill in result['route']['assignments'].items():
        physical=normalized['physical'].get(skill)
        if skill in entries and physical and physical!=skill:
            bindings[gate]={'id':skill,'physical_id':physical,'revision':entries[skill]['revision']}
    result['unified_routing']={'bindings':bindings,'holds':normalized['holds'],
        'physical':normalized['physical'],'physical_pins':normalized.get('physical_pins',{}),'proof_kinds':normalized['proof_kinds'],'independent':normalized['independent'],'assurance':'CALLER_REVIEWED_METADATA_ONLY'}
    if 'dynamic' in result:
        result['dynamic']['unified_bindings']=copy.deepcopy(bindings)
    return result

def receipt_gaps(revision,required,observations,kinds,independent,dynamic,unified_routing,unified_receipts):
    """Add checks, never replace baseline qualification. Use frozen compiler route."""
    embedded=(dynamic or {}).get('unified_bindings')
    if unified_routing is None:
        if embedded or unified_receipts: return ['UNIFIED_ROUTE_REQUIRED']
        return []
    bindings=unified_routing.get('bindings')
    if not isinstance(bindings,dict) or not set(bindings)<=set(required):
        return ['INVALID_UNIFIED_BINDINGS']
    if embedded is not None and bindings!=embedded:
        return ['UNIFIED_BINDINGS_CHANGED']
    receipts=unified_receipts or {}
    if set(receipts)!=set(bindings): return ['UNIFIED_RECEIPTS_MISSING_OR_EXTRA']
    plan={}; events=[]; outputs=[]
    for gate,b in bindings.items():
        row=receipts[gate]
        kind=kinds.get(gate)
        if not kind or not isinstance(row,dict): return ['UNIFIED_FROZEN_PROOF_REQUIRED:'+gate]
        plan[gate]=dict(b,task_revision=revision,attempt=row.get('attempt'),proof_kind=kind,independent=gate in independent)
        events.extend(row.get('events',[]))
        out=row.get('output',{})
        if out.get('ref')!=observations.get(gate,{}).get('ref'):
            return ['UNIFIED_OUTPUT_MISMATCH:'+gate]
        if gate in independent and out.get('reviewer')!=observations.get(gate,{}).get('source'):
            return ['UNIFIED_REVIEWER_MISMATCH:'+gate]
        outputs.append(out)
    frozen={g:dict(required_skill=p['id'],proof_kind=p['proof_kind'],independent=p['independent']) for g,p in plan.items()}
    return check_receipts(plan,events,outputs,required=frozen)

def complete_frozen(contract,observations,trusted_sources,*,implementer=None,activation_events=(),unified_receipts=None):
    """Single acceptance entry for a unified compiled route; delegates to ACP."""
    from strategy import prompt
    from discovery import completion,PROOF_KINDS
    p=prompt(contract,'accept')
    if p.get('status')!='READY_GUIDED':
        return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','reason':'COMPILED_CONTRACT_NOT_READY'}
    route=contract.get('routing',{}); u=route.get('unified_routing')
    if not isinstance(u,dict):
        return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','reason':'FROZEN_UNIFIED_ROUTE_REQUIRED'}
    gates=set(route['route']['assignments'])|set(route['route']['blocked'])
    required=gates|{r['id'] for r in p['acceptance_checklist']}
    kinds=dict(p.get('required_kinds',{}))
    d=route.get('dynamic')
    dyn={g:r['proof_kind'] for g,r in (d or {}).get('requirements',{}).items()}
    for g,k in {**u.get('proof_kinds',{}),**dyn}.items():
        if g not in required or k not in PROOF_KINDS or (g in kinds and kinds[g]!=k) or (g in u.get('proof_kinds',{}) and u['proof_kinds'][g]!=k):
            return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','reason':'FROZEN_PROOF_CONFLICT'}
        kinds[g]=k
    if not set(u['bindings'])<=set(kinds):
        return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','reason':'FROZEN_ALIAS_PROOF_KIND_MISSING'}
    independent=set(u.get('independent',[]))|({'review'}&gates)
    if not independent<=required:
        return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','reason':'INDEPENDENT_GATE_MISMATCH'}
    return completion(p['revision'],required,observations,trusted_sources,route['route']['blocked'],
        independent=independent,implementer=implementer,required_kinds=kinds,dynamic=d,
        activation_events=activation_events,unified_routing=u,unified_receipts=unified_receipts)
