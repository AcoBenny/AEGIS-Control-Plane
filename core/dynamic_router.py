"""DCR candidate: caller-reviewed semantic obligations; no host interception or authority."""
import re
import unicodedata
import hashlib

GATE = re.compile(r'cap:[a-z][a-z0-9_]{0,63}\Z')
ID = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z')
BODY = re.compile(r'[0-9a-f]{64}\Z')

def valid_text(value):
    return isinstance(value, str) and bool(value.strip())

def terms(text):
    return set(re.findall(r'\w+', ''.join(ch for ch in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(ch))))

def prepare(catalog, intents, mappings, visible, observed):
    """Catalog descriptions are untrusted hints; only reviewed mappings may route."""
    if any(not isinstance(x, (list, tuple)) for x in (catalog, intents, mappings)) or len(catalog)>4096 or len(intents)>64 or len(mappings)>4096:
        raise ValueError('invalid or unbounded registry')
    by_id = {}
    for c in catalog:
        if not isinstance(c, dict) or set(c)!={'id','revision','description'} or not all(valid_text(c[k]) for k in c) or not ID.fullmatch(c['id']) or c['id'] in by_id:
            raise ValueError('invalid or duplicate catalog identity')
        by_id[c['id']] = c
    requested = {}
    for i in intents:
        if not isinstance(i,dict) or not {'gate','reason','evidence','proof_kind'}<=set(i)<= {'gate','reason','evidence','proof_kind','required_skill'} or not all(valid_text(v) for v in i.values()) or not GATE.fullmatch(i['gate']) or i['gate'] in requested or ('required_skill' in i and not ID.fullmatch(i['required_skill'])):
            raise ValueError('invalid semantic obligation')
        requested[i['gate']] = i
    profiles = []
    seen = set()
    visible, observed = set(visible), set(observed)
    for m in mappings:
        if not isinstance(m,dict) or set(m)!={'id','revision','description','gates','requires','review_ref'} or not all(valid_text(m[k]) for k in ('id','revision','description','review_ref')) or not ID.fullmatch(m['id']) or not BODY.fullmatch(m['revision']) or m['id'] in seen:
            raise ValueError('invalid or duplicate reviewed mapping')
        seen.add(m['id'])
        if not isinstance(m['gates'],list) or not m['gates'] or any(not isinstance(g,str) or not GATE.fullmatch(g) for g in m['gates']) or len(set(m['gates']))!=len(m['gates']) or not isinstance(m['requires'],list) or any(not valid_text(r) for r in m['requires']) or 'skill_reader' not in m['requires']:
            raise ValueError('invalid mapping prerequisites')
        c=by_id.get(m['id'])
        if not c or m['id'] not in visible or any(m[k]!=c[k] for k in ('revision','description')) or not set(m['requires'])<=observed:
            continue
        gates=[g for g in m['gates'] if g in requested and requested[g].get('required_skill',m['id'])==m['id']]
        if gates:
            profiles.append(dict(m,gates=gates))
    suggestions={}
    for g,i in requested.items():
        query=terms(g+' '+i['reason'])
        candidates=[(len(query & terms(c['id']+' '+c['description'])),cid) for cid,c in by_id.items() if cid in visible and i.get('required_skill',cid)==cid]
        suggestions[g]=[cid for score,cid in sorted(candidates,key=lambda x:(-x[0],x[1])) if score][:5]
    return {'gates':list(requested),'requirements':{g:{'evidence':i['evidence'],'proof_kind':i['proof_kind']} for g,i in requested.items()},'profiles':profiles,'suggestions':suggestions,'assurance':'CALLER_REVIEWED_METADATA_ONLY'}

def extend_assessment(base, dynamic, visible, observed, proof_kinds):
    """Append obligations to the existing route without replacing any baseline check."""
    import copy
    if not isinstance(dynamic,dict) or set(dynamic)!={'catalog','intents','mappings'}:
        raise ValueError('reviewed routing input required')
    prepared=prepare(**dynamic, visible=visible, observed=observed)
    if any(r['proof_kind'] not in proof_kinds for r in prepared['requirements'].values()): raise ValueError('unknown proof kind')
    out=copy.deepcopy(base); route=out['route']; plan={}
    if set(prepared['gates']) & (set(route['assignments']) | set(route['blocked'])): raise ValueError('duplicate routed obligation')
    pending=set(prepared['gates'])
    for gate in prepared['gates']:
        eligible=[p for p in prepared['profiles'] if gate in p['gates']]
        if not eligible:
            route['blocked'].append(gate)
            out['gaps'].append({'obligation':gate,'alternatives':[], 'action':'REVIEW_EXISTING_FIRST'})
            continue
        p=min(eligible,key=lambda p:(p['id'] not in route['selected'],-len(set(p['gates'])&pending),p['id']))
        pending.discard(gate)
        route['assignments'][gate]=p['id']
        if p['id'] not in route['selected']: route['selected'].append(p['id'])
        plan[gate]={'id':p['id'],'revision':p['revision'],'description_sha256':hashlib.sha256(p['description'].encode()).hexdigest(),'review_ref':p['review_ref'],'status':'SELECTED'}
    if route['blocked']: route['status']='BLOCKED'
    out['dynamic']={'requirements':prepared['requirements'],'activation_plan':plan,'suggestions':{g:prepared['suggestions'][g] for g in prepared['gates'] if g not in plan},'assurance':prepared['assurance']}
    return out

def activation_status(plan, events, task_revision):
    """Validate transition metadata only; existing evidence gate verifies outputs separately."""
    if not valid_text(task_revision): raise ValueError('task revision required')
    status={g:'SELECTED' for g in plan}; refs={}
    for e in events:
        if not isinstance(e,dict) or set(e)!={'gate','id','revision','description','task_revision','stage','ref'} or not all(valid_text(v) for v in e.values()): raise ValueError('invalid activation receipt')
        g=e['gate']; p=plan.get(g)
        digest=hashlib.sha256(e['description'].encode()).hexdigest()
        identity=(e['stage'],e['id'],e['revision'],digest,e['task_revision'])
        if not p or e['task_revision']!=task_revision or any(e[k]!=p[k] for k in ('id','revision')) or digest!=p.get('description_sha256',hashlib.sha256(p.get('description','').encode()).hexdigest()) or (e['ref'] in refs and refs[e['ref']]!=identity):
            raise ValueError('stale or duplicate receipt')
        transition={'SELECTED':('LOADED','LOADED'),'LOADED':('APPLIED','APPLIED_UNVERIFIED')}.get(status[g])
        if not transition or e['stage']!=transition[0]: raise ValueError('invalid activation transition')
        status[g]=transition[1]; refs[e['ref']]=identity
    return status


def qualification(dynamic, required, events, revision, proof_kinds):
    """Return missing application metadata and typed output requirements; never authenticate receipts."""
    required={g for g in required if g.startswith('cap:')}
    if dynamic is None:
        if events: raise ValueError('activation receipts without frozen route')
        return sorted(required), {}
    if not isinstance(dynamic,dict) or not isinstance(dynamic.get('requirements'),dict) or not isinstance(dynamic.get('activation_plan'),dict): raise ValueError('invalid frozen dynamic route')
    requirements=dynamic['requirements']; plan=dynamic['activation_plan']
    if set(requirements)!=required or not set(plan)<=required: raise ValueError('dynamic obligation mismatch')
    kinds={g:r['proof_kind'] for g,r in requirements.items()}
    if any(k not in proof_kinds for k in kinds.values()): raise ValueError('unknown proof kind')
    statuses=activation_status(plan,events,revision)
    return sorted(g for g in required if statuses.get(g)!='APPLIED_UNVERIFIED'), kinds
