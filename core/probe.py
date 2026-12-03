"""Portable isolated demonstration. No network, external tools or privileged actions."""
import argparse, json, subprocess, sys
from pathlib import Path
from core import Kernel, compile_route, canonical

HERE=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('route'); q.add_argument('kind'); q.add_argument('text'); q.add_argument('--available',nargs='*',default=[])
    q=sub.add_parser('probe'); q.add_argument('database',type=Path)
    q=sub.add_parser('receipts'); q.add_argument('database',type=Path); q.add_argument('task')
    a=p.parse_args()
    if a.command=='route':
        caps=json.loads((HERE/'routes.json').read_text()); print(canonical(compile_route(a.kind,a.text,caps,set(a.available)))); return
    k=Kernel(a.database)
    try:
        if a.command=='receipts': print(canonical(k.receipts(a.task))); return
        k.open('public-fixture',{'objective':'isolated immutable fixture','revision':'fixture-v1','allowed':['put'],'protected':['locked'],'budget':1})
        good=k.put('public-fixture','one','sample','demo'); bad=k.put('public-fixture','two','locked','demo')
        if good['status']!='ALLOW' or bad['status']!='DENY_PROTECTED' or k.value('public-fixture','locked') is not None: raise RuntimeError('probe failed')
    finally: k.close()
    out=subprocess.check_output([sys.executable,str(HERE/'core.py'),str(a.database),'public-fixture'],text=True)
    observed=json.loads(out)
    if observed!=[good,bad]: raise RuntimeError('cross-process receipt mismatch')
    print(canonical({'status':'PASS','assurance':'LOCAL_FIXTURE_ONLY','restored_in_fresh_process':True,'receipts':observed}))

if __name__=='__main__': main()
