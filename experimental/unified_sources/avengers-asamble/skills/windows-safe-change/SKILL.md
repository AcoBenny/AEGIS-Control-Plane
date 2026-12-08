---
name: windows-safe-change
description: Plan reversible Windows configuration changes to services, policies, registry or scheduled tasks; use only after read-only investigation and when user explicitly requests actual optimization.
---

# Windows Safe Change Protocol
1. Require observed baseline, original values, OS edition/build, feature dependencies and evidence of a user-visible benefit.
2. Classify controls as protected, conditional or supported opt-out. Do not bulk-disable Defender, firewall, Update, BitLocker or arbitrary services.
3. Before an approved change, export exact original settings, create restore point where supported, and design one-click rollback.
4. Use dry-run first; request consent before modifications. Never run untrusted tweak packs from GitHub automatically.
5. Verify post-change functionality, reboot persistence, update resilience and rollback in an isolated Windows VM.
6. Report `change | evidence | risk | approval | backup | rollback test | functional test`.
