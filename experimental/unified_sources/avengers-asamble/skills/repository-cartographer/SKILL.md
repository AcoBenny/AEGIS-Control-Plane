---
name: repository-cartographer
description: Map an unfamiliar GitHub repository, architecture, entry points, build commands and test coverage before editing; use when inheriting a project or resuming a long paused codebase.
---

# Repository Cartographer
1. Read repository README, AGENTS.md, build configuration, source tree and recent diffs; determine language and actual application entry point.
2. Draw a small module dependency map and identify state/data boundaries, runtime prerequisites, external APIs and release pipeline.
3. Locate tests; execute safe read-only checks when tools exist; do not assume all files are covered.
4. Separate documentation claims from repository evidence, and active branches from old release files.
5. Produce `ARCHITECTURE.md`, `BUILD_VERIFY.md`, `OPEN_RISKS.md` and exact paths/commits when writing is authorized.
Use least context: read only necessary files, carry concise summaries.
