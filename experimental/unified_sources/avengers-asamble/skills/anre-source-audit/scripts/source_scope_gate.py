"""Conservative structural source-scope preflight for ANRE. NOT source truth or legal QA.

Usage: python source_scope_gate.py check path/to/cases.json
         python source_scope_gate.py selftest
"""
import json
import sys
from pathlib import Path

MANDATORY = ("case_id", "question_object", "source_object", "question_rule", "source_rule",
             "grade", "source_grades", "source_locator", "source_edition", "source_id")


def inspect_case(case):
    reasons = []
    for field in MANDATORY:
        if field not in case or case[field] in (None, "", []):
            reasons.append("MISSING_" + field.upper())
    if reasons:
        return {"case_id": case.get("case_id", "?"), "status": "BLOCKED_SOURCE_SCOPE", "reasons": reasons,
                "learning_approved": False}
    if not isinstance(case["source_grades"], list) or not all(isinstance(g, str) for g in case["source_grades"]):
        reasons.append("INVALID_SOURCE_GRADES_TYPE")
    if not isinstance(case.get("question_conditions", []), list) or not isinstance(case.get("source_required_conditions", []), list):
        reasons.append("INVALID_CONDITIONS_TYPE")
    if reasons:
        return {"case_id": case["case_id"], "status": "BLOCKED_SOURCE_SCOPE", "reasons": reasons, "learning_approved": False}
    if case["question_object"] != case["source_object"]:
        reasons.append("DIFFERENT_PHYSICAL_OBJECT")
    if case["question_rule"] != case["source_rule"]:
        reasons.append("DIFFERENT_RULE_TYPE")
    if case["grade"] not in case["source_grades"]:
        reasons.append("GRADE_NOT_IN_APPLICABLE_BIBLIOGRAPHY")
    missing_conditions = set(case.get("source_required_conditions", [])) - set(case.get("question_conditions", []))
    if missing_conditions:
        reasons.append("SOURCE_CONDITIONS_NOT_IN_STEM:" + ",".join(sorted(missing_conditions)))
    if case.get("source_edition_verified") is not True:
        reasons.append("SOURCE_EDITION_UNVERIFIED")
    if case.get("exam_edition_verified") is not True:
        reasons.append("EXAM_EDITION_UNVERIFIED")
    if case.get("technical_equivalence_claimed") and not case.get("technical_equivalence_independent_evidence"):
        reasons.append("TERMINOLOGY_EQUIVALENCE_UNPROVEN")
    # Treat the highest quality match as a RESEARCH lead, never an answer approval.
    return {"case_id": case["case_id"],
            "status": "BLOCKED_SOURCE_SCOPE" if reasons else "SCOPE_PREFLIGHT_PASS_NOT_ANSWER_APPROVAL",
            "reasons": reasons, "learning_approved": False}


def selftest():
    fixtures = Path(__file__).resolve().parents[1] / "tests" / "source_scope_cases.json"
    data = json.loads(fixtures.read_text(encoding="utf-8"))
    results = []
    for c in data["cases"]:
        got = inspect_case(c)
        results.append((got, c["expected_status"], set(c.get("expected_reasons", []))))
    errors = []
    for got, exp_status, exp_reasons in results:
        if got["status"] != exp_status:
            errors.append(f'{got["case_id"]}: status {got["status"]} != {exp_status}')
        if not exp_reasons.issubset(set(got["reasons"])):
            errors.append(f'{got["case_id"]}: missing required reasons {exp_reasons - set(got["reasons"])}')
        if got["learning_approved"] is not False:
            errors.append(f'{got["case_id"]}: approval leaked')
    print(json.dumps({"tests": len(results), "pass": len(results) - len(errors), "errors": errors}, ensure_ascii=False))
    return int(bool(errors))


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "selftest":
        return selftest()
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        cases = data["cases"] if isinstance(data, dict) else data
        results = [inspect_case(c) for c in cases]
        print(json.dumps({"results": results}, ensure_ascii=False, indent=2))
        return int(any(r["status"] == "BLOCKED_SOURCE_SCOPE" for r in results))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
