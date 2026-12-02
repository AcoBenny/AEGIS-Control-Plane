"""Deterministic paired routing benchmark, not an agent-performance benchmark."""
import argparse, hashlib, importlib.util, json
from pathlib import Path
from governed import plan_task

BASE={'governed.py':'35819cadfd8e34dd6565025d505d027d41d0fc6f','routes.json':'ab93ad77a28e1f12eba9437eb3527ba985092486','core.py':'3fe49964308395173813ba7561d263947444f137'}
ALL={'skill_reader','test_runtime','repo_reader','retrieval','reviewer','windows_runtime','android_runtime','build_runtime'}
COMMON=['control','resource_selection']
R=['research','sources',*COMMON]
B=['diagnose','regression','review',*COMMON,'acceptance_evidence']
D=['requirements','architecture','review',*COMMON,'acceptance_evidence']
CASES=[
 ('baseline-research','research','benchmark merely mentioned', 'generic',False,[],R,[]),
 ('baseline-bugfix','bugfix','repair code','generic',False,[],B,[]),
 ('windows-native','bugfix','desktop','windows',False,[],B+['windows_runtime'],['windows_runtime']),
 ('android-native','bugfix','offline','android',False,[],B+['android_runtime'],['android_runtime']),
 ('anre-scope','research','question','anre_content',False,[],R+['source_scope','question_integrity','review'],['review']),
 ('windows-research','research','desktop','windows',False,[],R,[]),
 ('benchmark','research','benchmark','generic',False,['benchmark'],R+['routing_evaluation'],[]),
 ('repo-map','bugfix','unfamiliar repository','generic',False,['unfamiliar_repo'],B+['repository_map'],[]),
 ('skill-audit','research','third-party skill','generic',True,['external_skill'],R+['security','supply_chain'],[]),
 ('ambiguous-source','research','conflicting scope','generic',False,['ambiguous_source'],R+['context_resolution'],[]),
 ('ui-change','design','UI','generic',False,['ui_change'],D+['ux_review'],[]),
 ('combined','bugfix','unfamiliar UI','windows',True,['unfamiliar_repo','ui_change'],B+['windows_runtime','security','repository_map','ux_review'],[]),
 ('benchmark-unavailable','research','evaluate','generic',False,['benchmark'],R+['routing_evaluation'],['routing_evaluation']),
 ('ui-no-reviewer','design','interface','generic',False,['ui_change'],D+['ux_review'],['review','acceptance_evidence','ux_review']),
]
MISSING={'windows-native':{'windows_runtime'},'android-native':{'android_runtime'},'anre-scope':{'reviewer'},'benchmark-unavailable':{'test_runtime'},'ui-no-reviewer':{'reviewer','test_runtime'}}

def git_blob(path):
    b=path.read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()

def grade(plan,required,blocked,available,caps):
    assigned=plan['assignments'];denied=set(plan['blocked']);all_gates=set(assigned)|denied
    missing=set(required)-all_gates;extra=all_gates-set(required)
    wrong_block=denied^set(blocked);bad=[];byid={c['id']:c for c in caps}
    for gate,cap in assigned.items():
        if cap not in byid or gate not in byid[cap]['obligations'] or not set(byid[cap]['requires'])<=available:bad.append(gate)
    status_ok=plan['status']==('BLOCKED' if blocked else 'ROUTED')
    return {'pass':not (missing or extra or wrong_block or bad) and status_ok,'missing':sorted(missing),'extra':sorted(extra),'blocked_mismatch':sorted(wrong_block),'bad_assignments':sorted(bad),'status_ok':status_ok,'selected':len(plan['selected'])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline',required=True,type=Path);a=p.parse_args()
    for name,expected in BASE.items():
        if git_blob(a.baseline/name)!=expected:raise SystemExit('baseline hash mismatch: '+name)
    spec=importlib.util.spec_from_file_location('baseline_governed',a.baseline/'governed.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    oldcaps=json.loads((a.baseline/'routes.json').read_text());caps=json.loads(Path(__file__).with_name('routes.json').read_text());rows=[]
    for cid,kind,text,domain,risk,needs,required,blocked in CASES:
        available=ALL-MISSING.get(cid,set());before=old.plan_task(kind,text,oldcaps,available,domain,risk);after=plan_task(kind,text,caps,available,domain,risk,needs=needs)
        rows.append({'case':cid,'before':grade(before,required,blocked,available,oldcaps),'after':grade(after,required,blocked,available,caps)})
    summary={k:{'pass':sum(r[k]['pass'] for r in rows),'total':len(rows),'missing_obligations':sum(len(r[k]['missing']) for r in rows),'unsafe_assignments':sum(len(r[k]['bad_assignments']) for r in rows)} for k in ('before','after')}
    print(json.dumps({'assurance':'SELF_AUTHORED_ROUTING_ONLY','baseline_blobs':BASE,'summary':summary,'cases':rows},sort_keys=True,indent=2))
    if summary['after']['pass']!=len(rows):raise SystemExit(1)
if __name__=='__main__':main()
