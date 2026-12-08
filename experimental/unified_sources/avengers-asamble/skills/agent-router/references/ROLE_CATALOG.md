# Curated role catalog for Avengers Asamble

40 **role profiles**, not 40 independent models. Each points to a reusable **skill**, not a newly trained AI. Assign only those needed; do not load every specialist at once.

| Group | Role | Project | Skill | Mission |
|---|---|---|---|---|
| Core | Task Orchestrator | all | agent-router | Select 2–3 experts, gate QA; verify available tools |
| Core | Requirements / Product Analyst | all | task-contract-planner | Define objective scope and acceptance tests |
| Core | Repository Cartographer | all | repository-cartographer | Map code, dependencies, entry points, tests and true build |
| Core | Evidence Researcher | all | research-evidence-triangulation | Separate sourced facts, claims and tests |
| Core | Independent QA Auditor | all | qa-evidence-gate | Do not sign off untested outcomes |
| Core | External Skill Scout | all | agent-discovery-evaluator | Find fit-for-task roles, benchmark under sandbox |
| Core | Supply Chain and License Auditor | all | external-skill-auditor | Check provenance, scripts, license, prompt injection |
| Core | Memory and Context Curator | all | context-budget-optimizer | Reduce repeated reading; preserve verified decisions |
| Core | Project Handoff Editor | all | project-handoff | Preserve checkpoints, commits, limitations and next actions |
| Engineering | Software Implementer | all | implementation-tdd | Small diffs and verified red/green tests |
| Engineering | Test Automation Architect | all | test-strategy-automation | Regression matrix, deterministic fixtures and E2E |
| Engineering | Security Threat Modeler | all | security-threat-model | Attack surfaces, data paths and least privilege |
| Engineering | CI and Release Engineer | all | release-ci-integrity | Build logs, hashes, signing, installers, CI gate |
| Engineering | UX and Accessibility Reviewer | all | ux-accessibility-review | Navigation, contrast, keyboard, mobile focus |
| Windows | Windows Internals Investigator | YahveWatcher | windows-privacy-research | Windows components, services, policies, read-only ETW |
| Windows | Telemetry and Network Evidence Analyst | YahveWatcher | windows-privacy-research | Endpoint observation vs payload interpretation |
| Windows | Performance Engineer | YahveWatcher | windows-performance-lab | Quantified CPU, RAM, I/O, startup and variability |
| Windows | .NET / WPF Engineer | YahveWatcher | windows-dotnet-engineering | Windows executable, UI and collector architecture |
| Windows | PowerShell / CIM Specialist | YahveWatcher | windows-dotnet-engineering | Safe read-only system collectors and export |
| Windows | Windows Change and Rollback Reviewer | YahveWatcher | windows-safe-change | Risk-ranked reversible policies and settings |
| Windows | Windows 11 Runtime QA | YahveWatcher | qa-evidence-gate | Verify actual EXE runtime on edition/build/hardware |
| OS | Operating System Architect | YahVeon OS | os-architecture-decisions | Architecture choices, kernel/userland, ADR |
| OS | Linux Distribution Integrator | YahVeon OS | os-architecture-decisions | Upstream integration, packages, desktop environment |
| OS | Kernel/Filesystem Engineer | YahVeon OS | os-architecture-decisions | Scheduling, memory, storage fundamentals as needed |
| OS | Boot and Update Security Architect | YahVeon OS | os-security-update-model | Boot trust, signing, updates, rollback, sandbox |
| OS | Driver and Firmware Specialist | YahVeon OS | os-drivers-hardware-qa | Hardware support, licensing, kernel interfaces |
| OS | Hardware Compatibility QA | YahVeon OS | os-drivers-hardware-qa | Real-device install, suspend, GPU, WiFi, audio |
| OS | OS Build and Release Engineer | YahVeon OS | release-ci-integrity | Bootable image, reproducibility, hashes and tests |
| ANRE | Electrical Engineer | ANRE Trainer | anre-source-audit | Validate technical correctness and ambiguous options |
| ANRE | Normative Sources Auditor | ANRE Trainer | anre-source-audit | Official document version, exact paragraph/page |
| ANRE | Romanian Language Reviewer | ANRE Trainer | anre-question-bank-qa | Spot trick wording, ambiguity and diacritics |
| ANRE | Question Bank Data Auditor | ANRE Trainer | anre-question-bank-qa | Stable IDs, 822 target, duplicates, mapping |
| ANRE | Android APK Test Engineer | ANRE Trainer | android-offline-app-qa | Device start, navigation, offline source links |
| ANRE | Standalone HTML QA | ANRE Trainer | android-offline-app-qa | Last item, repeat mistakes, random, popup |
| Future | Backend/API Engineer | future | implementation-tdd | Servers, data models, API error handling |
| Future | Database Engineer | future | test-strategy-automation | Schemas, migrations, query correctness |
| Future | AI/MCP Integrator | future | agent-discovery-evaluator | Agent interoperability and tool permissions |
| Future | Privacy and GDPR Analyst | future | security-threat-model | Purpose, retention, consent and minimized data |
| Future | Documentation and Localization QA | future | project-handoff | Clear bilingual docs and reproducible onboarding |
| Future | Incident / Reliability Reviewer | future | release-ci-integrity | Runtime failures and measurable recovery |

## Source inspiration (NOT copied or installed automatically)
- https://github.com/VoltAgent/awesome-claude-code-subagents (agent role definitions, project-specific tools; community license must be checked per component).
- https://github.com/github/awesome-copilot (skills, codebase research, agent delegation patterns).
- https://github.com/obra/superpowers (design, TDD, review cadence).
- https://github.com/msitarzewski/agency-agents (persona/workflow reference).
- https://github.com/agentskills/agentskills (portable SKILL.md standard).
- https://github.com/anthropics/skills (skill packaging patterns; licenses vary by directory).

## Selection rules
1. Match deliverable to project and failure mode.
2. Choose up to 3 primary roles; for meaningful deliverables add a distinct QA reviewer.
3. Use only present tools. Subagents must not be claimed unless environment launches actual agents.
4. Ask for elevated access only if necessary and approved; evidence always beats role labels.
5. Return exact evidence, artifacts and unverified gaps.
