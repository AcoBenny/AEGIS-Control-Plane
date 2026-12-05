"""Advisory context pressure and lossless optional-block deduplication."""
import json
from hashlib import sha256


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError('nonnegative integer required')
    return value


def assess(host, *, used=None, capacity=None, reserve=0, upcoming=0,
           workload_bytes=None, workload_limit=None, upcoming_bytes=0, warning=False,
           compaction=False):
    """Host observations are caller-supplied; never infer platform telemetry."""
    if host not in ('web', 'local', 'api', 'hybrid', 'unknown'):
        raise ValueError('unknown host classification')
    if type(warning) is not bool or type(compaction) is not bool:
        raise ValueError('boolean observations required')
    reserve, upcoming, upcoming_bytes = count(reserve), count(upcoming), count(upcoming_bytes)
    recovery = 'CHECKPOINT_AND_RECOVER_LOCAL' if host == 'local' else 'CHECKPOINT_AND_HANDOFF'
    if (used is None) != (capacity is None):
        raise ValueError('token observations must be paired')
    if (workload_bytes is None) != (workload_limit is None):
        raise ValueError('workload observations must be paired')
    if used is not None:
        used, capacity = count(used), count(capacity)
        if capacity == 0 or reserve >= capacity:
            raise ValueError('invalid capacity or reserve')
    if workload_bytes is not None:
        workload_bytes, workload_limit = count(workload_bytes), count(workload_limit)
        if workload_limit == 0:
            raise ValueError('invalid workload budget')
    if warning:
        return {'mode':'ACTIVE','risk':'HIGH','basis':'HOST_WARNING','action':recovery}
    if used is not None:
        projected = used + upcoming + reserve
        risk = 'HIGH' if projected >= capacity else 'ELEVATED' if projected*5 >= capacity*4 else 'LOW'
        action = recovery if risk == 'HIGH' else 'CHECKPOINT_BEFORE_NEXT_BATCH' if risk == 'ELEVATED' else 'CONTINUE'
        return {'mode':'MEASURED','risk':risk,'basis':'REPORTED_TOKEN_BUDGET','action':action}
    if host == 'local':
        return {'mode':'PASSIVE','risk':'UNKNOWN','basis':'LOCAL_NO_TELEMETRY','action':'CONTINUE'}
    if compaction and host in ('api','hybrid'):
        return {'mode':'PASSIVE','risk':'UNKNOWN','basis':'HOST_COMPACTION','action':'CONTINUE'}
    if workload_bytes is None:
        return {'mode':'ESTIMATE','risk':'UNKNOWN','basis':'NO_COUNTER','action':'CHECKPOINT_BEFORE_LARGE_BATCH'}
    projected_bytes = workload_bytes + upcoming_bytes
    risk = 'HIGH' if projected_bytes >= workload_limit else 'ELEVATED' if projected_bytes*2 >= workload_limit else 'LOW'
    action = recovery if risk == 'HIGH' else 'CHECKPOINT_BEFORE_NEXT_BATCH' if risk == 'ELEVATED' else 'CONTINUE'
    return {'mode':'ESTIMATE','risk':risk,'basis':'WORKLOAD_POLICY_NOT_CONTEXT','action':action}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def seal(protected):
    """Identity check only; caller owns completeness and authorization."""
    if not isinstance(protected, dict) or not protected:
        raise ValueError('nonempty protected record required')
    return sha256(canonical(protected)).hexdigest()


def integrity(original, candidate, expected_digest):
    """No semantic equivalence, proof authentication, or permission grant."""
    return seal(original) == expected_digest and seal(candidate) == expected_digest


def compact(blocks):
    """Remove byte-identical optional records only; retain protected and distinct records."""
    kept, seen, removed = [], set(), 0
    for block in blocks:
        if not isinstance(block, dict) or set(block) != {'kind','id','scope','revision','text'}:
            raise ValueError('invalid block shape')
        if block['kind'] not in ('protected','advisory') or any(not isinstance(v,str) or not v.strip() for v in block.values()):
            raise ValueError('invalid block value')
        key = canonical(block)
        if block['kind'] == 'advisory' and key in seen:
            removed += 1
            continue
        kept.append(dict(block))
        if block['kind'] == 'advisory':
            seen.add(key)
    return {'blocks':kept,'removed':removed,'input_bytes':len(canonical(blocks)),'output_bytes':len(canonical(kept))}
