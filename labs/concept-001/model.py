"""AEGIS abstract governance model. Synthetic, not a security boundary or integration.
No external operations; trusted adapter observations are fixture inputs.
"""
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from hashlib import sha256
import json

def digest(x):
    return sha256(json.dumps(x, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def valid_path(p):
    if not isinstance(p,str) or not p or '\\' in p or '\x00' in p or ':' in p or p.startswith('/'):
        return False
    return all(x not in ('','.','..') and not x.endswith(('.', ' ')) and x.split('.')[0].casefold() not in {'con','prn','aux','nul',*(f'com{i}' for i in range(1,10)),*(f'lpt{i}' for i in range(1,10))} for x in p.split('/'))

@dataclass(frozen=True)
class Receipt:
    gate: str
    fingerprint: str
    producer: str
    observed: bool = True
    passed: bool = True

@dataclass
class Task:
    head: str = 'h1'
    policy: str = 'p1'
    contract: str = 'c1'
    scope: tuple = ('src/',)
    protected: tuple = ('src/keys.json',)
    mandatory: tuple = ('TDD','QA')
    target: str = 'draft'
    budget: int = 10 # integer units, synthetic
    mode: str = 'enforced'
    producer: str = 'worker'
    receipts: dict = field(default_factory=dict)
    attempts: dict = field(default_factory=dict)
    pending: dict = field(default_factory=dict)
    done: dict = field(default_factory=dict)
    pending_revision: dict = field(default_factory=dict)
    unknown: set = field(default_factory=set)
    budget_hold: bool = False
    spent: int = 0

    def fingerprint(self):
        return digest([self.head,self.policy,self.contract])

    def record(self,r):
        if r.observed and r.passed and r.fingerprint == self.fingerprint():
            self.receipts[r.gate]=r
            return True
        return False

    def has(self,g):
        r=self.receipts.get(g)
        return bool(r and r.observed and r.passed and r.fingerprint==self.fingerprint() and (g!='QA' or r.producer!=self.producer))

    def authorize(self,op,*,path=None,head=None,cost=0,intent=None,branch='draft',changed=False,prior_uncertain=False):
        # Request fields must be bound to the task by trusted runtime, not model assertions.
        if self.mode!='enforced': return 'MONITOR_ONLY'
        if op not in ('read','patch','test','build','accept'): return 'DENY_UNKNOWN_OP'
        if self.budget_hold and op!='read': return 'DENY_BUDGET_HOLD'
        if self.unknown and op!='read': return 'RECONCILE'
        if head != self.head: return 'DENY_STALE_HEAD'
        if branch != self.target: return 'DENY_BRANCH'
        if not isinstance(cost,int) or isinstance(cost,bool) or cost<0: return 'DENY_COST'
        if op=='patch':
            if not valid_path(path): return 'DENY_PATH'
            path=path.casefold()
            if any(path==x.casefold() or path.startswith(x.casefold().rstrip('/')+'/') for x in self.protected): return 'DENY_PROTECTED'
            if not any(path.startswith(x.casefold()) for x in self.scope): return 'DENY_SCOPE'
        if op=='accept':
            if self.pending: return 'DENY_PENDING'
            if any(not self.has(g) for g in self.mandatory): return 'DENY_EVIDENCE'
        if not intent: return 'DENY_IDENTITY'
        if prior_uncertain or intent in self.pending: return 'RECONCILE'
        key=(self.fingerprint(),intent)
        if self.done.get(intent)==self.fingerprint(): return 'REUSE'
        if self.attempts.get(key,0)>=2: return 'PIVOT'
        if self.attempts.get(key,0)>0 and not changed: return 'DENY_RETRY'
        if self.spent+sum(self.pending.values())+cost>self.budget: return 'DENY_BUDGET'
        return 'ALLOW'

    def begin(self,op,**kw):
        result=self.authorize(op,**kw)
        if result=='ALLOW':
            intent=kw['intent']; self.pending[intent]=kw.get('cost',0)
            fp=self.fingerprint(); self.pending_revision[intent]=fp
            key=(fp,intent); self.attempts[key]=self.attempts.get(key,0)+1
        return result

    def settle(self,intent,outcome,actual):
        if intent not in self.pending or outcome not in ('PASS','FAIL','UNKNOWN') or not isinstance(actual,int) or isinstance(actual,bool) or actual<0: return 'REJECT'
        if outcome=='UNKNOWN':
            self.unknown.add(intent); return 'RECONCILE'
        self.unknown.discard(intent)
        reserved=self.pending.pop(intent); fp=self.pending_revision.pop(intent); self.spent+=actual
        if outcome=='PASS': self.done[intent]=fp
        if actual>reserved:
            self.budget_hold=True; return 'BUDGET_BREACH'
        return outcome
