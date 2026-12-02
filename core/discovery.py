"""Advisory discovery and acceptance checklist for ACP; no host interception.
All inputs are supplied observations. This module cannot authenticate their source,
fetch the catalog, install tools, or approve its own output.
"""
from governed import plan_task


def assess(kind, text, caps, visible, observed, domain='generic', high_risk=False,
           *, needs=(), hints=()):
    visible, observed = set(visible), set(observed)
    current = [c for c in caps if c['id'] in visible]
    route = plan_task(kind, text, current, observed, domain, high_risk, needs=needs)
    gaps = []
    for gate in route['blocked']:
        alternatives = [{'id': c['id'], 'visible': c['id'] in visible,
                         'missing': sorted(set(c.get('requires', []))-observed)}
                        for c in caps if gate in c.get('obligations', [])]
        gaps.append({'obligation': gate, 'alternatives': alternatives,
                     'action': 'CHECK_EXISTING_FIRST' if alternatives else 'RESEARCH_GAP'})
    return {'route': route, 'gaps': gaps, 'unverified_hints': sorted(set(hints)-observed),
            'unprofiled_visible': sorted(visible-{c['id'] for c in caps}),
            'assurance': 'CALLER_OBSERVATIONS_ADVISORY'}


def candidate_decision(missing, candidate, already_suggested):
    """Only a recommendation decision; never permission or automatic installation."""
    if not missing: return 'NO_GAP'
    if not set(missing) & set(candidate.get('covers', [])): return 'IRRELEVANT'
    state = candidate.get('state')
    if state == 'AVAILABLE': return 'USE_EXISTING'
    if state == 'INSTALLED_NOT_CONNECTED': return 'CHECK_CONNECTION'
    if state != 'NOT_INSTALLED': return 'RESEARCH_ONLY'
    if not all(isinstance(candidate.get(k), str) and candidate[k].strip()
               for k in ('id', 'catalog_ref', 'evidence_ref')): return 'RESEARCH_ONLY'
    if not all(candidate.get(k) is True for k in
               ('compatible', 'permissions_reviewed', 'cost_reviewed', 'risk_reviewed',
                'installation_available', 'cost_allowed')):
        return 'RESEARCH_ONLY'
    if candidate['id'] in already_suggested: return 'ALREADY_SUGGESTED'
    return 'SUGGEST_ONLY'


def completion(revision, required, observations, trusted_sources, blocked,
               *, independent=(), implementer=None):
    """Check supplied receipt metadata against a frozen checklist, not proof origin.
    Caller must independently verify observations and retain the approved checklist.
    Even READY_FOR_REVIEW is not acceptance, authorization, or permission to merge.
    """
    required, independent, blocked = set(required), set(independent), set(blocked)
    if not revision or not required or not independent <= required:
        raise ValueError('invalid frozen checklist')
    missing = []
    for gate in sorted(required):
        obs = observations.get(gate, {})
        valid = (isinstance(obs, dict) and obs.get('revision') == revision
                 and obs.get('status') == 'PASS' and obs.get('source') in trusted_sources
                 and isinstance(obs.get('ref'), str) and bool(obs['ref'].strip()))
        if gate in independent:
            valid = (valid and bool(implementer) and obs.get('source') != implementer
                     and obs.get('independent') is True)
        if not valid: missing.append(gate)
    return {'status': 'BLOCKED' if missing or blocked else 'READY_FOR_REVIEW',
            'missing': missing, 'blocked': sorted(blocked),
            'assurance': 'METADATA_CHECK_ONLY'}


def main():
    import argparse, json
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['assess', 'candidate', 'completion'])
    p.add_argument('input', type=Path)
    a = p.parse_args()
    data = json.loads(a.input.read_text(encoding='utf-8'))
    if a.mode == 'assess':
        caps = json.loads(Path(__file__).with_name('routes.json').read_text(encoding='utf-8'))
        result = assess(caps=caps, **data)
    elif a.mode == 'candidate':
        result = candidate_decision(**data)
    else:
        result = completion(**data)
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
