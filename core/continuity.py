"""Portable ACP journal handoff; SQLite transaction, private JSON, owner-held pin.
No network, authentication or automatic synchronization. Trusted operator must
retain the latest independent pin and enforce single-writer handoff across hosts.
"""
import argparse
import json
from pathlib import Path
from ace import Convergence, contract_fields, validate_question, ident, OUTCOMES, AEE_BATCH_PREFIX
from apm import validate, scope_ok
from ppe import canonical, digest, require, string, hexhash

MAX_BYTES = 16 * 1024 * 1024
NOTE = 'Private handoff; imported memory hints are drafts; no approval or authority transferred.'


def scopes_checked(scopes,root):
    require(isinstance(scopes,list) and len(scopes)<=32,'invalid selected scopes')
    require(all(scope_ok(s) and s['project']==root['project'] and s['version']==root['revision'] for s in scopes),'cross-project or revision scope')
    require(len({canonical(s) for s in scopes})==len(scopes),'duplicate scope')
    return sorted(scopes,key=canonical)


def validate_snapshot(s,root):
    # The independently retained expected digest is the integrity anchor. These
    # checks are defensive structural guards, not replay/authentication of history.
    fields={'root','initial_questions','budget','reserve','plan_id','questions','attempts','resolved','aliases','candidates','invalidations'}
    require(isinstance(s,dict) and set(s)==fields and s['root']==root,'journal scope/schema mismatch')
    budget,reserve=s['budget'],s['reserve']
    require(type(budget) is int and 1<=budget<=1000 and type(reserve) is int and 0<=reserve<=budget,'invalid journal budget')
    require(s['plan_id']==digest({k:s[k] for k in ('root','initial_questions','budget','reserve')}),'plan identity mismatch')
    qs=s['questions'];initial=s['initial_questions'];ats=s['attempts']
    require(isinstance(qs,dict) and isinstance(initial,list) and bool(initial) and len(initial)<=budget and len(qs)<=len(initial)+budget,'invalid frontier')
    for key,q in qs.items():
        require(validate_question(q,root)['id']==key,'question identity mismatch')
    require(len({q['id'] for q in initial})==len(initial) and all(qs.get(q['id'])==q and q['required'] and q['parent_ref'] is None for q in initial),'initial frontier changed')
    require({q['id'] for q in initial}=={key for key,q in qs.items() if q['required']},'mandatory frontier drift')
    require(isinstance(ats,list) and len(ats)<=budget,'journal exceeds budget')
    by_id={};receipts=set();counts={};pending=[];aee_trials=set()
    for n,a in enumerate(ats,1):
        require(isinstance(a,dict) and a.get('question') in qs and string(a.get('strategy')) and ident(a['strategy'])==a['strategy'] and hexhash(a.get('contract_id')),'invalid attempt')
        if a['strategy'].startswith(AEE_BATCH_PREFIX):
            trial=a['strategy'][len(AEE_BATCH_PREFIX):]
            require(hexhash(trial) and trial not in aee_trials and hexhash(a.get('aee_snapshot'))
                    and qs[a['question']]['lane']=='ppe' and qs[a['question']]['scope'].startswith('aee/'),
                    'invalid or repeated AEE reservation')
            aee_trials.add(trial)
        else:require('aee_snapshot' not in a,'unexpected AEE snapshot')
        key=(a['question'],a['strategy']);counts[key]=counts.get(key,0)+1
        require(counts[key]<=2 and a.get('id')==digest([s['plan_id'],n,*key]),'attempt identity/ceiling')
        outcome=a.get('outcome');require(outcome is None or outcome in OUTCOMES,'invalid outcome')
        if outcome in (None,'UNCERTAIN'):pending.append(n)
        if outcome is not None:require(string(a.get('receipt')) and isinstance(a.get('new_findings'),list) and type(a.get('recoverable')) is bool,'invalid attempt receipt')
        local_receipts=set()
        for k in ('receipt','uncertain_receipt'):
            if k in a:
                require(string(a[k]) and a[k] not in receipts,'duplicate attempt receipt');local_receipts.add(a[k])
        receipts.update(local_receipts)
        for f in a.get('new_findings',[]):
            require(isinstance(f,dict) and set(f)=={'origin','finding','locator'} and all(string(v) for v in f.values()),'invalid finding')
        require(outcome=='INSPECTED' or not a.get('new_findings'),'uninspected evidence')
        by_id[a['id']]=a
    require(not pending or pending==[len(ats)],'multiple or nonfinal pending attempts')
    require(isinstance(s['resolved'],dict),'invalid resolutions')
    for qid,r in s['resolved'].items():
        a=by_id.get(r.get('attempt'),{})
        require(qid in qs and a.get('question')==qid and a.get('receipt')==r.get('receipt') and a.get('outcome')=='INSPECTED' and bool(a.get('new_findings')),'unsupported resolution')
    require(isinstance(s['aliases'],dict) and isinstance(s['candidates'],dict) and isinstance(s['invalidations'],list),'invalid journal metadata')
    for aid,c in s['candidates'].items():
        require(aid in by_id and c.get('status')=='DRAFT_UNTRUSTED' and c.get('owner_lock')==root['owner_lock'] and c.get('candidate_id')==digest({k:v for k,v in c.items() if k!='candidate_id'}),'candidate scope or identity')
    return s


class Handoff:
    def __init__(self,path):
        self.guard=Convergence(path);self.db=self.guard.db
        self.db.execute('CREATE TABLE IF NOT EXISTS ace_imports (owner_lock TEXT PRIMARY KEY, bundle_id TEXT NOT NULL)');self.db.commit()
    def __enter__(self):return self
    def __exit__(self,*args):self.guard.__exit__(*args)
    def export(self,contract,scopes,*,reviewed_private=False,source_ref,seal=False):
        """Explicit private export; seal source atomically for single-writer transfer.
        An uncertain/pending reservation is preserved and must be reconciled at destination.
        A seal is irreversible here; keep the bundle and independent pin before switching.
        """
        require(reviewed_private is True and seal is True and string(source_ref),'explicit private review, source reference and seal required')
        root=contract_fields(contract);scopes=scopes_checked(scopes,root)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=validate_snapshot(self.guard._contract(contract),root)
            # Durable local outbox allows exact recovery if the response is lost.
            self.db.execute('CREATE TABLE IF NOT EXISTS ace_outbox (owner_lock TEXT PRIMARY KEY, body TEXT NOT NULL)')
            old=self.db.execute('SELECT body FROM ace_outbox WHERE owner_lock=?',(root['owner_lock'],)).fetchone()
            if old:
                b=json.loads(old[0]);require(b['bundle_id']==digest({k:v for k,v in b.items() if k!='bundle_id'}),'outbox integrity mismatch')
                require(b['scopes']==scopes and b['source_ref']==source_ref and b['journal']==s,'existing handoff; recover original bundle instead')
                require(self.db.execute('SELECT bundle_id FROM ace_handoff WHERE owner_lock=?',(root['owner_lock'],)).fetchone()==(b['bundle_id'],),'outbox seal mismatch');return b
            require(self.db.execute('SELECT 1 FROM ace_handoff WHERE owner_lock=?',(root['owner_lock'],)).fetchone() is None,'already sealed')
            rows=[]
            for rid, in self.db.execute('SELECT id FROM records ORDER BY id').fetchall():
                r=self.guard.memory.get(rid)
                if r['scope'] in scopes:rows.append({'record':r,'retired':self.guard.memory.status(rid)['status']=='RETIRED'})
            body={'schema':1,'privacy':'private','source_ref':source_ref,'root':root,'journal':s,'scopes':scopes,'memory':rows,'note':NOTE}
            b=dict(body,bundle_id=digest(body));require(len(canonical(b).encode())<=MAX_BYTES,'bundle too large')
            self.db.execute('INSERT INTO ace_outbox VALUES (?,?)',(root['owner_lock'],canonical(b)))
            self.db.execute('INSERT INTO ace_handoff VALUES (?,?)',(root['owner_lock'],b['bundle_id']))
        return b
    def restore(self,contract,bundle,*,expected_bundle_id,reviewed_private=False,single_writer_confirmed=False):
        require(reviewed_private is True and single_writer_confirmed is True,'explicit review and single-writer confirmation required')
        root=contract_fields(contract)
        require(isinstance(bundle,dict) and set(bundle)=={'schema','privacy','source_ref','root','journal','scopes','memory','note','bundle_id'},'invalid bundle fields')
        require(type(bundle['schema']) is int and bundle['schema']==1 and bundle['privacy']=='private' and bundle['root']==root and bundle['note']==NOTE and string(bundle['source_ref']),'handoff scope/schema mismatch')
        require(len(canonical(bundle).encode())<=MAX_BYTES,'bundle too large')
        require(hexhash(expected_bundle_id) and expected_bundle_id==bundle['bundle_id']==digest({k:v for k,v in bundle.items() if k!='bundle_id'}),'independently retained latest pin mismatch')
        scopes=scopes_checked(bundle['scopes'],root);s=validate_snapshot(bundle['journal'],root);rows=bundle['memory']
        require(isinstance(rows,list) and len(rows)<=10000,'invalid memory rows')
        ids=set()
        for row in rows:
            require(isinstance(row,dict) and set(row)=={'record','retired'} and type(row['retired']) is bool,'invalid memory row')
            r=validate(row['record']);require(r['scope'] in scopes and r['id'] not in ids,'memory scope or duplicate');ids.add(r['id'])
        lock=root['owner_lock']
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            existing=self.db.execute('SELECT 1 FROM ace_journal WHERE owner_lock=?',(lock,)).fetchone()
            if existing:
                prior=self.db.execute('SELECT bundle_id FROM ace_imports WHERE owner_lock=?',(lock,)).fetchone()
                require(prior==(expected_bundle_id,) and self.guard._read(lock)==s,'existing/diverged journal; never overwrite or rollback')
                require(self.db.execute('SELECT 1 FROM ace_handoff WHERE owner_lock=?',(lock,)).fetchone() is None,'destination already sealed')
                return {'status':'ALREADY_RESTORED','bundle_id':expected_bundle_id,'remaining_units':s['budget']-len(s['attempts']),'imported_approval':False}
            # Do not silently merge existing same-scope memory or its reviews.
            for rid, in self.db.execute('SELECT id FROM records').fetchall():
                require(self.guard.memory.get(rid)['scope'] not in scopes,'destination memory scope already exists; reconcile explicitly')
            for row in rows:
                r=row['record'];self.guard.memory._insert(r)
                if row['retired']:
                    self.db.execute('INSERT INTO reviews(id,decision,ref) VALUES (?,?,?)',(r['id'],'RETIRED','handoff:'+expected_bundle_id))
            self.db.execute('INSERT INTO ace_journal VALUES (?,?,?)',(lock,canonical(s),digest(s)))
            self.db.execute('INSERT INTO ace_imports VALUES (?,?)',(lock,expected_bundle_id))
        return {'status':'RESTORED_REVIEW_REQUIRED','bundle_id':expected_bundle_id,'remaining_units':s['budget']-len(s['attempts']),'memory_records':len(rows),'retired':sum(r['retired'] for r in rows),'imported_approval':False,'decision':self.guard.status(contract)['decision']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['export','restore']);p.add_argument('input',type=Path);p.add_argument('--db',type=Path,required=True);a=p.parse_args()
    with Handoff(a.db) as h:out=getattr(h,a.mode)(**json.loads(a.input.read_text(encoding='utf-8')))
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
