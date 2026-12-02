# AEGIS-001 historical evidence

Historical results from the original Concept Lab (2026-12-02), not a new execution:
- Initial synthetic suite: 28/28 PASS.
- Adversarial extension: 28/33 PASS, 5 failures.
- Corrected model: 36/36 PASS.
- Original package SHA-256: 13fc50277ed6ce065f22249854cf0dc8cc2f65177e00a0d67eb55f2899e63bdf.
- Original model.py SHA-256: 802d88ff382ca75d2e4b73dcca3b7bc3d2e319d70a36fe5e0a323f014e3fee0b.
- Original test_model.py SHA-256: bc70f591609d3bea44185da2d4967e6abdb8b6ca1c7ec35d6ac75a807edc0988.
- Original BLUEPRINT.md SHA-256: e5b6a794fe848dd58e9a26595ebd6367a75670572b266c1422213f0508d14818 (public copy redacts downstream project identifiers).
- Original adversarial_before.txt SHA-256: 4ce405aee27980ac162fcb582f5dcd3689c9f671544970fe419ada50b21e3fea.
- Original results.txt SHA-256: 8824947bfc4a8f01b34135c29233281320bdd56833a091ededc7340d7d598d2c.

Public archive stores the model, tests, sanitized blueprint and historical evidence summary; raw logs and original ZIP remain in the original owner-held artifact. The five historical failures were:
| Test | Observed | Required |
|---|---|---|
| test_budget_breach_freezes_mutation | ALLOW | DENY_BUDGET_HOLD |
| test_completed_intent_not_reused_after_revision_change | REUSE | not REUSE |
| test_revision_change_with_unknown_operation | ALLOW | RECONCILE |
| test_windows_case_alias_protected | ALLOW | DENY_PROTECTED |
| test_windows_trailing_dot_alias | ALLOW | DENY_PATH |

Reproduce from repository root: `cd labs/concept-001 && python -m unittest -v`.
Synthetic fixtures are not trusted external receipts, security assurance, or ChatGPT integration evidence. No independent review or runtime probe has been performed.
