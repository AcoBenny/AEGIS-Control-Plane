"""AEGIS convergence journal: one bounded research budget for project and PPE.
Local advisory metadata, not interception or proof authentication. Caller reviews
canonical identities, source evidence, relevance and authorization. No network.
"""
import argparse
import json
import unicodedata
from pathlib import Path
from ppe import canonical, digest, require, string, unique_strings, hexhash
from apm import Memory
from discovery import PROOF_KINDS

ASSURANCE = 'ADVISORY_METADATA_ONLY'
LANES = ('project', 'ppe')
KINDS = ('GAP', 'CHALLENGE', 'EXPLORE')
AEE_BATCH_PREFIX = 'aee-batch:'
OUTCOMES = ('INSPECTED', 'FAILED', 'BLOCKED', 'UNCERTAIN')


def ident(s):
    require(string(s) and len(s) <= 256, 'invalid canonical identity')
    # Exact canonical IDs, not semantic matching; normalize presentation only.
    v = ' '.join(unicodedata.normalize('NFKC', s).casefold().split())
    require(bool(v), 'empty identity')
    return v


def contract_fields(contract):
    require(isinstance(contract, dict) and isinstance(contract.get('locked'), dict), 'invalid compiled contract')
    require(contract.get('contract_id') == digest({k:v for k,v in contract.items() if k != 'contract_id'}), 'contract snapshot changed')
    # strategy.digest and ppe.digest both use canonical UTF-8 for ordinary JSON.
    lock = contract['locked']
    require(contract.get('owner_lock') == digest(lock), 'owner lock changed')
    require(contract.get('assurance') == 'GUIDED_ONLY' and contract.get('status') in ('READY_GUIDED','PARTIAL_HOLD','RECONCILE'), 'invalid contract status')
    reqs = lock.get('requirements')
    require(isinstance(reqs,list) and bool(reqs) and all(isinstance(r,dict) and string(r.get('id')) for r in reqs), 'missing owner requirements')
    expected = ['R-'+r['id'] for r in reqs]
    require(unique_strings(expected), 'duplicate owner requirements')
    rules = contract.get('rules')
    require(isinstance(rules,list) and len(rules)==len(expected) and all(isinstance(r,dict) and r.get('mandatory') is True for r in rules), 'invalid mandatory rules')
    for r,owner in zip(rules,reqs):
        expected_rule = {'id':'R-'+owner['id'],'trigger':owner['trigger'],'instruction':owner['instruction'],'evidence':owner['evidence'],'resource':owner['resource'],'mandatory':True}
        if 'proof_kind' in owner:
            require(isinstance(owner['proof_kind'],str) and owner['proof_kind'] in PROOF_KINDS, 'invalid frozen proof kind')
            expected_rule['proof_kind'] = owner['proof_kind']
        require(r == expected_rule, 'mandatory rule drift')
    return {'owner_lock':contract['owner_lock'],'revision':lock['revision'],'project':lock['project'],'objective':lock['objective'],'rules':expected}


def question(obligation, concept, scope, question_id, need, *, lane='project', kind='GAP', required=True, reason, parent_ref=None):
    require(lane in LANES and kind in KINDS and type(required) is bool and string(reason), 'invalid question')
    require(not required or kind != 'EXPLORE', 'exploration cannot replace mandatory work')
    require(parent_ref is None or string(parent_ref), 'invalid parent evidence')
    body = {'obligation':obligation,'concept':ident(concept),'scope':ident(scope),'question':ident(question_id),'need':ident(need),'lane':lane,'kind':kind,'required':required,'reason':reason,'parent_ref':parent_ref}
    # Lane/wording do not create a new evidence need. Same question across lanes shares identity.
    body['id'] = digest({k:body[k] for k in ('obligation','concept','scope','question','need')})
    return body


def validate_question(q, root):
    require(isinstance(q,dict) and q.get('obligation') in root['rules'], 'unanchored question')
    require(q == question(q['obligation'],q['concept'],q['scope'],q['question'],q['need'],lane=q['lane'],kind=q['kind'],required=q['required'],reason=q['reason'],parent_ref=q['parent_ref']), 'question identity drift')
    return q


class Convergence:
    """Use the same owner-selected SQLite database as APM; separate namespaced table.
    No automatic open/create of remote stores or external side effects. One active
    journal per exact owner lock, regardless of route changes. Budget is reserved
    research-step units, not dollars, tool calls, time or host enforcement.
    """
    def __init__(self, path, *, existing=False, read_only=False):
        self.memory = Memory(path, existing=existing, read_only=read_only)
        self.db = self.memory.db
        if existing or read_only:return
        self.db.execute('CREATE TABLE IF NOT EXISTS ace_journal (owner_lock TEXT PRIMARY KEY, body TEXT NOT NULL, digest TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS ace_handoff (owner_lock TEXT PRIMARY KEY, bundle_id TEXT NOT NULL)')
        self.db.commit()
    def __enter__(self): return self
    def __exit__(self,*args): self.memory.__exit__(*args)
    def _read(self, lock):
        require(hexhash(lock), 'invalid owner lock')
        row=self.db.execute('SELECT body,digest FROM ace_journal WHERE owner_lock=?',(lock,)).fetchone()
        require(row is not None, 'journal not initialized')
        s=json.loads(row[0]);require(digest(s)==row[1] and s['root']['owner_lock']==lock, 'journal integrity mismatch')
        return s
    def _save(self,s):
        require(self.db.execute('SELECT 1 FROM ace_handoff WHERE owner_lock=?',(s['root']['owner_lock'],)).fetchone() is None, 'HOLD: journal sealed for portable handoff')
        self.db.execute('UPDATE ace_journal SET body=?,digest=? WHERE owner_lock=?',(canonical(s),digest(s),s['root']['owner_lock']))
    def start(self, contract, questions, *, budget, reserve=1):
        root=contract_fields(contract)
        require(type(budget) is int and 1<=budget<=1000 and type(reserve) is int and 0<=reserve<=budget,'invalid bounded research budget')
        require(isinstance(questions,list) and bool(questions) and len(questions)<=budget,'invalid initial frontier')
        qs=[validate_question(q,root) for q in questions]
        require(len({q['id'] for q in qs})==len(qs) and any(q['required'] for q in qs), 'duplicate or missing mandatory research question')
        require(all(q['required'] and q['parent_ref'] is None for q in qs),'initial frontier must identify required evidence needs')
        plan={'root':root,'initial_questions':qs,'budget':budget,'reserve':reserve}
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            old=self.db.execute('SELECT 1 FROM ace_journal WHERE owner_lock=?',(root['owner_lock'],)).fetchone()
            if old:
                s=self._read(root['owner_lock']);require(s['plan_id']==digest(plan),'existing journal; cannot reset budget or scope');return self.status(contract)
            s={**plan,'plan_id':digest(plan),'questions':{q['id']:q for q in qs},'attempts':[],'resolved':{},'aliases':{},'candidates':{},'invalidations':[]}
            self.db.execute('INSERT INTO ace_journal VALUES (?,?,?)',(root['owner_lock'],canonical(s),digest(s)))
        return self.status(contract)
    def _contract(self,contract):
        root=contract_fields(contract);s=self._read(root['owner_lock']);require(root==s['root'],'objective or requirement drift');return s
    def alias(self,contract,alias_question,canonical_id,*,review_ref):
        """Explicit semantic review; never merge different obligations, scope or need."""
        require(string(review_ref),'alias review required')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=self._contract(contract)
            q=validate_question(alias_question,s['root']);base=s['questions'].get(canonical_id)
            require(base is not None and q['id']!=canonical_id and q['id'] not in s['questions'],'invalid alias target')
            require(all(q[k]==base[k] for k in ('obligation','scope','need')) and q['required']==base['required'],'cannot merge distinct obligation/scope/evidence need')
            value={'target':canonical_id,'ref':review_ref,'question':q}
            old=s['aliases'].get(q['id']);require(old is None or old==value,'alias identity conflict')
            s['aliases'][q['id']]=value;self._save(s)
        return canonical_id
    def add_direction(self,contract,q):
        """New optional/challenge direction must derive from actual inspected receipt.
        Mandatory owner requirements cannot be added/removed by the model.
        """
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=self._contract(contract);validate_question(q,s['root'])
            require(not q['required'] and q['parent_ref'],'new direction must be bounded and source-linked')
            require(q['id'] not in s['aliases'],'alias already resolves to canonical question')
            if q['id'] in s['questions']:
                require(s['questions'][q['id']]==q,'question identity conflict');return False
            require(len(s['questions'])<len(s['initial_questions'])+s['budget'],'frontier bounded by shared budget')
            require(any(a.get('receipt')==q['parent_ref'] and a.get('outcome')=='INSPECTED' and a.get('new_findings') and s['questions'][a['question']]['obligation']==q['obligation'] for a in s['attempts']),'no material same-obligation parent evidence')
            s['questions'][q['id']]=q;self._save(s);return True
    def begin(self,contract,question_id,strategy,*,change_ref=None,relevance_reviewed=False,ppe_depth=0):
        """Reserve one unit before the caller acts; no external execution here."""
        require(relevance_reviewed is True and type(ppe_depth) is int and ppe_depth==0,'goal review required; no recursive PPE trial')
        strategy=ident(strategy)
        require(not strategy.startswith(AEE_BATCH_PREFIX),'AEE strategies require the batch planner')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            return self._begin_locked(self._contract(contract),contract,question_id,strategy,change_ref)

    def _begin_locked(self,s,contract,question_id,strategy,change_ref,*,aee_snapshot=None):
        # Shared reservation gates. Caller must hold the same write transaction.
        require(self.db.in_transaction,'reservation transaction required')
        qid=s['aliases'].get(question_id,{}).get('target',question_id)
        require(qid in s['questions'],'REFOCUS: question not anchored')
        require(contract['status']!='RECONCILE','REFOCUS: contract conflict')
        require(not any(a.get('outcome') in (None,'UNCERTAIN') for a in s['attempts']),'HOLD: reconcile pending effect before new work')
        require(qid not in s['resolved'],'REUSE: evidence already sufficient for this question')
        remaining=s['budget']-len(s['attempts']);require(remaining>0,'BUDGET_LIMIT')
        q=s['questions'][qid];missing=[x for x,v in s['questions'].items() if v['required'] and x not in s['resolved']]
        require(bool(missing),'CONVERGE: required research already resolved')
        # Keep at least one potential step per unresolved required question,
        # and the configured reserve, before optional directions can run.
        if not q['required'] and missing:require(remaining>max(s['reserve'],len(missing)),'DEFER: preserve required research capacity')
        history=[a for a in s['attempts'] if a['question']==qid and a['strategy']==strategy]
        require(len(history)<2,'PIVOT: strategy attempt ceiling reached')
        if history:
            prior=history[-1]
            require(prior['outcome']!='BLOCKED' and prior.get('recoverable') is True,'PIVOT: prior strategy not recoverable')
            require(string(change_ref) and change_ref!=prior.get('change_ref') and change_ref!=prior.get('receipt'),'PIVOT: specific changed condition required')
        else:require(change_ref is None or string(change_ref),'invalid change reference')
        # After two consecutive inspected no-delta steps, require a distinct
        # strategy + reviewed change. Do not equate inaccessible sources with saturation.
        last=s['attempts'][-2:]
        if len(last)==2 and all(a.get('outcome')=='INSPECTED' and not a.get('new_findings') for a in last):
            require(not history and string(change_ref) and change_ref not in {a.get('receipt') for a in last},'PIVOT: two no-delta rounds; changed approach required')
        aid=digest([s['plan_id'],len(s['attempts'])+1,qid,strategy])
        attempt={'id':aid,'question':qid,'strategy':strategy,'change_ref':change_ref,'contract_id':contract['contract_id'],'outcome':None}
        if aee_snapshot is not None:
            require(strategy.startswith(AEE_BATCH_PREFIX) and hexhash(aee_snapshot),'invalid AEE snapshot')
            attempt['aee_snapshot']=aee_snapshot
        s['attempts'].append(attempt)
        self._save(s);return {'attempt_id':aid,'remaining':remaining-1,'status':'RESERVED','assurance':ASSURANCE}
    def finish(self,contract,attempt_id,*,outcome,receipt,findings=None,resolved=False,recoverable=False,reconciled=False):
        """Evidence findings are canonical IDs + origin + exact inspected locator.
        A new label or mirrored URL is not distinct evidence by itself. Caller
        reviews semantics/origin and actual evidence; this is metadata validation.
        """
        require(outcome in OUTCOMES and string(receipt) and type(resolved) is bool and type(recoverable) is bool and type(reconciled) is bool,'invalid outcome')
        findings=[] if findings is None else findings
        require(isinstance(findings,list) and len(findings)<=100,'invalid findings')
        require(outcome=='INSPECTED' or (not findings and not resolved),'uninspected work is not proof')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=self._contract(contract)
            a=next((x for x in s['attempts'] if x['id']==attempt_id),None);require(a is not None,'unknown reservation')
            require(a.get('outcome') is None or (a.get('outcome')=='UNCERTAIN' and reconciled is True and outcome!='UNCERTAIN'),'attempt already recorded or unreconciled')
            require(a['contract_id']==contract['contract_id'] or reconciled is True,'reconcile changed route before recording')
            require(not any(x['id']!=attempt_id and receipt in (x.get('receipt'),x.get('uncertain_receipt')) for x in s['attempts']),'duplicate attempt receipt')
            if a.get('outcome')=='UNCERTAIN':a['uncertain_receipt']=a['receipt']
            seen={(x['question'],f['origin'],f['finding']) for x in s['attempts'] if x['id']!=attempt_id for f in x.get('new_findings',[])}
            seen.update((i['question'],i['evidence']['origin'],i['evidence']['finding']) for i in s['invalidations'])
            new=[]
            for f in findings:
                require(isinstance(f,dict) and set(f)=={'origin','finding','locator'} and all(string(v) for v in f.values()),'invalid evidence finding')
                row={'origin':ident(f['origin']),'finding':ident(f['finding']),'locator':f['locator']}
                key=(a['question'],row['origin'],row['finding'])
                if key not in seen:new.append(row);seen.add(key)
            # A previously inspected finding may justify a later sufficiency decision,
            # but a new completion claim cannot be based solely on a duplicate receipt.
            require(not resolved or bool(new),'resolution requires distinct reviewed evidence')
            a.update(outcome=outcome,receipt=receipt,new_findings=new,recoverable=recoverable)
            if resolved:s['resolved'][a['question']]={'attempt':attempt_id,'receipt':receipt}
            self._save(s)
        return self.status(contract)
    def status(self,contract):
        s=self._contract(contract);attempts=s['attempts'];remaining=s['budget']-len(attempts)
        missing=[q for q,v in s['questions'].items() if v['required'] and q not in s['resolved']]
        pending=[a['id'] for a in attempts if a.get('outcome') in (None,'UNCERTAIN')]
        unresolved_optional=[q for q,v in s['questions'].items() if not v['required'] and q not in s['resolved']]
        if self.db.execute('SELECT 1 FROM ace_handoff WHERE owner_lock=?',(s['root']['owner_lock'],)).fetchone():decision='HANDOFF_SEALED'
        elif contract['status']=='RECONCILE':decision='REFOCUS'
        elif pending:decision='HOLD_PENDING_EFFECT'
        elif not missing:decision='CONVERGE_RESEARCH_REVIEW' # not task acceptance, optional frontier can be deferred
        elif remaining<=0:decision='BUDGET_LIMIT_PARTIAL'
        elif len(attempts)>=2 and all(a.get('outcome')=='INSPECTED' and not a.get('new_findings') for a in attempts[-2:]):decision='PIVOT_OR_PARTIAL'
        elif attempts and attempts[-1].get('outcome') in ('FAILED','BLOCKED'):decision='PIVOT_OR_HOLD'
        else:decision='CONTINUE'
        return {'decision':decision,'owner_lock':s['root']['owner_lock'],'plan_id':s['plan_id'],'remaining_units':remaining,'reserved_units':len(attempts),'missing_required':missing,'resolved':sorted(s['resolved']),'optional_deferred':unresolved_optional,'pending':pending,'distinct_findings':sum(len(a.get('new_findings',[])) for a in attempts)+len(s['invalidations']),'reopenings':len(s['invalidations']),'contract_status':contract['status'],'blocked_obligations':contract.get('routing',{}).get('route',{}).get('blocked',[]),'missing_resources':contract.get('missing',[]),'assurance':ASSURANCE,'final_acceptance':False}
    def reopen(self,contract,question_id,*,evidence,receipt,reviewed=False):
        """Material contrary evidence may reopen an already resolved question.
        Evidence comes from a separately authorized observed action. No budget
        increase, retry reset or deletion of historical resolution.
        """
        require(reviewed is True and string(receipt) and isinstance(evidence,dict) and set(evidence)=={'origin','finding','locator'} and all(string(v) for v in evidence.values()),'reviewed contrary evidence required')
        row={'origin':ident(evidence['origin']),'finding':ident(evidence['finding']),'locator':evidence['locator']}
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=self._contract(contract)
            qid=s['aliases'].get(question_id,{}).get('target',question_id)
            require(qid in s['resolved'],'question not resolved')
            require(not any(a.get('outcome') in (None,'UNCERTAIN') for a in s['attempts']),'HOLD: reconcile pending effect')
            require(not any(receipt in (a.get('receipt'),a.get('uncertain_receipt')) for a in s['attempts']) and not any(i['receipt']==receipt for i in s['invalidations']),'duplicate reopening receipt')
            known=[f for a in s['attempts'] if a['question']==qid for f in a.get('new_findings',[])]+[i['evidence'] for i in s['invalidations'] if i['question']==qid]
            require(not any((f['origin'],f['finding'])==(row['origin'],row['finding']) for f in known),'no new contrary evidence')
            prior=s['resolved'].pop(qid)
            s['invalidations'].append({'question':qid,'receipt':receipt,'evidence':row,'prior_resolution':prior,'contract_id':contract['contract_id']})
            self._save(s)
        return self.status(contract)
    def propose_candidate(self,contract,attempt_id,observation,guidance):
        """One draft per evidenced PPE reservation, bound to real phase compiler.
        Persist only as experimental data. A second variant requires another
        authorized research need/attempt; no budget reset or automatic activation.
        """
        from ppe import propose
        from strategy import prompt
        with self.db:
            self.db.execute('BEGIN IMMEDIATE');s=self._contract(contract)
            a=next((x for x in s['attempts'] if x['id']==attempt_id),None)
            require(a is not None and a.get('outcome')=='INSPECTED' and bool(a.get('new_findings')),'PPE requires inspected material evidence')
            q=s['questions'][a['question']]
            require(q['lane']=='ppe' and q['obligation']==observation.get('obligation_id') and a.get('receipt')==observation.get('receipt') and a['contract_id']==contract['contract_id'],'PPE reservation scope mismatch')
            require(not any(x.get('outcome') in (None,'UNCERTAIN') for x in s['attempts']),'HOLD: reconcile pending effect')
            candidate=propose(prompt(contract,observation['phase']),observation,guidance)
            old=s['candidates'].get(attempt_id)
            require(old is None or old==candidate,'one candidate per reserved PPE attempt')
            if old is None:s['candidates'][attempt_id]=candidate;self._save(s)
        return candidate
    def snapshot(self,contract):
        s=self._contract(contract);return json.loads(canonical(s))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['start','alias','add_direction','begin','finish','reopen','status','snapshot','propose_candidate']);p.add_argument('input',type=Path);p.add_argument('--db',type=Path,required=True);a=p.parse_args()
    with Convergence(a.db) as c:out=getattr(c,a.mode)(**json.loads(a.input.read_text(encoding='utf-8')))
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
