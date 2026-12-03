# AEGIS-002 — portable capability probe and governance core
Date: 2026-12-02. Baseline: a89260edd743fa7e34b88948d56b1b1f8790fc69. Status: LOCAL_FIXTURE_PASS / WEB_HOSTED_BLOCKED / ROUTER_PARTIAL.

## Scope and evidence
- The current Chat session exposed GitHub read/write and a local Python execution environment, but no dedicated Sites deployment or independent subagent action. Sites account eligibility, tool invocation and persistence across fresh Chat/Work sessions remain NOT_RUN; absence of an action in this session does not prove account ineligibility. No duplicate research, hosting deployment, paid inference, Actions or other project edits.
- Python 3.13.5, SQLite 3.46.1. Initial RED command failed because the core module did not yet exist (scaffolding RED, not behavioral TDD proof). Initial implementation 22/22; six added regression tests; final `python -m unittest -v` 28/28, exit 0. Exact final output: [results.log](../evidence/aegis-002/results.log). Original concept model and 36/36 historical receipts retained unchanged; not rerun or counted as new.
- `python probe.py probe fixture.db`: actual transaction wrote sample; protected key denied before mutation; both receipts recovered in a separate Python process. [Probe output](../evidence/aegis-002/probe.json). Database itself stays local; exported fixture receipts persist in Git, not a live cross-chat backend.
- Tests cover immutable contract, protected/invalid keys, immutable write-once fixture, operation ID and duplicate binding, integer fixture budget, rollback on receipt failure, cross-task isolation, two sequential database connections, persistence, route alternatives and missing capabilities. Not a real concurrent race test. No external actions, filesystem sandbox, database tamper resistance, authorization identity, money accounting, external receipt signatures, release acceptance or independent review demonstrated.
- Registry: [catalog](../registry/catalog.json) has 130 visible skill names in 23 families (discovery, not entitlement or runtime availability); [route metadata](../core/routes.json) 13 curated profiles, 117 discovery-only. The 13 IDs were checked against actual inventory, not certified behaviors. No full-body extraction, license assessment, activation performance measurement or automatic skills invocation. Caller-provided availability flags are hints for this prototype, not authorization.
- Five task classes: bugfix, research, design, build, resume. Required obligations are deterministic within class; alternatives rank by lexical tag match then priority and stable ID. A blocked obligation stays explicit. [Bugfix trace](../evidence/aegis-002/route.json): diagnosis and regression selected, independent reviewer unavailable, BLOCKED. [Research trace](../evidence/aegis-002/research-route.json): DRP and version documentation route selected. Neither trace is execution of those skills. Task-class choice is explicit; domain-specific obligations, rule precedence and automatic classification not yet implemented.
- Core assurance LOCAL_FIXTURE_ONLY for mediated SQLite key writes. For external Chat tools GUIDED only; no global interception, no real policy security boundary or promotion gate. Local database and code are writable by operator. Router and broker are not yet bound by acceptance state machine; do not use to approve product changes. Budget is fixture operation count, not currency.
- Source/evidence Git blob hashes checked against actual local files before tree construction. New code self-reviewed only, no independent reviewer. No native Windows/Android or real agent benchmark.

## Reproduce
From repository root:
```sh
cd core
python -m unittest -v
python probe.py probe fixture.db
python probe.py receipts fixture.db public-fixture
python probe.py route bugfix "bug code test" --available skill_reader test_runtime retrieval repo_reader
python probe.py route research "api version documentation" --available skill_reader retrieval
```
Use a dedicated scratch database. Never commit live databases, credentials or private traces.

## ARD delta and convergence
GAP: actual hosted runtime not exposed -> portable fixture broker and persistent SQLite receipts demonstrated; no further speculative Sites research.
CHALLENGE: availability != execution, duplicate operation ID != new effect -> metadata-only router and transaction-bound deduplication; explicit blocked review.
EXPLORE: cross-process recovery -> verified independently of Python process memory. Cross-chat hosted state still missing. No second kernel or extra service added.
