"""AEGIS knowledge graph: scoped derived index of APM and admitted methods.
No external extraction, semantic classifier, authority, or graph database. Exact
links come from validated local fields; suggested relations stay inferred.
"""
import argparse
from collections import deque
import json
from pathlib import Path
from ppe import canonical,digest,require,string,unique_strings
from apm import Memory,record,scope_ok
from arsenal import select,shortlist,_terms
from ace import contract_fields,Convergence

ASSURANCE='CANDIDATE_HINTS_ONLY'
BASIS=('EXTRACTED','INFERRED','AMBIGUOUS')
RELATIONS=('related_to','overlaps','contradicts','depends_on','addresses')


def relation(scope, source, target, relation_type, evidence, *, ambiguous=False, dependencies=None, privacy='private'):
    """Store reviewed relation proposals through existing APM, never as authority."""
    require(scope_ok(scope) and string(source) and string(target) and source!=target and relation_type in RELATIONS and type(ambiguous) is bool,'invalid relation')
    require(unique_strings(evidence) and bool(evidence),'relation needs evidence references')
    payload={'schema':1,'source':source,'target':target,'relation':relation_type,'basis':'AMBIGUOUS' if ambiguous else 'INFERRED'}
    return record('relational',scope,canonical(payload),evidence,dependencies=dependencies,privacy=privacy)


class Graph:
    def __init__(self):self.nodes={};self.edges={};self.adj={};self.search={}
    def node(self,key,kind,label,ref,*,search_text=None):
        require(all(string(v) for v in (key,kind,label,ref)),'invalid graph node')
        row={'id':key,'kind':kind,'label':label,'source_ref':ref}
        require(key not in self.nodes or self.nodes[key]==row,'graph node identity collision')
        self.nodes[key]=row;self.adj.setdefault(key,[]);self.search[key]=_terms(label+' '+key+' '+(search_text or ''));return key
    def edge(self,source,target,relation,basis,ref):
        require(source in self.nodes and target in self.nodes and source!=target and basis in BASIS and string(relation) and string(ref),'invalid graph edge')
        row={'source':source,'target':target,'relation':relation,'basis':basis,'source_ref':ref};key=digest(row)
        if key not in self.edges:
            self.edges[key]={'id':key,**row};self.adj[source].append(key);self.adj[target].append(key)
        return key
    def recall(self,query='',*,seeds=(),max_nodes=16,max_hops=2,max_edges=48,include_inferred=False,include_ambiguous=False):
        require(isinstance(query,str) and len(query)<=4000 and isinstance(seeds,(list,tuple)) and all(string(x) and x in self.nodes for x in seeds),'invalid query or seed')
        require(type(max_nodes) is int and 1<=max_nodes<=64 and type(max_hops) is int and 0<=max_hops<=4 and type(max_edges) is int and 1<=max_edges<=256,'invalid traversal bounds')
        require(type(include_inferred) is bool and type(include_ambiguous) is bool,'invalid relation filter')
        allowed={'EXTRACTED'}|({'INFERRED'} if include_inferred else set())|({'AMBIGUOUS'} if include_ambiguous else set())
        terms=_terms(query)
        scores=[(len(terms&self.search[key]),key) for key,n in self.nodes.items() if n['kind'] not in ('evidence','attempt')]
        ranked=[key for score,key in sorted(scores,key=lambda x:(-x[0],x[1])) if score]
        # Seed priority: reviewed exact IDs, then bounded lexical candidate hints.
        require(len(set(seeds))<=min(4,max_nodes),'too many explicit seeds for bounds')
        roots=list(dict.fromkeys([*seeds,*ranked]))[:min(4,max_nodes)]
        seen={k:{'depth':0,'path':[],'weakest':'EXTRACTED','seed':k} for k in roots};queue=deque(roots);edge_ids=[];examined=0;truncated=False
        weight={v:i for i,v in enumerate(BASIS)}
        while queue:
            k=queue.popleft();cur=seen[k]
            if cur['depth']>=max_hops:continue
            for eid in sorted(self.adj[k],key=lambda e:(weight[self.edges[e]['basis']],e)):
                if examined>=max_edges:truncated=True;break
                examined+=1;e=self.edges[eid]
                if e['basis'] not in allowed:continue
                other=e['target'] if e['source']==k else e['source']
                if other in seen:continue
                if len(seen)>=max_nodes:truncated=True;continue
                weakest=max((cur['weakest'],e['basis']),key=lambda x:weight[x])
                seen[other]={'depth':cur['depth']+1,'path':[*cur['path'],eid],'weakest':weakest,'seed':cur['seed']};queue.append(other);edge_ids.append(eid)
            if examined>=max_edges and queue:truncated=True;break
        return {'nodes':[dict(self.nodes[k],**v) for k,v in seen.items()],'edges':[self.edges[e] for e in edge_ids], 'seeds':roots,'examined_edges':examined,'truncated':truncated,'assurance':ASSURANCE,'authority_granted':False}
    def impact(self,seed,*,max_nodes=32,max_hops=3,max_edges=64):
        """Reverse dependency traversal only; no inferred edges or auto invalidation."""
        require(seed in self.nodes and type(max_nodes) is int and 1<=max_nodes<=64 and type(max_hops) is int and 0<=max_hops<=4 and type(max_edges) is int and 1<=max_edges<=256,'invalid impact bounds')
        seen={seed:0};queue=deque([seed]);paths={seed:[]};examined=0;truncated=False
        while queue:
            k=queue.popleft()
            if seen[k]>=max_hops:continue
            for eid in sorted(self.adj[k]):
                if examined>=max_edges:truncated=True;break
                examined+=1;e=self.edges[eid]
                if e['relation']!='depends_on' or e['basis']!='EXTRACTED' or e['target']!=k or e['source'] in seen:continue
                n=e['source']
                if len(seen)>=max_nodes:truncated=True;continue
                seen[n]=seen[k]+1;paths[n]=[*paths[k],eid];queue.append(n)
            if examined>=max_edges and queue:truncated=True;break
        return {'affected_candidates':[dict(self.nodes[k],depth=d,path=paths[k]) for k,d in seen.items() if k!=seed],'examined_edges':examined,'truncated':truncated,'assurance':ASSURANCE,'auto_invalidated':False}


def build(memory,scope,*,current_dependencies=(),method_ids=(),query=None,contract=None,convergence=None,include_drafts=False):
    """Rebuild only a scoped projection from durable sources; no second memory store.
    Caller supplies reviewed scope/dependency observations and an explicit method
    selection, or requests existing lexical shortlist (not activation).
    """
    require(isinstance(memory,Memory) and scope_ok(scope) and type(include_drafts) is bool,'invalid scoped graph')
    require(isinstance(method_ids,(list,tuple)) and all(string(x) for x in method_ids),'invalid method IDs')
    require(query is None or (string(query) and not method_ids),'choose exact methods or shortlist query')
    if query is not None:method_ids=[x['id'] for x in shortlist(query,limit=6)]
    cards=select(method_ids,limit=6);g=Graph();deferred=[]
    for c in cards:
        m=g.node('method:'+c['id'],'method',c['title']+' | '+c['trigger'],'bundled:'+c['id'],search_text=' '.join([c['method'],c['output'],*c.get('aliases',[])]))
        for owner in c['existing_owners']:
            o=g.node('owner:'+owner,'workflow_owner',owner,'bundled-owner:'+owner)
            g.edge(m,o,'workflow_owner','EXTRACTED','bundled:'+c['id'])
    found=memory.find(scope,current_dependencies=current_dependencies,reviewed_only=not include_drafts)
    known={i for i, in memory.db.execute('SELECT id FROM records')}
    # A recorded dependency that is itself a memory must also be eligible in
    # this exact scope; a caller hint cannot revive retired/cross-scope records.
    eligible={item['record']['id']:item for item in found};excluded=[]
    while True:
        invalid=[i for i,item in eligible.items() if any(d in known and d not in eligible for d in item['record']['dependencies'])]
        if not invalid:break
        for i in invalid:excluded.append(i);eligible.pop(i)
    found=list(eligible.values())
    for item in found:
        r=item['record'];g.node('memory:'+r['id'],'memory',r['kind']+' | '+item['status']+' | '+r['lesson'][:300],r['id'],search_text=r['lesson'])
    for item in found:
        r=item['record'];m='memory:'+r['id']
        for ref in r['evidence']:
            ev=g.node('evidence:'+digest(ref),'evidence',ref,ref);g.edge(m,ev,'references','EXTRACTED',r['id'])
        for dep in r['dependencies']:
            d='memory:'+dep if dep in eligible else g.node('dependency:'+digest(dep),'dependency',dep,dep)
            if d!=m:g.edge(m,d,'depends_on','EXTRACTED',r['id'])
        if r['kind']=='relational':deferred.append(r)
    if contract is not None:
        root=contract_fields(contract);require(root['project']==scope['project'] and root['revision']==scope['version'],'contract outside memory scope')
        obj=g.node('objective:'+root['owner_lock'],'objective',root['objective'],root['owner_lock'])
        for r in contract['rules']:
            o=g.node('obligation:'+r['id'],'obligation',r['instruction'],contract['contract_id']);g.edge(o,obj,'addresses','EXTRACTED',root['owner_lock'])
        for card in contract.get('arsenal',[]):
            m='method:'+card['id']
            if m in g.nodes:g.edge(m,obj,'selected_for','EXTRACTED',contract['contract_id'])
        if convergence is not None:
            require(isinstance(convergence,Convergence),'invalid convergence journal')
            state=convergence.snapshot(contract)
            for q in state['questions'].values():
                k=g.node('question:'+q['id'],'question',q['concept']+' | '+q['question']+' | '+q['need'],state['plan_id'])
                g.edge(k,'obligation:'+q['obligation'],'addresses','EXTRACTED',state['plan_id'])
            for a in state['attempts']:
                k=g.node('attempt:'+a['id'],'attempt',a['strategy']+' | '+(a['outcome'] or 'PENDING'),a['id']);g.edge(k,'question:'+a['question'],'attempts','EXTRACTED',a['id'])
                if a.get('receipt'):
                    ref=a['receipt'];ev=g.node('evidence:'+digest(ref),'evidence',ref,ref);g.edge(k,ev,'references','EXTRACTED',a['id'])
            for aid,candidate in state['candidates'].items():
                k=g.node('candidate:'+candidate['candidate_id'],'ppe_candidate','DRAFT_UNTRUSTED | '+candidate['guidance'][:300],candidate['candidate_id'])
                g.edge(k,'attempt:'+aid,'derived_from','EXTRACTED',candidate['candidate_id'])
            for i in state['invalidations']:
                ref=i['receipt'];ev=g.node('evidence:'+digest(ref),'evidence',ref,ref)
                g.edge(ev,'question:'+i['question'],'reopens','EXTRACTED',state['plan_id'])
    else:require(convergence is None,'journal requires matching compiled contract')
    # Relational memory is still untrusted. Do not silently promote a caller's
    # claim of EXTRACTED or create endpoints from unreviewed text.
    skipped=[]
    for r in deferred:
        try:link=json.loads(r['lesson'])
        except (ValueError,TypeError):skipped.append(r['id']);continue
        if not isinstance(link,dict) or set(link)!={'schema','source','target','relation','basis'} or type(link['schema']) is not int or link['schema']!=1 or not all(string(link[k]) for k in ('source','target','relation','basis')) or link['basis'] not in ('INFERRED','AMBIGUOUS') or link['relation'] not in RELATIONS or link['source'] not in g.nodes or link['target'] not in g.nodes or link['source']==link['target']:
            skipped.append(r['id']);continue
        g.edge(link['source'],link['target'],link['relation'],link['basis'],r['id'])
    return g,{'scope':scope,'methods':list(method_ids),'memory_records':len(found),'excluded_memory_dependencies':sorted(excluded),'skipped_relations':skipped,'nodes':len(g.nodes),'edges':len(g.edges),'assurance':ASSURANCE,'availability_observed':False,'drafts_included':include_drafts}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['recall','impact']);p.add_argument('input',type=Path);p.add_argument('--db',type=Path,required=True);a=p.parse_args()
    data=json.loads(a.input.read_text(encoding='utf-8'));opts=data.pop('options',{});scope=data.pop('scope')
    # Open a local database selected by the operator. Optional journal is read
    # from that same database and uses the exact compiled contract.
    with Convergence(a.db) as c:
        with_journal=data.pop('with_journal',False)
        require(type(with_journal) is bool and (not with_journal or data.get('contract') is not None),'journal requires contract')
        if with_journal:data['convergence']=c
        g,meta=build(c.memory,scope,**data);out=getattr(g,a.mode)(**opts)
    print(json.dumps({'index':meta,'result':out},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
