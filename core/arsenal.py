"""Select permanent advisory perspectives by reviewed exact IDs, not tool authority.
The current model chooses material needs from INDEX.md; existing ACP routes retain
ownership of execution and mandatory obligations. No network, install or dispatch.
"""
import argparse
import json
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
    for ident in ids:
        family,name=ident.split('/')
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
    a=p.parse_args()
    print(json.dumps(select(a.ids,limit=a.limit),ensure_ascii=False,indent=2))

if __name__=='__main__': main()
