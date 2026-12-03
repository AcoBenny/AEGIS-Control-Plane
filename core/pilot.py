"""Run only an isolated AEGIS fixture; no network, project writes or paid calls."""
import argparse, os, secrets
from pathlib import Path
from core import canonical
from governed import Gate
from runtime import AnchoredGate

CONTRACT={'objective':'isolated fixture','revision':'v1','target':'sample','expected':'demo','limit':4,'review':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['init','execute','status']);p.add_argument('state',type=Path);p.add_argument('--value',default='demo');p.add_argument('--anchor',type=Path);p.add_argument('--expect-checkpoint');a=p.parse_args()
    if a.expect_checkpoint and not a.anchor:p.error('--expect-checkpoint requires --anchor')
    if a.anchor and a.anchor.resolve().is_relative_to(a.state.resolve()):p.error('anchor must be outside the state directory')
    root=a.state;keyfile=root/'owner.key';db=root/'fixture.db'
    if a.action=='init':
        root.mkdir(mode=0o700,parents=False,exist_ok=False)
        fd=os.open(keyfile,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(secrets.token_bytes(32))
    if not keyfile.is_file() or (a.action!='init' and not db.is_file()):raise SystemExit('missing fixture state; init first')
    g=AnchoredGate(db,a.anchor,keyfile.read_bytes(),create=a.action=='init',expected_checkpoint=a.expect_checkpoint) if a.anchor else Gate(db,keyfile.read_bytes())
    try:
        if a.action=='init':g.open('fixture',CONTRACT); print(canonical({'status':'INITIALIZED','assurance':'LOCAL_GATED_FIXTURE'}))
        elif a.action=='execute':
            r=g.put('fixture',a.value);print(canonical({'decision':r['status'],'authenticated':g.verify_receipt(r),'acceptance':g.accept('fixture')['status'],'assurance':r['assurance']}))
        else:
            s=g.status('fixture');print(canonical({'accepted':s['accepted'],'attempts':s['attempts'],'receipts':len(s['receipts']),'value':s['value'],'authenticated':all(g.verify_receipt(r) for r in s['receipts'])}))
        if a.anchor:print(canonical({'checkpoint':g.checkpoint(),'runtime':g.runtime_id,'assurance':'LOCAL_ANCHORED_FIXTURE'}))
    finally:g.close()

if __name__=='__main__':main()
