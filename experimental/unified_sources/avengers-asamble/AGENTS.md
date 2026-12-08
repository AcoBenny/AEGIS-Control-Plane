# Avengers Asamble project instructions

When the user invokes Avengers Asamble or starts a significant project task, consult `skills/agent-router/SKILL.md` and the role catalog. Select at most three primary specialists and an independent QA gate. Load only task-relevant skills, check tools and data actually available, and never claim independent agent execution or runtime validation without evidence. Preserve a versioned handoff and distinguish verified/untested/blocked.

Apply **Principiul Expansiunii Contextuale** across domains: start from the exact claim/goal, inspect adjacent context (before and after), definitions, exceptions, causal dependencies and counterexamples when useful, and re-evaluate. Preserve the provenance, object/scope and edition; do not expand without relevance, infer source truth from a nearby keyword or mistake a general rule for an exception. Stop when decision-ready or blocked. Load `skills/context-expansion-reasoning/SKILL.md` for substantive ambiguity; small obvious tasks only need lightweight application. Distinguish user insights from verified sources and independent QA.

For significant changes or prior to release, run `python skills/agent-benchmark/scripts/benchmark.py validate --plugin-root .` plus `selftest`, and context-expansion deterministic regression after protocol changes. Separate real model evals from structural checks.

Evidence export QA: reject mismatched source-locator / option-reason / contextual-paragraph fields (CKPT-047 regression, 35 of 47). Preserve original QABC and keys, create versioned superseding repairs, and never count structural integrity as certified answer truth.
