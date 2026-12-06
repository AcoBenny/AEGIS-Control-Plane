"""Read-only scoped ACP AEE observer. No draft review, reservation, execution or sync."""
import argparse
import json
from pathlib import Path
import sqlite3

from ace import AEE_BATCH_PREFIX, Convergence
from aee_batch import CONTEXT, HEX, MAX_INPUT, TOKEN, digest, fields, no_duplicate_keys, plan, require
from apm import record, scope_ok

OBSERVATION = "aee-observation-v1:"
CHECK = {"schema": 1, **{k: "0" * 64 for k in CONTEXT}, "prior_attempts": []}


def token(value):
    return type(value) is str and TOKEN.fullmatch(value)


def hash_value(value):
    return type(value) is str and HEX.fullmatch(value)


def question_scope(scope, problem, metric):
    require(scope_ok(scope) and token(problem) and token(metric), "AEE scope")
    return "aee/" + digest([scope, problem, metric])


def dependencies_ok(values):
    return (type(values) is list and len(values) <= 128 and all(map(hash_value, values))
            and len(values) == len(set(values)))


def _proposal(scope, problem, metric, slot, change, critical, run, receipt):
    return {
        "scope": {"project": digest(scope["project"]), "task_class": digest(scope["task_class"]),
                  "phase": scope["phase"], "problem": problem, "metric": metric},
        "slot": slot, "change": change, "critical": critical,
        "evidence": [{"run": run, "receipt": receipt, "reviewed": True}],
    }


def observation_record(scope, *, problem, metric, slot, change, run, receipt,
                       dependencies, critical=False):
    """Build a private APM draft. Review remains a separate existing APM action."""
    question_scope(scope, problem, metric)
    require(dependencies_ok(dependencies) and bool(dependencies), "pinned observation dependencies")
    plan({**CHECK, "proposals": [_proposal(scope, problem, metric, slot, change, critical, run, receipt)]})
    body = dict(problem=problem, metric=metric, slot=slot, change=change, run=run,
                receipt=receipt, critical=critical)
    lesson = OBSERVATION + json.dumps(body, sort_keys=True, separators=(",", ":"))
    return record("evolution", scope, lesson, [receipt], dependencies=sorted(dependencies))


class BatchObserver(Convergence):
    """One existing database, one journal; no new DB, schema or export format."""

    def __init__(self, path):
        require(Path(path).is_file(), "existing ACP database")
        super().__init__(path, read_only=True)

    def _preview_locked(self, journal, *, scope, problem, metric, comparison, current_dependencies):
        root = journal["root"]
        question_scope(scope, problem, metric)
        require(scope["project"] == root["project"] and scope["version"] == root["revision"],
                "reviewed scope matching project and revision")
        require(dependencies_ok(current_dependencies), "current dependency set")
        fields(comparison, CONTEXT, "frozen comparison")
        require(all(map(hash_value, comparison.values())), "comparison digests")
        # Dependencies are part of the frozen runtime conditions, not evidence counts.
        frozen = {**comparison, "conditions": digest([comparison["conditions"], sorted(current_dependencies)])}
        trial_id = digest(["acp-aee-batch-v1", *[frozen[k] for k in CONTEXT]])
        strategy = AEE_BATCH_PREFIX + trial_id
        prior = next((a for a in journal["attempts"] if a["strategy"] == strategy), None)
        state = (None if prior is None else "RESERVED" if prior["outcome"] is None else
                 "UNCERTAIN" if prior["outcome"] == "UNCERTAIN" else "OBSERVED")
        history = [] if state is None else [dict(trial_id=trial_id, state=state)]
        rows = self.memory.find(scope, current_dependencies=current_dependencies, reviewed_only=True)
        proposals, reviewed_rows = [], []
        for row in rows:
            r = row["record"]
            if r["kind"] != "evolution" or not r["lesson"].startswith(OBSERVATION):
                continue
            body = json.loads(r["lesson"][len(OBSERVATION):], object_pairs_hook=no_duplicate_keys)
            fields(body, ("problem", "metric", "slot", "change", "critical", "run", "receipt"),
                   "typed observation")
            require(r == observation_record(scope, dependencies=r["dependencies"], **body),
                    "canonical private observation")
            if (body["problem"], body["metric"]) == (problem, metric):
                proposals.append(_proposal(scope, **body))
                reviewed_rows.append([r["id"], row["review_ref"]])
        result = plan(dict(schema=1, **frozen, prior_attempts=history, proposals=proposals))
        row = next(iter(result["groups"]), None)
        sealed = self.db.execute("SELECT 1 FROM ace_handoff WHERE owner_lock=?",
                                 (root["owner_lock"],)).fetchone() is not None
        status = ("HOLD_SEALED" if sealed else "HOLD_PRIOR_ATTEMPT" if prior else
                  row["status"] if row else "HOLD_INSUFFICIENT")
        count = (len(row["proposals"]) if row else 0) + len(result["critical_proposal_ids"])
        return {"status": status, "reviewed_observations": len(proposals),
                "consolidated_proposals": count, "merged_rows": len(proposals) - count,
                "alternative_slots": len(row["alternative_slots"]) if row else 0, "prior_state": state, "trial_id": trial_id,
                "supported_distinct": row["supported_distinct"] if row else 0,
                "critical_count": len(result["critical_proposal_ids"]),
                "review_snapshot": digest(sorted(reviewed_rows)),
                "reserved_snapshot": prior.get("aee_snapshot") if prior else None,
                "validation": "NOT_RUN", "executed": False, "assurance": "LOCAL_ADVISORY_ONLY"}

    def preview(self, contract, **request):
        with self.db:
            self.db.execute("BEGIN")
            return self._preview_locked(self._contract(contract), **request)

def read_request(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_INPUT + 1)
    require(len(raw) <= MAX_INPUT, "request size")
    data = json.loads(raw, object_pairs_hook=no_duplicate_keys)
    fields(data, ("contract", "scope", "problem", "metric", "comparison",
                  "current_dependencies"), "request")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("--db", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = read_request(args.request)
        with BatchObserver(args.db) as batch:
            outcome = batch.preview(**data)
    except (OSError, sqlite3.Error, ValueError, RecursionError, KeyError, TypeError):
        parser.exit(2, "aee_observer: invalid request or unavailable scoped local evidence\n")
    print(json.dumps(outcome, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
