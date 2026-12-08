---
name: windows-performance-lab
description: Measure Windows 11 CPU, memory, disk, startup, background scheduling and network usage using reproducible ETW-based or built-in diagnostics; use to validate performance claims for YahveWatcher.
---

# Windows Performance Laboratory
1. Define machine model, Windows edition/build, hardware, power mode, idle/active workload and measurement duration.
2. Capture a baseline through supported counters, WPR/WPA/ETW and autoruns inventory when available; do not infer performance from service presence alone.
3. Compare matched before/after experiments and repeats, distinguish bursts from steady state, quantify uncertainty.
4. Map findings to process/service owners, dependency chain and user-visible effect; omit sensitive payloads.
5. Report metrics CPU%, working set, I/O, startup, battery/network impact as measured, not guesses.
6. For candidate tweak, require safety review and reversible opt-in; never disable security services to chase synthetic benchmarks.
