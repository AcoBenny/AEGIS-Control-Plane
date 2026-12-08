"""Optional metadata linter. Does not verify truth, sources or independence."""
import argparse
import json
from pathlib import Path

STATUSES = {"VERIFIED", "PARTIAL", "CONFLICTED", "UNVERIFIED", "BLOCKED"}
ACCESS = {"INSPECTED", "LEAD", "INACCESSIBLE"}


def audit(data):
    errors = []
    if not isinstance(data, dict):
        return ["root must be an object"]
    sources, claims = data.get("sources"), data.get("claims")
    if not isinstance(sources, list) or not isinstance(claims, list):
        return ["sources and claims must be arrays"]
    if not claims:
        errors.append("no claims to audit")
    src = {}
    def nonempty(v):
        return isinstance(v, str) and bool(v.strip())
    for i, s in enumerate(sources):
        if not isinstance(s, dict) or not all(nonempty(s.get(k)) for k in ("id", "locator", "origin")):
            errors.append(f"source {i}: invalid id, locator or declared origin")
            continue
        sid = s["id"]
        if sid in src:
            errors.append(f"duplicate source id {sid}")
        if not isinstance(s.get("access"), str) or s["access"] not in ACCESS:
            errors.append(f"source {sid}: invalid access")
        src[sid] = s
    seen = set()
    for i, c in enumerate(claims):
        if not isinstance(c, dict) or not all(nonempty(c.get(k)) for k in ("id", "claim", "scope")):
            errors.append(f"claim {i}: invalid id, wording or scope")
            continue
        cid = c["id"]
        if cid in seen:
            errors.append(f"duplicate claim id {cid}")
        seen.add(cid)
        status = c.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{cid}: invalid status")
        refs = {}
        for field in ("support", "counterevidence"):
            v = c.get(field)
            if not isinstance(v, list) or not all(nonempty(x) for x in v):
                errors.append(f"{cid}: invalid {field} list")
                refs[field] = []
                continue
            if len(set(v)) != len(v):
                errors.append(f"{cid}: duplicate {field} reference")
            for x in v:
                if x not in src:
                    errors.append(f"{cid}: unknown {field} reference {x}")
            refs[field] = [src[x] for x in v if x in src and src[x].get("access") == "INSPECTED"]
        for field in ("independent_corroboration", "unresolved_conflict"):
            if type(c.get(field)) is not bool:
                errors.append(f"{cid}: {field} must be boolean")
        if status == "VERIFIED" and (not refs["support"] or c.get("unresolved_conflict") is not False):
            errors.append(f"{cid}: verified requires inspected support and no declared unresolved conflict")
        if status == "CONFLICTED" and (not refs["counterevidence"] or c.get("unresolved_conflict") is not True):
            errors.append(f"{cid}: conflicted requires inspected counterevidence and conflict flag")
        if c.get("independent_corroboration") is True and len({s["origin"] for s in refs["support"]}) < 2:
            errors.append(f"{cid}: independent corroboration needs at least two declared inspected origins")
        if status != "VERIFIED" and not nonempty(c.get("limitation")):
            errors.append(f"{cid}: non-verified claim needs limitation")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        errors = audit(json.loads(args.ledger.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"status": "FAIL_STRUCTURE" if errors else "PASS_STRUCTURE_ONLY", "errors": errors,
                      "not_verified": ["source access", "factual support", "actual independence", "model behavior"]}, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
