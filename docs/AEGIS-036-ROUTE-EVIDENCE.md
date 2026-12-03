# AEGIS-036 | Preserve routed checks through handoff
Exact rc.11 base 0deb174bce54a616c8e49a1ec78a8533f3c36cec. Product objective:
an obligation chosen by ACP must be visible at acceptance and cannot vanish
on resume just because routing metadata changes. No change to owner authority,
capability registry, lexical hints, compatible stable defaults, or host effects.

Plan: reproduce missing acceptance rows and weaker route on resume; preserve the
routed obligation floor across the same verified owner snapshot; add a separate,
compact unresolved-route evidence view in the final prompt; qualify Windows,
Android, ANRE content, external-skill intake and design/research variants using
the same packaged CLI and negative controls.

DRP + ARD: [OpenAI Agents SDK guardrail scoping](https://openai.github.io/openai-agents-python/guardrails/#workflow-boundaries)
distinguishes a selected check from one that runs at a particular boundary.
[OPA policy testing](https://www.openpolicyagent.org/docs/policy-testing)
uses data-driven policy cases including denials. The source audit changed the
question from "which skill ranked first?" to "did an assigned obligation survive
into acceptance and across resume?". Reuse the current compiler and evidence
facility, not an external policy runtime or claims of mediated enforcement.

## Candidate rc.12
- Final prompt now includes `route_evidence_checklist` separately from the
  unchanged owner checklist. Each entry is ASSIGNED or BLOCKED and always
  starts NOT_VERIFIED. Resolve receipts through the existing evidence workflow;
  capability availability does not prove execution or independence. Only the
  acceptance phase receives the extra list.
- Same-owner resume retains all prior routed labels, including blocked ones.
  Missing labels or omission of the router produce ROUTING_RECHECK_REQUIRED.
  The hold carries the prior route and stays safe to checkpoint; a refreshed
  full contract can recover. Scope, permissions, budget and resources are not
  upgraded by this behavior. Hashes detect accidental snapshot drift, not
  malicious callers. The guard needs the actual prior snapshot and is not
  host enforcement.
- In the matched suite the final prompt exposed 37 routed checks across six
  cases, versus none as routed-evidence rows in rc.11; assignments and original
  owner checklist were identical. A synthetic weaker resume dropped Windows
  runtime, security and external-source review in rc.11; rc.12 held it and
  recovered with the full route. Missing Android runtime remained PARTIAL_HOLD.
- Full local suite 352/352; extracted 76-file ZIP and 10 CLI starts. Compare
  using `python evidence/aegis-036/compare.py /rc11/core/strategy.py /rc12/core/strategy.py`.
  No physical-device, hosted model or native ChatGPT verification, no changes
  to installed plugins, no CI, merge or release.
