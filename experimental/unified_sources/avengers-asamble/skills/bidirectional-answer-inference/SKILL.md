---
name: bidirectional-answer-inference
description: Infer an intended model from question-to-option and option-to-option comparisons without confusing elimination with technical truth, official key evidence, or learning approval; use on ambiguous multiple-choice questions, audits and cross-domain assessments.
---

# Bidirectional Question–Option Inference | Avengers Asamble v0.4.6

**Owner insight (ANRE CKPT-057):** eliminarea nu se face doar *între variante*, ci și *între întrebare și fiecare variantă*. Options sometimes reveal the simplified model an examiner meant, but they are not independent proof of correctness. Applies to other subject areas, not just electrical questions.

## Two axes, then a reverse proof

1. **Vertical / stem ↔ A/B/C:** preserve the exact statement, qualifiers, scope and original A/B/C. For each option, compare it to the stem's object/action, domain, limiting words, sign, numerical consequences, terminology and context. Mark SUPPORTS / CONDITIONAL / CONTRADICTS / UNKNOWN, with a reason. Include the **unlisted general answer** as a negative test when it exists.
2. **Horizontal / A ↔ B ↔ C:** compare **all three unordered pairs**, recording mutual exclusion, overlap, inclusion, independence or unknown. An option may be a narrow special case of another, rather than a false distractor. Cross-check choices that are jointly true or jointly false.
3. **Reverse-check / answer ↔ stem ↔ source:** derive the *possible intended model* from remaining options. Re-check that model against immediate neighboring definitions, the exact same object/scope/grade/era, mathematical examples and counterexamples, and evidence for the candidate. An eliminated answer is not automatically proven. Do not invent an arbitrary condition merely to rescue the supplied key.

## Scope guard, authority guard, stop conditions

- Distinguish **exam intention** from **technical truth across all models**, **official question publication** from **verified official grading key**, and **user interpretation** from independently inspected authority.
- If a model must be inferred from the choices (e.g., 'pure inductive' inferred from an available 90°), record the missing qualifier, positive supporting source, mathematical counterexample and a **PROVISIONAL** conclusion. Even a plausible intended answer does NOT imply universal technical validity.
- **Do not force a survivor** if none is exact, multiple alternatives can be correct, source/model/edition contradict, the item is ambiguous or only the key suggests the answer. Escalate the genuine interpretive ambiguity when needed, preserving all failed attempts and source limitations.
- Record and preserve a user's exact reasoning as `USER_INTERPRETATION`, not `OFFICIAL_KEY_VERIFIED`; never change canonical text/key, app, or approve for learning without separate authorization and independent QA.
- Apply `context-expansion-reasoning`, `anre-source-audit`, and `terminology_authority_gate.py` where applicable; this skill complements, not replaces, those gates.

## Evidence card (append only)

Record `id`, canonical source/version, stem and A/B/C/key, `stem_vs_options` (three entries), `option_vs_option` (A-B, A-C, B-C), implied model and whether explicit, affirmative source locator and exact scope, counterexamples and excluded/general cases, unresolved choices, user's contribution, historical/offical-key status, independent-QA status and reason for stopping. Do not count a reanalysis as a new audited question.

## Executable synthetic structural preflight

```bash
python skills/bidirectional-answer-inference/scripts/bidirectional_gate.py selftest
python skills/bidirectional-answer-inference/scripts/bidirectional_gate.py check CARD.json
```

The script checks **auditor-supplied fields only**. It cannot inspect physical truth, confirm official ANRE keys, prove the source text, or create a genuine independent review. A pass must be labeled `PROVISIONAL_*`, **never answer approval**.

## Regression examples

- **ELE-128:** inductive RL can have φ=45° although that option is absent; 0° and −90° conflict with inductive behavior; +90° indicates a *pure-L* idealization. A is probable **intended** but not the universal solution of 'inductive character'. Preserve user's question-vs-answers inference and the mixed RL counterexample (CKPT-055–057).
- **ELE-222:** reactance option points to a simplified purely reactive model; admittance = 1/Z and conductance = 1/R must not be conflated; general B = −X/(R²+X²), so an unqualified 1/X rule is not universal (CKPT-050/051/056).
- **False positives:** absent exact result, two simultaneously correct options, a generic-to-specific scope leap, an invented limiting assumption, or a survivor with no affirmative support must block. An official **question** without official **answer key** does not become a signed-off key after elimination.

**Never claim actual agents, independent QA, user approval, or historical terminology change from synthetic tests.**
