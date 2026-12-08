---
name: security-threat-model
description: Review architecture and code for privacy, access control, privilege escalation, data leakage and unsafe defaults; use before high-risk OS, Windows, cloud or mobile changes.
---

# Security Threat Model
1. Inventory assets, trust boundaries, permissions, update channels, secrets and data collection.
2. Identify realistic threats, severity, prerequisites, mitigations and residual risks.
3. Prefer least privilege, local-first storage, encryption as needed, opt-in consent and fail-safe behavior; never require disabling protections casually.
4. Perform static checks and targeted tests; do not claim a penetration test or exploit assessment was performed if not run.
5. Demand rollback, audit trails and informed consent for elevated or destructive changes.
Output `asset | threat | boundary | likelihood rationale | impact | control | test | status`.
