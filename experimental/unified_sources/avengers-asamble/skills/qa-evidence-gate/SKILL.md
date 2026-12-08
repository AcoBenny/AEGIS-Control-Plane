---
name: qa-evidence-gate
description: Verify changes, code, apps, data files, links, builds and claimed results before release; use before reporting that work is complete, fixed, tested, or ready.
---

# QA Evidence Gate

1. Enumerate acceptance criteria and risks. For each criterion record: test, expected outcome, observed outcome, evidence location, status.
2. Run feasible tests (lint/build/unit/integration/UI/platform-specific) and inspect exit codes/output. Inspect changes and check for regressions, dependency problems and unsafe commands.
3. Separate `verified`, `partially verified`, `not tested`, and `blocked`. Do not convert code review, static validation, or generated screenshots into a claim of runtime success.
4. For Windows EXE: validate binary/packaging on the target OS and test actual controls on Windows 11. If Windows isn't available, explicitly say runtime verification remains pending.
5. For scientific/technical claims: provide links to original sources and document conditions and negative findings.
6. **Context-expansion negative gate:** independently ask whether a neighboring paragraph, definition, exception, time/version, prerequisite or causal dependency changes the conclusion. Check if a source merely shares keywords rather than the exact object. Test disconfirming evidence, competing interpretations and premature stop/broadening. Distinguish a general rule from explicit exception scope and 'elimination' from affirmative proof. Record unresolved conflicts, exploration budget and why further context was unnecessary; run `context_expansion_gate.py selftest` after changes to the workflow. Synthetic PASS is not semantic or independent execution proof.
7. For ANRE source reviews, independent QA **must independently extract the physical/legal object, action, exception, grade and normative version**, and reject wrong-scope source substitutions. Require before/after trace when prior report selected a generic or wrong source. Run `anre-source-audit` NOR032 source-scope regression where feasible; do not accept `SCOPE_PREFLIGHT_PASS_NOT_ANSWER_APPROVAL` as answer approval.
8. **Terminology-era negative check:** challenge claims that modern terminology corrects old exam terminology; distinguish official published questions from official scored keys, and publication age from historical semantic change. Same object/grade/convention must be proven, technical contradictions retained even if exam intent is likely. Run `terminology_authority_gate.py selftest` for rule updates.
9. **Bidirectional option-inference negative check (v0.4.6):** require three independent stem-to-option analyses AND all three option-to-option pairs. Reverse-check the surviving candidate against a scoped source, plus at least one plausible mixed/limiting model. Test false positives with zero exact general answers, two true options, source-scope mismatch, missing positive evidence, or a condition inferred solely to force the historical key. Mark exam *intent* separate from technical universal validity. Require `bidirectional_gate.py selftest` and its unit tests after the rule changes; neither is genuine agent QA or answer certification.
10. Produce concise release summary: result, tests, known gaps, rollback instructions.

Minimum release checklist:
- Scope traced to requirement; regulated object and source-rule object matched, not merely similar keywords.
- Context before/after and relevant cross-reference or dependency checked when ambiguity warrants it, with bounded budget and named stop reason.
- Relevant tests executed and logged; exceptions, current edition and question wording verified separately.
- Security-sensitive modifications verified as opt-in and reversible.
- UI interactions actually tested where possible.
- Artifact path/content/hash verified.
- Reviewer does not simply trust the implementer's assertion or the match-by-topic source.
