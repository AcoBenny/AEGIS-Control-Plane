# AEGIS-018: ACP developing ACP, Datadog candidate

**State:** ACP 0.2.4-rc.1 candidate only. Stable ACP 0.2.3 and main remain untouched. Compare against 67dff27a3091185fa09bacb2d2e971f82ecc2472. No Actions, plugin update, live telemetry, model API calls, privileges, downstream changes or release.

## Actual dogfood run

The stable checkout compiled the frozen guided contract and its evidence gates. Its local ACE journal accepted a budget of four research steps. It refused a second open attempt until the first was reconciled (observed during the run, not inferred from a fixture). Two observations closed the bounded research slice: source provenance, then scope/overlap. The stable control entry returned CONVERGE_RESEARCH_REVIEW with two remaining units and independent review blocked. That is research convergence, not release approval. The provenance inspection was a cross-check of an already fetched source, not a claim that ACP intercepted the initial fetch. No live journal was exported.

## DRP + ARD decision

The [Datadog commit](https://github.com/datadog-labs/agent-skills/tree/8e1306ada01e08bfd16ce342ff83e9334d455a15) resolves all 68 ledger identities and has one additional orchestrator entrypoint not in the ledger. Trace investigation was narrowed to the distinction between *scored evidence* and *existing but unobserved evidence*, and replay investigation to the difference between *single callable branch* and *whole execution*. Looked for the same decisions in the existing arsenal before adapting. Scopes and reasons are recorded individually in DATADOG_REVIEW.json; the source license is bundled. No upstream scripts or service instructions are used by the methods.

20 dispositions: 7 source contributions to 5 methods, 5 retained as overlap, 8 held as service/runtime dependent. 48 Datadog records remain pending; overall catalog count is 245/598 dispositioned, 353 pending. Candidate inventory: 238 methods (160 original + 78 overlays), not installed agents. No claim that all 68 entries were body-reviewed.

## Qualification

Five frozen paired compiler fixtures (two ACP, three synthetic JARVIS) preserve all common rules, locked scope, acceptance and reviewer hold. The add-on is explicitly selected in the test. The unrelated control adds nothing. Five shared baseline prompts also match between exact stable and candidate checkouts. Fixture tests establish method loading and phase behavior, not model effectiveness, true JARVIS outcomes, automatic selection quality or independent review. Added wording is 60–75 words per selected method, not measured reading latency or human effort. 307/307 Python tests pass. No runtime source file changed.

## Promotion gate

Not promoted. Run the existing controlled comparison protocol with separately initialized same-model sessions, fixed capability availability and redacted, matched ACP and real downstream tasks. Freeze scoring before either arm, record actionable findings, missed requirements and work repeated, and grade ambiguous evidence independently. Do not present synthetic fixtures or one-model self-review as that trial. Apply stable ACP to remaining source-reviewed work without resetting prior counts or rerunning this completed structural check. Keep the 48 pending entries and 8 holds distinguishable.
