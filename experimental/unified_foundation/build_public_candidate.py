"""Build a non-release candidate from owner-authorized public source snapshots."""
import argparse, hashlib, json, re, shutil
from pathlib import Path
TARGET='aegis-unified'
VERSION='0.3.0-rc.1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def patch(p,old,new):
    s=p.read_text(encoding='utf-8')
    if s.count(old)!=1: raise ValueError('unexpected patch context: '+str(p))
    p.write_text(s.replace(old,new),encoding='utf-8')
def desc(path):
    s=path.read_text(encoding='utf-8').split('---',2)
    if len(s)!=3 or s[0]: raise ValueError('missing frontmatter '+str(path))
    m=re.search(r'^description:\s*(.+)$',s[1],re.M)
    n=re.search(r'^name:\s*(.+)$',s[1],re.M)
    if not m or not n or n[1].strip().strip('"\'')!=path.parent.name: raise ValueError('bad skill metadata '+str(path))
    return m[1].strip().strip('"\'')
def copy_skill(src,dst):
    if dst.exists(): raise ValueError('duplicate skill '+dst.name)
    for p in src.rglob('*'):
        if p.is_symlink(): raise ValueError('symlink '+str(p))
    shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))

def build(repo,out):
    repo,out=Path(repo),Path(out)
    if out.exists(): raise ValueError('output already exists')
    snapshots=repo/'experimental/unified_sources'
    inventory=json.loads((snapshots/'source_inventory.json').read_text())
    roots={'aegis-control-plane':repo}
    for s in inventory['sources']:
        root=snapshots/s['package']
        observed={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
        if observed!=set(s['paths'])|{'PUBLIC_SOURCE_NOTICE.md'}: raise ValueError('snapshot path mismatch '+s['package'])
        if json.loads((root/'plugin.json').read_text())['version']!=s['version']: raise ValueError('source version mismatch')
        roots[s['package']]=root
    out.mkdir(parents=True)
    records=[]; source_hashes={}
    for name,root in roots.items():
        files=([p for p in (root/'skills').rglob('*') if p.is_file()]+[root/'plugin.json',root/'.codex-plugin/plugin.json']) if root==repo else [p for p in root.rglob('*') if p.is_file()]
        source_hashes[name]={p.relative_to(root).as_posix():sha(p) for p in sorted(files) if '__pycache__' not in p.parts}
        for src in sorted((root/'skills').iterdir()):
            if not (src/'SKILL.md').is_file(): continue
            dst=out/'skills'/src.name; copy_skill(src,dst)
            records.append(dict(id=name+'/'+src.name,physical_id=TARGET+'/'+src.name,source_revision=sha(src/'SKILL.md'),path='skills/'+src.name+'/SKILL.md'))
        if root!=repo:
            notes=out/'source_notes'/name; notes.mkdir(parents=True)
            for p in root.iterdir():
                if p.is_file(): shutil.copy2(p,notes/p.name)
            if (root/'qa').is_dir(): shutil.copytree(root/'qa',notes/'qa')
    if len(records)!=33 or len({r['physical_id'].casefold() for r in records})!=33: raise ValueError('33 identity floor violated')
    for p in ['plugin.json','.codex-plugin/plugin.json']:
        data=json.loads((repo/p).read_text());data.update(name=TARGET,version=VERSION,description='Experimental unified governance, research, execution and specialist workflows')
        data.pop('license',None)
        interface=data.get('interface',data.get('extensions',{}).get('com.openai',{}).get('interface',{}))
        interface.update(displayName='AEGIS Unified Experimental',shortDescription='Unified governance and skills')
        dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(data,indent=2)+'\n')
    shutil.copy2(repo/'LICENSE',out/'ACP_LICENSE.txt')
    scripts=out/'skills/aegis-entry/scripts'
    for name in ('routing_integrity.py','unified_runtime.py'):
        shutil.copy2(repo/'experimental/unified_foundation'/name,scripts/name)
    discovery=scripts/'discovery.py'
    patch(discovery,'from dynamic_router import extend_assessment, qualification','from dynamic_router import extend_assessment, qualification\nfrom unified_runtime import normalize, bind, receipt_gaps')
    patch(discovery,'*, needs=(), hints=(), dynamic=None):','*, needs=(), hints=(), dynamic=None, unified=None):\n    visible=list(visible)\n    normalized=None\n    if unified is not None:\n        normalized,dynamic=normalize(visible,dynamic,unified)\n        visible=normalized["visible"]\n    elif any(x.startswith("aegis-unified/") for x in visible):\n        raise ValueError("unified physical IDs require reviewed registry")')
    patch(discovery,'return result if dynamic is None else extend_assessment(result, dynamic, visible, observed, PROOF_KINDS)','result = result if dynamic is None else extend_assessment(result, dynamic, visible, observed, PROOF_KINDS)\n    return result if normalized is None else bind(result,normalized,unified["registry"])')
    patch(discovery,'dynamic=None, activation_events=()):','dynamic=None, activation_events=(), unified_routing=None, unified_receipts=None):')
    patch(discovery,"    return result\n\n\ndef main():","    extra=receipt_gaps(revision,required,observations,kinds,independent,dynamic,unified_routing,unified_receipts)\n    if extra:\n        result['status']='BLOCKED'; result['unified_gaps']=extra\n    return result\n\n\ndef main():")
    strategy=scripts/'strategy.py'
    patch(strategy,'        if missing or changed:\n','        old_bind=previous["routing"].get("unified_routing",{}).get("bindings",{})\n        new_bind=route.get("unified_routing",{}).get("bindings",{})\n        changed.update(g for g in set(old_bind)|set(new_bind) if g in _route_ids(previous) and old_bind.get(g)!=new_bind.get(g))\n        old_u=previous["routing"].get("unified_routing")\n        new_u=route.get("unified_routing")\n        if old_u is not None and (new_u is None or any(old_u.get(k)!=new_u.get(k) for k in ("physical_pins","proof_kinds","independent"))):\n            changed.update(_route_ids(previous))\n        if missing or changed:\n')
    patch(strategy,"    if contract.get('arsenal'):", "    if 'unified_routing' in contract.get('routing',{}):\n        output['unified_routing']=copy.deepcopy(contract['routing']['unified_routing'])\n        output['directive']+=' Resolve canonical IDs via observed physical locators. For acceptance pass the frozen unified route and typed physical receipts; never infer activation.'\n    if contract.get('arsenal'):")
    entry=out/'skills/aegis-entry/SKILL.md'
    with entry.open('a',encoding='utf-8') as f:f.write('\n\n## Unified experimental adapter (B00–B02)\nACP remains the sole coordinator. Use the generated canonical registry in references/UNIFIED_REGISTRY.json; its rows are metadata, not proof of visibility. Normalize only observed host aliases through discovery.assess with unified registry and catalog. Preserve legacy exact pins, all static and dynamic gates, external skill discovery, typed proof and independent review. Explicit ACP, DRP/ARD, ARA/GFR and Avengers commands retain their meanings; use their distinct methods once, sharing the existing owner contract, budget and journal. Resolve Precision Lab through the same reviewed registry. A missing or ambiguous identity is HOLD. For a compiled unified route use unified_runtime.complete_frozen with the complete original compiler snapshot, inspected physical receipts and existing activation/evidence. Freeze proof kinds for aliased static gates and any independent review requirements at route compilation. Do not use the legacy detached completion API to accept a unified route. Do not treat this experimental adapter as host enforcement or installation.\n')
    bridge=out/'skills/agent-router/references/PRECISION_LAB_V01_BRIDGE.md'
    with bridge.open('a',encoding='utf-8') as f:f.write('\n\n## Unified experimental packaging override\nThe owner-authorized unified candidate bundles the same three specialist skill bodies once. Resolve the legacy avengers-precision-lab canonical IDs through the reviewed registry and observed host alias; the separate plugin remains an eligible original when observed and matching. This supersedes only the historical separate-package assumption, not the one-specialist budget, unavailable fallback, evidence, source fidelity or independent QA rules. Do not call two copies or treat packaging as activation.\n')
    benchmark=out/'skills/agent-benchmark/scripts/benchmark.py'
    old_version="    if not re.fullmatch(r'\\d+\\.\\d+\\.\\d+',version):\n        failures.append('Manifest version is not strict semver')"
    new_version="    unified=manifest.get('name')=='aegis-unified'\n    expected_version=r'\\d+\\.\\d+\\.\\d+-rc\\.\\d+' if unified else r'\\d+\\.\\d+\\.\\d+'\n    if not re.fullmatch(expected_version,version):\n        failures.append('Manifest version is not valid for this package channel')"
    patch(benchmark,old_version,new_version)
    patch(benchmark,"    if len(ids)!=25: failures.append('Expected 25 current skills, found '+str(len(ids)))","    if unified:\n        registry=json.loads((root/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').read_text(encoding='utf-8'))\n        entries=registry['entries']; declared={x['id'].split('/',1)[1] for x in entries}\n        avengers={x['id'].split('/',1)[1] for x in entries if x['id'].startswith('avengers-asamble/')}\n        if len(entries)!=33 or len(declared)!=33 or ids!=declared or len(avengers)!=27:\n            failures.append('Unified inventory mismatch: expected 33 unique skills including 27 Avengers')\n    elif len(ids)!=27:\n        failures.append('Expected 27 current Avengers skills, found '+str(len(ids)))")
    # Keep upstream exact reference path, preserve original preflight in source_notes.
    precision=out/'qa/precision_preflight.py';precision.parent.mkdir(exist_ok=True)
    shutil.copy2(roots['avengers-precision-lab']/'qa/preflight.py',precision)
    patch(precision,'assert manifest["name"]==root.name','assert manifest["name"]=="aegis-unified"')
    patch(precision,'assert manifest["version"]=="0.1.0"','assert manifest["version"]=="0.3.0-rc.1"')
    shutil.copy2(roots['avengers-precision-lab']/'qa/test-scenarios.json',out/'qa/test-scenarios.json')
    for r in records:
        p=out/r['path'];r['revision']=sha(p);r['description']=desc(p)
        r['review_ref']='public-source-body-parity' if r['revision']==r['source_revision'] else None
    routes=json.loads((scripts/'routes.json').read_text())
    original=json.loads((repo/'skills/aegis-entry/scripts/routes.json').read_text())
    if routes!=original or len(routes)!=28: raise ValueError('static profile floor changed')
    registry={'entries':records,'source_hashes':source_hashes,'static_profiles':[x['id'] for x in routes],
      'status':'STAGED_FOR_REVIEW_NOT_RELEASE','host_activation':'NOT_RUN','license_review':'HOLD'}
    (out/'skills/aegis-entry/references/UNIFIED_REGISTRY.json').write_text(json.dumps(registry,indent=2)+'\n')
    (out/'README.md').write_text('# AEGIS Unified experimental staging\n33 skill bodies, 28 protected profiles. Not a release or redistribution grant. ACP license in ACP_LICENSE.txt; companion notices in source_notes. Exact private archive equivalence and host activation remain open.\n')
    print(json.dumps({'status':registry['status'],'skills':len(records),'static_profiles':len(routes),'body_parity':sum(r['review_ref'] is not None for r in records),'changed_bodies':[r['id'] for r in records if r['review_ref'] is None]}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);a=p.parse_args();build(a.repo,a.out)
