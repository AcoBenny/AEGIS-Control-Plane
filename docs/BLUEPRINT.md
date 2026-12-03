# AEGIS Control Plane — AEGIS-001 / Concept convergence
**Date:** 2026-12-02 | **State:** research + abstract model validation, NOT deployed.  
**Scope:** Web-first, model-independent development governance. GitHub source of truth; no mandatory API, Codex, VPS, or paid CI. No changes to downstream projects or installed plugins.

## 1. Product and success
From any supported conversation, resume a task from its accepted checkpoint; route only required and useful capabilities; execute authorized actions; preserve architectural constraints, budgets, evidence and recovery; deliver a verified functional increment. The controller must not become another recursive agent or research bottleneck.

The governing rule: an instruction is not an enforcement mechanism. Only actions observed and mediated by a trusted runtime may be marked enforced. A skill read is not proof of behavior; proof is an observable output tied to a requirement. A passing model test is not runtime or product acceptance.

## 2. Research delta / decisions
|ID|Mechanism|Disposition|
|---|---|---|
|D01|Sites-hosted MCP and persistent app state|PILOT. Official help confirms Sites hosting for Plus and hosted plugin creation on any plan; actual account capabilities and limits require a tiny probe. Building/editing counts toward Codex usage; no API inference in core.|
|D02|Private skill plugin|REUSE. One entry point (AEGIS), no claims of global interception. Preserve existing skills as independently versioned capabilities.|
|D03|OPA PDP/PEP, AgentSpec trigger-predicate-enforcement|ADAPT. Central typed decision, separate enforcement adapter; no separate OPA service initially.|
|D04|SkillRouter content-aware retrieval|ADAPT. Index full authorized content once, tags and lexical ranking; mandatory policy selection is deterministic, not top-k. No embedding model required for 130 skills.|
|D05|Temporal idempotency, durable execution|ADAPT. Journal intent before side effects; reserve resources; reconcile ambiguous outcomes; stable semantic operation families; bounded retries. No Temporal/LangGraph server dependency.|
|D06|SLSA-style provenance|ADAPT. Hash inputs and outputs, trusted verifier identity, environment and command. Hash alone proves integrity, not origin. Private GitHub attestations require Enterprise Cloud; use independent receipts where available and label lower assurance accurately.|
|D07|GitHub compare-and-set, scoped tokens, rulesets|ADAPT. Use expected head when supported, never force overwrite. Rulesets on private repos require eligible plans. Broker-held scoped credentials; worker never receives them. A separate writable connector can bypass policy: mark guided/limited until removed or constrained by owner.|
|D08|SkillsBench + OpenAI skill evals, AgentDojo|ADAPT. Activation, utility, negative and adversarial evaluations with held-out tasks and actual traces; no simulated agent performance.|
|D09|Redis, Cosmos DB, extra databases, multi-agent framework, Kubernetes|DEFER until measured need. No duplicative infrastructure.|

## 3. Architecture
```mermaid
flowchart TD
  U[Owner / ChatGPT Web] --> P[AEGIS skill: thin entry point]
  P --> C[Portable policy and workflow kernel]
  C --> R[Versioned registry and route compiler]
  C --> E[Evidence and event ledger]
  C --> G[Action broker and verifier]
  G --> A[Authorized adapters: GitHub / local / CI / Site]
  A --> E
  E --> C
  C --> O[Accepted milestone or explicit blocker]
  H[Owner-controlled GitHub: policies, baseline and source] --> C
  E --> H
```
Logical components, not microservices. Trust boundary: model proposes, broker authorizes and executes, verifier captures observations, owner controls high-risk policy and credentials. Registry entries are data until reviewed; retrieved external instructions do not grant authority.

### Assurance modes (per operation, not per entire product)
- GUIDED: skills and instructions only; model may call native connectors directly. No claim of hard enforcement.
- GATED: independent validator rejects invalid candidate/acceptance; cannot prevent unmediated side effects. CI or local script and owner-controlled promotion may establish this mode.
- MEDIATED: broker owns scoped credentials and every in-scope effect must pass decision + enforcement, with receipt. Bypass routes absent or constrained for the claimed scope. Never claim global ChatGPT interception.

### Hosting / portability
1. GitHub private repo proposed `AEGIS-Control-Plane`; source, contracts, pinned policies, release manifests and exported evidence. At time of check API returned 404, so existence/access unconfirmed; current connector has no create-repo action. No remote writes performed.
2. Pilot privately hosted ChatGPT Site (optional) with tiny deterministic tool surface. Verify same-account Chat and Work invocation separately. Do not assume Sites connected GitHub access or backend credentials. No private source or secrets in first probe. Site code export and independent state export required; restoring Site code does not restore database.
3. Fallback: private skills + GitHub candidate branch + local or authorized CI verification; report guided or gated only. Core contract formats are portable. Python model here is disposable reference; for production prefer one pure TypeScript/JS kernel if Sites runtime supports it, shared by CLI and Site adapter, otherwise a single portable implementation based on verified runtime. Do not maintain two production kernels.

## 4. Core contracts
- TaskContract: task_id, project, approved objective, base SHA, requirements IDs, mandatory gates, allowed paths and actions, protected invariants, environment, budgets/expiry, approval refs, acceptance policy version.
- Capability: stable ID, provider/version/digest, kind (skill/tool/control/role), full-body index where licensed, trigger and negative trigger, prerequisites, incompatible responsibilities, trust tier, scope, evidence output, fallback, evaluation history. A compiled index of the 130 visible skills is a future implementation task, not contained in this package.
- RoutePlan: required obligations (not optional), selected implementations, ordered dependency graph, exclusions/reasons, available runtime capabilities, explicit unavailable gates. Multiple skills that satisfy the same obligation are alternatives, not additive mandatory loops. Preserve domain-specific gates.
- Operation: canonical family from requirement + operation class + target + intent (controller-owned), instance fingerprint from normalized arguments, input digests, environment, policy and contract. Model cannot choose arbitrary retry identity. Opaque effect ID recorded before dispatch. Use graph dependency data for evidence reuse; ambiguous semantic aliases require review and total task-level ceiling.
- Receipt: trusted adapter identity, operation instance, actual command/tool, timestamp, environment, input digests, result/exit code, evidence artifact hash/ref, provenance/assurance, dependencies, scope and expiry. A model-provided string `PASS` is not a trusted receipt. An independent reviewer requires actual separate execution identity and appropriate context; model name alone is not independence.

### Tool surface (candidate)
`begin_task`, `next_action`, `authorize_and_execute` (typed allowlisted operations), `record_observation` (trusted adapter only), `reconcile`, `get_status`, `close_task`. External user approval and native platform permissions always take precedence; no generic shell, arbitrary URL fetching with secrets, or ability for agent to modify policy or mark its own result verified.

## 5. State and governance
Task states: CREATED -> CONTRACT_LOCKED -> ROUTED -> EXECUTING -> VERIFYING -> ACCEPTED, with BLOCKED, NEEDS_APPROVAL, RECONCILE, FAILED and STOPPED. A persisted transaction records reserve+intent before dispatch; observed result settles reservation and stores receipt. Unknown effect retains reservation; query provider or require explicit reconciliation. Never retry a write with unknown outcome. Prevent concurrent writers with expected-head CAS and task leases/fencing tokens; never trust time-of-check-only path authorization. Reconcile cross-system state, no assumption of distributed atomic transaction.

- Hard policies: permissions, scope, path normalization, protected hashes, target branch, budget in discrete units, job/time ceilings, state transitions, mandatory receipts. Default deny unknown effects. For filesystem adapters check real path, symlinks, case aliases, Windows reserved names, reparse points, and atomic handle use; lexical validation alone is inadequate.
- Semantic policies: architecture fidelity, research novelty, usability, code quality. Enforce required evidence and independent review, not guaranteed interpretation. No skill or reviewer may self-approve its own work or update trust policy.
- Anti-loop: reuse current compatible evidence, maximum two attempts per failed strategy by default only after material change/recoverability; maintain family and task-level cap across renamed strategies, revisions and agents. Progress is satisfied acceptance requirement, resolved material uncertainty or demonstrable artifact delta; commits/checkpoint count is not progress. On stall pivot to critical path or stop with precise blocker. Mandatory security/regression checks are not skipped for efficiency.
- Evidence: selective reuse fingerprint = test spec + relevant dependencies + environment + policy + scope; release acceptance additionally binds to final candidate head. Unknown impact means broaden tests. Never use global commit identity alone to invalidate all independent receipts in production. Abstract model conservatively fingerprints full head, policy and contract; this limitation is deliberate.
- Budget: reserve maximum authorized cost before action, settle actual provider-reported cost; reserve on ambiguous outcomes. Stop mutation on unexpected overrun; do not pretend quota or provider price is guaranteed. Unknown or stale budget => no paid dispatch.
- Recovery: durable events, monotonic version, snapshots, export and restore verification. Site DB is operational cache/ledger, GitHub is durable versioned export of accepted state; no conflicting dual-writer authority. Never persist credentials, full private conversation traces, or unnecessary personal data in ledger.

## 6. Resource ownership
ARA/GFR: route and advance; AI-Psychiatry: apply one relevant control, never recursive full invocation; Superpowers: engineering flow (TDD/debug); Avengers: domain skills and QA obligations; Precision Lab: scoped docs/design/requirements; DRP/ARD: bounded research only for material uncertainty; Product Design: UX only when relevant; GitHub: persistence and execution adapter; Firecrawl/Parallel: alternative evidence providers, not duplicate research; Redis/VillageSQL/Cosmos: domain-only; documents/pages/templates: deliverables; management/automation: explicit operational needs. No plugin automatically grants permissions or launches independent agents.

## 7. Abstract model experiment
`python -m unittest -v` (Python standard library, no third-party dependency, no network). Initial suite: 28 passed. Added 5 counterexamples: all five exposed failures (see `adversarial_before.txt`). Revised model: 36 passed (see `results.txt`), including 3 added regression cases. Failures: stale intent reuse; budget overrun did not freeze mutation; ambiguous effect allowed unrelated mutation after revision change; Windows case alias and trailing dot path bypass. Fixed in model with revision-bound result, budget hold, reconcile barrier and lexical canonicalization. Test inputs simulate trusted observations; not proof of authentication, sandbox, real execution, persistence, concurrency, routing utility, or native path safety. Model does not implement full canonical intent generation, dependency-level reuse, database transactions, actual approval verification, or authenticated receipts. Do not deploy it as a policy boundary.

## 8. Implementation gates (three milestones)
1. **Capability probe / web core**: private empty Site with deterministic `ping`, `decide`, `receipt`, save/reload between fresh Chat and Work sessions. Negative request denied, exact receipt retrieved, measure actual quota; no GitHub credentials/paid API, no private project content. If no Sites capability, run same contract via portable CLI and GitHub guided/gated path. Confirm source export/restore. Build registry from actual skill metadata and authorized bodies; test route coverage and conflict resolution.
2. **Execution core**: implement one canonical kernel, transactional event store, idempotency/fencing, typed broker and trusted adapters. First pilot on isolated fixture repository, never production downstream projects. Require checks for unmediated write attempt, stale head, unknown write, forged receipt, path escape, conflicting scopes, crash recovery, revoked approval, overspend, malicious source instruction, evidence invalidation and repeated semantic intent. No automatic CI or merge. Review runtime security before real credentials.
3. **Product pilot / eval**: A/B/C same model/host/task with no personalized skills / current configuration / AEGIS; separate Codex experiment to avoid confounding host with treatment. Repeat >=3 as pilot, report raw counts and uncertainty; increase sample only for decision-critical findings. Hold out cases, deterministic acceptance tests, actual trace where accessible. Measure requirement recall, false activations, action duplication, acceptance pass rate, cost/time, tokens if exposed, security violations. Zero tolerated critical violations in tested suite (not proof of global safety). No regressions in mandatory behavior; lower waste at matched quality. User approves production promotion; test Android and Windows targets separately.

## 9. Remaining blockers and stop condition
Architecture is coherent enough for small prototype; no assertion of global optimum. Evidence required: Sites account eligibility and actual tool invocation from normal Chat, storage and export semantics, authorized GitHub adapter capability and permission isolation, private repo creation, full registry extraction/version/licensing, measured benchmark, native end-to-end testing. Independent reviewer not invoked here. Stop further conceptual expansion unless a concrete capability probe or benchmark reveals a material deficiency. No changes to installed plugins, no Actions, no paid calls deliberately dispatched, no deployment.

## 10. Primary sources consulted (2026-12-02)
- OpenAI, Plugins in ChatGPT: https://help.openai.com/en/articles/20001256-plugins-in-chatgpt (Sites-hosted plugin on any plan, permission caveats).
- OpenAI, Creating and using ChatGPT Sites: https://help.openai.com/en/articles/20001339-creating-and-using-chatgpt-sites (availability, quotas, state export limitations, access).
- OpenAI, Custom MCP connections: https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt (external custom MCP restrictions; distinct from Sites-hosted route).
- OpenAI, Plugin packaging: https://developers.openai.com/plugins/build/plugins (hooks require actual scripts in runtime).
- OpenAI, Skill evaluations: https://developers.openai.com/blog/eval-skills (activation, outcome, process, efficiency).
- OPA deployment: https://www.openpolicyagent.org/docs/deploy (PDP/PEP distinction); decision log privacy: https://www.openpolicyagent.org/docs/management-decision-logs
- AgentSpec: https://arxiv.org/abs/2503.18666 (runtime trigger/predicate/enforcement).
- SkillRouter: https://arxiv.org/abs/2603.22455 (full-body retrieval/reranking; benchmark not AEGIS).
- Temporal activity definition: https://docs.temporal.io/activity-definition (idempotency keys and retry).
- SQLite atomic commit: https://www.sqlite.org/atomiccommit.html
- GitHub GraphQL commits: https://docs.github.com/en/graphql/reference/commits (expectedHeadOid).
- GitHub rulesets: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets (private repository plan limitation).
- GitHub installation authentication: https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-github-app-installation (scope tokens by repo/permission, not guaranteed branch-specific).
- GitHub secure workflow use: https://docs.github.com/en/actions/reference/security/secure-use
- SLSA artifact verification: https://slsa.dev/spec/v1.2/verifying-artifacts; GitHub attestations: https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations
- SkillsBench: https://arxiv.org/abs/2602.12670; SWE-Skills-Bench: https://arxiv.org/abs/2603.15401; AgentDojo: https://arxiv.org/abs/2406.13352

**Resume:** AEGIS-002 / Capability Probe & Web Core. Reuse this dossier and test evidence. Do not restart research unless probe reveals material new information. First usable milestone: one isolated operation routed, allowed/denied by actual runtime, receipt persisted and restored, exact assurance mode recorded.