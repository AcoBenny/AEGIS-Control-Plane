# Prompt contract v0.1

Descriptive template, not a mandatory form. Emit decision-relevant sections as concise prose or Markdown.

```yaml
original_request_verbatim: "<verbatim user text>"
status: READY | PROVISIONAL_BLOCKED | PARTIALLY_READY
intent:
objective:
deliverable:
inputs_available: []
confirmed_constraints: []
explicit_prohibitions: []
evidence:
  - claim:
    source_url:
    source_kind: official_doc | repository | file | third_party
    version_or_date:
    scope:
    verification: verified | partially_verified | unverified
safe_defaults:
  - choice:
    why_low_risk:
    rollback:
open_questions:
  - field:
    why_blocking:
    question:
acceptance_tests:
  - id:
    condition:
    observable_evidence:
execution_prompt:
qa_signoff: not_run | pass | blocked
```

On continuation reuse established decisions with current scope/authority and evidence; revise only changed or contradicted fields and their dependent acceptance tests. Unchanged evidence is reusable only when still applicable; new conflicts reopen the relevant decision. Do not re-ask settled facts, infer new permission from prior work or silently drop a prohibition. READY requires no unresolved BLOCKER and an observable acceptance test. Non-reversible assumptions about permissions, credentials, expense, file integrity, release, legal/exam answer are blockers. The contract is not proof of execution or QA.
