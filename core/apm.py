"""ACP portable memory: explicit SQLite storage, scoped immutable records, JSON exchange.
Imported records never bring trusted approval. No network, secrets, or automatic writes.
"""
import argparse
import json
import sqlite3
from pathlib import Path
from ppe import canonical,digest,require,string,unique_strings,PHASES,hexhash

KINDS=('semantic','episodic','procedural','relational','evolution')
SCHEMA=1

def scope_ok(s):
    return isinstance(s,dict) and set(s)=={'project','task_class','version','phase'} and all(string(v) for v in s.values()) and s['phase'] in PHASES

def record(kind,scope,lesson,evidence,*,dependencies=None,privacy='private'):
    r={'schema':SCHEMA,'kind':kind,'scope':scope,'lesson':lesson,'evidence':evidence,
       'dependencies':dependencies or [],'privacy':privacy}
    r['id']=digest(r);validate(r);return json.loads(canonical(r))

def validate(r):
    require(isinstance(r,dict) and set(r)=={'schema','kind','scope','lesson','evidence','dependencies','privacy','id'},'invalid record fields')
    require(type(r['schema']) is int and r['schema']==SCHEMA and r['kind'] in KINDS and scope_ok(r['scope']),'invalid record scope/schema')
    require(string(r['lesson']) and len(r['lesson'].encode('utf-8'))<=16000,'invalid lesson')
    require(unique_strings(r['evidence']) and bool(r['evidence']) and unique_strings(r['dependencies']),'invalid evidence/dependencies')
    require(r['privacy'] in ('private','redacted') and hexhash(r['id']),'invalid privacy/identity')
    require(r['id']==digest({k:v for k,v in r.items() if k!='id'}),'record digest mismatch')
    return r

def backend(*,github_private_rw=False,github_authorized=False,local_persistent=False,project_file_rw=False,project_authorized=False,offline_only=False):
    vals=(github_private_rw,github_authorized,local_persistent,project_file_rw,project_authorized,offline_only)
    require(all(type(v) is bool for v in vals),'invalid observations')
    if not offline_only and github_private_rw and github_authorized: choice='GITHUB_PRIVATE_GUIDED'
    elif local_persistent: choice='SQLITE_LOCAL'
    elif not offline_only and project_file_rw and project_authorized: choice='PROJECT_FILE_GUIDED'
    else: choice='PORTABLE_JSON_MANUAL'
    return {'backend':choice,'assurance':'CALLER_OBSERVATIONS_ONLY','auto_sync':False}

class Memory:
    def __init__(self,path,*,existing=False,read_only=False):
        uri=existing or read_only
        target=Path(path).resolve().as_uri()+('?mode=ro' if read_only else '?mode=rw') if uri else str(path)
        self.db=sqlite3.connect(target,timeout=10,uri=uri)
        self.db.execute('PRAGMA foreign_keys=ON')
        if read_only:self.db.execute('PRAGMA query_only=ON')
        if uri:return
        self.db.executescript('''CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reviews(seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT NOT NULL REFERENCES records(id),
        decision TEXT NOT NULL, ref TEXT NOT NULL, UNIQUE(id, decision, ref));''')
    def __enter__(self):return self
    def __exit__(self,*args):self.db.close()
    def _insert(self,r):
        validate(r);body=canonical(r)
        old=self.db.execute('SELECT body FROM records WHERE id=?',(r['id'],)).fetchone()
        if old is not None:require(old[0]==body,'identity conflict');return False
        self.db.execute('INSERT INTO records VALUES (?,?)',(r['id'],body));return True
    def put(self,r):
        with self.db:return self._insert(r)
    def get(self,ident):
        row=self.db.execute('SELECT body FROM records WHERE id=?',(ident,)).fetchone()
        require(row is not None,'unknown memory id');r=validate(json.loads(row[0]));require(r['id']==ident,'row identity mismatch');return r
    def status(self,ident):
        self.get(ident)
        row=self.db.execute('SELECT decision,ref FROM reviews WHERE id=? ORDER BY seq DESC LIMIT 1',(ident,)).fetchone()
        return {'status':row[0],'review_ref':row[1]} if row else {'status':'DRAFT','review_ref':None}
    def review(self,ident,decision,ref,*,owner_confirmed=False):
        """Explicit caller attestation, not authenticated owner or evidence."""
        require(decision in ('REVIEWED_HINT','RETIRED') and string(ref) and owner_confirmed is True,'explicit owner confirmation required')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');self.get(ident)
            if self.db.execute('SELECT 1 FROM reviews WHERE id=? AND decision=? AND ref=?',(ident,decision,ref)).fetchone():return False
            self.db.execute('INSERT INTO reviews(id,decision,ref) VALUES (?,?,?)',(ident,decision,ref));return True
    def find(self,scope,*,current_dependencies=(),reviewed_only=False):
        require(scope_ok(scope) and isinstance(current_dependencies,(list,tuple)) and all(string(x) for x in current_dependencies) and type(reviewed_only) is bool,'invalid lookup')
        found=[]
        for ident, in self.db.execute('SELECT id FROM records ORDER BY id').fetchall():
            r=self.get(ident)
            if r['scope']!=scope or not set(r['dependencies'])<=set(current_dependencies):continue
            state=self.status(ident)
            if state['status']=='RETIRED' or (reviewed_only and state['status']!='REVIEWED_HINT'):continue
            found.append({'record':r,**state,'assurance':'ADVISORY_DATA_REVIEW_REQUIRED'})
        return found
    def export(self,scope,*,reviewed_export=False,include_private=False):
        require(reviewed_export is True and type(include_private) is bool and scope_ok(scope),'explicit reviewed scope required')
        records=[]
        for ident, in self.db.execute('SELECT id FROM records ORDER BY id').fetchall():
            r=self.get(ident)
            # Retired lessons cannot accidentally revive on another host.
            if r['scope']==scope and self.status(ident)['status']!='RETIRED' and (include_private or r['privacy']=='redacted'):records.append(r)
        payload={'schema':SCHEMA,'scope':scope,'records':records,'note':'Imported as drafts; no approval or authority transferred.'}
        return dict(payload,bundle_id=digest(payload))
    def import_bundle(self,bundle,scope):
        require(isinstance(bundle,dict) and set(bundle)=={'schema','scope','records','note','bundle_id'},'invalid bundle')
        require(type(bundle['schema']) is int and bundle['schema']==SCHEMA and scope_ok(scope) and bundle['scope']==scope,'bundle scope/schema mismatch')
        require(bundle['bundle_id']==digest({k:v for k,v in bundle.items() if k!='bundle_id'}),'bundle digest mismatch')
        rs=bundle['records'];require(isinstance(rs,list) and len(rs)<=10000,'invalid bundle size')
        for r in rs:validate(r);require(r['scope']==scope,'cross-scope record')
        require(len({r['id'] for r in rs})==len(rs),'duplicate bundle record')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');added=sum(self._insert(r) for r in rs)
        return {'added':added,'already_present':len(rs)-added,'imported_approval':False,'bundle_id':bundle['bundle_id']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['backend','put','find','export','import','review']);p.add_argument('input',type=Path);p.add_argument('--db',type=Path);a=p.parse_args()
    data=json.loads(a.input.read_text(encoding='utf-8'))
    if a.mode=='backend':out=backend(**data)
    else:
        require(a.db is not None,'explicit --db required')
        with Memory(a.db) as m:
            if a.mode=='put':out={'added':m.put(data),'id':data['id']}
            elif a.mode=='find':out=m.find(**data)
            elif a.mode=='export':out=m.export(**data)
            elif a.mode=='import':out=m.import_bundle(**data)
            else:out={'changed':m.review(**data)}
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
