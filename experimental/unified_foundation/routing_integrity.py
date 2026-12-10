"""Experimental ACP migration preflight. Caller metadata, not authenticated evidence.
Keep canonical IDs stable; map reviewed package aliases at the host boundary.
No host calls, writes, execution, authorization or production acceptance here.
"""
import hashlib
import json
import math
import re
from pathlib import Path

ID = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')
MAX_FILES = 10000
MAX_BYTES = 64 * 1024 * 1024

def sha(data): return hashlib.sha256(data).hexdigest()
def digest_ok(s): return isinstance(s,str) and bool(DIGEST.fullmatch(s))
def nonempty(s): return isinstance(s,str) and bool(s.strip())
def id_ok(s): return isinstance(s,str) and bool(ID.fullmatch(s))

def freeze_inventory(roots, expected, target):
    """Freeze exact unpacked bytes; archive SHA and license review are separate."""
    if set(roots) != set(expected) or not re.fullmatch(r'[A-Za-z0-9_.-]+', target):
        raise ValueError('missing or unexpected source or invalid target')
    sources, entries, physical = {}, [], set()
    for name in sorted(roots):
        root=Path(roots[name]); spec=expected[name]
        if root.is_symlink() or not root.is_dir(): raise ValueError('invalid root')
        files={}; paths=set(); size=0
        for path in sorted(root.rglob('*')):
            if path.is_symlink(): raise ValueError('symlink not permitted')
            if path.is_dir(): continue
            if not path.is_file(): raise ValueError('nonregular file')
            relative=path.relative_to(root).as_posix()
            if relative.casefold() in paths: raise ValueError('case-insensitive path collision')
            paths.add(relative.casefold()); size+=path.stat().st_size
            if len(files)>=MAX_FILES or size>MAX_BYTES: raise ValueError('inventory exceeds bounds')
            files[relative]=sha(path.read_bytes())
        manifest=json.loads((root/'plugin.json').read_text(encoding='utf-8'))
        if manifest.get('name')!=name or manifest.get('version')!=spec['version']:
            raise ValueError('source identity/version mismatch')
        skills={p.split('/')[1]:p for p in files if re.fullmatch(r'skills/[^/]+/SKILL\.md',p)}
        if set(skills)!=set(spec['skills']): raise ValueError('skill inventory mismatch')
        if 'file_count' in spec and len(files)!=spec['file_count']: raise ValueError('file inventory mismatch')
        for skill,p in sorted(skills.items()):
            new=f'{target}/{skill}'
            if not id_ok(f'{name}/{skill}') or not id_ok(new) or new.casefold() in physical: raise ValueError('skill identity collision')
            physical.add(new.casefold())
            front=(root/p).read_text(encoding='utf-8').split('---',2)
            if len(front)!=3 or front[0] or not re.search(r'^name:\s*'+re.escape(skill)+r'\s*$',front[1],re.M): raise ValueError('skill frontmatter mismatch')
            entries.append({'id':f'{name}/{skill}','physical_id':new,'revision':files[p],'path':p,'source':name,'review_ref':None})
        sources[name]={'version':spec['version'],'digest':sha(json.dumps(files,sort_keys=True,separators=(',',':')).encode()),'file_count':len(files),'license':manifest.get('license'),'files':files}
    return {'sources':sources,'entries':entries,'assurance':'FILE_BYTES_ONLY_NOT_LICENSE_OR_ACTIVATION'}

def canonical_catalog(entries,catalog,visible):
    """Translate observed new physical aliases, not user pins, to canonical IDs.
    Caller must independently review alias equivalence; unreviewed/changed = HOLD.
    External unknown/unprofiled metadata survives unchanged for the existing HSR.
    """
    by_id={}; aliases={}; canonical={}; observed=set(visible)
    if len(catalog)>4096 or len(entries)>4096: raise ValueError('catalog bound exceeded; hold and reconcile')
    for c in catalog:
        k=c.get('id')
        if not id_ok(k) or k in by_id or not nonempty(c.get('description')) or not nonempty(c.get('revision')): raise ValueError('invalid catalog row')
        by_id[k]=c
    if observed-set(by_id): raise ValueError('visible IDs missing catalog metadata')
    for e in entries:
        old,new=e.get('id'),e.get('physical_id')
        if not id_ok(old) or not id_ok(new) or old in canonical or new in aliases or old==new or not digest_ok(e.get('revision')): raise ValueError('invalid or duplicate alias')
        canonical[old]=e; aliases[new]=old
    if set(canonical)&set(aliases): raise ValueError('alias chain or cycle')
    result=[]; physical={}; holds={}
    for old,e in sorted(canonical.items()):
        new=e['physical_id']; present=[by_id[k] for k in (old,new) if k in observed]
        if not present: holds[old]='NOT_VISIBLE'; continue
        # An actually observed original is permitted even if its new alias is unreviewed.
        # Conflicting visible identities are quarantined instead of picking an arbitrary copy.
        if any(c['revision']!=e['revision'] or (e.get('description') is not None and c['description']!=e['description']) for c in present) or len({c['description'] for c in present})>1:
            holds[old]='BODY_OR_DESCRIPTION_MISMATCH'; continue
        selected=next((c for c in present if c['id']==old),None)
        if selected is None:
            if not nonempty(e.get('review_ref')) or not nonempty(e.get('description')):
                holds[old]='ALIAS_NOT_REVIEWED'; continue
            selected=present[0]
        physical[old]=selected['id']; result.append(dict(selected,id=old))
    for k in sorted(observed-set(canonical)-set(aliases)):
        physical[k]=k; result.append(dict(by_id[k]))
    return {'catalog':result,'visible':sorted(physical),'physical':physical,'holds':holds,'assurance':'CALLER_REVIEWED_METADATA_ONLY'}

def check_contract(before,after):
    """Fail closed for silent requirement, pin, scope, budget or continuity loss."""
    missing=[]
    fields=('requirements','scope','budget','spent','unit','attempts','uncertain_effects','task_revision')
    if not all(k in before and k in after for k in fields): return ['INCOMPLETE_CONTRACT']
    if before['task_revision']!=after['task_revision']: missing.append('TASK_REVISION_CHANGED')
    for g,r in before['requirements'].items():
        if after['requirements'].get(g)!=r: missing.append('REQUIREMENT_CHANGED:'+g)
    if set(before['scope'])!=set(after['scope']): missing.append('SCOPE_CHANGED')
    amounts=(before['spent'],after['spent'],before['budget'],after['budget'])
    if (not all(type(v) in (int,float) and math.isfinite(v) and v>=0 for v in amounts) or before['unit']!=after['unit'] or before['budget']!=after['budget'] or not before['spent']<=after['spent']<=after['budget']): missing.append('BUDGET_CHANGED_OR_ROLLBACK')
    for key,n in before['attempts'].items():
        if type(n) is not int or type(after['attempts'].get(key)) is not int or after['attempts'][key]<n: missing.append('ATTEMPT_ROLLBACK:'+key)
    if not set(before['uncertain_effects'])<=set(after['uncertain_effects']): missing.append('UNRECONCILED_EFFECT_LOST')
    return missing

def check_receipts(plan,events,outputs,*,required=None):
    """Structural checks only: no receipt authenticity or independent QA guarantee.
    Existing ACP qualification still owns actual acceptance. A caller must bind a
    plan to all frozen gates; an empty/partial plan must not be used to close work.
    """
    if required is None: return ['FROZEN_REQUIREMENTS_MISSING']
    frozen=set(required); gaps=['PLAN_MISSING:'+g for g in sorted(frozen-set(plan))]
    gaps.extend('UNEXPECTED_PLAN:'+g for g in sorted(set(plan)-frozen))
    if isinstance(required,dict):
        for g in frozen & set(plan):
            spec=required[g]; p=plan[g]
            if ((spec.get('required_skill') and p.get('id')!=spec['required_skill']) or
                p.get('proof_kind')!=spec.get('proof_kind') or
                bool(p.get('independent'))!=bool(spec.get('independent'))):
                gaps.append('FROZEN_PROOF_OR_PIN_CHANGED:'+g)
    refs={}; state={g:0 for g in plan}; verified=set()
    keys=('id','physical_id','revision','task_revision','attempt')
    def valid(e,p): return p is not None and all(nonempty(e.get(k)) and e[k]==p.get(k) for k in keys) and digest_ok(e['revision']) and nonempty(e.get('ref'))
    for e in events:
        g=e.get('gate'); p=plan.get(g); stage=e.get('stage'); ref=e.get('ref')
        if not valid(e,p) or stage!=('LOADED' if state.get(g)==0 else 'APPLIED' if state.get(g)==1 else None): gaps.append('INVALID_ACTIVATION:'+str(g)); continue
        # Reuse a single read for same body/attempt only; applications/output proofs distinct.
        fingerprint=tuple(e[k] for k in keys)+(stage,)
        if ref in refs and not(stage=='LOADED' and refs[ref]==fingerprint): gaps.append('REUSED_RECEIPT:'+g); continue
        refs[ref]=fingerprint; state[g]+=1
    for e in outputs:
        g=e.get('gate'); p=plan.get(g); ref=e.get('ref')
        if not valid(e,p) or state.get(g)!=2 or ref in refs or g in verified or e.get('proof_kind')!=p.get('proof_kind') or not nonempty(p.get('proof_kind')):
            gaps.append('INVALID_OUTPUT:'+str(g)); continue
        if p.get('independent') and (not nonempty(e.get('reviewer')) or not nonempty(e.get('executor')) or e['reviewer']==e['executor']): gaps.append('INDEPENDENT_REVIEW_MISSING:'+g); continue
        refs[ref]=('OUTPUT',g); verified.add(g)
    for g in plan:
        if state[g]!=2: gaps.append('APPLICATION_MISSING:'+g)
        if g not in verified: gaps.append('TYPED_OUTPUT_MISSING:'+g)
    return gaps


def assess_chronology(plan, activations, outputs, trace, preflight, *, required):
    """Check receipt order and causal links against one existing trace.

    preflight maps each declared action obligation to its prerequisite skill
    gates. It must come from the frozen contract, not executor-supplied policy.
    Caller must verify the exact full trace, identity, retained anchor and
    actual effects; use the existing complete_frozen/guarded_complete path.
    Shared LOADED receipts retain the existing check_receipts identity rule.
    APPLIED and OUTPUT receipts remain distinct and bound to their own gate.
    """
    try:
        gaps = check_receipts(plan, activations, outputs, required=required)
        if gaps:
            return gaps
        if not isinstance(preflight, dict) or len(preflight) > 256:
            return ['PREFLIGHT_MAP_INVALID']
        if not isinstance(trace, list) or len(trace) > 512:
            return ['TRACE_INVALID']
        def token(v): return isinstance(v, str) and bool(v.strip()) and len(v) <= 256
        by_ref, ancestors = {}, {}
        for i, e in enumerate(trace, 1):
            if not isinstance(e, dict) or type(e.get('seq')) is not int or e['seq'] != i:
                return ['TRACE_SEQUENCE_INVALID']
            if not token(e.get('ref')) or e['ref'] in by_ref or not token(e.get('obligation')):
                return ['TRACE_IDENTITY_INVALID']
            if e.get('kind') not in ('action', 'write', 'verify', 'poll', 'control'):
                return ['TRACE_KIND_INVALID']
            if e.get('outcome') not in ('FAILED','NO_DELTA','PROGRESS','PENDING','UNCERTAIN','RECONCILED'):
                return ['TRACE_OUTCOME_INVALID']
            parents=e.get('parents')
            if (not isinstance(parents,list) or len(parents)>16 or
                    any(type(p) is not int or not 1<=p<i for p in parents) or
                    len(set(parents))!=len(parents)):
                return ['TRACE_CAUSALITY_INVALID']
            ancestors[i] = set(parents).union(*(ancestors[p] for p in parents))
            by_ref[e['ref']] = e
        rows = {(e['gate'],e['stage']):e for e in activations}
        proofs = {e['gate']:e for e in outputs}
        read_gates = {}
        for e in activations:
            if e['stage']=='LOADED':
                read_gates.setdefault(e['ref'],set()).add(e['gate'])
        def bind(receipt, gates, kinds):
            r=by_ref.get(receipt['ref'])
            return r if r and r['obligation'] in gates and r['kind'] in kinds and r['outcome']=='PROGRESS' else None
        for action_gate, gates in preflight.items():
            if (not token(action_gate) or not isinstance(gates,list) or not gates or len(gates)>256 or
                    any(not token(g) or g not in plan or g==action_gate for g in gates) or
                    len(set(gates))!=len(gates)):
                return ['PREFLIGHT_GROUP_INVALID']
            effects=[r for r in trace if r['obligation']==action_gate and r['kind'] in ('action','write')]
            if not effects:
                gaps.append('DEPENDENT_ACTION_NOT_OBSERVED:'+action_gate)
            for g in gates:
                loaded_receipt=rows[(g,'LOADED')]
                loaded=bind(loaded_receipt,read_gates[loaded_receipt['ref']],('action','verify','control'))
                applied=bind(rows[(g,'APPLIED')],{g},('action','verify','control'))
                output=bind(proofs[g],{g},('verify',))
                if not loaded or not applied or not output:
                    gaps.append('UNBOUND_CHRONOLOGY_RECEIPT:'+g); continue
                if loaded['seq'] not in ancestors[applied['seq']] or applied['seq'] not in ancestors[output['seq']]:
                    gaps.append('ACTIVATION_CAUSALITY_MISSING:'+g)
                for effect in effects:
                    if applied['seq'] not in ancestors[effect['seq']]:
                        gaps.append('PRE_ACTION_APPLICATION_MISSING:'+action_gate+':'+g)
        return sorted(set(gaps))
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):
        return ['CHRONOLOGY_INPUT_INVALID']
