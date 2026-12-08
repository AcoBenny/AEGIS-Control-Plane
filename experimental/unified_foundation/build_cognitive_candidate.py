"""Extend existing B00-B02 builder; produce a staged package, never install or publish."""
import argparse, hashlib, json, shutil, zipfile
from pathlib import Path
from build_public_candidate import build, patch, sha, desc

def stage(repo,out):
    repo,out=Path(repo),Path(out)
    build(repo,out)
    src=repo/'experimental/unified_foundation'
    scripts=out/'skills/aegis-entry/scripts'
    refs=out/'skills/aegis-entry/references'
    shutil.copy2(src/'cognitive_guardian.py',scripts/'cognitive_guardian.py')
    shutil.copy2(src/'COGNITIVE_GUARDIAN.md',refs/'COGNITIVE_GUARDIAN.md')
    runtime=scripts/'unified_runtime.py'
    with runtime.open('a',encoding='utf-8') as f:
        f.write("""
def guarded_complete(contract, observations, trusted_sources, *, events, authorized=False, previous=None, implementer=None, activation_events=(), unified_receipts=None):
    from cognitive_guardian import assess
    prior=assess(contract,events,authorized=authorized,previous=previous)
    if prior['control'].startswith('HOLD') or prior['control']=='RECONCILE_EFFECT':
        return {'status':'BLOCKED','assurance':'METADATA_CHECK_ONLY','cognitive':prior}
    base=complete_frozen(contract,observations,trusted_sources,implementer=implementer,activation_events=activation_events,unified_receipts=unified_receipts)
    control=assess(contract,events,authorized=authorized,previous=previous,completion_requested=True,acceptance=base)
    return {**base,'status':base['status'] if control['control']=='STOP_READY_FOR_REVIEW' else 'BLOCKED','cognitive':control}
""")
    entry=out/'skills/aegis-entry/SKILL.md'
    with entry.open('a',encoding='utf-8') as f:
        f.write('\n\n## Cognitive Guardian experimental (B03–B05)\nOn substantial work use references/COGNITIVE_GUARDIAN.md once, with the existing ACP contract, checkpoint and evidence. Apply one relevant intervention to observable state only; no private reasoning logs, recursion, new authority, journal or budget. For unified cognitive routes use unified_runtime.guarded_complete with the exact compiler contract, inspected events, prior checkpoint and all existing acceptance receipts. Missing required skill remains HOLD; explicit external AI-Psychiatry remains its original exact pin. No autonomous installation, rule promotion or host interception. In GUIDED mode disclose when executable checks are NOT_RUN.\n')
    strategy=scripts/'strategy.py'
    patch(strategy,"        output['directive']+=' Resolve canonical IDs via observed physical locators. For acceptance pass the frozen unified route and typed physical receipts; never infer activation.'","        output['directive']+=' Resolve canonical IDs via observed physical locators. For cognitive acceptance use guarded_complete with the frozen unified route, typed physical receipts and reviewed trace; never infer activation.'\n        output['cognitive_guardian']={'mode':'GUIDED_OBSERVATIONS_ONLY','method':'references/COGNITIVE_GUARDIAN.md','auto_execution':False}")
    regpath=refs/'UNIFIED_REGISTRY.json'; reg=json.loads(regpath.read_text())
    e=next(x for x in reg['entries'] if x['id']=='aegis-control-plane/aegis-entry')
    e.update(revision=sha(entry),description=desc(entry),review_ref=None)
    reg['cognitive_guardian']={'status':'STAGED_FOR_REVIEW','mode':'GUIDED','host_activation':'NOT_RUN','performance':'NOT_RUN'}
    regpath.write_text(json.dumps(reg,indent=2)+'\n')
    (out/'README.md').write_text('# AEGIS Unified experimental staging (B03–B05)\n33 skill bodies, 28 protected profiles, one ACP coordinator and Cognitive Guardian. No release or redistribution grant. ACP license in ACP_LICENSE.txt; companion notices in source_notes. Exact archive, component rights, changed ACP alias review, real host activation and comparative qualification remain open.\n')
    # Deterministic archive bytes; only ephemeral CI verification, no release/upload.
    return reg

def pack(out,dest):
    out,dest=Path(out),Path(dest)
    if dest.exists() or out.resolve() in dest.resolve().parents:raise ValueError('fresh archive outside stage required')
    files=[p for p in sorted(out.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:
            if p.is_symlink():raise ValueError('symlink')
            i=zipfile.ZipInfo(p.relative_to(out).as_posix(),date_time=(2020,1,1,0,0,0))
            i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,p.read_bytes())
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None or len(z.namelist())!=len(files):raise ValueError('archive integrity')
        for p in files:
            if z.read(p.relative_to(out).as_posix())!=p.read_bytes():raise ValueError('archive readback mismatch')
    return {'files':len(files),'sha256':sha(dest),'size':dest.stat().st_size,'status':'EPHEMERAL_NOT_RELEASE'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--archive');a=p.parse_args()
    stage(a.repo,a.out)
    if a.archive: print(json.dumps(pack(a.out,a.archive),sort_keys=True))
