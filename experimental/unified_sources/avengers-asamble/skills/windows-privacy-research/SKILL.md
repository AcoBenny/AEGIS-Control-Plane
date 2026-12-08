---
name: windows-privacy-research
description: Investigate Windows 11 privacy, telemetry, Recall, scheduled tasks, services and performance claims for YahveWatcher using sourced hypotheses and safe read-only tests.
---

# Windows Privacy Research

1. Register the exact claim as written, source URL/date, affected Windows edition/build and whether it alleges local storage, network transfer or performance cost.
2. Determine the closest *documented* mechanism (service, scheduled task, registry/policy setting, process, Windows feature or endpoint). Do not infer network payload from a service name or a DNS request.
3. Define falsifiable read-only tests: configuration, process/service state, relevant Event Tracing for Windows, Sysinternals, logs, endpoint connections, before/after controlled benchmark.
4. Classify evidence: `documented mechanism`, `observed locally`, `inference`, `unconfirmed`, or `contradicted`. The labels can coexist where scope differs.
5. Document limitations (encryption, permissions, test duration, edition, build), and any approved official opt-out mechanism.
6. Never auto-disable Windows Update, Defender, firewall, BitLocker, diagnostics needed for safety, or arbitrary Windows services. Modifications need informed consent, backup and rollback verification.

Output schema fields:
`claim_id, claim_text, origin, last_checked, windows_build, mechanism, component, verification_method, observations, evidence_links, uncertainty, privacy_impact, performance_impact, safe_action, rollback, QA_status`.

Never capture or publish personal screenshots, typed text, passwords, private documents, or credentials during research.
