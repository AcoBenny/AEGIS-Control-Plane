---
name: test-strategy-automation
description: Design functional, unit, integration, end-to-end and regression tests with coverage and reproducibility; use for web, Android, Windows desktop, offline, or data-heavy apps.
---

# Test Strategy and Automation
1. Build a requirement-to-test matrix, prioritizing irreversible failures and core user journeys.
2. Cover happy path, invalid inputs, boundaries, persistence, restart, offline, security, and update regressions. Separate unit/integration/UI/performance.
3. Prefer deterministic fixtures, isolated test environments and reproducible scripts. Avoid production credentials and external side effects.
4. Run only tests actually supported in the environment. For UI use target device/OS where possible and record observed screenshots or logs without leaking private data.
5. Categorize `pass | fail | not-run | blocked`, with reproduction steps and evidence file.
6. Send release blockers to independent `qa-evidence-gate`.
