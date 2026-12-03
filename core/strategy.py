"""Contextual, advisory contract compiler. No external calls or authority.
Owner fields and observations must be obtained and checked by the caller.
A hash identifies a snapshot; it does not authenticate approval or evidence.
"""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

from discovery import assess
from arsenal import select as select_arsenal

FIELDS = ('project','objective','milestone','revision','requirements','allowed','protected','budget')
PHASES = ('pre','execute','correct','accept')
# Local adaptations of complementary AoA methods; not extra skill profiles.
# Explicit needs are selected by the caller from the grounded project briefing.
LENSES = {
    'idea_stress': ('brainstorm','strategic_bet'),
    'perspective_relay': ('brainstorm','strategic_bet','multiple_perspectives'),
    'context_bridge': ('context_recovery','ambiguous_project'),
    'decision_memory': ('unstructured_briefing','material_decisions'),
    'attention_triage': ('stalled','prioritization'),
    'html_variants': ('html_alternatives',),
}
NEEDS = frozenset(n for values in LENSES.values() for n in values)


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def strings(value, label):
    if not isinstance(value, (list, tuple, set, frozenset)) or any(not isinstance(s,str) or not s.strip() for s in value):
        raise ValueError('invalid '+label)
    return sorted(set(value))


def select_lenses(needs=()):
    requested = set(strings(needs, 'strategy needs'))
    if not requested <= NEEDS:
        raise ValueError('unknown strategy need')
    return [lens for lens, triggers in LENSES.items() if requested.intersection(triggers)]


def compile_contract(owner, report, observed, previous=None, *, needs=(), arsenal_requests=(), arsenal_limit=4):
    if not isinstance(owner,dict) or not isinstance(report,dict):
        raise ValueError('owner and report must be objects')
    for key in FIELDS:
        if key not in owner: raise ValueError('missing owner field: '+key)
    for key in ('project','objective','milestone','revision'):
        if not isinstance(owner[key],str) or not owner[key].strip(): raise ValueError('invalid '+key)
    if type(owner['budget']) is not int or owner['budget']<0: raise ValueError('invalid owner budget')
    for key in ('allowed','protected'):
        if not isinstance(owner[key],list): raise ValueError('invalid '+key)
        strings(owner[key],key)
    reqs=owner['requirements']
    if not isinstance(reqs,list) or not reqs: raise ValueError('empty requirements')
    if any(not isinstance(r,dict) or not all(isinstance(r.get(k),str) and r[k].strip() for k in ('id','instruction','evidence')) or r.get('trigger') not in PHASES or not isinstance(r.get('resource'),str) for r in reqs): raise ValueError('invalid requirement')
    if len({r['id'] for r in reqs})!=len(reqs): raise ValueError('duplicate requirement ID')
    locked=copy.deepcopy({k:owner[k] for k in FIELDS})
    lock=digest(locked)
    if previous is not None:
        if not isinstance(previous,dict) or not isinstance(previous.get('locked'),dict) or previous.get('owner_lock')!=digest(previous['locked']):
            raise ValueError('invalid previous snapshot metadata')
        if previous['owner_lock'] != lock:
            return {'status':'OWNER_CHANGE_REQUIRED','owner_lock':previous['owner_lock'],'assurance':'GUIDED_ONLY'}
    observed=set(strings(observed,'observed resources'))
    rules=[{'id':'R-'+r['id'],'trigger':r['trigger'],'instruction':r['instruction'],'evidence':r['evidence'],'resource':r['resource'],'mandatory':True} for r in reqs]
    needed={r['resource'] for r in rules if r['resource']}
    active=sorted(needed & observed)
    missing=sorted(needed-observed)
    conflicts=sorted(k for k in FIELDS if k in report and report[k]!=owner[k])
    future=sorted(set(strings(report.get('future_resources',[]),'future resources'))-observed)
    selected=set(strings(report.get('selected_resources',[]),'selected resources'))
    status='RECONCILE' if conflicts else 'PARTIAL_HOLD' if missing else 'READY_GUIDED'
    result={'status':status,'owner_lock':lock,'locked':locked,'rules':rules,'active':active,'missing':missing,'future':future,'conflicts':conflicts,'selected_observed':sorted(selected&observed),'selected_unverified':sorted(selected-observed),'lenses':select_lenses(needs),'assurance':'GUIDED_ONLY'}
    chosen=select_arsenal(arsenal_requests,limit=arsenal_limit)
    if chosen:
        result['arsenal']=chosen
    result['contract_id']=digest(result)
    return result


def compile_strategy(owner, report, observed, routing, caps, previous=None, *, needs=(), arsenal_requests=(), arsenal_limit=4):
    """Use existing router, not an additional competing authority.
    routing is reviewed caller input for discovery.assess excluding caps.
    No route assignment or perspective counts as executed work or independent QA.
    """
    result=compile_contract(owner, report, observed, previous, needs=needs, arsenal_requests=arsenal_requests, arsenal_limit=arsenal_limit)
    if result['status']=='OWNER_CHANGE_REQUIRED': return result
    route=assess(caps=caps, **routing)
    result['routing']=route
    if route['route']['blocked'] and result['status']=='READY_GUIDED': result['status']='PARTIAL_HOLD'
    result.pop('contract_id')
    result['contract_id']=digest(result)
    return result


def prompt(contract,phase, *, compact=False):
    if type(compact) is not bool: raise ValueError('invalid compact flag')
    if phase not in PHASES: raise ValueError('unknown phase')
    if 'rules' not in contract: return {'status':contract['status'],'directive':'STOP affected action: reconcile owner revision before proceeding.','assurance':'GUIDED_ONLY'}
    if contract.get('contract_id') != digest({k:v for k,v in contract.items() if k!='contract_id'}):
        raise ValueError('invalid contract snapshot metadata')
    if contract.get('owner_lock') != digest(contract['locked']):
        raise ValueError('invalid owner lock metadata')
    rules=[r for r in contract['rules'] if r['trigger']==phase]
    directive={
        'RECONCILE':'Hold affected actions; reconcile briefing conflicts with the approved contract.',
        'PARTIAL_HOLD':'Hold affected actions and acceptance; continue authorized independent work.',
        'READY_GUIDED':'Apply relevant rules and verify actual evidence; this is not acceptance or authorization.',
    }[contract['status']]
    if phase=='accept': directive+=' Check every frozen obligation using the existing evidence gate; do not self-certify.'
    if phase=='correct': directive+=' Reuse valid evidence and pivot on demonstrated stalls; do not change locked owner fields.'
    output={'contract_id':contract['contract_id'],'phase':phase,'status':contract['status'],'objective':contract['locked']['objective'],'milestone':contract['locked']['milestone'],'allowed':contract['locked']['allowed'],'protected':contract['locked']['protected'],'budget':contract['locked']['budget'],'rules':[dict(r,availability='BLOCKED' if r['resource'] in contract['missing'] else 'AVAILABLE') for r in rules],'unresolved':contract['conflicts'],'missing_resources':contract['missing'],'blocked_obligations':contract.get('routing',{}).get('route',{}).get('blocked',[]),'lenses':contract['lenses'] if phase=='execute' else [],'directive':directive,'assurance':'GUIDED_ONLY'}
    output['owner_lock']=contract['owner_lock']
    output['revision']=contract['locked']['revision']
    output['arsenal_policy']='OFFLINE_ARSENAL: no external model/API, source fetch, telemetry or installation for method use; no permission grants.'
    if phase=='accept':
        # The phase filter is useful for action prompts, but acceptance must see
        # every frozen requirement, including those from previous phases.
        output['acceptance_checklist']=[dict(r,availability='BLOCKED' if r['resource'] in contract['missing'] else 'AVAILABLE') for r in contract['rules']]
    if contract.get('arsenal'):
        cards=contract['arsenal']
        overlays=[c for c in cards if c.get('offline_arsenal')]
        if phase in ('pre','execute'):
            methods=[c for c in cards if not c.get('offline_arsenal') or phase in c['phases']]
            output['arsenal']=[c['id'] for c in methods] if compact else methods
            if compact and methods: output['method_lookup']='Read only the exact card needed for the current decision before applying it.'
        else:
            output['arsenal']=[c['id'] for c in cards]
            if overlays:
                output['phase_methods']=[c for c in overlays if phase in c['phases']]
        if overlays:
            output['arsenal_ids']=[c['id'] for c in cards]
        output['arsenal_note']='Advisory only; use existing owner skills and actual evidence. Merge distinct steps; never expand scope, satisfy mandatory review, or change acceptance obligations.'
    return copy.deepcopy(output)



_PACKET_FIELDS = {'role','recipient','result','reason','obligations','refs','max_reads'}
_OBSERVATION_FIELDS = {'owner_authorized','available','authorized_inputs','implementer'}
_OPAQUE_REF = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}')


def specialist_packet(contract, request=None, observations=None):
    """Prepare a local read-only review proposal; not a host adapter or proof of approval.

    Only use caller-verified observations. A packet is never sent by ACP.
    Recheck the recipient, references and all fields before any separate handoff.
    """
    pre = prompt(contract, 'pre', compact=True)
    state = pre['status']
    out = {'decision':'KEEP_DIRECT','status':state,'assurance':'GUIDED_ONLY','dispatched':False}
    if state != 'READY_GUIDED':
        return {**out, 'decision':'HOLD_AFFECTED',
                'reason':'Reconcile the affected scope or missing prerequisite; keep other authorized local work separate.',
                'blocked':pre.get('blocked_obligations', []), 'missing':pre.get('missing_resources', [])}
    if request is None:
        return out
    if not isinstance(request,dict) or set(request) != _PACKET_FIELDS:
        raise ValueError('invalid specialist request')
    if not isinstance(observations,dict) or set(observations) != _OBSERVATION_FIELDS:
        raise ValueError('caller observations required')
    role,recipient=request['role'],request['recipient']
    if role not in ('specialist','independent_review') or not isinstance(recipient,str) or not _OPAQUE_REF.fullmatch(recipient):
        raise ValueError('invalid specialist role or recipient')
    for key in ('result','reason'):
        if not isinstance(request[key],str) or not request[key].strip() or len(request[key])>240:
            raise ValueError('short result and reason required')
    if type(request['max_reads']) is not int or not 1<=request['max_reads']<=8:
        raise ValueError('read cap outside 1..8')
    obligations=strings(request['obligations'],'packet obligations')
    refs=strings(request['refs'],'packet input refs')
    if not (1<=len(obligations)<=4 and 1<=len(refs)<=6) or any(
            len(request[k])!=len(v) or not all(_OPAQUE_REF.fullmatch(s) for s in v)
            for k,v in (('refs',refs),('obligations',obligations))):
        raise ValueError('bounded unique opaque references required')
    proof = {r['id']:r['evidence'] for r in contract['rules']}
    if any(k not in proof for k in obligations):
        raise ValueError('obligation outside frozen contract')
    available=strings(observations['available'],'observed available recipients')
    authorized_inputs=observations['authorized_inputs']
    if not isinstance(authorized_inputs,dict):
        raise ValueError('recipient-scope mapping required')
    allowed_refs=set(strings(authorized_inputs.get(recipient,[]),'recipient input refs'))
    implementer=observations['implementer']
    if (observations['owner_authorized'] is not True or recipient not in available or not set(refs)<=allowed_refs
            or (role=='independent_review' and (not isinstance(implementer,str)
                or not _OPAQUE_REF.fullmatch(implementer) or recipient==implementer))):
        return {**out,'decision':'HOLD_AFFECTED','reason':'Recipient, exact inputs, permission or reviewer separation is not established.'}
    return {**out,'decision':'PROPOSAL_ONLY','packet':{
        'recipient':recipient,'role':role,'owner_lock':contract['owner_lock'],'revision':pre['revision'],
        'result':request['result'],'reason':request['reason'],'refs':refs,
        'required_proof':{k:proof[k] for k in obligations},'max_reads':request['max_reads'],'cost_cap':0,
        'constraints':'Review only designated references. No writes, remote calls, spend or further delegation. Stop when the result is supported, a required ref is inaccessible or the read cap is reached.',
        'return':'Result, evidence references, unverified claims and blockers.',
        'grants_authority':False,'independent_review_complete':False}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path,help='Reviewed owner, report, observed, routing (optional), needs (optional), previous (optional)')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--phase',choices=PHASES)
    mode.add_argument('--specialist-packet',type=Path,help='Reviewed request/observations JSON; local proposal only')
    p.add_argument('--compact',action='store_true',help='Use advisory card references in pre/execute phase output')
    a=p.parse_args()
    if a.compact and not a.phase: p.error('--compact requires --phase')
    data=json.loads(a.input.read_text(encoding='utf-8'))
    if 'routing' in data:
        caps=json.loads(Path(__file__).with_name('routes.json').read_text(encoding='utf-8'))
        result=compile_strategy(caps=caps,**data)
    else:
        result=compile_contract(**data)
    if a.specialist_packet:
        packet_data=json.loads(a.specialist_packet.read_text(encoding='utf-8'))
        result=specialist_packet(result,**packet_data)
    elif a.phase:
        result=prompt(result,a.phase,compact=a.compact)
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))

if __name__=='__main__': main()
