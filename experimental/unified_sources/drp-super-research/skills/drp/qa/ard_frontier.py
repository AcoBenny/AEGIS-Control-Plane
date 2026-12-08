"""Optional deterministic aid for declared ARD metadata; no network or AI.
Does not infer semantic equivalence, source truth, novelty or actual costs.
The host must review canonical IDs, evidence, budget and selected queries.
"""
import argparse
import json
from pathlib import Path


KEY_FIELDS = ('concept', 'scope', 'question', 'need')
LANES = {'GAP', 'CHALLENGE', 'EXPLORE'}
BASES = {'INSPECTED', 'LEAD', 'HYPOTHESIS'}
OUTCOMES = {'INSPECTED', 'FAILED', 'BLOCKED'}


def nonempty(x):
    return isinstance(x, str) and bool(x.strip())


def exact_int(x, lower, upper=None):
    return type(x) is int and x >= lower and (upper is None or x <= upper)


def key(row):
    # IDs are already canonicalized by the researcher. Case/punctuation can be
    # significant for API symbols, versions, and legal scope. Do not guess.
    return tuple(row[k].strip() for k in KEY_FIELDS)


def query_key(row):
    # Preserve case, operators and quoting. Trim outer whitespace only.
    return row['query'].strip()


def valid_row(row):
    return (isinstance(row, dict)
            and all(nonempty(row.get(k)) for k in ('id', *KEY_FIELDS, 'query', 'basis_ref', 'strategy'))
            and isinstance(row.get('lane'), str) and row['lane'] in LANES
            and isinstance(row.get('basis'), str) and row['basis'] in BASES
            and type(row.get('essential')) is bool
            and exact_int(row.get('impact'), 0, 2)
            and exact_int(row.get('novelty'), 0, 2)
            and exact_int(row.get('cost'), 1)
            and ('change_reason' not in row or nonempty(row['change_reason'])))


def select_round(frontier, attempted, remaining, allow_explore=True):
    """Return a bounded recommendation, not an actual search or admission grant.

    Cost is an integer declared in one common unit; different resource dimensions
    must be checked separately. Do not substitute estimates for actual receipts.
    """
    result = {'selected': [], 'deferred': {}, 'rejected': {}, 'cost': 0, 'errors': []}
    if (not isinstance(frontier, (list, tuple)) or not isinstance(attempted, (list, tuple))
            or not exact_int(remaining, 0) or type(allow_explore) is not bool):
        result['errors'].append('invalid frontier, history or budget'); return result
    ids = [r.get('id') for r in frontier if isinstance(r, dict) and nonempty(r.get('id'))]
    if len(set(ids)) != len(ids):
        result['errors'].append('duplicate frontier IDs'); return result
    if not all(valid_row(r) and isinstance(r.get('outcome'), str) and r['outcome'] in OUTCOMES
               and type(r.get('recoverable')) is bool for r in attempted):
        result['errors'].append('invalid attempt history; reconcile before selection'); return result
    hist = {}
    for r in attempted:
        hist.setdefault(key(r), []).append(r)
    eligible = []
    invalid_required = False
    for index, row in enumerate(frontier):
        rid = row.get('id', f'row-{index}') if isinstance(row, dict) else f'row-{index}'
        if not valid_row(row):
            result['rejected'][rid if isinstance(rid, str) else f'row-{index}'] = 'INVALID_METADATA'
            invalid_required |= not isinstance(row, dict) or row.get('essential') is not False
            continue
        old = hist.get(key(row), [])
        same = [r for r in old if r['strategy'] == row['strategy']]
        if any(r['outcome'] == 'INSPECTED' for r in old):
            result['rejected'][rid] = 'REVIEW_PRIOR_EVIDENCE_FIRST'; continue
        if old and not nonempty(row.get('change_reason')):
            result['rejected'][rid] = 'MATERIAL_CHANGE_REQUIRED'; continue
        if len(same) >= 2 or (same and (same[-1]['outcome'] == 'BLOCKED' or not same[-1]['recoverable'])):
            result['rejected'][rid] = 'STRATEGY_EXHAUSTED'; continue
        if not row['essential'] and row['lane'] == 'EXPLORE':
            if not allow_explore or not row['novelty'] or not row['impact']:
                result['deferred'][rid] = 'NO_JUSTIFIED_EXPLORATION'; continue
        eligible.append((index, row))
    # Essential obligations always outrank optional branches; ordinal labels are
    # declared estimates, not measured probabilities or source validation.
    rank = {'CHALLENGE': 0, 'GAP': 1, 'EXPLORE': 2}
    eligible.sort(key=lambda t: (not t[1]['essential'], -t[1]['impact'], rank[t[1]['lane']],
                                 -t[1]['novelty'], t[1]['cost'], t[0]))
    seen, queries = set(), set()
    explored = False
    essential_deferred = invalid_required
    for _, r in eligible:
        rid, k, q = r['id'], key(r), query_key(r)
        optional_explore = not r['essential'] and r['lane'] == 'EXPLORE'
        if k in seen:
            result['deferred'][rid] = 'SAME_DECLARED_QUESTION'; continue
        if q in queries:
            result['deferred'][rid] = 'SHARED_QUERY_REVIEW_SCOPE_SEPARATELY'
            if r['essential']: essential_deferred = True
            continue
        if not r['essential'] and essential_deferred:
            result['deferred'][rid] = 'PRESERVE_REQUIRED_CAPACITY'; continue
        if optional_explore and explored:
            result['deferred'][rid] = 'EXPLORATION_SLOT_USED'; continue
        if result['cost'] + r['cost'] > remaining:
            result['deferred'][rid] = 'BUDGET'
            if r['essential']: essential_deferred = True
            continue
        result['selected'].append(rid)
        result['cost'] += r['cost']
        seen.add(k); queries.add(q)
        explored |= optional_explore
    return result


def convergence(required_open, rounds, discovery_pending, viable_frontier, retrieval_available, remaining):
    """Classify a declared stop condition. COMPLETE is metadata-only, never QA.

    required_open: all unresolved essential claim IDs (including conflicts).
    discovery_pending: required exploration remains, not arbitrary optional leads.
    viable_frontier: relevant, materially changed strategy is actually eligible.
    rounds: chronological records with adequate/inspected/material_delta labels.
    All inputs must be derived from actual receipts and reviewed by the host.
    """
    if (not isinstance(required_open, (list, tuple)) or not all(nonempty(x) for x in required_open)
            or not isinstance(rounds, (list, tuple)) or not exact_int(remaining, 0)
            or not all(type(x) is bool for x in (discovery_pending, viable_frontier, retrieval_available))):
        return 'INVALID_STATE'
    if not required_open and not discovery_pending:
        return 'COMPLETE'
    if not retrieval_available:
        return 'RETRIEVAL_BLOCKED'
    if remaining == 0:
        return 'BUDGET_LIMIT'
    if viable_frontier:
        return 'CONTINUE'
    def plateau(r):
        return (isinstance(r, dict) and r.get('adequate') is True
                and exact_int(r.get('inspected'), 1) and exact_int(r.get('material_delta'), 0, 0))
    if len(rounds) >= 2 and all(plateau(r) for r in rounds[-2:]):
        return 'SATURATION_PARTIAL'
    return 'FRONTIER_EXHAUSTED_PARTIAL'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot', type=Path)
    a = p.parse_args()
    try:
        x = json.loads(a.snapshot.read_text(encoding='utf-8'))
        if not isinstance(x, dict): raise ValueError('snapshot must be an object')
        r = select_round(x['frontier'], x['attempted'], x['remaining'], x.get('allow_explore', True))
        if 'convergence' in x:
            r['convergence'] = convergence(**x['convergence'])
        r['status'] = 'INVALID_METADATA' if r['errors'] else 'DECLARED_METADATA_ONLY'
        r['not_verified'] = ['semantic equivalence', 'actual retrieval', 'source truth', 'material novelty', 'actual costs', 'model behavior']
    except (OSError, ValueError, TypeError, KeyError) as e:
        r = {'status': 'INVALID_METADATA', 'errors': [str(e)]}
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return int(r['status'] == 'INVALID_METADATA')


if __name__ == '__main__':
    raise SystemExit(main())
