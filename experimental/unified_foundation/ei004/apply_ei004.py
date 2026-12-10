"""Exact-pinned EI003 -> EI004 review-only delta; no installation."""
import argparse, hashlib, shutil
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROUTING='skills/aegis-entry/scripts/routing_integrity.py'
GUIDE='skills/aegis-entry/references/EI_PROSPECTIVE_ACTIVATION.md'
TEST='skills/aegis-entry/scripts/test_ei004_adversarial.py'
PINS={ROUTING:'49ceb93b1e569c8158ac6f4f8a5375c2e58afa4e578b38aa85484ebd22d4a424',GUIDE:'9226c06cc82943dc15b4e332b43c9f2c64431f30dca8254aca9757b65946d8bd'}

def sha(data):return hashlib.sha256(data).hexdigest()
def once(s,a,b):
    if s.count(a)!=1:raise ValueError('exact source anchor mismatch')
    return s.replace(a,b,1)

def apply(base,out):
    base=Path(base).resolve();out=Path(out).resolve()
    if out.exists() or base==out or base in out.parents or out in base.parents:raise ValueError('fresh separate output required')
    if any(p.is_symlink() for p in base.rglob('*')) or (base/TEST).exists():raise ValueError('invalid base')
    for path,pin in PINS.items():
        if sha((base/path).read_bytes())!=pin:raise ValueError('source pin mismatch: '+path)
    s=(base/ROUTING).read_text()
    s=once(s,'shared_loads=(), activation_only=False):','shared_loads=(), activation_only=False, require_preflight_proof=False):')
    a="                        gaps.append('PRE_ACTION_APPLICATION_MISSING:'+action_gate+':'+g)"
    s=once(s,a,a+"\n                    if require_preflight_proof and output['seq'] not in ancestors[effect['seq']]:\n                        gaps.append('PRE_ACTION_PROOF_MISSING:'+action_gate+':'+g)")
    s=once(s,'required=frozen,shared_loads=shared))','required=frozen,shared_loads=shared,require_preflight_proof=True))')
    g=(base/GUIDE).read_text()
    g=once(g,'join real LOADED/APPLIED references and typed output to the same causal trace, and use','join real LOADED/APPLIED references and typed output to the same causal trace. Before each dependent effect, require the applied skill and its verified prerequisite output to be causal ancestors of the effect; retrospective verification cannot cure an earlier violation. Post-execution task output and independent review remain separate. Use')
    compile(s,ROUTING,'exec')
    shutil.copytree(base,out)
    (out/ROUTING).write_bytes(s.encode('utf-8'));(out/GUIDE).write_bytes(g.encode('utf-8'))
    shutil.copyfile(HERE/'test_ei004_adversarial.py',out/TEST)
    print('REVIEW_ONLY_NOT_RELEASE',sha((out/ROUTING).read_bytes()),sha((out/GUIDE).read_bytes()))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',required=True);p.add_argument('--out',required=True);a=p.parse_args();apply(a.base,a.out)
