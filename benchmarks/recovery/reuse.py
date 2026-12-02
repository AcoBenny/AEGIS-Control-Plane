"""Scope-only evidence reuse planner for the pinned AEGIS Windows qualification.
Not a receipt authenticator, authorization gate, or general dependency analyzer.
"""
import argparse
import json
from pathlib import Path

WORKFLOW = '.github/workflows/aegis-windows-qualification.yml'


def classify(before, after):
    result = {'core':'REUSE','q60':'REUSE','unknown':[]}
    for path in sorted(before.keys() | after.keys()):
        if before.get(path) == after.get(path):
            continue
        if path == WORKFLOW:
            result.update(core='RETEST',q60='RETEST')
        elif path.startswith('core/'):
            result['core'] = 'RETEST'
        elif path == 'benchmarks/q60/RUNBOOK.md':
            continue
        elif path.startswith('benchmarks/q60/'):
            result['q60'] = 'RETEST'
        elif path == 'README.md' or (path.startswith('docs/') and path.endswith('.md')):
            continue
        elif path.startswith('evidence/') and path not in before and path.endswith(('.json','.log')):
            # New archival records do not change executable input; never trust them automatically.
            continue
        else:
            result['unknown'].append(path)
    if result['unknown']:
        result.update(core='HOLD',q60='HOLD')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path,help='Reviewed complete before/after path-to-identity maps')
    a = p.parse_args()
    data = json.loads(a.input.read_text())
    if set(data) != {'before','after'} or any(not isinstance(m,dict) or any(not isinstance(k,str) or not isinstance(v,str) or not v for k,v in m.items()) for m in data.values()):
        raise SystemExit('invalid scope input')
    print(json.dumps(classify(data['before'],data['after']),sort_keys=True))

if __name__ == '__main__': main()
