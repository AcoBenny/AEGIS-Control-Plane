"""ACG: bounded observation and single intervention. No host interception or authority.
Use ACP's existing contract, evidence gates and checkpoint; no second budget or journal.
All receipts, strategies and material deltas are caller-reviewed observations.
"""
from strategy import prompt
from ppe import digest, diagnose, hexhash, CAUSES, PHASES
from apm import record

MAX_EVENTS=512
FIELDS={'seq','obligation','strategy','kind','outcome','ref','effect','delta','cause','parents'}
KINDS={'action','write','poll','verify','control'}
OUTCOMES={'FAILED','NO_DELTA','PROGRESS','PENDING','UNCERTAIN','RECONCILED'}

def token(s):
    return isinstance(s,str) and bool(s.strip()) and len(s)<=256

def validate(contract,events):
    p=prompt(contract,'accept')
    gates={x['id'] for x in p.get('acceptance_checklist',[])}|{x['id'] for x in p.get('route_evidence_checklist',[])}
    if not isinstance(events,list) or len(events)>MAX_EVENTS:
        raise ValueError('bounded full trace required')
    refs=set(); deltas=set(); uncertain={}
    for i,e in enumerate(events,1):
        if not isinstance(e,dict) or set(e)!=FIELDS or type(e['seq']) is not int or e['seq']!=i or e['obligation'] not in gates:
            raise ValueError('trace identity or obligation')
        if not all(token(e[k]) for k in ('strategy','ref')) or (e['ref'] in refs or e['ref'] in deltas) or e['kind'] not in KINDS or e['outcome'] not in OUTCOMES or e['cause'] not in CAUSES:
            raise ValueError('invalid or duplicate observation')
        refs.add(e['ref'])
        parents=e['parents']
        if not isinstance(parents,list) or len(parents)>16 or any(type(n) is not int or not 1<=n<i for n in parents) or len(set(parents))!=len(parents):
            raise ValueError('invalid causal references')
        if e['outcome']=='PROGRESS':
            if not token(e['delta']) or e['delta'] in deltas or e['delta'] in refs: raise ValueError('distinct inspected delta required')
            deltas.add(e['delta'])
        elif e['delta'] is not None: raise ValueError('non-progress cannot assert delta')
        if e['effect'] is not None and not token(e['effect']): raise ValueError('invalid effect identity')
        if e['outcome']=='PENDING' and e['kind']!='poll': raise ValueError('pending observation must be polling')
        if e['outcome']=='UNCERTAIN':
            if e['kind']!='write' or not token(e['effect']) or e['effect'] in uncertain: raise ValueError('uncertain write identity')
            uncertain[e['effect']]=e['obligation']
        elif e['outcome']=='RECONCILED':
            if e['kind']!='verify' or uncertain.get(e['effect'])!=e['obligation']: raise ValueError('unmatched reconciliation')
            del uncertain[e['effect']]
        elif e['kind']=='write' and (not token(e['effect']) or e['effect'] in uncertain):
            raise ValueError('write without identity or replay of uncertain effect')
    return p,uncertain

def checkpoint(contract,events):
    validate(contract,events)
    return dict(contract_id=contract['contract_id'],owner_lock=contract['owner_lock'],count=len(events),trace_digest=digest(events))

def retained(contract,events,previous):
    if previous is None:return True
    if not isinstance(previous,dict) or set(previous)!={'contract_id','owner_lock','count','trace_digest'}:return False
    n=previous['count']
    return (previous['contract_id']==contract['contract_id'] and previous['owner_lock']==contract['owner_lock']
            and type(n) is int and 0<=n<=len(events) and previous['trace_digest']==digest(events[:n]))

def assess(contract,events,*,authorized=False,previous=None,completion_requested=False,acceptance=None):
    """Select one control; caller supplies actual reviewed observations, not thoughts."""
    def result(control,reason,**more):
        return dict(control=control,reason=reason,assurance='GUIDED_OBSERVATIONS_ONLY',executed=False,**more)
    if authorized is not True:
        return result('HOLD_AUTHORITY','No observed authorization for affected work.')
    try:
        p,uncertain=validate(contract,events)
        if not retained(contract,events,previous):
            return result('HOLD_CONTINUITY','Prior trace or contract changed; reconcile original checkpoint.')
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):
        return result('HOLD_INVALID_TRACE','Invalid contract or observation trace; do not infer missing evidence.')
    if uncertain:
        return result('RECONCILE_EFFECT','Verify uncertain effect before another affected write.',effects=sorted(uncertain))
    if p.get('status')!='READY_GUIDED':
        return result('HOLD_AFFECTED','Existing ACP contract or routing hold remains binding.',blocked=p.get('blocked_obligations',[]))
    if completion_requested is True and isinstance(acceptance,dict) and acceptance.get('status')=='READY_FOR_REVIEW':
        return result('STOP_READY_FOR_REVIEW','ACP metadata gate is ready; independent/owner acceptance remains separate.')
    # Separate obligations. Progress on another output cannot erase an unresolved loop.
    for gate in sorted({e['obligation'] for e in events}):
        rows=[e for e in events if e['obligation']==gate]
        last=max((i for i,e in enumerate(rows) if e['outcome'] in ('PROGRESS','RECONCILED')),default=-1)
        tail=rows[last+1:]
        fails=[e for e in tail if e['outcome'] in ('FAILED','NO_DELTA')]
        same=[e for e in fails if fails and e['strategy']==fails[-1]['strategy']]
        if len(same)>=2:
            return result('PIVOT_OR_HOLD','Two unchanged failed attempts; inspect cause and use existing ARA/ACE/PPE recovery.',obligation=gate,refs=[e['ref'] for e in same[-2:]])
        if len(fails)>=4:
            ids=[e['strategy'] for e in fails[-4:]]
            if ids[0]==ids[2] and ids[1]==ids[3]:
                return result('PIVOT_OR_HOLD','Alternating failed strategies without material delta.',obligation=gate,refs=[e['ref'] for e in fails[-4:]])
        if len(tail)>=3 and all(e['outcome']=='PENDING' for e in tail[-3:]):
            return result('RECONCILE_PENDING','Bounded polling threshold; inspect external status before continuing.',obligation=gate)
    if completion_requested is True:
        return result('RETRIEVE_REQUIRED_EVIDENCE','Existing acceptance is not ready; preserve all frozen proof kinds and pins.')
    if len(events)>=MAX_EVENTS:
        return result('HOLD_CONTINUITY','Trace bound reached; reconcile at existing checkpoint before continuing.')
    return result('CONTINUE','No active control indicated by supplied observations.')

def diagnose_chain(contract,events,target):
    """Explicit earlier dependencies only; correlation is not proof of cause."""
    validate(contract,events)
    if type(target) is not int or not 1<=target<=len(events):raise ValueError('invalid target')
    by_id={e['seq']:e for e in events}; seen=set(); queue=[target]
    while queue:
        n=queue.pop()
        if n in seen:continue
        seen.add(n);queue.extend(by_id[n]['parents'])
    failures=sorted(n for n in seen if by_id[n]['outcome'] in ('FAILED','NO_DELTA','UNCERTAIN'))
    first=failures[0] if failures else None
    return dict(target=target,earliest_candidate=first,causal_refs=[by_id[n]['ref'] for n in failures],
                cause=by_id[first]['cause'] if first else 'unresolved',assurance='CALLER_OBSERVED_CANDIDATE_ONLY')

def draft_lesson(contract,events,target,*,task_class,phase,dependencies,reviewed=False,evidence_mode='UNKNOWN'):
    """Build existing APM draft and PPE diagnosis, never write or promote a rule."""
    if reviewed is not True or evidence_mode!='REAL' or phase not in PHASES or not token(task_class) or not isinstance(dependencies,list) or not 1<=len(dependencies)<=128 or not all(hexhash(x) for x in dependencies) or len(set(dependencies))!=len(dependencies):
        raise ValueError('reviewed real evidence and pinned dependencies required')
    chain=diagnose_chain(contract,events,target)
    if chain['earliest_candidate'] is None:raise ValueError('observed failure required')
    e=events[chain['earliest_candidate']-1]; lock=contract['locked']
    obs=dict(contract_id=contract['contract_id'],revision=lock['revision'],phase=phase,obligation_id=e['obligation'],
             receipt=e['ref'],delta='no inspected material delta',cause=e['cause'],material_change=False)
    diagnosis=diagnose(obs)
    scope=dict(project=lock['project'],task_class=task_class,version=lock['revision'],phase=phase)
    # No raw trace, user content or executable rule is stored.
    lesson='ACG reviewed failure candidate: '+e['cause']+'; '+diagnosis['action']+'. Inspect scoped receipts before reuse.'
    r=record('procedural',scope,lesson,chain['causal_refs'],dependencies=sorted(dependencies),privacy='private')
    return dict(status='DRAFT_UNTRUSTED',record=r,diagnosis=diagnosis,chain=chain,persisted=False,authority='NONE')

def draft_evolution(contract,*,scope,problem,metric,slot,change,run,receipt,dependencies,plan,runs,reviewed=False,evidence_mode='UNKNOWN'):
    """Reuse PPE paired gate and AEE observation constructor. Never reserve or publish."""
    from ppe import evaluate
    from aee_observer import observation_record
    if reviewed is not True or evidence_mode!='REAL' or scope.get('project')!=contract['locked']['project'] or scope.get('version')!=contract['locked']['revision']:
        raise ValueError('real reviewed matching scope required')
    acceptance=prompt(contract,'accept')
    frozen={x['id'] for x in acceptance.get('acceptance_checklist',[])}|{x['id'] for x in acceptance.get('route_evidence_checklist',[])}
    if acceptance.get('status')!='READY_GUIDED' or not frozen or set(plan.get('requirements',[]))!=frozen or plan.get('baseline_hash')!=digest(prompt(contract,scope['phase'])):
        raise ValueError('comparison must preserve exact compiled prompt and all frozen obligations')
    if plan.get('owner_lock')!=contract['owner_lock'] or plan.get('candidate_hash')!=change:
        raise ValueError('paired comparison not bound to candidate and owner')
    comparison=evaluate(plan,runs)
    if comparison['status']!='READY_FOR_OWNER_REVIEW':
        return dict(status='HOLD',comparison=comparison,persisted=False)
    matched=next((r for r in runs if r.get('arm')=='candidate' and digest(r)==run and digest(r.get('run_receipt'))==receipt),None)
    if matched is None:
        raise ValueError('observation must reference inspected candidate run metadata')
    baseline=next(r for r in runs if r['case']==matched['case'] and r['arm']=='baseline')
    if metric not in ('completion','repeats','owner_interventions','actions') or not (matched['metrics'][metric]>baseline['metrics'][metric] if metric=='completion' else matched['metrics'][metric]<baseline['metrics'][metric]):
        return dict(status='HOLD',comparison=comparison,persisted=False,reason='No gain for selected metric in referenced pair')
    r=observation_record(scope,problem=problem,metric=metric,slot=slot,change=change,run=run,receipt=receipt,dependencies=dependencies)
    return dict(status='DRAFT_UNTRUSTED',record=r,comparison=comparison,persisted=False)
