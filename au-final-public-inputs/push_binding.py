#!/usr/bin/env python3
"""Derive path evidence from the checked-out Git commit, not fabricated webhook fields."""
import hashlib,json,os,pathlib,re,subprocess,sys
AUTH='au-final-public-inputs/authorization.json'
BRANCH='refs/heads/candidate/au-ram-final-public-pilot'
REPO='AcoBenny/AEGIS-Control-Plane'
def need(ok,why):
    if not ok: raise ValueError(why)
def git(*args):
    return subprocess.check_output(['git',*args],stderr=subprocess.DEVNULL)
def derive(event,env,repo,head,parents,message,changes,auth_bytes,phase):
    need(env.get('GITHUB_EVENT_NAME')=='push' and env.get('GITHUB_RUN_ATTEMPT')=='1','push-attempt')
    need(env.get('GITHUB_REPOSITORY')==REPO and env.get('GITHUB_REF')==BRANCH,'repository-ref')
    need(event.get('forced') is False and event.get('deleted') is False and event.get('created') is False and event.get('ref')==BRANCH,'push-flags')
    need(re.fullmatch('[0-9a-f]{40}',head) and env.get('GITHUB_SHA')==event.get('after')==head,'head-binding')
    need(len(parents)==1 and event.get('before')==parents[0],'single-commit-lineage')
    old=event.get('head_commit') or {}
    need(old.get('id')==head and old.get('message','').strip()==message,'head-commit')
    need(phase in ('preflight','benchmark'),'phase')
    digest=hashlib.sha256(auth_bytes).hexdigest()
    need(message=='AU-FINAL-'+phase.upper()+' '+digest,'authorization-title')
    need(repo.get('full_name')==REPO and repo.get('visibility')=='public' and repo.get('private') is False,'live-public-repository')
    original=event.get('repository') or {}
    need(original.get('full_name')==REPO and original.get('private') is False and original.get('visibility','public')=='public','event-public-repository')
    added=[p for s,p in changes if s=='A']; modified=[p for s,p in changes if s=='M']
    need(AUTH in added+modified,'authorization-change')
    # Preserve the raw webhook separately. Only fill absent fields from independent, inspected Git/API data.
    derived=json.loads(json.dumps(event)); h=derived['head_commit']
    for key,actual in [('added',added),('modified',modified)]:
        if key in h: need(isinstance(h[key],list) and set(h[key])==set(actual),'contradictory-'+key)
        else: h[key]=actual
    derived['repository'].setdefault('visibility',repo['visibility'])
    return derived

def main():
    phase,repo_path,out=sys.argv[1:];raw=pathlib.Path(os.environ['GITHUB_EVENT_PATH']).read_bytes();event=json.loads(raw)
    head=git('rev-parse','HEAD').decode().strip();parents=git('show','-s','--format=%P',head).decode().split();message=git('show','-s','--format=%B',head).decode().strip()
    need(len(parents)==1,'parent-count')
    bits=git('diff','--name-status','--no-renames','-z',parents[0],head).split(b'\0');need(bits[-1:]==[b''] and (len(bits)-1)%2==0,'diff-format')
    changes=[(bits[i].decode(),bits[i+1].decode()) for i in range(0,len(bits)-1,2)]
    auth=pathlib.Path(AUTH).read_bytes();need(auth==git('show',head+':'+AUTH),'working-tree-auth')
    derived=derive(event,os.environ,json.loads(pathlib.Path(repo_path).read_text()),head,parents,message,changes,auth,phase)
    data=json.dumps(derived,separators=(',',':'),sort_keys=True).encode();pathlib.Path(out).write_bytes(data)
    print(json.dumps({'status':'PUSH_PATH_EVIDENCE_DERIVED_FROM_GIT','raw_event_sha256':hashlib.sha256(raw).hexdigest(),'derived_event_sha256':hashlib.sha256(data).hexdigest(),'head':head,'parent':parents[0],'authorization_sha256':hashlib.sha256(auth).hexdigest()}))
if __name__=='__main__':
    try: main()
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as e:
        print('HOLD push binding: '+(str(e) if isinstance(e,ValueError) else type(e).__name__),file=sys.stderr);sys.exit(1)
