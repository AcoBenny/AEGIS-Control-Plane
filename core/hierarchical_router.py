"""Bounded, multi-label family retrieval. Suggestions are never authorization.
The host coordinator supplies semantic intent and reviews the actual skill body.
"""
import hashlib
import json
import re
import unicodedata
from collections import defaultdict

FAMILY = re.compile(r'[a-z][a-z0-9_-]{0,63}\Z')
# Seed vocabulary, not a closed ontology or a per-skill registry. Explicit
# reviewed metadata and previously unseen plugin namespaces are supported.
SEEDS = {
    'ux':'ux ui accessibility accessible interface interfata design dashboard layout vizual typography screenshot',
    'testing':'test testing regression qa benchmark validation verification verificare audit',
    'platform':'windows android linux desktop mobile hardware driver firmware dotnet wpf apk',
    'performance':'performance latency throughput profiling optimization optimizare cpu gpu memory memorie ram',
    'architecture':'architecture arhitectura architecture diagram system kernel requirements contract',
    'development':'implementation code coding software development implementare debug bugfix engineering',
    'security':'security securitate privacy permissions sandbox threat encryption authentication',
    'research':'research discovery cercetare sources source evidence document documentation literature',
    'data':'data database redis sql storage spreadsheet cluster analytics',
    'learning':'learning invatare exam anre education question answer assessment',
    'voice':'voice audio speech tts stt vocal microphone transcription',
    'operations':'build release deployment ci artifact rollback monitoring operations',
    'orchestration':'agent routing router delegation plugin skill planning capability orchestrare',
    'authoring':'writing authoring document presentation content edit text writing',
    'memory':'context checkpoint resume handoff memory persistence continuity recall',
}

def terms(text):
    return set(re.findall(r'[^\W_]+', ''.join(ch for ch in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(ch))))

def legacy_terms(text):
    return set(re.findall(r'\w+', ''.join(ch for ch in unicodedata.normalize('NFKD', text.casefold()) if not unicodedata.combining(ch))))

def check_families(value):
    if not isinstance(value,list) or not 1<=len(value)<=8 or any(not isinstance(x,str) or not FAMILY.fullmatch(x) for x in value) or len(value)!=len(set(value)):
        raise ValueError('invalid semantic families')
    return value

class FamilyIndex:
    def __init__(self, by_id, visible):
        self.catalog={cid:c for cid,c in sorted(by_id.items()) if cid in visible}
        self.members=defaultdict(set); self.vocabulary=defaultdict(set); self.words={}; self.legacy_words={}
        for cid,c in self.catalog.items():
            words=terms(cid+' '+c['description']); self.words[cid]=words; self.legacy_words[cid]=legacy_terms(cid+' '+c['description'])
            # Explicit labels are hints. Always retain source namespace as a
            # separate family; never silently drop an unseen capability.
            labels=c.get('families')
            if labels is None:
                labels=[f for f,s in SEEDS.items() if words & terms(s)]
            for f in set(labels)|{'plugin:'+cid.split('/',1)[0]}:
                self.members[f].add(cid); self.vocabulary[f].update(words | terms(f) | terms(SEEDS.get(f,'')))
        self.digest=hashlib.sha256(json.dumps(list(self.catalog.values()),sort_keys=True,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()

    def shortlist(self, intent):
        pin=intent.get('required_skill'); query=terms(intent['gate']+' '+intent['reason'])
        if pin:
            found=pin in self.catalog
            return ([pin] if found else []), {'mode':'EXACT_PIN','families':sorted(f for f,m in self.members.items() if pin in m) if found else [],'families_considered':len(self.members),'global_rescue':[],'visible_candidates':len(self.catalog)}
        preferred=intent.get('families',[])
        scored=[(len(query & words),f) for f,words in self.vocabulary.items()]
        if preferred:
            first=[f for f in preferred if f in self.members]
        else:
            first=[f for n,f in sorted(scored,key=lambda x:(-x[0],x[1])) if n][:3]
        narrowed=set().union(*(self.members[f] for f in first)) if first else set()
        # Preserve the old global lexical shortlist as an escape hatch even
        # if a family was misclassified. Only IDs are exposed to the caller.
        def rank(ids):
            return [cid for n,cid in sorted(((len(query & self.words[cid]),cid) for cid in ids),key=lambda x:(-x[0],x[1])) if n][:5]
        within=rank(narrowed)
        legacy_query=legacy_terms(intent['gate']+' '+intent['reason'])
        global_top=[cid for n,cid in sorted(((len(legacy_query & w),cid) for cid,w in self.legacy_words.items()),key=lambda x:(-x[0],x[1])) if n][:5]
        rescue=[cid for cid in global_top if cid not in within]
        found=list(dict.fromkeys(within+rescue))
        return found, {'mode':'HIERARCHICAL_HINTS' if found else 'ABSTAIN','families':first,'families_considered':len(self.members),'members_in_selected':len(narrowed),'global_rescue':rescue,'visible_candidates':len(self.catalog)}
