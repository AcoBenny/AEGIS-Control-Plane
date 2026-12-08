---
name: release-ci-integrity
description: Verify reproducible builds, CI/CD, hashes, release notes, signed binaries and packaging before downloadable code is called final; use when delivering an APK, EXE, HTML or OS image.
---

# Release, CI and Artifact Integrity
1. Identify target OS, CPU arch, signing requirements, build tooling and version provenance.
2. Build or inspect CI logs with exact repository commit; check compiler/lint/test exit codes.
3. Verify all bundled files, package layout and checksums. Scan dependencies and reject hardcoded secrets.
4. Run smoke tests on the target environment when available; report separately if not available.
5. Check working links and that offered file paths actually exist in the active runtime.
6. Ship a compact release report `revision | build | tests | hash | platform tested | known issues | rollback`.
