"""Select permanent advisory perspectives by reviewed exact IDs, not tool authority.
The current model chooses material needs from INDEX.md; existing ACP routes retain
ownership of execution and mandatory obligations. No network, install or dispatch.
"""
import argparse
import json
import math
import re
import unicodedata
from pathlib import Path

FAMILIES = ('creative','product','reasoning','architecture','ai','voice','learning','data','reliability','ux','security','experiment','platform','integrations','cloud','operations')
BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / 'references' / 'arsenal'
# Canonical repository layout, as opposed to packaged skill layout.
if not ROOT.is_dir():
    ROOT = BASE / 'plugin-src' / 'skills' / 'aegis-entry' / 'references' / 'arsenal'
DEFAULT_LIMIT = 4
MAX_LIMIT = 6


def load_family(family):
    if family not in FAMILIES:
        raise ValueError('unknown arsenal family')
    data = json.loads((ROOT / (family + '.json')).read_text(encoding='utf-8'))
    if data.get('schema') != 1 or data.get('family') != family:
        raise ValueError('invalid arsenal family metadata')
    if not isinstance(data.get('existing_owners'), list) or not data['existing_owners'] or any(not isinstance(x,str) or not x.strip() for x in data['existing_owners']):
        raise ValueError('invalid existing owners')
    cards = data.get('cards')
    if not isinstance(cards,list) or not cards:
        raise ValueError('missing arsenal cards')
    seen=set()
    for card in cards:
        if set(card)!= {'id','title','trigger','method','output'} or any(not isinstance(v,str) or not v.strip() for v in card.values()):
            raise ValueError('invalid arsenal card')
        if not card['id'].startswith(family+'/') or card['id'].count('/')!=1 or card['id'] in seen:
            raise ValueError('invalid or duplicate arsenal id')
        seen.add(card['id'])
    return data


# The AoA reference is the canonical method body; the local index carries routing
# metadata only. Both resolve through the same selector, never the upstream catalog.
def load_overlays(requests=None):
    root = ROOT.parent / 'aoa'
    data = json.loads((root / 'INDEX.json').read_text(encoding='utf-8'))
    if data.get('schema') != 2 or set(data) != {'schema','cards'}:
        raise ValueError('invalid overlay index')
    rows = data.get('cards')
    if not isinstance(rows,list) or not rows: raise ValueError('empty overlay index')
    index = {}
    groups = {}
    for row in rows:
        if not isinstance(row,dict) or set(row) != {'id','title','trigger','owners','phases','aliases','source'}:
            raise ValueError('invalid overlay card')
        ident = row['id']
        if not isinstance(ident,str) or not re.fullmatch(r'aoa/[a-z0-9-]+',ident) or ident in index:
            raise ValueError('invalid or duplicate overlay ID')
        if any(not isinstance(row[k],str) or not row[k].strip() for k in ('title','trigger')):
            raise ValueError('invalid overlay title/trigger')
        for k in ('owners','phases','aliases'):
            if not isinstance(row[k],list) or not row[k] or any(not isinstance(v,str) or not v.strip() for v in row[k]) or len(set(row[k]))!=len(row[k]):
                raise ValueError('invalid overlay '+k)
        if not set(row['phases']) <= {'pre','execute','correct','accept'}:
            raise ValueError('invalid overlay phase')
        source = row['source']
        if not isinstance(source,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*\.md',source):
            raise ValueError('invalid overlay source path')
        index[ident]=row
        groups.setdefault(source,set()).add(ident)
    if requests is None: wanted=set(index)
    else:
        if not isinstance(requests,(list,tuple)) or any(not isinstance(x,str) or x not in index for x in requests):
            raise ValueError('unknown arsenal overlay ID')
        wanted=set(requests)
    methods={}
    for source, expected in groups.items():
        if not expected & wanted: continue
        path=root/source
        if path.is_symlink() or path.resolve().parent != root.resolve():
            raise ValueError('unsafe overlay source')
        body=path.read_text(encoding='utf-8')
        sections=re.split(r'^## (aoa/[a-z0-9-]+)\s*$',body,flags=re.M)
        found={}
        for i in range(1,len(sections),2):
            ident=sections[i]
            if ident in found: raise ValueError('duplicate overlay method')
            text=re.split(r'^## ',sections[i+1],maxsplit=1,flags=re.M)[0].strip()
            method,sep,output=text.partition('Output: ')
            if not sep or not method.strip() or not output.strip():
                raise ValueError('overlay lacks method or output: '+ident)
            found[ident]=(method.strip(),output.strip())
        if set(found)!=expected: raise ValueError('unindexed or missing overlay method')
        methods.update(found)
    cards={}
    for ident,row in index.items():
        if ident not in wanted: continue
        method,output=methods[ident]
        cards[ident]={'id':ident,'title':row['title'],'trigger':row['trigger'],'method':method,'output':output,
            'existing_owners':list(row['owners']),'phases':list(row['phases']),'aliases':list(row['aliases']),
            'mode':'ADVISORY_ONLY','independent_review':False,'offline_arsenal':True}
    return cards


def _terms(text):
    plain = ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(c))
    return {w for w in re.findall(r'[a-z0-9]+',plain) if len(w)>2 and w not in {
        'the','and','for','with','from','that','this','are','not','into','use','then','all','one',
        'care','este','sunt','pentru','din','mai','fara','prin','acest','toate','trebuie','daca'}}


def shortlist(query, *, limit=8):
    """Local lexical candidate hints, not semantic decisions or authorization.
    Score title/trigger/aliases and full method/output with corpus rarity; never
    activate a card. The caller must review distinct output and actual owners.
    """
    if not isinstance(query,str) or not query.strip() or len(query)>12000:
        raise ValueError('invalid shortlist query')
    if type(limit) is not int or not 1<=limit<=12: raise ValueError('shortlist limit outside 1..12')
    cards = [c for f in FAMILIES for c in load_family(f)['cards']] + list(load_overlays().values())
    terms = _terms(query)
    fields = [(_terms(' '.join([c['title'],c['trigger'],*c.get('aliases',[])])),
               _terms(c['method']+' '+c['output'])) for c in cards]
    idf = {t:math.log((1+len(cards))/(1+sum(t in a or t in b for a,b in fields)))+1 for t in terms}
    ranked=[]
    for c,(a,b) in zip(cards,fields):
        head=terms&a; body=terms&b
        score=sum(idf[t]*3 for t in head)+sum(idf[t] for t in body-head)
        if score:
            ranked.append((score,c['id'],{'id':c['id'],'title':c['title'],'matched_intent':sorted(head),
                'matched_body':sorted(body-head),'status':'REVIEW_CANDIDATE_ONLY'}))
    ranked.sort(key=lambda x:(-x[0],x[1]))
    return [r[2] for r in ranked[:limit]]


def select(requests=(), *, limit=DEFAULT_LIMIT):
    if type(limit) is not int or not 1<=limit<=MAX_LIMIT:
        raise ValueError('arsenal limit outside 1..6')
    if not isinstance(requests,(list,tuple)) or any(not isinstance(x,str) or x.count('/')!=1 for x in requests):
        raise ValueError('request exact family/card IDs as a list')
    ids=list(dict.fromkeys(requests))
    if len(ids)>limit:
        raise ValueError('too many distinct perspectives; narrow to distinct material needs or split milestones')
    families={}
    selected=[]
    overlays=None
    for ident in ids:
        family,name=ident.split('/')
        if family == 'aoa':
            if overlays is None: overlays=load_overlays([x for x in ids if x.startswith('aoa/')])
            if ident not in overlays: raise ValueError('unknown arsenal card: '+ident)
            selected.append(overlays[ident])
            continue
        if family not in families:
            families[family]=load_family(family)
        data=families[family]
        card=next((c for c in data['cards'] if c['id']==ident),None)
        if card is None:
            raise ValueError('unknown arsenal card: '+ident)
        selected.append({**card,'existing_owners':list(data['existing_owners']),'mode':'ADVISORY_ONLY','independent_review':False})
    return selected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',nargs='*')
    p.add_argument('--limit',type=int,default=DEFAULT_LIMIT)
    p.add_argument('--query',help='Offline candidate hints only; does not select or execute cards')
    a=p.parse_args()
    if a.query is not None and a.ids: p.error('choose IDs or --query')
    result=shortlist(a.query,limit=a.limit) if a.query is not None else select(a.ids,limit=a.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
