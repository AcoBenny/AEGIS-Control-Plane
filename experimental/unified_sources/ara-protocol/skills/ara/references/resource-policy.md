# Resource policy: selective retrieval and bounded execution
Read only the relevant section. This is supporting guidance, not another mandatory startup checklist.

## Evidence reuse and invalidation
- Checkpoint/conversation is an index, not authority. Match principal/project/task, exact source/version, scope, result, environment, dependencies/policy and acceptance. Separate when a claim was valid from when it was known; unknown time stays unknown. Historical results are not current acceptance. Missing evidence is UNKNOWN/NOT_RUN, never PASS.
- Check volatile state once when needed (head/status/permission/budget). Immutable source is not proof of current applicability. Track direct dependencies and the bounded claim/search scope: insertion of contrary evidence, coverage gaps, changed requirements or time boundaries can invalidate conclusions without editing their sources. Invalidate affected transitive dependents; if impact unknown expand within authorized scope. Do not reopen unrelated work. Freshness, revocation, corrections, mandatory legal/security checks and independent review override savings.
- Retrieve metadata, changed files, ranges or IDs first; filter to relevant status, path, digest, errors/excerpts. Fetch full source for required completeness, audit, ambiguity or tool limitations. Use conditional reads where supported. Mandatory original evidence cannot be replaced by summaries; keep raw artifacts at source.
- Do not reload unchanged inventories, references, skills or queries absent new evidence or mandatory checks. Record inaccessible sources and a bounded alternative; never guess.

## Adaptive routing and scope
- Approved project index and prior successful routes first, as candidates only. Recheck scope, availability, cost, risk and requirements. A failed strategy record (task class, relevant preconditions/version, failure and receipt) avoids replay of unchanged attempts; materially changed conditions can justify retry. Choose specialists for expertise, independent validation or genuinely parallel work. Escalate for insufficiency, contradiction, QA or risk, with scoped context. No fake dispatch, duplicate agents or public upload of private inputs. Discover new capabilities when needed; no unrelated account scans.
- Respect user scope/lot caps. Choose a coherent deliverable; deep research pursues distinct searches until evidence suffices, returns diminish, approved limits or hard blocker. No arbitrary cap sacrificing correctness; separate optional leads from mandatory gaps. Initialize a reusable index once for new projects or broad audits.
- Before writes confirm exact target and current version; keep one owner of each effect. For unknown result of a write/build/dispatch, reconcile actual receipt/state before any retry. Retry budget default two total attempts per strategy and shared across layers, only justified transient or changed precondition. Respect stricter user caps. If exhausted, change mechanism with evidence or report blocker; never bypass safety. Preserve previous failures separately.

## Budget and context
- Prior approved budget is a ceiling, not new allowance. Verify current remaining scope and permissions before paid/CI/model calls; no automatic top-ups or installs. Free/local/already-included only where appropriate. Router availability is not proof of price or working credentials; use secret references, never read or expose secrets. No untrusted code execution or private transfers without authorization.
- Report actual context/token metrics only if exposed; otherwise use volume/repetition/resource counts as proxies. No exact remaining context, savings or cross-chat state claims without proof. Compact redundancy, preserve scope, requirements, evidence, negatives and anchors. Stop at a verified coherent checkpoint if capacity requires; continue independent authorized work. No unsupported background claim.

## Compact checkpoint contract
Use existing project checkpoint/ledger, not a second store. Fields: task/project and objective/acceptance; current branch/commit/receipt with scope; verified done (IDs + refs, not full history); next remaining IDs and dependencies; hard constraints and current authorization/budget status; relevant changed evidence, unresolved/failed/unknown attempts; next exact action. Only retain decision-relevant lessons: conclusion/strategy, scope and preconditions, exact supporting and conflicting evidence refs, validity/freshness and affected claim/dependency IDs when useful. Copied evidence is not independent support; distinguish observed from inferred and never promote a lesson to authority. Keep one compact checkpoint with links to larger evidence; no new index or memory service. If a valid compact receipt cannot establish coverage/freshness, retrieve the relevant original evidence or abstain. Write only when useful and authorized, verify saved delta once. If durable write unavailable, provide a compact handoff and say not saved. No automatic cross-chat persistence promised.

## Acceptance and comparison
Use exact source/version/test/environment/criterion for reuse; affected regression and required independent reviewer remain mandatory. Compare old workflow to new on same goals and acceptance: source reads/bytes, duplicate calls, attempts, actual tokens if exposed, time, verified output/critical errors. Prefer unchanged baseline and independently held-out scenarios; no measured platform savings from synthetic fixtures. Separate authored self-review from independent review. No repeat of unchanged test suite solely to claim work.

## Research basis (read only for policy review)
- https://arxiv.org/abs/2512.12818 (Hindsight: evidence-backed observations, temporal recall; inspiration only)
- https://github.com/Graphify-Labs/graphify (source-linked dependency navigation; no runtime dependency)
- https://openai.com/index/harness-engineering/ (compact index, progressive disclosure)
- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents (high-signal context)
- https://www.anthropic.com/research/code-execution-with-mcp (filter before context)
- https://www.anthropic.com/research/multi-agent-research-system (tradeoff coordination cost)
- https://www.anthropic.com/research/effective-harnesses-for-long-running-agents (incremental artifacts)
- https://be.bazel.build/designs/skyframe.html (dependency invalidation and change pruning)
- https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api (conditional reads where supported)
- https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp03.html (one retry layer)
