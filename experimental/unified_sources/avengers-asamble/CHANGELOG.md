# CHANGELOG

## v0.4.6 (2026-11-16)
- Added `bidirectional-answer-inference` as a cross-domain skill: (1) question ↔ each ABC answer, (2) all ABC ↔ ABC pairs, and (3) reverse proof of the likely intended model against source conditions and counterexamples.
- Embedded the skill trigger in agent routing and independent QA guidance; preserved original v0.4.5 source-era safeguards and source specificity.
- Added executable structural preflight with 19 deterministic synthetic scenarios and 5 Python unit tests, including ELE128/222 and adversarial zero-true/two-true, unproven model, fake reviewer and forced-answer cases. Tests are NOT semantic truth verification or actual reviewer-agent benchmarks.
- No ANRE barem/question/HTML/APK, repository stable branch or release touched.

## v0.4.5 (2026-11-16)
- Introduced the Terminology/Source Authority/Era Gate across Avengers Asamble: separate exam intended answer, directly verified official answer key, source applicability, technical semantic truth, alternate interpretations and unproven chronology narratives.
- ELE057 regression: preserved historical stored A and user B argument without promoting unofficial key to official signoff or claiming proven changes in terminology.
- Added 14 deterministic routing-only synthetic preflights, plus agent routing and QA checks. No canonical question, barem, HTML, APK or release gate changed.

## v0.4.4 (2026-11-16)
- Applied context expansion to real CKPT-047 ANRE evidence and detected a five-column documentation shift affecting 35/47 cards; canonical original questions, answers and keys matched 47/47.
- Introduced versioned non-destructive repair, source-locator and A/B/C explanation alignment preflight, wrong-key negative test, and learner-approval gate. 14 local synthetic cases and 47 real records tested.
- Added regression instructions to coordinator and QA, without changing previous rules. No model/independent agent benchmark claimed, no learner release.

## v0.4.3 (2026-11-16)
- Introduced **Principiul Expansiunii Contextuale** as a cross-domain, bounded, provenance-aware workflow: anchor -> expand before/after/definitions/exceptions/dependencies/counterevidence -> reconcile and stop.
- Added `context-expansion-reasoning` specialist skill with deterministic synthetic preflight regression script covering ANRE general rule/exceptions, ambiguity, cross-source scope, debugging, language, code and other domains, with explicit negative cases.
- Updated agent routing, source research, QA gate, context budget, ANRE source audit and project playbooks. Combined option elimination with affirmative-source proof; user interpretation is a valued hypothesis, not a substitute for independent review.
- No prior ANRE question, answer key, plugin model weights or historical evidence changed. Synthetic checks must not be presented as real agent capability or product QA.

## v0.4.2 (2026-11-11)
- Fixed ANRE wrong-scope source selection (NOR032): general I7 conduit pulling box **cannot** override specific PE155 service branch-column junction-box clause.
- Added mandatory source-object/action/grade/edition/conditions comparison to source audit, question QA, agent routing and evidence QA skills.
- Added conservative preflight script and 6 reproducible tests: NOR032 wrong I7 rejection, PE155 matching source research-only pass, NOR027 PE102 wrong-grade, NOR027 uncertain terminology, NOR029 maximum wording and edition unverified.
- No question, answer key, plugin model weights or prior audit conclusions silently rewritten. A source-scope preflight pass is never final content validation.

## v0.4.0 (2026-11-07)
- Corrected `grade` CI exit code: nonzero on any rejected case, not only hard fail.
- Corrected `selftest`: all negatives must fail, not just one.
- Added required capability coverage groups instead of any-one-role matching.
- Require `qa_review` explicit NOT_RUN and reject unsupported completed QA declarations.
- Reject provenance mismatch and detect common false execution claims in raw output (heuristic, not exhaustive).
- Added six adversarial selftest cases and ten unittest checks.
- All offline pass results are classified ROUTING_ONLY/NOT_CERTIFIED.
