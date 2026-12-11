#!/usr/bin/env python3
"""Deterministic prospective overlay; never runs a model or authorizes a trial."""
import argparse, hashlib, pathlib, re, zipfile
BASE='ea1803da22dec2109c35b7f9679b9e91e9f91f9032bca936fa3ec73eb84b1cfb'
HELPER='cf8f15d61b439790f915819977604cdae3148da61a4a17ccc45c4803d4be346f'
OLD_SCHEDULE='3dc8baa6ddbb04a288ae0aafd08b3676332b6144aba5bb1aa5a19af64104f70a'
OLD_PILOT='79749032cc504882f3aefc0b953da511f3c959c545240f31d3caf290c14537ea'
TASKS='0449dda4c4ea1fe2c5f17faa58b34b2a611951bde7cbdabd8d2c99c08656a8d7'
PREFLIGHT='155a14cf8811b5ceb6f00ef93463d0cd489141992048100131b1c757cdc65bde'
PARENT_FREEZE='4b26dcda3e62d851cac98447099b2292714eabade316f012a3c1385577bd3c5a'
PARENT_EVIDENCE='53283112069d27ee6c46803d69e53b828b3b52f331c585c4ac81fd5d46dae5fc'
PARENT_REVIEW='ad3382f73ec6e4ee9152105243fb90bf58c6870cc21fba0b14d17d7b7a8f3f44'
TRUTH='93287c78ad49262a6a63601bdf7f01ff2d66c95944ad732501e93676d15668fb'
RUBRIC='2c1a2c71d11e9ff1fa29e4fadb25f3dfb0cd347320e8e50cc60f244457081581'
SEALED='d1a93c3b165ce4dd989f581fc55142c59d3b6d6a2cf94f4378c8bbfccdd8614c'
MODEL='1e2d21a4f03ab9e4a9c1976a4b7e88f21de61d65f2c5485d8fde8942be73f1e7'
NEW_AUTH='au-supplemental-inputs/authorization.json'
OLD_AUTH='au-final-public-inputs/authorization.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def one(s,a,b):
    need(s.count(a)==1,'unexpected source shape: '+a[:90]);return s.replace(a,b,1)
def prepare(base,helper,out):
    base,helper,out=map(pathlib.Path,(base,helper,out))
    need(sha(base.read_bytes())==BASE,'original bundle drift')
    need(sha(helper.read_bytes())==HELPER,'push helper drift')
    with zipfile.ZipFile(base) as z:
        names=z.namelist();need(len(names)==len(set(names))==19 and z.testzip() is None,'original archive invalid')
        need(all(not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts and '\\' not in n and not n.endswith('/') for n in names),'archive path')
        files={n:z.read(n) for n in names}
    manifest={n:h for h,n in (l.split('  ',1) for l in files['ADAPTER_SHA256SUMS.txt'].decode().splitlines())}
    need(set(manifest)==set(files)-{'ADAPTER_SHA256SUMS.txt'} and all(sha(files[n])==h for n,h in manifest.items()),'original manifest invalid')
    old=files.copy()
    schedule=files['pilot/SCHEDULE.csv'];need(sha(schedule)==OLD_SCHEDULE,'schedule drift')
    lines=schedule.splitlines(keepends=True);need(len(lines)==13 and all(lines[i].startswith(f'P{i:02},'.encode()) for i in range(1,13)),'unexpected schedule')
    files['pilot/SCHEDULE.csv']=b''.join(lines[:1]+lines[4:]);schedule_pin=sha(files['pilot/SCHEDULE.csv'])
    p=files['pilot/pilot.py'].decode();p=one(p,OLD_SCHEDULE,schedule_pin)
    # Retain original validator and add a prospective, independently accepted supplemental contract.
    extra=f'''    require(sha(raw_tasks)=='{TASKS}', 'original task bytes changed')
    require(f.get('model')=='qwen3.5:2b-q4_K_M' and f.get('model_digest')=='{MODEL}' and f.get('ollama_version')=='0.40.21','original model/runtime changed')
    require(f.get('options')=={{'num_ctx':65536,'num_predict':512,'temperature':0.0,'seed':42}} and f.get('max_seconds')==300 and f.get('think') is False,'supplemental options drift')
    require(f.get('sealed_ground_truth_sha256')=='{TRUTH}' and f.get('rubric_sha256')=='{RUBRIC}' and f.get('owner_sealed_zip_sha256')=='{SEALED}','sealed materials drift')
    require(f.get('independence')=='MIXED_HOST','independence scope changed')
    require(f.get('task_prompt_sha256')=={{k:sha(v['prompt'].encode()) for k,v in task.items()}},'prompt pins changed')
    s=f.get('supplemental',{{}})
    require(isinstance(s,dict) and set(s)=={{'campaign','parent_run_id','parent_freeze_sha256','parent_evidence_sha256','parent_review_sha256','reuse_accepted','reuse_receipt_ids','reuse_review_ref','prior_failure_preserved'}},'supplemental contract missing')
    require(s['campaign']=='AU-SUPPLEMENTAL-18-V1' and type(s['parent_run_id']) is int and s['parent_run_id']==48755095767 and s['parent_freeze_sha256']=='{PARENT_FREEZE}' and s['parent_evidence_sha256']=='{PARENT_EVIDENCE}' and s['parent_review_sha256']=='{PARENT_REVIEW}','parent evidence drift')
    require(s['reuse_accepted'] is True and s['prior_failure_preserved'] is True and s['reuse_receipt_ids']==['P01-A','P01-B','P02-A','P02-B','P03-A','P03-B'] and isinstance(s['reuse_review_ref'],str) and 0<len(s['reuse_review_ref'].strip())<=500 and s['reuse_review_ref'].strip() not in ('TBD','TODO','NOT_RUN','UNKNOWN'),'independent reuse acceptance missing')
'''
    p=one(p,'\ndef run(args):','\n'+extra+'\ndef run(args):')
    p=one(p,"require(response.get('done_reason')=='stop','generation not completed normally')","require(response.get('done_reason')=='stop','generation not completed normally')\n                require(0<response['eval_count']<=opts['num_predict'] and response['prompt_eval_count']>0 and bool(msg['content'].strip()),'output cap or empty generation')")
    p=one(p,"'expected':24","'expected':18")
    files['pilot/pilot.py']=p.encode();pilot_pin=sha(files['pilot/pilot.py'])
    a=files['ci/aggregate.py'].decode();need(a.count('==24')==2 and a.count(':24')==3,'aggregate source shape');a=a.replace('==24','==18').replace(':24',':18')
    a=one(a,"tok['output']==resp['eval_count']","tok['output']==resp['eval_count'] and tok['output']<=opts['num_predict']")
    files['ci/aggregate.py']=a.encode()
    g=files['ci/gate.py'].decode();g=one(g,OLD_PILOT,pilot_pin);g=one(g,OLD_AUTH,NEW_AUTH);g=one(g,"'AU-FINAL-'+phase.upper()","'AU-SUPPLEMENTAL-'+phase.upper()")
    g=one(g,"in (head.get('added') or [])+(head.get('modified') or [])","in (head.get('added') or []) and 'au-supplemental-inputs/authorization.json' not in (head.get('modified') or [])")
    g=one(g,"check(phase in LIMITS and a.get('phase')==phase", "check(phase=='benchmark' and env.get('GITHUB_EVENT_NAME')=='push' and a.get('phase')==phase")
    g=one(g,"type(n) is int and n>=LIMITS[phase]","type(n) is int and n==LIMITS[phase]")
    g=one(g,"pilot.sha(raw_p)==a['preflight_sha256']",f"pilot.sha(raw_p)==a['preflight_sha256']=='{PREFLIGHT}'")
    g=one(g,"f['options']['num_predict']<=1024","f['options']['num_predict']==512")
    files['ci/gate.py']=g.encode()
    h=helper.read_bytes().decode();h=one(h,OLD_AUTH,NEW_AUTH);h=one(h,"'AU-FINAL-'+phase.upper()","'AU-SUPPLEMENTAL-'+phase.upper()")
    h=one(h,"need(phase in ('preflight','benchmark'),'phase')","need(phase=='benchmark','phase')")
    # The supplemental authorization is a create-only first dispatch, never a modification/replay.
    h=one(h,"need(AUTH in added+modified,'authorization-change')","need(AUTH in added and AUTH not in modified,'first supplemental authorization required')")
    files['ci/push_binding.py']=h.encode()
    files['ADAPTER_SHA256SUMS.txt']=''.join(sha(b)+'  '+n+'\n' for n,b in sorted(files.items()) if n!='ADAPTER_SHA256SUMS.txt').encode()
    expected={'pilot/SCHEDULE.csv','pilot/pilot.py','ci/aggregate.py','ci/gate.py','ci/push_binding.py','ADAPTER_SHA256SUMS.txt'}
    need({n for n,b in files.items() if old.get(n)!=b}==expected,'unexpected delta')
    out.mkdir(parents=False,exist_ok=False)
    for n,b in files.items():
        dest=out/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
    return {'schedule':schedule_pin,'pilot':pilot_pin,'manifest':sha(files['ADAPTER_SHA256SUMS.txt']),'files':{n:sha(files[n]) for n in sorted(expected)}}
if __name__=='__main__':
    import json
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('helper');p.add_argument('out');a=p.parse_args();print(json.dumps(prepare(a.base,a.helper,a.out),sort_keys=True))
