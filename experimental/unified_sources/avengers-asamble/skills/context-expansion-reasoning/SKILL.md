---
name: context-expansion-reasoning
description: Expand nearby or causally linked context to resolve ambiguity in research, QA, debugging, language and decision making; use when a statement, source excerpt or conclusion seems incomplete, contradictory or under-specified.
---

# Context Expansion Reasoning | Principiul Expansiunii Contextuale v0.4.3

This is a **cross-domain reasoning gate**. Expand context to discover *decision-relevant clues*, not to accumulate words. Preserve the original question and the distinction between verified evidence, provisional inference and user insight.

## Mandatory three-stage workflow
1. **Anchor the question.** State the exact claim/task, requested output, existing evidence, object/entity, scope, time/version, assumptions and unresolved uncertainty. Preserve a direct reference to the source snippet or artifact.
2. **Expand selectively and bidirectionally.** Read adjacent paragraphs/lines/steps (before **and** after), headings, definitions, exceptions, conditions, examples, references, dependencies, causes, effects, counterexamples and the closest competing source. Prefer evidence with exact same object, action, conditions, domain, grade/version and authority. Ask: *Does this clue change the answer? Why?* Seek contradicting evidence, not just confirmation. For A/B/C, test each option with direct evidence **and** elimination; failure of B/C alone never proves A without affirmative support. If no explicit exception appears in a generic exam question, infer its **general/default rule**, not that exceptions do not exist. Distinguish 'may be installed below maximum' from 'what is the highest permitted limit'.
3. **Reconcile and stop.** Tag each clue as SUPPORTS, QUALIFIES, CONTRADICTS or NO_CHANGE; update a scoped conclusion and state the competing interpretation when it remains reasonable. Stop when evidence is sufficient, additional context has diminishing value, uncertainty is blocked, or the allotted search budget is reached. Preserve source passages and applicable version. If useful new clues overturn a past conclusion, add a versioned superseding note; never erase history. An unresolved material contradiction blocks unconditional approval.

## Expand without drifting
- **Relevance test:** Every expansion step must explain *exactly* how it applies to the same object, action, time, population, task or causal path. Reject merely topical, convenient or keyword-similar material. For norms, require source-specificity plus grade and edition. For code, map the causal call/dependency path, not unrelated modules. For language, check grammatical antecedent and surrounding intent, not imagined motives.
- **Trust test:** Separate `SOURCE_VERIFIED`, `SOURCE_PARTIAL`, `UNVERIFIED`, `USER_INTERPRETATION` and `HYPOTHESIS`. User reasoning is a valuable interpretive input and can identify an overlooked rule, but does not replace source authentication or an independent safety/technical/clinical/legal review. Contradictory authorities cannot be arbitrarily averaged.
- **Budget test:** Prefer a first expansion of 1–2 neighboring units, then definitions/exceptions/cross-references, then broader sources *only if still necessary*. Avoid unlimited browsing and prompt bloat. Reuse previous verified snippets/anchors and retain hashes/versions; re-open when scope, edition or dispute demands it.
- **Negative-result test:** A nearby clause can impose an exception rather than defeat the general rule; a distractor mentioning 'never' can be wrong without making other options correct. Two compatible choices can expose an under-specified question. Never claim every ambiguity resolved or any agent/QA was independently run without evidence.

## Standard evidence card
Record `anchor`, `context_steps[]` (direction, source_locator, quoted/paraphrased content, exact-scope link, implication, confidence), `options_or_hypotheses`, `conclusion` (scope, status, reason), `unresolved_conflicts`, `stop_reason`, source/version dates and `independent_QA` status. Keep the readable explanation short; provide relevant surrounding paragraph(s) when inviting user interpretation. This protocol itself is not source verification or a correctness proof.


## Structured-evidence semantic alignment (v0.4.4 development patch)

A file's row count and original A/B/C/key integrity can pass while its **source locator and explanatory fields have shifted**. Before accepting research cards, compare the meaning of fields, not just their presence. Run:

```bash
python skills/context-expansion-reasoning/scripts/semantic_field_alignment.py selftest
python skills/context-expansion-reasoning/scripts/semantic_field_alignment.py scan --archive INPUT.zip --bank CANONICAL_822.csv
```

A shifted source locator that reads like the **A option explanation**, an A explanation that begins with **B**, a B explanation that begins with **C**, and a short context field containing only an article reference is a strong export-rotation signal. For that documented exact pattern only, use `recover --archive INPUT.zip --out NEW.zip --bank CANONICAL_822.csv`, always creating a **new artifact**, never overwriting original records or grading keys. The script rejects unsound learner approval flags and wrong canonical Q/A/B/C/key against the user-supplied bank. Other ambiguous shifts stay blocked for manual QA. A successful data-alignment preflight is **not** source authentication, independent reviewer execution, or proof of answer correctness.

Real-world evidence: CKPT-047 had **35/47** research cards with this 5-field rotation across B/C/D lots, while the 47 original QABC/key snapshots were unchanged. CKPT-048 documents the repair and regression tests. Do not silently count this as a new answer adjudication.


## Terminology-authority and era gate (v0.4.5)

When source vocabulary, school convention, formula or exam wording can support multiple interpretations, **never resolve by "newest publication wins" or "older exam is always right" alone**. Preserve distinct layers: (a) current canonical exam key and original A/B/C; (b) *officially directly verified* answer key versus an official **question-only** file versus unofficial worked solutions; (c) the precise technical truth under the object, model, definition and boundary conditions; (d) user-proposed alternative, separate from source confirmation. An old author and a current author using different scopes do **not** prove a historical terminology shift. Require date-stamped, same-concept definitions across periods to claim an actual change in usage.

Anchor to the examined version, grade and domain before comparing sources. Prefer the documented exam's terminology and bibliography **to interpret its intended answer**, but do not suppress known mathematical counterexamples or pretend an unofficial answer key is official. Check applicability for the right subject and grade, then distinguish "synchronic/same frequency/phasor-compatible" from "fundamental and higher harmonic/integer-multiple frequencies" and "sum remains sinusoidal" from the definition actually asked. If more than one ABC is literally defensible, preserve the conflict until corroboration. A newer binding law supersedes older law when applicability is proven; a newer textbook does NOT automatically supersede an exam's terminology.

**ELE057 regression:** source `ELECTROTEHNICA-09.2024-2.xlsx` question is publicly listed on ANRE; stored key A and older solved collection suggests A, but an official ANRE letter-A grading key has not been independently verified. User interpreted B using same-frequency phasor addition (physically valid in that scope). Store both, label A as *provisional examination intended*, flag ambiguity and **no user insight as answer certification**. If an official key or stronger exact-scope source is found, update evidence status; never change canonical answer/app automatically.

Run `python skills/context-expansion-reasoning/scripts/terminology_authority_gate.py selftest` after terminology-rule changes. Inputs are auditor supplied; the deterministic preflight **cannot authenticate sources, verify actual historical meaning or approve answers**.

## Regression cases
- ANRE **NOR028**: general prohibition holds by default; adjacent exceptions do **not** silently reverse a generic question.
- ANRE **NOR090**: neighboring §5.2.12.2.11 qualifies direct mounting in specified environments; both the general permission and special conditions must be recorded, not forced into a universal claim.
- ANRE **NOR023**: local-heating clause supports A; B contradicts, C adds an unlisted niche; PE102 Grade II vs I7 Grade I grade scope is a separate issue.
- ANRE **NOR032**: a generic I7 25m conduit clause must **not** override a PE155 15m service-branch-column clause.
- Generic code: trace actual stack/call chain instead of declaring a coincident preceding log line the cause.
- Run `python skills/context-expansion-reasoning/scripts/context_expansion_gate.py selftest` on any change to this principle; these are **deterministic synthetic preflight tests**, not a real model/agent performance benchmark.
