"""Advisory evidence-delta helpers. No network, execution, persistence or authority."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

SHA = re.compile(r'[0-9a-f]{40}\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')
MAX_ITEMS = 10000
MAX_MATCHES = 100000


def require(value, message):
    if not value:
        raise ValueError(message)


def rows(value):
    require(isinstance(value, list) and len(value) <= MAX_ITEMS, 'ROWS')
    return value


def text(value):
    require(isinstance(value, str) and 0 < len(value) <= 1024 and value.strip() and not any(ord(c) < 32 for c in value), 'TEXT')
    return value


def path(value):
    text(value)
    require(not value.startswith('/') and '\\' not in value and ':' not in value and all(p not in ('', '.', '..') for p in value.split('/')), 'PATH')
    return value


def shape(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys.split()), 'SHAPE')


def pin(value, pattern):
    require(isinstance(value, str) and pattern.fullmatch(value) is not None, 'PIN')
    return value


def impact(data):
    """Use a caller-observed complete change inventory and reviewed mapping rules."""
    shape(data, 'base head inventory_complete changes rules')
    pin(data['base'], SHA); pin(data['head'], SHA)
    require(type(data['inventory_complete']) is bool, 'COVERAGE')
    require(data['base'] != data['head'] or not rows(data['changes']), 'SAME_REVISION_CHANGE')
    rules = {}
    rule_count = 0
    for r in rows(data['rules']):
        shape(r, 'prefix obligations')
        prefix = path(r['prefix'])
        obligations = sorted(set(text(x) for x in rows(r['obligations'])))
        require(obligations, 'EMPTY_RULE')
        rule_count += len(obligations)
        require(rule_count <= MAX_MATCHES, 'RULE_LIMIT')
        rules.setdefault(prefix, set()).update(obligations)
    affected, unknown, entries = set(), set(), []
    seen = set()
    match_count = 0
    for c in rows(data['changes']):
        shape(c, 'status paths')
        status = c['status']
        require(isinstance(status, str) and status in {'A','M','D','T','R','C'}, 'STATUS')
        paths = rows(c['paths'])
        require(len(paths) == (2 if status in {'R','C'} else 1), 'PATH_COUNT')
        for p in paths:
            path(p)
        require(len(paths) == 1 or paths[0] != paths[1], 'IDENTICAL_ENDPOINTS')
        key = (status, tuple(paths))
        require(key not in seen, 'DUPLICATE_CHANGE')
        seen.add(key)
        for p in paths:
            matches = set()
            parts = p.split('/')
            for i in range(1, len(parts)+1):
                matches.update(rules.get('/'.join(parts[:i]), ()))
            match_count += len(matches)
            require(match_count <= MAX_MATCHES, 'MATCH_LIMIT')
            ids = sorted(matches)
            affected.update(ids)
            if not ids:
                unknown.add(p)
            entries.append({'status':status, 'path':p, 'obligations':ids})
    return {'status':'REVIEW_REQUIRED' if unknown or not data['inventory_complete'] else 'MAPPED_ADVISORY',
            'base':data['base'], 'head':data['head'], 'entries':entries,
            'affected':sorted(affected), 'unknown':sorted(unknown),
            'acceptance':'NOT_RUN', 'waives_obligations':False}


def date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'DATE')
    return dt.date.fromisoformat(value)


def observations(items, as_of):
    found = {}
    for item in rows(items):
        shape(item, 'id observed published digest state')
        ident = text(item['id']); require(ident not in found, 'DUPLICATE_ID')
        observed = date(item['observed']); require(observed <= as_of, 'FUTURE_OBSERVATION')
        published = None if item['published'] is None else date(item['published'])
        require(published is None or published <= observed, 'FUTURE_PUBLICATION')
        state = item['state']; require(isinstance(state, str) and state in {'INSPECTED','BLOCKED','FAILED'}, 'STATE')
        if state == 'INSPECTED':
            pin(item['digest'], DIGEST)
        else:
            require(item['digest'] is None, 'UNINSPECTED_DIGEST')
        found[ident] = (item, observed, published)
    return found


def pulse(data):
    """Compare reviewed canonical source IDs/digests; date is not a quality score."""
    shape(data, 'as_of window_days previous current')
    as_of = date(data['as_of']); days = data['window_days']
    require(type(days) is int and 1 <= days <= 366, 'WINDOW')
    old = observations(data['previous'], as_of); new = observations(data['current'], as_of)
    out = []
    for ident in sorted(old.keys() | new.keys()):
        before, after = old.get(ident), new.get(ident)
        if after is None:
            status = 'NOT_REOBSERVED'
        elif before and after[1] < before[1]:
            status = 'STALE_OBSERVATION'
        elif after[0]['state'] != 'INSPECTED':
            status = 'HOLD_UNINSPECTED'
        elif before is None or before[0]['state'] != 'INSPECTED':
            status = 'NEW_INSPECTED'
        elif before[0]['digest'] != after[0]['digest']:
            status = 'CHANGED_REVIEW'
        elif before[2] != after[2]:
            status = 'METADATA_REVIEW'
        else:
            status = 'UNCHANGED_BYTES'
        published = after[2] if after else None
        recency = 'UNKNOWN' if published is None else ('IN_WINDOW' if (as_of-published).days < days else 'OLDER')
        out.append({'id':ident,'status':status,'publication_recency':recency})
    return {'as_of':data['as_of'],'window_days':days,'sources':out,'acceptance':'NOT_RUN','waives_obligations':False}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'DUPLICATE_JSON_KEY')
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['impact','pulse']); parser.add_argument('input', type=Path)
    args = parser.parse_args()
    try:
        with args.input.open('rb') as f:
            payload = f.read(2*1024*1024+1)
        require(len(payload) <= 2*1024*1024, 'INPUT_LIMIT')
        result = (impact if args.mode == 'impact' else pulse)(json.loads(payload, object_pairs_hook=unique_object))
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, TypeError) as exc:
        parser.exit(2, f'Review refused: {exc}\n')


if __name__ == '__main__':
    main()
