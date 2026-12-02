"""AEGIS-002: local fixture broker and metadata router, not a global security boundary."""
import hashlib, json, re, sqlite3, sys

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)

def fingerprint(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()

OBLIGATIONS = {'bugfix': ['diagnose','regression','review'], 'research': ['research','sources'], 'design': ['requirements','architecture','review'], 'build': ['build','review'], 'resume': ['handoff','review']}

def compile_route(kind, text, caps, available, extra=()):
    if kind not in OBLIGATIONS: raise ValueError('unknown task class')
    ids=[c['id'] for c in caps]
    if len(set(ids))!=len(ids): raise ValueError('duplicate capability id')
    terms=set(re.findall(r'\w+',text.casefold()))
    selected=[]; blocked=[]; assignments={}
    for gate in dict.fromkeys([*OBLIGATIONS[kind], *extra]):
        eligible=[c for c in caps if gate in c.get('obligations',[]) and set(c.get('requires',[]))<=set(available)]
        if not eligible: blocked.append(gate); continue
        eligible.sort(key=lambda c:(c['id'] not in selected,-len(terms & set(c.get('tags',[]))),c.get('priority',100),c['id']))
        choice=eligible[0]['id']; assignments[gate]=choice
        if choice not in selected: selected.append(choice)
    return {'status':'BLOCKED' if blocked else 'ROUTED','selected':selected,'blocked':blocked,'assignments':assignments,'evidence':'METADATA_SELECTION_ONLY'}

class Kernel:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, contract TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS items(task TEXT REFERENCES tasks(id), key TEXT, value TEXT, PRIMARY KEY(task,key));
        CREATE TABLE IF NOT EXISTS receipts(task TEXT REFERENCES tasks(id), fp TEXT, body TEXT NOT NULL, PRIMARY KEY(task,fp));
        CREATE TABLE IF NOT EXISTS aliases(task TEXT, id TEXT, fp TEXT, PRIMARY KEY(task,id), FOREIGN KEY(task,fp) REFERENCES receipts(task,fp));''')
    def close(self): self.db.close()
    def open(self,task,c):
        required={'objective','revision','allowed','protected','budget'}
        if set(c)!=required or not isinstance(c['budget'],int) or isinstance(c['budget'],bool) or not 0<=c['budget']<=10000: raise ValueError('invalid contract')
        if not all(isinstance(c[k],str) and c[k] for k in ('objective','revision')): raise ValueError('invalid contract')
        if any(not isinstance(c[k],list) or any(not isinstance(v,str) for v in c[k]) for k in ('allowed','protected')): raise ValueError('invalid contract')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('INSERT OR IGNORE INTO tasks VALUES (?,?)',(task,canonical(c)))
            if self.contract(task)!=c: raise ValueError('objective locked')
            self.db.commit()
        except BaseException: self.db.rollback(); raise
    def contract(self,t):
        row=self.db.execute('SELECT contract FROM tasks WHERE id=?',(t,)).fetchone()
        if row is None: raise KeyError(t)
        return json.loads(row[0])
    def value(self,t,key):
        row=self.db.execute('SELECT value FROM items WHERE task=? AND key=?',(t,key.casefold())).fetchone()
        return row[0] if row else None
    def receipts(self,t):
        self.contract(t)
        return [json.loads(r[0]) for r in self.db.execute('SELECT body FROM receipts WHERE task=? ORDER BY rowid',(t,))]
    def put(self,t,i,key,value):
        if not isinstance(i,str) or not i or len(i)>128 or not isinstance(key,str) or not isinstance(value,str): raise ValueError('invalid typed request')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            c=self.contract(t); key=key.casefold(); fp=fingerprint([t,c,'put',key,value])
            alias=self.db.execute('SELECT fp FROM aliases WHERE task=? AND id=?',(t,i)).fetchone()
            if alias and alias[0]!=fp: raise ValueError('operation identity collision')
            old=self.db.execute('SELECT body FROM receipts WHERE task=? AND fp=?',(t,fp)).fetchone()
            if old:
                self.db.execute('INSERT OR IGNORE INTO aliases VALUES (?,?,?)',(t,i,fp)); self.db.commit(); return json.loads(old[0])
            status='ALLOW'
            if 'put' not in c['allowed']: status='DENY_ACTION'
            elif not re.fullmatch(r'[a-z0-9_-]{1,64}',key) or len(value)>1024: status='DENY_INPUT'
            elif key in {x.casefold() for x in c['protected']}: status='DENY_PROTECTED'
            elif self.value(t,key) is not None: status='DENY_IMMUTABLE'
            elif self.db.execute('SELECT COUNT(*) FROM items WHERE task=?',(t,)).fetchone()[0]>=c['budget']: status='DENY_BUDGET'
            if status=='ALLOW': self.db.execute('INSERT INTO items VALUES (?,?,?)',(t,key,value))
            receipt={'task':t,'fingerprint':fp,'contract_digest':fingerprint(c),'operation':'put','key':key,'status':status,'effect_applied':status=='ALLOW','assurance':'LOCAL_FIXTURE_ONLY','independent_review':False}
            self.db.execute('INSERT INTO receipts VALUES (?,?,?)',(t,fp,canonical(receipt)))
            self.db.execute('INSERT INTO aliases VALUES (?,?,?)',(t,i,fp)); self.db.commit(); return receipt
        except BaseException: self.db.rollback(); raise

if __name__=='__main__':
    k=Kernel(sys.argv[1])
    try: print(canonical(k.receipts(sys.argv[2])))
    finally: k.close()
