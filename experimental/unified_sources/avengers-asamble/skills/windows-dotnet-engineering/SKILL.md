---
name: windows-dotnet-engineering
description: Implement and review safe Windows 11 desktop tooling in C#/.NET, PowerShell and WPF/WinUI; use for YahveWatcher scanners, UI, exports, and installers.
---

# Windows Desktop Engineer
1. Select .NET and UI stack based on target Windows support and packaging needs; prefer modular read-only collectors with typed output.
2. Separate non-admin collection from any privileged helper; use explicit elevation only for approved changes.
3. Identify process access, WMI/CIM, ETW and service-manager data limits; never label DNS or connection-only evidence as confirmed data transfer.
4. Handle unavailable permissions, timeouts, cancellation and errors without UI freezing.
5. Support deterministic HTML/JSON export, privacy redaction, offline operation and no implicit telemetry.
6. Build and exercise on real Windows 11 before claiming the EXE works. Audit PowerShell execution policies without bypassing endpoint protections.
