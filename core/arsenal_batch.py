"""Developer-only pinned arsenal intake. Reads local Git objects; never runs provider code."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

ADOPT = {'ADOPT_DISTINCT_STEP', 'MERGE_DISTINCT_STEP'}
RETAIN = 'RETAIN_EXISTING_SCOPED_OVERLAP'
HOLDS = {'HOLD_EXTERNAL_OR_HOST_RUNTIME', 'HOLD_LICENSE_UNVERIFIED', 'HOLD_LICENSE_OUTSIDE_APPROVED_SET'}
HEX = re.compile(r'[0-9a-f]{40}')
SPANS = re.compile(r'[1-9][0-9]*-[1-9][0-9]*(?:,[1-9][0-9]*-[1-9][0-9]*)*')
NEW_ID = re.compile(r'aoa/[a-z0-9-]+')
DECISION_FIELDS = {'id','blob','reviewed_lines','decision','mapping','reason','group'}
DEV_BATCH_REGISTRY = Path(__file__).resolve().parents[1] / 'registry/arsenal-batches.json'


def _git(source, *args, data=None):
    return subprocess.check_output(['git', '-C', str(source), *args], input=data,
                                   env={**os.environ,'GIT_NO_LAZY_FETCH':'1'})


def _tree(source,pin):
    if not HEX.fullmatch(pin) or _git(source,'rev-parse','--verify',pin+'^{commit}').decode().strip()!=pin:
        raise ValueError('exact commit required')
    result={}
    for entry in _git(source,'ls-tree','-r','-z','--full-tree',pin).split(b'\x00'):
        if not entry:
            continue
        meta, name = entry.split(b'\t',1)
        mode, kind, oid = meta.decode('ascii').split()
        if kind=='blob':
            result[name.decode('utf-8','surrogateescape')]=(mode,oid)
    return result


def _blobs(source,oids):
    ids=sorted(set(oids))
    if not all(HEX.fullmatch(oid) for oid in ids):
        raise ValueError('invalid git object id')
    stream=_git(source,'cat-file','--batch',data=('\n'.join(ids)+'\n').encode())
    data={}; at=0
    for oid in ids:
        end=stream.index(b'\n',at)
        ident,kind,n=stream[at:end].decode().split()
        if (ident,kind)!=(oid,'blob'):
            raise ValueError('unexpected git object')
        at=end+1
        finish=at+int(n)
        if stream[finish:finish+1]!=b'\n':
            raise ValueError('invalid git blob boundary')
        data[oid]=stream[at:finish].decode('utf-8')
        at=finish+1
    if at!=len(stream):
        raise ValueError('unconsumed git input')
    return data


def _regular(tree,path):
    mode,oid=tree.get(path,('',None))
    if oid is not None and mode not in {'100644','100755'}:
        raise ValueError('source is not a regular Git file: '+path)
    return oid


def _license(tree,path):
    for parent in PurePosixPath(path).parents:
        candidates=sorted(str(parent/name) for name in ('LICENSE','LICENSE.txt','LICENSE.md','COPYING','COPYING.txt')
                          if str(parent/name) in tree)
        if candidates:
            if len(candidates)>1:
                return None,None
            return candidates[0],_regular(tree,candidates[0])
    return None,None


def _terms(text):
    return set(re.findall(r'[a-z0-9]{4,}',text.lower())) - {
        'skills','workflow','recipe','google','workspace','gws','skill','command','provider','before','after','using'}


def inventory(ledger,provider,pin,source,method_ids=()):
    tree=_tree(source,pin)
    rows=[r for r in ledger['records'] if r['repo']==provider and r['revision']==pin and r['status'].startswith('PENDING_')]
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('empty or duplicate source scope')
    files=[]
    paths=set()
    for r in rows:
        path=r['path']+'/SKILL.md'
        if not re.fullmatch(r'[A-Za-z0-9._/-]+',path) or path.startswith('/') or any(p in {'','.','..'} for p in path.split('/')):
            raise ValueError('invalid catalog path')
        if path in paths:
            raise ValueError('duplicate provider skill path: '+path)
        paths.add(path)
        oid=_regular(tree,path)
        if oid is None:
            raise ValueError('missing pinned source: '+path)
        lp,lb=_license(tree,path)
        files.append((r['id'],path,oid,lp,lb))
    texts=_blobs(source,[oid for _,_,b,_,lic in files for oid in (b,lic) if oid])
    fingerprints=defaultdict(list)
    for ident,_,oid,_,_ in files:
        fingerprints[oid].append(ident)
    terms={ident:_terms(ident) for ident in set(method_ids)}
    results=[]
    for ident,path,oid,lp,lb in files:
        grant=texts.get(lb,'')
        license='MIT' if 'MIT License' in grant and 'Permission is hereby granted' in grant else 'UNVERIFIED'
        if ('Redistribution and use in source and binary forms' in grant
                and 'Redistributions of source code must retain' in grant
                and 'Redistributions in binary form must reproduce' in grant
                and 'may be used to endorse or promote products derived' in grant
                and 'THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS' in grant):
            license='BSD-3-Clause'
        if 'GNU General Public License' in grant and 'either version 2 of the License' in grant:
            license='GPL-2.0-or-later'
        if 'Apache License' in grant and 'Version 2.0, January 2004' in grant and len(grant)>9000:
            license='Apache-2.0'
        lines=texts[oid].splitlines()
        description=' '.join(s for s in lines[:7] if s.startswith(('description:','name:')))[:240]
        words=_terms(path+' '+description)
        hints=[(len(v&words),name) for name,v in terms.items() if v&words]
        results.append(dict(id=ident,source_path=path,blob=oid,license=license,license_path=lp,license_blob=lb,
                            line_count=len(lines),overlap_hints=[x[1] for x in sorted(hints,key=lambda x:(-x[0],x[1]))[:4]],
                            identical_source_ids=sorted(set(fingerprints[oid])-{ident})))
    return dict(provider=provider,revision=pin,records=results)


def reconcile(ledger,inv,plan,existing,new):
    source={r['id']:r for r in inv['records']}
    if len(source)!=len(inv['records']) or not source or len(plan)!=len(source) or {r['id'] for r in plan}!=set(source):
        raise ValueError('plan must cover the exact batch with no duplicate IDs')
    if new & existing or not all(NEW_ID.fullmatch(x) for x in new):
        raise ValueError('new methods collide or do not use the advisory namespace')
    updated=deepcopy(ledger)
    ledger_rows={r['id']:r for r in updated['records']}
    if len(ledger_rows)!=len(updated['records']):
        raise ValueError('duplicate ledger identity')
    review=[];used=set()
    for p in sorted(plan,key=lambda x:x['id']):
        src=source[p['id']]
        r=ledger_rows[p['id']]
        if set(p)!=DECISION_FIELDS or p['blob']!=src['blob'] or (r['repo'],r['revision'],r['path']+'/SKILL.md')!=(inv['provider'],inv['revision'],src['source_path']):
            raise ValueError('plan schema or source identity mismatch')
        if not r['status'].startswith('PENDING_') or not HEX.fullmatch(p['blob']) or not SPANS.fullmatch(p['reviewed_lines']):
            raise ValueError('historical row, invalid blob or invalid source ranges')
        for span in p['reviewed_lines'].split(','):
            a,b=map(int,span.split('-'))
            if not 1<=a<=b<=src['line_count']:
                raise ValueError('review range outside source')
        if not all(isinstance(p[key],str) and p[key].strip() for key in ('reason','group')):
            raise ValueError('missing review reason or group')
        d,m=p['decision'],p['mapping']
        if d in ADOPT and m in new and src['license'] in {'MIT','Apache-2.0','BSD-3-Clause'}:
            status='ADAPTED_GUIDED_OFFLINE';used.add(m)
        elif d==RETAIN and m in existing:
            status=d
        elif d in HOLDS and m is None:
            status=d
        else:
            raise ValueError('decision, reviewed license and mapping are incompatible')
        r.update(status=status,mapping=m)
        review.append({**p,**{k:src[k] for k in ('source_path','license','license_path','license_blob')},
                       'provider':inv['provider'],'revision':inv['revision']})
    if used!=new:
        raise ValueError('missing source contribution for a new method')
    updated['counts']=dict(Counter(r['status'] for r in updated['records']))
    return updated,dict(counts=dict(Counter(r['decision'] for r in review)),records=review)


def audit_sample(review):
    strata=defaultdict(list)
    for row in review:
        strata[(row['group'],row['decision'])].append(row)
    return [min(rows,key=lambda x:sha256(x['id'].encode()).hexdigest())['id']
            for _,rows in sorted(strata.items())]


def registered_batches(aoa, *, after=None):
    """Repository regression support; filenames are only read from a trusted local registry."""
    names=json.loads(DEV_BATCH_REGISTRY.read_text())['reviews']
    if len(names)!=len(set(names)) or any(not re.fullmatch(r'[A-Z0-9_]+_REVIEW.json',n) for n in names):
        raise ValueError('invalid review registry')
    if after is not None:
        names=names[names.index(after)+1:]
    return [row for name in names for row in json.loads((aoa/name).read_text())['records']]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger',type=Path);parser.add_argument('repo',type=Path)
    parser.add_argument('provider');parser.add_argument('pin')
    parser.add_argument('--index',type=Path)
    parser.add_argument('--families',type=Path,help='Trusted directory of base-family JSON files')
    parser.add_argument('--plan',type=Path,help='Reviewed JSON rows; emits a proposal without writing the ledger')
    parser.add_argument('--new-id',action='append',default=[])
    args=parser.parse_args()
    ids=[r['id'] for r in json.loads(args.index.read_text())['cards']] if args.index else []
    if args.families:
        ids.extend(c['id'] for f in sorted(args.families.glob('*.json')) for c in json.loads(f.read_text())['cards'])
    ledger=json.loads(args.ledger.read_text())
    inv=inventory(ledger,args.provider,args.pin,args.repo,ids)
    result=inv
    if args.plan:
        proposed,review=reconcile(ledger,inv,json.loads(args.plan.read_text()),set(ids),set(args.new_id))
        review['audit_sample']=audit_sample(review['records'])
        result={'ledger':proposed,'review':review}
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
