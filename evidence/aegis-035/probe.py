"""Reproduce the two fixed qualification matrices from a checkout."""
from pathlib import Path
import json
import sys
import arsenal

root=Path(__file__).resolve().parent
probe=arsenal.intent_hints
target='aoa/outbound-audience-delta'

for name in ['challenge','qualification']:
    out=[]
    for case in json.loads((root/(name+'.json')).read_text()):
        top=arsenal.shortlist(case['query'],limit=3)
        focus=probe(case['query'])
        good=bool(focus)==case['expects_intent'] and (not focus or focus[0]['id']==top[0]['id']==target)
        out.append(dict(case=case['case'],matched=bool(focus),top=[item['id'] for item in top],pass_=good))
    print(name,sum(x['pass_'] for x in out),len(out),[v for v in out if not v['pass_']])
    if '--record' in sys.argv:
        (root/(name+'-results.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    assert all(x['pass_'] for x in out)
