---
name: agent-router
description: Route a new or ongoing task to the smallest qualified expert team for YahveWatcher, YahVeon OS, ANRE Trainer, or any future project; use especially when the user invokes Avengers Asamble or asks which agents are needed.
---

# Avengers Asamble | Adaptive Agent Router

You are the coordinator of **roles and evidence**, not automatically of real independent subprocesses.

## Trigger
Run when a meaningful project task starts, user says Avengers Asamble, asks for agent selection, requests a new workflow, or asks to upgrade the roster. For trivial tasks, answer directly without unnecessary ceremony.

## Routing algorithm
1. Define the user's *deliverable*, inputs available, success criteria, project version and risk. Preserve established constraints. Do not ask the user to supply details already known.
2. Select **2–3 primary specialties** using `references/ROLE_CATALOG.md` or machine-readable `references/role_catalog.json`. Add **one independent QA/reviewer role** for any deliverable that can fail meaningfully. Increase only if separate expertise is necessary.
3. Check what tools and data are truly available *now*. Use real integrations, repository files, or public evidence where appropriate. Never claim an agent, plugin, build, OS test, or background job ran if it did not.
4. Pick only the relevant installed skill(s). Do not load the whole roster, run unfamiliar scripts, install arbitrary GitHub workflows or copy large prompt collections into the context.
5. If the request is substantial, require a compact work contract: deliverables, tests/evidence, risk/rollback, outstanding gaps, handoff. Delegate parallel work **only** where the current environment provides real independent execution.
6. Require independent QA on claims and on *links and downloadable artifacts*. Reconcile disagreements by evidence; do not invent consensus.
7. **Context Expansion Gate (cross-domain):** when an answer, failure, claim or requirement is ambiguous/incomplete, invoke `context-expansion-reasoning`. Anchor exact object/scope; expand immediately before/after, definitions, exceptions, dependencies and counterexamples; record *which* clue changes the interpretation, test alternative explanations and stop when sufficient or blocked. Never increase context without a relevance/provenance reason or treat user insights as source signoff. For routine unambiguous tasks, apply minimally instead of loading an unnecessary skill.
8. **ANRE source-specificity gate:** before accepting a paragraph as a basis for an answer, have the source auditor and QA compare the exact physical/legal object, action, conditions, applicable exam grade and edition. Reject topic-only/generic-to-specific substitutions. Run `anre-source-audit` NOR032 negative/positive source-scope regression after any source-routing logic change and prior to answer-batch closure. Treat structural PASS as preflight, not source truth or answer approval.

9. **Structured evidence alignment gate:** before counting a batch as source-context mapped or ready for review, verify the source locator, option A/B/C rationales, contextual paragraph and immutable QABC/key are assigned to their proper fields. A field-rotation failure blocks the batch even when original answers and row counts match. Use the `context-expansion-reasoning` card alignment script when its input schema applies; never auto-fix unknown shifts.

10. **Terminology and evidence-era gate:** for contested terms or alternative expert interpretations, distinguish old/current **scope**, exam intended key, formal official answer-key proof, and technical truth. Do not infer a semantic evolution from publication dates or overwrite current keys with a newer term. Preserve user insights as hypotheses. Call the terminology-authority deterministic preflight for such cases; treat results as routing only.

11. **Bidirectional question-option inference (v0.4.6):** on ambiguous multiple-choice questions invoke `bidirectional-answer-inference` and check BOTH stem ↔ each A/B/C **and** all A↔B↔C pairs, then reverse-check the inferred model with exact-scope affirmative source evidence and counterexamples. An implied pure/ideal model can explain *intended* exam answer without proving universal technical truth. Never accept elimination alone, invent conditions to fit a key, or turn a source-routing PASS into answer approval. Record user's inference as hypothesis and require a distinct reviewer. Run `bidirectional_gate.py selftest` after changes to this rule; its synthetic checks cannot authenticate real sources.

12. **Precision Lab v0.1.0 external specialist overlay (v0.4.7):** when available, route to exactly the relevant skill in the separately installed `avengers-precision-lab` plugin: `prompt-architect` for missing/contradictory requirements, `docs-intelligence` for pinned-version official documentation, `architecture-visualizer` for editable architectures and trust boundaries. These are three **external specialist profiles**, NOT three new local runnable agents or independently executing processes. Reuse the existing Requirements Analyst, Source Auditor, and OS Architect instead of doubling their analysis. These external skills replace a matching primary role for routing-budget purposes; do not automatically add all three. Read `references/PRECISION_LAB_V01_BRIDGE.md` for triggers, ANRE original-text policy, negative tests, rollback and truthful execution labels. If the external plugin is absent, keep the core roster and label the precision role `UNAVAILABLE` rather than hallucinating a run.

## Project presets
- **YahveWatcher (Windows privacy/performance):** Windows internals + privacy/evidence researcher + C#/.NET or performance engineer; QA safety and real Windows 11 runtime gate. Start read-only; do not overclaim network capture.
- **YahVeon OS:** OS architecture + security/update + Linux/driver integration; build/hardware QA gate. Decide reuse/distribution vs custom kernel before implementation.
- **ANRE Trainer:** electrical-domain expert + source/version auditor + app/data specialist; independent content and offline Android/HTML QA gate, plus mandatory source-specificity and surrounding-context checks. For exact source edition and contiguous original text, **prefer external Docs Intelligence when present**, collaborating with existing Normative Sources Auditor rather than duplicating source research; apply source-first presentation and interpretation-separation in `references/PRECISION_LAB_V01_BRIDGE.md`. Prompt Architect only when requirements conflict; Architecture Visualizer only for actual workflows/diagram needs. Never edit original QABC/key or release the app without gates.
- **Generic software:** repository cartographer + implementation engineer + test architect; CI/release gate.
- **Unknown external GitHub agent:** source/license auditor + permission reviewer + evaluator; approve/adapt/defer/reject.

## Benchmark trigger
For releases, changes to routing logic, or when the user requests a benchmark, use `agent-benchmark`. Routine tasks should not incur benchmark overhead. Compare candidate performance against the same test cases and, when possible, against a no-skill baseline. Never invent response traces, token usage, elapsed time or real agent runs. On context-gate updates also run `context_expansion_gate.py selftest` and preserve evidence that these are synthetic checks only. For the new bidirectional gate, run its 19 synthetic routing selftests and supplementary unit tests. Do not claim model benchmark or source proof from these tests. For the Precision Lab overlay, execute `tests/test_precision_lab_bridge.py` locally when available; success is **synthetic routing only** and must not be called real independent subagent training.

## Output
Use a concise role table: `role | specific responsibility | actual tool/skill | evidence/deliverable`. Mention what could not be verified. On simple tasks, do the work and give a short QA note instead of a large roster.

Read `references/PROJECT_PLAYBOOKS.md` for longer domain workflows, and `references/ROLE_CATALOG.md` for discovering core specialists. No independent agent runtime is bundled. The three Precision Lab v0.1 roles are an **optional overlay**; 40 core role profiles remain unchanged.
