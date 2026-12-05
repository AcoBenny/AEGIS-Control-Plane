# AEGIS-030 | Recursive suggestions, flat delegation
Target: let a specialist expose a missing fact without choosing an executor or
changing the contract. The coordinator owns routing, permissions and acceptance.
No worker dispatch, install, dependency, native update, or new orchestration engine.

Implementation plan: characterize missing behavior with failing tests in
`core/test_coordinator_feedback.py`; implement one advisory entry in the existing
`core/strategy.py` CLI; carry reviewed history through the existing task checkpoint;
document GUIDED use and package the exact candidate. Check both recovery and
unnecessary work, preserve the existing accept prompt and direct route, ship no
stable change.

## DRP + ARD: design delta
[OpenAI Agents SDK](https://openai.github.io/openai-agents-python/multi_agent/) separates manager-owned tools from handoffs; use one owner, not nested authority. [LangGraph workflows](https://docs.langchain.com/oss/python/langgraph/workflows-agents) shows evaluator feedback and explicit control flow; use feedback, not a second runner. [Anthropic's multi-agent research](https://www.anthropic.com/research/multi-agent-research-system) describes duplicated work when assignments are vague; make the follow-up about a named decision and proof, not another team. The rc.8 probe exposed a concrete boundary: the formatter cannot decide dependency order and an old proposal does not self-invalidate. Therefore the next probe is about exact current contract, dependency status, replay, and false positives, not expanding the roster. Stop when a local check is sufficient; do not require a separate reviewer for routine tasks or use local checks in lieu of required independent evidence.

## Local evidence and limits
- 331 rc.8 tests preserved; six new tests went failing-to-passing, for 337/337 in the full local suite. The standalone package contains 76 verified files; ten CLI starts and five end-to-end feedback cases passed. See evidence/aegis-030.
- A missing benchmark harness pin can route to the coordinator despite a worker suggesting an extra agent. An unresolved prerequisite waits; an optional false alarm and a renamed repeat of the same observation do not start work. A separately scoped specialist still gets only a proposal, and a required independent review is never completed by that proposal. Exact current contract binding and rechecks do not authenticate caller input.
- The two-admission limit is scoped to the unchanged owner snapshot and relies on the coordinator carrying checkpoint history. IDs are not semantic deduplication: verify whether differently named receipts describe the same fact. Measure added work and missed findings versus rc.8 using matched real model sessions before promoting. Model comparison and native ChatGPT behavior NOT_RUN.
