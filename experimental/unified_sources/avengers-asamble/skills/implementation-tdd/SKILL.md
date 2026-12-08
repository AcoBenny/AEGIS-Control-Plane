---
name: implementation-tdd
description: Plan and implement a small software change using explicit failing tests, code review and minimal diffs; use when writing or revising code rather than merely discussing architecture.
---

# Implementation with Tests
1. Inspect repository conventions and acceptance criterion; choose a minimal vertical slice.
2. Write a focused test that fails for the expected reason where test tools are available, then implement the smallest fix.
3. Run unit, integration and regression tests; inspect exit codes and generated artifacts.
4. Review security, dependencies, error states, accessibility and performance regression where relevant.
5. Commit/publish only with authorization and report exact files, tests run and environment.
Never substitute simulated tool output for real compilation or UI runtime tests.
