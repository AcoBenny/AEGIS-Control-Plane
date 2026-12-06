"""AEGIS-004: authenticated local fixture with a separately retained rollback anchor.
Trusted local operator only. A matching old pair requires a trusted external checkpoint.
"""
import hashlib, hmac, platform, sqlite3, re
from pathlib import Path
from contextlib import contextmanager, closing
from core import fingerprint
from governed import Gate, plan_task

class AnchoredGate(Gate):
    def __init__(self,state,anchor,key,*,create=False,expected_checkpoint=None):
        if expected_checkpoint is not None and (not isinstance(expected_checkpoint,str) or not re.fullmatch(r'[0-9a-f]{64}',expected_checkpoint)):raise ValueError('invalid external checkpoint')
        self.expected_checkpoint=expected_checkpoint
        state,anchor=Path(state),Path(anchor)
        if state.resolve()==anchor.resolve() or state.is_symlink() or anchor.is_symlink(): raise ValueError('distinct regular paths required')
        if state.exists() and anchor.exists() and state.samefile(anchor): raise ValueError('distinct files required')
        if create:
            if state.exists() or anchor.exists(): raise ValueError('fresh pair required')
        elif not state.is_file() or not anchor.is_file(): raise ValueError('missing state or retained anchor')
        super().__init__(state,key)
        self._inside=False
        try:
            self.db.execute('ATTACH DATABASE ? AS anchor',(str(anchor),))
            for schema in ('main','anchor'):
                if self.db.execute(f'PRAGMA {schema}.journal_mode=DELETE').fetchone()[0]!='delete': raise ValueError('rollback journal required')
                self.db.execute(f'PRAGMA {schema}.synchronous=FULL')
            self.runtime_info={'adapter':'aegis.local.sqlite','python':platform.python_version(),'sqlite':sqlite3.sqlite_version,'platform':platform.system(),'sources':{p:hashlib.sha256(Path(__file__).with_name(p).read_bytes()).hexdigest() for p in ('core.py','governed.py','runtime.py')}}
            self.runtime_id=fingerprint(self.runtime_info)
            if create: self.db.execute('CREATE TABLE anchor.heads(id TEXT PRIMARY KEY,generation INTEGER NOT NULL,digest TEXT NOT NULL,runtime TEXT NOT NULL,mac TEXT NOT NULL)')
            else: self.db.execute('SELECT generation FROM anchor.heads LIMIT 0')
        except BaseException: self.close();raise
    def receipt(self,s,operation,status,fp=None):
        r=super().receipt(s,operation,status,fp);r.pop('mac')
        r['provenance']={'adapter':'aegis.local.sqlite','runtime':self.runtime_id}
        return dict(r,mac=self.mac('receipt',r))
    def verify_receipt(self,r):
        return super().verify_receipt(r) and r.get('provenance')=={'adapter':'aegis.local.sqlite','runtime':self.runtime_id}
    def _states(self):
        rows={t:self.checked(t,body,mac) for t,body,mac in self.db.execute('SELECT id,body,mac FROM governed')}
        for t,s in rows.items():
            if any(not self.verify_receipt(r) or r['task']!=t or r['contract']!=fingerprint(s['contract']) or r['sequence']!=i for i,r in enumerate(s['receipts'],1)):raise ValueError('invalid receipt provenance')
        return rows
    def _heads(self):
        rows={t:(g,d,rt,m) for t,g,d,rt,m in self.db.execute('SELECT id,generation,digest,runtime,mac FROM anchor.heads')}
        for t,(g,d,rt,m) in rows.items():
            if type(g) is not int or g<1 or rt!=self.runtime_id or not hmac.compare_digest(self.mac('anchor',[t,g,d,rt]),m):raise ValueError('anchor authentication or runtime mismatch')
        return rows
    def _validate(self):
        states,heads=self._states(),self._heads()
        if states.keys()!=heads.keys() or any(fingerprint(s)!=heads[t][1] for t,s in states.items()):raise ValueError('rollback, deletion or divergence detected')
        return states,heads
    @contextmanager
    def tx(self):
        if self._inside:raise RuntimeError('nested transaction')
        with super().tx():
            before,heads=self._validate()
            if self.expected_checkpoint is not None and not hmac.compare_digest(fingerprint(heads),self.expected_checkpoint):raise ValueError('external checkpoint mismatch')
            self._inside=True
            try:
                yield
                after=self._states()
                if not before.keys()<=after.keys():raise ValueError('state deletion')
                for t,s in after.items():
                    if t in before:
                        old=before[t]
                        if old==s:continue
                        if old['contract']!=s['contract'] or s['receipts'][:len(old['receipts'])]!=old['receipts']:raise ValueError('history changed')
                    g=heads[t][0]+1 if t in heads else 1;d=fingerprint(s);rt=self.runtime_id
                    self.db.execute('INSERT INTO anchor.heads VALUES (?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET generation=excluded.generation,digest=excluded.digest,runtime=excluded.runtime,mac=excluded.mac',(t,g,d,rt,self.mac('anchor',[t,g,d,rt])))
                _,new_heads=self._validate()
                next_checkpoint=fingerprint(new_heads)
            finally:self._inside=False
        if self.expected_checkpoint is not None:self.expected_checkpoint=next_checkpoint
    def status(self,t):
        if self._inside:return super().status(t)
        with self.tx():return super().status(t)
    def checkpoint(self):
        with self.tx():return fingerprint(self._heads())
    def require_checkpoint(self,expected):
        if not isinstance(expected,str) or not hmac.compare_digest(self.checkpoint(),expected):raise ValueError('external checkpoint mismatch')
        return True
    def restore(self,snapshot):
        raise ValueError('migration requires owner-verified anchor; legacy restore disabled')

def route_with_observations(kind,text,caps,hints=(),domain='generic',high_risk=False,needs=()):
    # Model-supplied names are not runtime observations. Only this local probe is observed.
    with closing(sqlite3.connect(':memory:')) as db:
        if db.execute('SELECT 1').fetchone()!=(1,):raise RuntimeError('runtime probe failed')
    r=plan_task(kind,text,caps,{'test_runtime'},domain,high_risk,needs=needs)
    return dict(r,observed=['test_runtime'],unverified_hints=sorted(set(hints)-{'test_runtime'}),assurance='LOCAL_RUNTIME_OBSERVATION_ONLY')
