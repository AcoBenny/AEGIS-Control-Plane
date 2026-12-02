"""AEGIS-003 isolated gated fixture; trusted local operator, not hostile-runtime isolation."""
import hmac, hashlib, json, sqlite3, re
from contextlib import contextmanager
from core import canonical, fingerprint, compile_route

class Gate:
    def __init__(self,path,key):
        if not isinstance(key,bytes) or len(key)<32: raise ValueError('owner key required')
        self.key=key; self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute('CREATE TABLE IF NOT EXISTS governed(id TEXT PRIMARY KEY, body TEXT NOT NULL, mac TEXT NOT NULL)')
    def close(self): self.db.close()
    def mac(self,domain,obj): return hmac.new(self.key,canonical([domain,obj]).encode(),hashlib.sha256).hexdigest()
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try: yield; self.db.commit()
        except BaseException: self.db.rollback(); raise
    def checked(self,t,body,mac):
        if not hmac.compare_digest(self.mac('state',[t,body]),mac): raise ValueError('state authentication failed')
        s=json.loads(body)
        if s['task']!=t: raise ValueError('task mismatch')
        return s
    def status(self,t):
        row=self.db.execute('SELECT body,mac FROM governed WHERE id=?',(t,)).fetchone()
        if row is None: raise KeyError(t)
        return self.checked(t,*row)
    def save(self,t,s):
        body=canonical(s); self.db.execute('UPDATE governed SET body=?,mac=? WHERE id=?',(body,self.mac('state',[t,body]),t))
    def open(self,t,c):
        if not isinstance(t,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',t): raise ValueError('invalid task id')
        if set(c)!={'objective','revision','target','expected','limit','review'} or any(not isinstance(c[k],str) or not c[k] or len(c[k])>1024 for k in ('objective','revision','target','expected')) or c['target']!='sample' or type(c['limit']) is not int or not 1<=c['limit']<=100 or type(c['review']) is not bool: raise ValueError('invalid fixture contract')
        s={'task':t,'contract':c,'route':['preflight','effect','readback']+(['independent_review'] if c['review'] else []),'attempts':0,'failures':0,'value':None,'accepted':False,'receipts':[]}
        body=canonical(s)
        with self.tx():
            self.db.execute('INSERT OR IGNORE INTO governed VALUES (?,?,?)',(t,body,self.mac('state',[t,body])))
            if self.status(t)['contract']!=c: raise ValueError('objective locked')
    def receipt(self,s,operation,status,fp=None):
        r={'task':s['task'],'contract':fingerprint(s['contract']),'operation':operation,'status':status,'intent':fp,'sequence':len(s['receipts'])+1,'assurance':'LOCAL_GATED_FIXTURE'}
        return dict(r,mac=self.mac('receipt',r))
    def verify_receipt(self,r):
        if not isinstance(r,dict) or not isinstance(r.get('mac'),str): return False
        return hmac.compare_digest(r['mac'],self.mac('receipt',{k:v for k,v in r.items() if k!='mac'}))
    def hold(self,t,s,status):
        for r in s['receipts']:
            if r['operation']=='hold' and r['status']==status: return r
        r=self.receipt(s,'hold',status);s['receipts'].append(r);self.save(t,s);return r
    def put(self,t,value):
        if not isinstance(value,str) or len(value)>1024: raise ValueError('invalid typed input')
        with self.tx():
            s=self.status(t); c=s['contract']; fp=fingerprint([t,c,'put',c['target'],value])
            for r in s['receipts']:
                if r['intent']==fp: return r
            if s['accepted']: return self.hold(t,s,'CLOSED')
            if s['failures']>=2: return self.hold(t,s,'PIVOT')
            if s['attempts']>=c['limit']: return self.hold(t,s,'DENY_BUDGET')
            s['attempts']+=1
            if value!=c['expected'] or s['value'] is not None:
                status='DENY_CONTRACT';s['failures']+=1
            else: status='ALLOW';s['value']=value
            r=self.receipt(s,'put',status,fp);s['receipts'].append(r);self.save(t,s);return r
    def accept(self,t):
        with self.tx():
            s=self.status(t);c=s['contract']; good=any(r['operation']=='put' and r['status']=='ALLOW' and self.verify_receipt(r) for r in s['receipts'])
            if not good or s['value']!=c['expected']: return {'status':'BLOCKED'}
            if c['review']: return {'status':'BLOCKED_REVIEW'}
            if not s['accepted']:
                s['accepted']=True;s['receipts'].append(self.receipt(s,'readback','ACCEPTED_FIXTURE'));self.save(t,s)
            return {'status':'ACCEPTED_FIXTURE'}
    def export(self,t):
        s=self.status(t);body=canonical(s);return {'task':t,'body':body,'mac':self.mac('state',[t,body])}
    def restore(self,snapshot):
        t=snapshot['task'];body=snapshot['body'];mac=snapshot['mac'];self.checked(t,body,mac)
        with self.tx():
            row=self.db.execute('SELECT body,mac FROM governed WHERE id=?',(t,)).fetchone()
            if row and row!=(body,mac): raise ValueError('restore cannot overwrite')
            self.db.execute('INSERT OR IGNORE INTO governed VALUES (?,?,?)',(t,body,mac))

# Explicit domain and risk from the owner-approved contract, never inferred permission.
DOMAINS={'generic':(), 'windows':('windows_runtime',), 'android':('android_runtime',), 'anre_content':('source_scope','question_integrity','review')}
NEEDS={'benchmark':'routing_evaluation','unfamiliar_repo':'repository_map','external_skill':'supply_chain','ambiguous_source':'context_resolution','ui_change':'ux_review'}
def plan_task(kind,text,caps,available,domain='generic',high_risk=False,*,needs=()):
    if domain not in DOMAINS or type(high_risk) is not bool: raise ValueError('unknown domain or risk')
    if isinstance(needs,str) or any(n not in NEEDS for n in needs):raise ValueError('unknown explicit need')
    extra=['control','resource_selection']+[NEEDS[n] for n in needs]
    if kind=='resume': extra.append('context_reuse')
    if kind in ('bugfix','build','design'): extra.append('acceptance_evidence')
    if domain=='anre_content' or kind in ('bugfix','build'): extra.extend(DOMAINS[domain])
    if high_risk: extra.append('security')
    return compile_route(kind,text,caps,available,extra)
