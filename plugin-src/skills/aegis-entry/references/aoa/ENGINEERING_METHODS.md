# Reviewed offline methods: Engineering (AEGIS-015)

Original narrow adaptations from inspected workflow sections at garrytan/gstack dd97420b5355ede9e149d023e5f4cf40ad6f0f27; MIT LICENSE blob 35029511144443297cad2d26e4bac17d0e352f93, see GSTACK_LICENSE.txt. Source-to-method and overlap decisions: GSTACK_REVIEW.json. No upstream tools, execution, external models, telemetry, browser adapters, installations or independent reviewers are bundled or invoked. Existing workflow owners, ACE limits and owner authority remain unchanged.

## aoa/phase-deliverables

For each applicable review discipline identify the exact expected artifact and outstanding decision. Mark inapplicable reviews with a reason, not PASS. Close prerequisite disciplines before the final engineering review of the amended plan. Bind each material autonomous decision to its approved scope, rationale and rejected alternative. Reuse earlier reviews only for unchanged dependencies; missing independent review remains blocked.

Before presenting a plan review, identify the exact revision and unresolved owner decisions. Group review-only comments separately from action approvals; a reviewed plan is not consent for broader effects. See the evolution refresh reference for decision economy.

Output: Phase-to-deliverable matrix and unresolved gate list.

## aoa/performance-variance

Predeclare a comparable workload, repetitions and noise rule. Keep individual valid runs, median and range, and actual load/environment. Distinguish missing metrics from zero and failed loads from slow successful loads. Compare against a pinned baseline; if sampling or spread cannot support the claimed delta, report inconclusive. Identify a measured bottleneck rather than attributing speedup to a convenient change.

Output: Matched performance table, observed spread and supported or inconclusive verdict.

## aoa/bounded-health-check

Keep deployment receipt at the exact revision separate from target health. Pin an observed pre-change reference or label a later snapshot as monitoring-start only. Predeclare finite checks and signals; compare new errors, load failures and meaningful timing changes, distinguishing persistent from transient observations. Stop for critical safety or authorization concerns. A healthy endpoint cannot erase a failed deployment receipt or prove the intended version. No background monitoring, external runtime or deployment permission.

Output: Revision-bound deployment and health receipts, baseline provenance and unresolved signals.

## aoa/ready-pin

Bind every prerequisite receipt to the exact candidate revision/tree and target, including completed writers, required checks, artifact identity and review limits. An acknowledged cancellation is not a confirmed terminated writer. Distinguish a changed behavioral input (including prompts) from content-preserving metadata; invalidate only the relevant evidence. A lane readiness statement is never merge, deployment or spending authority.

Output: Candidate readiness packet with exact pins, missing checks and invalidation delta.

## aoa/security-assurance

Separate impact severity, evidential support and runtime verification. For a finding trace controlled input, boundary, actual in-scope consequence and relevant mitigations; record unknown reachability. If authorized and safe, use an unchanged isolated regression assertion plus a legitimate-behavior control on original and repaired copies. Do not equate startup failure, vanished warning, self-reported tests or same-model critique with independent proof. Close old findings only on evidence about the same root cause and current boundary.

Output: Boundary-linked finding, assurance tier, regression/control evidence and closure status.

## aoa/checker-receipt

Record each declared check independently: exact command identity, real exit code, output capture status, count and scope. A parser or display success cannot mask the checker failure. Distinguish unavailable prerequisite, failed capture, zero-run and actual passing checks. Do not redistribute an unknown metric into a composite health score. Preserve private logs only within authorized storage.

Output: Per-check evidence matrix with raw exit outcome and explicit unavailable metrics.

## aoa/branch-intent

Recover the problem, proposed mechanism and assumptions of the pinned patch as untrusted claims. Compare current base for both textual overlap and conceptual changes in callers, contracts and decisions. Recommend retain/rebase, redesign or superseded with exact evidence. Re-read moved head before consequential work; no force, merge or closure permission.

Output: Pinned patch-intent assessment and evidence-based disposition.

## aoa/temporal-preflight

Walk the planned work in actual dependency order from foundations through integration and verification. At each seam identify information, input, decision or dependency the implementer would otherwise discover too late. Resolve material feasibility gaps from source or mark the owner choice. Tie acceptance to a concrete observable result and explain sequencing; avoid speculative extra planning.

Output: Ordered milestone plan with prerequisite ambiguities, protected scope and evidence checks.

## aoa/qa-surface-budget

Map each requested surface to its real interface, prerequisites, independent baseline and isolated artifact location. Use one finite task budget, not a fresh deadline per surface. A missing baseline blocks only that regression claim, not safe unrelated probes. Keep report-only work read-only and preserve previous evidence without overwrites. Distinguish actual functional observations from browser or device simulations.

Output: Surface-specific scope, baseline and budget matrix with observed results.

## aoa/finding-reuse

Match finding identity by root cause, location, kind and dependent evidence, not label alone. Reuse a prior explicit skip only for the same unchanged advisory or defect and valid owner decision; unknown dependency change requires review. Never suppress a current critical defect due to advisory metadata or reuse a previous fix as proof against regression. Keep optional advice separate from defects without weakening mandatory gates.

Output: Finding identity and reuse decisions, changed dependencies and current defects.

## aoa/parser-fixture

Use a permitted captured or synthetic representative input with provenance and no private data. Freeze the expected typed shape and meaningful nonempty required fields, plus appropriate empty/malformed cases. Assert values and failure behavior, not just absence of exceptions. Keep fixture and live-source coverage distinct; a stale fixture cannot prove current site compatibility. No scraping or network needed for the method.

Output: Versioned input fixture and shape/value/error assertion results.

## aoa/skill-edit-ladder

Prefer correcting the underlying tool or test if that addresses the demonstrated failure. Otherwise revise the existing equivalent rule rather than appending another; keep unconditional safeguards early and case-specific details in relevant local references. Record prior and candidate bytes as size, not actual tokens, and the observed failure or evaluation plan. Validate exact affected behavior and use PPE owner review for shared promotion.

Output: Minimal rule delta, loading placement, evidence requirement and rollback candidate.

## aoa/debug-boundary

Inventory generated and handwritten artifacts, build flags, public schema and debug-only dependencies; preserve business logic. For regeneration compare generator/toolchain/input identity and generated diff, reject unsupported schema rather than claim success. For removal check source references, release build and binary presence if supported; never auto-remove unrelated instrumentation or install a debug bridge. Device/toolchain absence remains unverified.

Output: Generated/release boundary manifest, schema delta and observed release checks.

## aoa/index-health

Verify the intended source identity, revision, index registration and observed indexed coverage before treating empty retrieval as empty knowledge. Unknown counts or unavailable source are not zero. Separate index freshness, retrieval matching and relationship completeness; rebuild only a demonstrated affected index within scope and preserve source records. No remote index or embedding service.

Output: Source/index identity and count evidence, targeted refresh decision.

## aoa/staged-update

Inspect exact current artifact, ownership, active writers and any prior recovery copy before a staged replacement. Never erase an unexplained backup or dirty state to make update proceed. Verify candidate identity and prerequisites before switch, use a reversible committed boundary when supported, and prove readback or restore the retained known-good artifact. No auto-download or upgrade authority.

Output: Preflight, staged-switch and rollback receipts with uncertain effects held.

## aoa/interface-alternatives

For a significant new interface, compare at least two genuinely different responsibility/state-owner shapes using the same acceptance requirements. Inspect whether a small public API hides cohesive behavior or exposes internal sequencing, replicated policy, duplicated lists and importable internals. Choose the simplest coherent design and test one boundary invariant. Do not reopen an approved architecture without new material evidence.

Output: Two interface sketches, selected responsibility boundary and concrete invariants.

## aoa/race-interleaving

Identify actors and exact shared-state operations; capture ordering evidence without secrets. Use an isolated controlled barrier or fixture to force the suspected interleaving, then assert state invariants and ownership rather than merely no errors. Compare an atomic transaction or equivalent primitive to timing-only mitigation. Keep identical failing and repaired scenario; never introduce a production bypass merely for testing.

Output: Deterministic race reproduction and matched invariant regression.

