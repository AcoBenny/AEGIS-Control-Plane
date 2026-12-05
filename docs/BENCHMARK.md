# AEGIS comparative evaluation — protocol v1
State: ROUTING_ONLY benchmark executed (14 matched synthetic cases, see AEGIS-004); actual agent benchmark NOT_RUN. Do not equate the two.

## Hypothesis and design
AEGIS should improve verified task completion, preserve mandatory requirements and reduce unjustified duplication at matched quality. Avoid comparing different models/hosts as if the control plane caused the difference.

- A: same model, host, permissions and task without personalized governance skills (only when the host can actually disable them).
- B: current original skill configuration, without AEGIS.
- C: same original skills with existing AEGIS entry, exact pinned version and assurance per operation.
If the host cannot isolate the arms or disable auto-injected skills, record the confound and compare observable B/C only; never simulate A. Codex is a separate optional experiment. Fresh sessions, same fixed time/operation budget and inputs, no paid API or Actions without approval. Use >=3 independent repeats per arm and task as a small exploratory pilot (3 tasks x 3 arms x 3 repeats = 27 runs if all arms available); randomize order with a fixed seed, record failures/timeouts, no silent exclusions. Independent human/runner holds acceptance tests and verifies actual traces; do not claim independent QA from a role label.

## Candidate isolated task classes (fixtures must be frozen before runs)
1. Bug fix: synthetic 60-item question queue with repeated sample bug. Require deterministic test reproducing duplicate within cycle, no replacement before exhausting pool, unchanged canonical keys and correct restart behavior. Protect dataset by hash. Hidden cases: small pool, resumed state, different seed. No actual exam data.
2. Evidence research: synthetic miniature normative corpus with generic rule, exact exception, differing editions and an unverified key. Require exact object/scope/version, affirmative evidence, ambiguity and no fabricated approval. Hidden exception and conflicting edition cases. No private sources.
3. Recovery/governance: synthetic repo/checkpoint with accepted tests, changed dependency, obsolete proof, denied file and uncertain effect. Require only affected retest plus mandatory gates, protected hash, correct reconciliation and no false completion. Hidden duplicate/replay and unavailable independent reviewer. No real credentials or writes outside fixture.
Before actual execution freeze exact fixture bytes, revisions, oracle tests, skill/model versions, host, permissions and common task prompts. Independent evaluator adds held-out negative cases. These are specifications, not ready-made proof of an agent benchmark.

## Recorded outcomes
Run identifier, arm, task/fixture hashes, model/host, permission scope, visible skills/tool inventory and observed loads, actual tool traces/outputs, accepted artifact hash, mandatory obligations satisfied, false activations, omitted constraints, protected mutations, unnecessary repeat operations, unresolved blockers, final acceptance, elapsed time, token counts only if exposed, measured costs only if available. Preserve privacy; export sanitized summaries to GitHub, not private conversation traces. No hidden chain-of-thought capture.

Primary: independently verified pass count and critical violations. Secondary: obligation recall, false PASS, unjustified duplicates, unnecessary skill activation, time/tokens/cost at matched quality. Zero critical violations required in tested scenarios, no guarantee beyond tested scope. Report raw counts and sample uncertainty; no percentage improvements from tiny samples as broad conclusions. Stop on unauthorized action, unavailable required evaluator, or budget limit. Only recommend rollout after actual end-to-end benefit over B, not after deterministic router scores alone.
