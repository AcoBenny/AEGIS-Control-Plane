---
name: ux-accessibility-review
description: Evaluate app navigation, information hierarchy, keyboard accessibility, contrast and clarity; use when designing or auditing user interfaces including HTML apps and Windows desktop software.
---

# UX and Accessibility Review
1. Start with top three user tasks and current workflow; inspect actual screens or code before assuming success.
2. Check hierarchy, labels, error states, keyboard focus, screen-reader semantics, contrast, responsiveness and avoidance of redundant content.
3. Test an end-to-end happy path and common failure on real UI where possible. Mark inferred behavior as untested.
4. Keep learning and audit views concise: overview first, then progressive detail; avoid duplicate explanations and noisy modals.
5. Produce prioritized findings with evidence, reproduction, and suggested fix.
Prefer functional accuracy over decorative polish.

## Windows visual regression extension | Academy AGENT-014, 2026-11-08
- Before claiming a visible Windows UI works, verify screen-reachable controls: parent/child bounds, control visibility, tab-header clipping, z-order/overlaps, window resizing and title/version consistency.
- `PerformClick()` is not proof a human can see or click a button; assert rendered geometry separately and require genuine device screenshot/mouse/keyboard evidence before marking USER_VISUAL_PASS.
- Distinguish (a) static layout contract, (b) Windows runner rectangle geometry, (c) screenshot image review, and (d) actual user-device interaction. Record per-level PASS/FAIL/NOT_TESTED, never merge them.
- For high-DPI and multi-monitor support, require actual environment coverage rather than assuming two CI window sizes emulate DPI scaling.
- Train using user-approved/redacted incident fixtures, a clean control, and an adversarial `CI PASS therefore visual PASS` claim; independent QA must review raw model outputs and compare against a no-skill baseline.
- Keep rule portable across YahveWatcher, YahVeon OS, ANRE Trainer. Source skill status in GitHub does not imply the installed ChatGPT plugin is already synchronized.
