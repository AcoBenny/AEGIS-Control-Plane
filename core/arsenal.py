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


def _plain(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(c))


# Narrow, additive review hints. Vocabulary in a field alone cannot establish
# the requested deliverable. Add a profile only with real misses and controls.
_INTENT_CUES = {
    'aoa/outbound-audience-delta': {
        'audience': r'destinatar(?:ul|ului|i|ii|ilor)?|recipients?|(?:in|la) copie|copi[ae] ascuns[ae]|cc|bcc|(?:ce|which) adrese',
        'message': r'e[ -]?mail(?:ul|ului|uri|urile|urilor)?|mail(?:ul|ului|uri|urile|urilor)?|mesaj(?:ul|e|ele)?|notific\w*|redirection\w*|forward\w*|reply|outbound',
        'decision': r'noua?|adaug\w*|condit\w*|conditional\w*|activat\w*|bifat\w*|implicit\w*|mosten\w*|ascuns\w*|cine|primesc|effective|actual|additions?|removals?|inherited|hidden|default|include automat|diff|delta|which|who',
    },
}
_INTENT_EXCLUSIONS = {'aoa/outbound-audience-delta': re.compile(
    r"\b(?:nu (?:mai )?(?:analiza|verifica|audita|examina)(?:m)?(?:\s+\w+){0,3} (?:destinatar\w*|cc|bcc)|"
    r"nu (?:ma )?intereseaza(?:\s+\w+){0,3} destinatar\w*|"
    r"(?:ignore|do not (?:check|audit|analy[sz]e)) (?:the )?recipients?)\b")}
_INTENT_WINDOW = 20  # token span; never join separate paragraphs or semicolon clauses


def _validate_query(query):
    if not isinstance(query,str) or not query.strip() or len(query)>12000:
        raise ValueError('invalid shortlist query')


def _intent_matches(query):
    found={}
    for clause in re.split(r';|\n\s*\n',_plain(query)):
        tokens=re.findall(r'[a-z0-9]+',clause)
        # Match related signals across a short span; distinct cue groups, not
        # keyword counts. Regexes are maintained locally, never user-provided.
        for ident,groups in _INTENT_CUES.items():
            exclude=_INTENT_EXCLUSIONS.get(ident)
            if ident in found or (exclude and exclude.search(clause)):
                continue
            hits={key:[] for key in groups}
            for start in range(len(tokens)):
                for end in (start+1,start+2):
                    if end>len(tokens):
                        continue
                    phrase=' '.join(tokens[start:end])
                    for label,pat in groups.items():
                        if re.fullmatch(pat,phrase):
                            hits[label].append((start,end,phrase))
            windows=sorted((start,label,phrase) for label,items in hits.items() for start,_,phrase in items)
            latest={}
            for start,label,phrase in windows:
                latest[label]=(start,phrase)
                if len(latest)==len(groups) and start-min(pos for pos,_ in latest.values())<_INTENT_WINDOW:
                    found[ident]={k:latest[k][1] for k in groups}
                    break
    return found


def _focused_hint(card, evidence):
    return {'id':card['id'],'title':card['title'],'matched_intent':sorted(set(evidence.values())),
            'matched_body':[],'intent_evidence':evidence,'status':'REVIEW_CANDIDATE_ONLY'}


def intent_hints(query):
    """Cheap, narrow hint path; empty is abstention, not no useful method."""
    _validate_query(query)
    matches=_intent_matches(query)
    if not matches:
        return []
    return [_focused_hint(c,matches[c['id']]) for c in select(list(matches),limit=MAX_LIMIT)]


def _terms(text):
    plain = _plain(text)
    return {w for w in re.findall(r'[a-z0-9]+',plain) if len(w)>2 and w not in {
        'the','and','for','with','from','that','this','are','not','into','use','then','all','one',
        'care','este','sunt','pentru','din','mai','fara','prin','acest','toate','trebuie','daca'}}


def shortlist(query, *, limit=8):
    """Return bounded intent hints, then the existing lexical ranking.
    IDs are candidates only; never activate a card or claim all intents covered.
    """
    _validate_query(query)
    if type(limit) is not int or not 1<=limit<=12: raise ValueError('shortlist limit outside 1..12')
    matches = _intent_matches(query)
    cards = [c for f in FAMILIES for c in load_family(f)['cards']] + list(load_overlays().values())
    terms = _terms(query)
    fields = [(_terms(' '.join([c['title'],c['trigger'],*c.get('aliases',[])])),
               _terms(c['method']+' '+c['output'])) for c in cards]
    idf = {t:math.log((1+len(cards))/(1+sum(t in a or t in b for a,b in fields)))+1 for t in terms}
    ranked=[]
    for c,(a,b) in zip(cards,fields):
        head=terms&a; body=terms&b
        score=sum(idf[t]*3 for t in head)+sum(idf[t] for t in body-head)
        if c['id'] in matches:
            ranked.append((float('inf'),c['id'],_focused_hint(c,matches[c['id']])))
        elif score:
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
    p.add_argument('--intent',help='Focused intent hints; abstains without scanning the corpus')
    a=p.parse_args()
    if sum((bool(a.ids),a.query is not None,a.intent is not None))>1: p.error('choose IDs, --query, or --intent')
    if a.intent is not None: result=intent_hints(a.intent)
    elif a.query is not None: result=shortlist(a.query,limit=a.limit)
    else: result=select(a.ids,limit=a.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
