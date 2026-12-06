"""AEGIS-044: pure advisory decisions; caller observations are not authenticated.
No dispatch, authority, persistence, cost reservation, or acceptance is performed.
"""
from copy import deepcopy
from math import isfinite
import hashlib
import json

EFFORT = ('low', 'medium', 'high', 'xhigh')
PHASES = ('pre', 'execute', 'correct', 'accept')
ROLES = ('direct', 'architect', 'executor', 'verifier')
HOSTS = ('web', 'local', 'api', 'hybrid', 'unknown')


def need(ok, message):
    if not ok:
        raise ValueError(message)


def exact(obj, keys):
    need(type(obj) is dict and set(obj) == set(keys.split()), 'invalid fields')


def string(x):
    return type(x) is str and bool(x.strip()) and len(x) <= 512


def num(x):
    return type(x) in (int, float) and isfinite(x) and x >= 0


def boolean(x):
    return type(x) is bool


def strs(x):
    return type(x) is list and all(string(i) for i in x) and len(x) == len(set(x))


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def result(code, reason, **kw):
    return dict(decision=code, reason=reason, assurance='GUIDED_ONLY', dispatch='NOT_RUN', acceptance='NOT_VERIFIED', **kw)


def pin(prompt):
    return {k: prompt[k] for k in ('owner_lock', 'contract_id', 'revision', 'phase')}


def assess(prompt, obs):
    """Use only the frozen phase output, reviewed host observations and eligible IDs.
    Caller must independently check permission, freshness and actual cost/identity.
    Invalid inputs HOLD, not an implicit authorization to use another provider.
    """
    if type(prompt) is not dict or prompt.get('status') != 'READY_GUIDED' or prompt.get('blocked_obligations'):
        return result('HOLD_AFFECTED', 'existing contract or routed obligations on hold')
    try:
        exact(obs, 'schema binding host role complexity risk dependencies_ready capabilities required_caps model_pin minimum_effort write_scope approved_write_scope current native_selection remote_allowed private_input independent_required implementer_identity attempt_ref budget candidates')
        need(obs['schema'] == 1 and type(obs['schema']) is int, 'schema')
        if obs['binding'] != pin(prompt):
            return result('RECONCILE', 'contract/revision/phase changed')
        need(obs['host'] in HOSTS and obs['role'] in ROLES, 'host/role')
        need(obs['complexity'] in ('simple','complex') and obs['risk'] in ('low','high'), 'complexity/risk')
        for k in ('dependencies_ready','native_selection','remote_allowed','private_input','independent_required'):
            need(boolean(obs[k]), k)
        need(string(obs['attempt_ref']) and (obs['implementer_identity'] is None or string(obs['implementer_identity'])), 'attempt/reviewer identity')
        need(strs(obs['capabilities']) and strs(obs['required_caps']), 'capabilities')
        need(strs(obs['write_scope']) and strs(obs['approved_write_scope']), 'write scope')
        if not set(obs['write_scope']) <= set(obs['approved_write_scope']):
            return result('HOLD_AFFECTED','write scope exceeds reviewed approval')
        if obs['role'] in ('architect','verifier') and obs['write_scope']:
            return result('HOLD_AFFECTED','read-only role has writable scope')
        if obs['role']=='executor' and not obs['write_scope']:
            return result('HOLD_AFFECTED','bounded executor scope absent')
        need(obs['model_pin'] is None or string(obs['model_pin']), 'pin')
        need(obs['minimum_effort'] in EFFORT, 'effort')
        exact(obs['current'], 'id effort receipt')
        cur=obs['current']
        need(cur['id'] is None or string(cur['id']), 'current model')
        need(cur['effort'] is None or cur['effort'] in EFFORT, 'current effort')
        need(cur['receipt'] is None or string(cur['receipt']), 'current receipt')
        b=obs['budget']; exact(b,'unit remaining fresh receipt')
        need(string(b['unit']) and boolean(b['fresh']) and (b['remaining'] is None or num(b['remaining'])) and (b['receipt'] is None or string(b['receipt'])), 'budget')
        need(type(obs['candidates']) is list and len(obs['candidates']) <= 128, 'candidate list')
        seen=set(); eligible=[]; rejected=[]
        floor=max(EFFORT.index(obs['minimum_effort']), 2 if obs['risk']=='high' else 1 if obs['complexity']=='complex' else 0)
        for c in obs['candidates']:
            exact(c,'id effort location capabilities available authorized fresh receipt cost unit cost_kind independent_identity')
            need(string(c['id']) and c['effort'] in EFFORT and c['location'] in ('local','remote') and strs(c['capabilities']), 'candidate identity')
            key=(c['id'],c['effort']); need(key not in seen,'duplicate candidate'); seen.add(key)
            need(all(boolean(c[k]) for k in ('available','authorized','fresh')), 'candidate flags')
            need(c['receipt'] is None or string(c['receipt']), 'candidate receipt')
            need(c['cost'] is None or num(c['cost']), 'cost')
            need(string(c['unit']) and c['cost_kind'] in ('estimated','measured','unknown'), 'cost kind')
            need(c['independent_identity'] is None or string(c['independent_identity']), 'review identity')
            why=[]
            if not (c['available'] and c['authorized'] and c['fresh'] and c['receipt']): why.append('unqualified availability/authorization')
            if obs['model_pin'] is not None and c['id']!=obs['model_pin']: why.append('pinned model')
            if not set(obs['required_caps']) <= set(c['capabilities']): why.append('missing capability')
            if EFFORT.index(c['effort'])<floor: why.append('effort floor')
            if c['location']=='remote' and (not obs['remote_allowed'] or obs['private_input']): why.append('remote data boundary')
            if obs['independent_required'] and (not c['independent_identity'] or not obs['implementer_identity'] or c['independent_identity']==obs['implementer_identity']): why.append('independent reviewer unobserved')
            if not (b['fresh'] and b['receipt'] and b['remaining'] is not None and c['cost'] is not None and c['unit']==b['unit'] and c['cost_kind']!='unknown' and c['cost']<=b['remaining']): why.append('budget unqualified')
            if why: rejected.append({'id':c['id'],'effort':c['effort'],'reasons':why})
            else: eligible.append(c)
        if not obs['dependencies_ready']:
            return result('HOLD_AFFECTED','dependencies unready')
        if not set(obs['required_caps']) <= set(obs['capabilities']) and not eligible:
            return result('HOLD_AFFECTED','required capability unavailable',rejected=rejected)
        # Never claim exact model or independent review from a label alone.
        verified_current=cur['id'] is not None and cur['effort'] is not None and cur['receipt'] is not None
        direct_ok=(not obs['independent_required'] and set(obs['required_caps'])<=set(obs['capabilities']) and (obs['model_pin'] is None or (verified_current and cur['id']==obs['model_pin'])) and (verified_current and EFFORT.index(cur['effort'])>=floor or obs['model_pin'] is None and floor==0))
        if obs['role']=='direct' and obs['complexity']=='simple' and obs['risk']=='low' and direct_ok:
            return result('DIRECT','no delegation overhead justified',selected=deepcopy(cur) if verified_current else None)
        if obs['host'] in ('web','unknown') or not obs['native_selection']:
            if obs['model_pin'] is not None and not direct_ok or obs['independent_required']:
                return result('HOLD_AFFECTED','native selection or independent reviewer unavailable')
            if not set(obs['required_caps']) <= set(obs['capabilities']):
                return result('HOLD_AFFECTED','required capability unavailable on current host')
            # A confirmed insufficient effort cannot pass on a non-switching host.
            # Explicit elevated minima and high risk require observed sufficiency.
            # Unknown ordinary guided effort is only advisory, never model proof.
            if verified_current and EFFORT.index(cur['effort']) < floor:
                return result('HOLD_AFFECTED','observed effort below required floor',required_effort=EFFORT[floor])
            if not verified_current and (obs['minimum_effort']!='low' or obs['risk']=='high'):
                return result('HOLD_AFFECTED','required effort unverified on current host',required_effort=EFFORT[floor])
            return result('DIRECT','current host only; no model/effort change asserted; model-specific proof remains unresolved when unobserved',selected=deepcopy(cur) if verified_current else None,recommended_effort=EFFORT[floor],model_specific_proof='NOT_VERIFIED')
        if not eligible:
            return result('HOLD_AFFECTED','no qualified route',rejected=rejected)
        best=min(eligible,key=lambda c:(c['cost'], EFFORT.index(c['effort']), c['id']))
        return result('ROUTE_PROPOSAL','eligible candidate; verify actual host receipt before any model-specific proof',selected=deepcopy(best),binding=pin(prompt),attempt_ref=obs['attempt_ref'],role=obs['role'],write_scope=deepcopy(obs['write_scope']),obligations=deepcopy(prompt.get('route_evidence_checklist',[])),rejected=rejected)
    except (ValueError,TypeError,KeyError,OverflowError) as e:
        return result('HOLD_AFFECTED','invalid or incomplete observation',missing=str(e))


def escalation(prompt, event, prior):
    """Read-only correction advice. Prior history supplied from existing checkpoint.
    Does not increment ACE budget or create a journal. Caller reconciles first.
    """
    if type(prompt) is not dict or prompt.get('status')!='READY_GUIDED': return result('HOLD_AFFECTED','existing contract hold')
    try:
        exact(event,'binding strategy attempt evidence cause changed idempotent uncertain_effect spent unit continuation native_switch handoff_authorized worker_role')
        exact(prior,'binding attempts spent unit seen')
        binding=pin(prompt)
        # Across phases, original revision/owner must stay pinned; same phase for this correction receipt.
        if event['binding']!=binding or prior['binding']!=binding: return result('RECONCILE','checkpoint binding changed')
        need(string(event['strategy']) and string(event['evidence']) and string(event['unit']), 'event identity')
        need(type(event['attempt']) is int and event['attempt']>=1 and type(prior['attempts']) is dict and all(string(k) and type(v) is int and 1<=v<=2 for k,v in prior['attempts'].items()),'attempt history')
        need(strs(prior['seen']) and num(event['spent']) and num(prior['spent']), 'history')
        need(all(boolean(event[k]) for k in ('changed','idempotent','uncertain_effect','continuation','native_switch','handoff_authorized')), 'flags')
        if event['unit']!=prior['unit'] or event['spent']<prior['spent']: return result('RECONCILE','budget unit or spent history drift')
        if event['evidence'] in prior['seen'] or event['attempt']!=prior['attempts'].get(event['strategy'],0)+1: return result('RECONCILE','duplicate or stale attempt')
        if event['worker_role']!='coordinator': return result('HOLD_AFFECTED','worker cannot dispatch')
        if event['uncertain_effect']: return result('RECONCILE','inspect external effect before replay')
        cause=event['cause']; need(cause in ('transient','implementation','premise','capability','budget','authority','unknown'), 'cause')
        if cause in ('budget','authority','unknown'): return result('HOLD_AFFECTED','resolve '+cause+' without replay')
        if event['attempt']>=2: return result('HOLD_AFFECTED','existing per-strategy attempt ceiling reached')
        if not event['changed']: return result('HOLD_AFFECTED','no material change')
        if cause=='transient' and not event['idempotent']: return result('RECONCILE','retry not proved idempotent')
        action={'transient':'RETRY_PROPOSAL','implementation':'REPAIR_PROPOSAL','premise':'REPLAN_PROPOSAL','capability':'ESCALATE_PROPOSAL'}[cause]
        if cause=='capability' and not (event['continuation'] and (event['native_switch'] or event['handoff_authorized'])):
            return result('HOLD_AFFECTED','no qualified context-preserving transition')
        return result(action,'coordinator must recheck existing authority, budget and evidence',binding=binding,spent=event['spent'],unit=event['unit'],attempt=event['attempt'],strategy=event['strategy'],evidence=event['evidence'])
    except (ValueError,TypeError,KeyError,OverflowError) as e:
        return result('HOLD_AFFECTED','invalid correction observation',missing=str(e))


def model_receipt(proposal, actual):
    """Metadata comparison only, not host authentication or review acceptance."""
    try:
        exact(actual,'binding attempt_ref id effort receipt observed independent_identity')
        need(proposal['decision']=='ROUTE_PROPOSAL' and actual['binding']==proposal['binding'] and actual['attempt_ref']==proposal['attempt_ref'] and actual['observed'] is True and string(actual['receipt']), 'unobserved or wrong binding')
        s=proposal['selected']
        need(actual['receipt']!=s['receipt'], 'availability receipt is not execution evidence')
        need(actual['id']==s['id'] and actual['effort']==s['effort'], 'actual model/effort mismatch')
        need(s['independent_identity'] is None or actual['independent_identity']==s['independent_identity'], 'reviewer mismatch')
        return result('RESULT_OBSERVED','caller-reported metadata match; existing proof gate remains mandatory',receipt=actual['receipt'])
    except (ValueError,TypeError,KeyError) as e:
        return result('HOLD_AFFECTED','model-specific evidence unresolved',missing=str(e))


def evolution_observation(proposal, actual, metrics):
    """Prepare untrusted, redacted metadata for existing APM/PPE review.
    Caller must supply actual receipts and independently review proof/privacy.
    No APM write, candidate promotion, or metric inference is performed.
    """
    receipt=model_receipt(proposal,actual)
    if receipt['decision']!='RESULT_OBSERVED':
        return result('HOLD_AFFECTED','model evidence unresolved')
    try:
        exact(metrics,'task_class outcome time_ms cost cost_unit cost_receipt quality_receipt transfer_ms reviewed redacted')
        need(string(metrics['task_class']) and metrics['outcome'] in ('complete','partial','failed','hold'), 'task/outcome')
        need(metrics['reviewed'] is True and metrics['redacted'] is True, 'review/privacy prerequisite')
        need(num(metrics['time_ms']) and num(metrics['transfer_ms']), 'time')
        need(metrics['cost'] is None or num(metrics['cost']), 'cost')
        need(string(metrics['cost_unit']) and (metrics['cost_receipt'] is None or string(metrics['cost_receipt'])) and string(metrics['quality_receipt']), 'receipt')
        need(metrics['cost'] is None or metrics['cost_receipt'] is not None, 'observed cost needs evidence')
        # Avoid copying prompt, worker prose or resource estimates as actual measurements.
        return result('DRAFT_UNTRUSTED','submit to existing scoped APM/PPE/AEE review; no storage or promotion',observation={'binding':deepcopy(proposal['binding']),'attempt_ref':proposal['attempt_ref'],'model_id':actual['id'],'effort':actual['effort'],'model_receipt':actual['receipt'],'metrics':deepcopy(metrics)})
    except (ValueError,TypeError,KeyError,OverflowError) as e:
        return result('HOLD_AFFECTED','incomplete reviewed observation',missing=str(e))
