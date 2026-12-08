---
name: android-offline-app-qa
description: Test ANRE Trainer Android APK and standalone HTML offline for navigation, local references, storage, compatibility and regressions; use before releasing application builds.
---

# Android and Offline App QA
1. Record APK/HTML version, hash, Android/browser target and actual device/emulator tested.
2. Verify app launch, grade switching, randomization, answer feedback, repeat mistakes, last question and restart.
3. Disconnect network: check offline documents, direct paragraph anchors, popups and persistence.
4. Verify touch hit targets, scroll, permission behavior and crash logs when available.
5. Compare displayed content to accepted source datasets; flag duplicate explanation and missing excerpts.
6. Report `pass | fail | blocked/not run` with reproducible evidence and no invented compatibility claims.
