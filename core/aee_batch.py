"""Offline advisory planner for ACP AEE batches; never executes or publishes."""
import argparse
from collections import defaultdict
import hashlib
import json
import re
import sys

MIN_PROPOSALS = 3
MAX_INPUT = 2 * 1024 * 1024
CONTEXT = ("baseline", "candidate", "evaluation", "conditions")
SCOPE = ("project", "problem", "task_class", "phase", "metric")
HISTORY_STATES = {"RESERVED", "OBSERVED", "UNCERTAIN"}
HEX = re.compile(r"[0-9a-f]{64}")
TOKEN = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode()).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(f"invalid {label}")


def fields(value, expected, label):
    require(type(value) is dict and value.keys() == set(expected), label)


def matching(support):
    """Match distinct proposals to distinct origin clusters, rather than counting links."""
    by_sample = {}

    def visit(pid, seen):
        for sample in sorted(support[pid]):
            if sample in seen:
                continue
            seen.add(sample)
            if sample not in by_sample or visit(by_sample[sample], seen):
                by_sample[sample] = pid
                return True
        return False

    for pid in sorted(support):
        visit(pid, set())
    return sorted(by_sample.values())


def merged_evidence(suggestions):
    """One origin cluster for connected aliases sharing a run or receipt."""
    parents = {}

    def root(key):
        while parents[key] != key:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    for entry in suggestions.values():
        for run, receipt in entry["evidence"]:
            a, b = ("run", run), ("receipt", receipt)
            parents.setdefault(a, a)
            parents.setdefault(b, b)
            left, right = sorted((root(a), root(b)))
            parents[right] = left

    return {pid: {root(("run", run)) for (run, _), flags in row["evidence"].items()
                  if flags == {True}}
            for pid, row in suggestions.items()}


def plan(data):
    fields(data, ("schema", *CONTEXT, "prior_attempts", "proposals"), "request")
    require(type(data["schema"]) is int and data["schema"] == 1, "schema")
    for key in CONTEXT:
        require(type(data[key]) is str and HEX.fullmatch(data[key]), key)
    trial_id = digest(["acp-aee-batch-v1", *[data[key] for key in CONTEXT]])
    history = data["prior_attempts"]
    require(type(history) is list and len(history) <= 128, "prior attempts")
    attempted = False
    for row in history:
        fields(row, ("trial_id", "state"), "prior attempt")
        require(type(row["trial_id"]) is str and HEX.fullmatch(row["trial_id"]), "prior trial id")
        require(type(row["state"]) is str and row["state"] in HISTORY_STATES, "prior state")
        attempted |= row["trial_id"] == trial_id

    groups = defaultdict(dict)
    changes_to_slot = {}
    suggestions = data["proposals"]
    require(type(suggestions) is list and len(suggestions) <= 128, "proposals")
    for row in suggestions:
        fields(row, ("scope", "slot", "change", "critical", "evidence"), "proposal")
        scope = row["scope"]
        fields(scope, SCOPE, "proposal scope")
        require(all(type(v) is str and TOKEN.fullmatch(v) for v in scope.values()), "scope tokens")
        slot, change = row["slot"], row["change"]
        require(type(slot) is str and TOKEN.fullmatch(slot), "slot")
        require(type(change) is str and HEX.fullmatch(change), "change")
        require(type(row["critical"]) is bool, "critical")
        scope_id = digest(scope)
        require(changes_to_slot.setdefault((scope_id, change), slot) == slot,
                "same change assigned to multiple slots")
        proposal_id = digest([scope_id, change])
        item = groups[scope_id].setdefault(proposal_id, {"slot": slot, "critical": False,
                                                        "evidence": defaultdict(set)})
        item["critical"] |= row["critical"]
        evidence = row["evidence"]
        require(type(evidence) is list and len(evidence) <= 32, "evidence")
        for obs in evidence:
            fields(obs, ("run", "receipt", "reviewed"), "observation")
            require(all(type(obs[k]) is str and HEX.fullmatch(obs[k]) for k in ("run", "receipt")),
                    "observation identity")
            require(type(obs["reviewed"]) is bool, "review flag")
            item["evidence"][obs["run"], obs["receipt"]].add(obs["reviewed"])

    results, urgent = [], []
    for scope_id, proposals in sorted(groups.items()):
        urgent.extend(pid for pid, row in proposals.items() if row["critical"])
        # Keep critical/unreviewed edges for alias deduplication but never count them as support.
        support = merged_evidence(proposals)
        active = {pid: row for pid, row in proposals.items() if not row["critical"]}
        if not active:
            continue
        slots = defaultdict(list)
        for pid, row in active.items():
            if support[pid]:
                slots[row["slot"]].append(pid)
        alternatives = sorted(slot for slot, ids in slots.items() if len(ids) > 1)
        matched = matching({ids[0]: support[ids[0]] for ids in slots.values() if len(ids) == 1})
        has_conflicts = any(len(flags) > 1 for row in active.values() for flags in row["evidence"].values())
        status = ("HOLD_EVIDENCE_CONFLICT" if has_conflicts else
                  "HOLD_ALTERNATIVES" if alternatives else
                  "HOLD_INSUFFICIENT" if len(matched) < MIN_PROPOSALS else
                  "HOLD_PRIOR_ATTEMPT" if attempted else "READY_FOR_TRIAL")
        results.append({"scope_id": scope_id, "status": status, "supported_distinct": len(matched),
                        "eligible_proposal_ids": matched, "alternative_slots": alternatives,
                        "trial_id": trial_id if status in {"READY_FOR_TRIAL", "HOLD_PRIOR_ATTEMPT"} else None,
                        "proposals": [{"id": pid, "slot": row["slot"],
                                       "reviewed_samples": len(support[pid])}
                                      for pid, row in sorted(active.items())]})
    return {"schema": 1, "validation": "NOT_RUN", "threshold": MIN_PROPOSALS,
            "critical_proposal_ids": sorted(urgent), "groups": results}


def no_duplicate_keys(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, "duplicate JSON key")
        out[key] = value
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", help="local JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        if args.request == "-":
            raw = sys.stdin.buffer.read(MAX_INPUT + 1)
        else:
            with open(args.request, "rb") as stream:
                raw = stream.read(MAX_INPUT + 1)
        require(len(raw) <= MAX_INPUT, "request size")
        result = plan(json.loads(raw, object_pairs_hook=no_duplicate_keys))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "aee_batch: invalid or unreadable local request\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
