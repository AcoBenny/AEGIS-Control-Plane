#!/usr/bin/env python3
"""Source-fidelity QA on the *rendered* Markdown reply, not keyword-only rules.

This tool checks literal textual identity/contiguity to a verified source extract.
It cannot independently prove the extract itself is authentic, its edition applicable,
or the right to reproduce it. No exam-answer certification is implied.
"""
import argparse
import json
import pathlib
import re
import sys

ALLOWED_RIGHTS = {"user_supplied", "licensed_for_reproduction", "public_domain_confirmed"}


def section(markdown, heading_prefix):
    pattern = rf"(?m)^## {re.escape(heading_prefix)}[^\n]*\n([\s\S]*?)(?=^## |\Z)"
    match = re.search(pattern, markdown)
    return match.group(1).strip("\n") if match else None


def deformat_source(markdown):
    lines = markdown.strip("\n").splitlines()
    rendered = []
    for line in lines:
        if line.startswith(">"):
            line = line[1:]
            if line.startswith(" "):
                line = line[1:]
        rendered.append(line.replace("**", ""))
    return "\n".join(rendered).strip("\n")


def check(original, answer):
    errors = []
    source = original.get("source", {})
    question = original.get("question", {})
    rights = source.get("reproduction_rights")
    if rights not in ALLOWED_RIGHTS:
        return {"status": "BLOCKED_SOURCE_REPRODUCTION", "errors": ["Original cannot lawfully be copied in full from this source. Provide an exact short quote and direct source link, and disclose limitation."], "proof": "NONE"}
    if not source.get("extraction_verified"):
        return {"status": "BLOCKED_UNVERIFIED_SOURCE", "errors": ["Three original paragraphs not independently extracted/verified."], "proof": "NONE"}
    if not source.get("edition") or not source.get("title") or not source.get("locator"):
        errors.append("missing_source_provenance")
    for key in ("before", "target", "after"):
        if not isinstance(source.get(key), str) or not source.get(key).strip():
            errors.append(f"missing_{key}_paragraph")
    if errors:
        return {"status": "FAIL", "errors": errors, "proof": "NONE"}

    q_block = section(answer, "Întrebare")
    if q_block is None:
        errors.append("missing_question_block")
    else:
        required = [question.get("text", ""), *(f"{k}. {question.get('options', {}).get(k, '')}" for k in ("A", "B", "C"))]
        actual = [x for x in q_block.strip("\n").splitlines() if x.strip()]
        if actual != required:
            errors.append("question_or_ABC_not_exact_or_ordered")

    header = re.search(r"(?m)^## Documentație originală([^\n]*)\n", answer)
    if not header:
        errors.append("missing_original_source_header")
    else:
        for value in (source["title"], source["edition"], source["locator"]):
            if value not in header.group(1):
                errors.append("missing_source_header_" + value)

    block = section(answer, "Documentație originală")
    if block is None:
        errors.append("missing_verbatim_source_block")
    else:
        expected = "\n\n".join(source[k] for k in ("before", "target", "after"))
        actual = deformat_source(block)
        if actual != expected:
            errors.append("source_not_three_exact_contiguous_paragraphs")
        if block.count("**") % 2:
            errors.append("unbalanced_highlight_markdown")
    if source.get("url") and source["url"] not in answer:
        errors.append("missing_source_link")
    if errors:
        return {"status": "FAIL", "errors": sorted(set(errors)), "proof": "DISPLAYED_TEXT_MISMATCH"}
    return {"status": "PASS_FORMAT_ONLY", "errors": [], "proof": "EXACT_THREE_PARAGRAPHS_COMPARED_TO_SUPPLIED_REFERENCE"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--original", required=True, type=pathlib.Path)
    p.add_argument("--answer", required=True, type=pathlib.Path)
    args = p.parse_args()
    result = check(json.loads(args.original.read_text(encoding="utf-8")), args.answer.read_text(encoding="utf-8"))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS_FORMAT_ONLY" else 2


if __name__ == "__main__":
    sys.exit(main())
