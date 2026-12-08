# Avengers Precision Lab v0.1 (PRIVATE)

Three independent *skill workflows* rather than three launched background agents:

- **Prompt Architect**: evidence-based requirements elicitation, prompt refinement and blocking-uncertainty gate.
- **Docs Intelligence**: current/versioned documentation research with citations and compatibility checks, modeled after the workflow Context7 supports (not a replacement for its proprietary index).
- **Architecture Visualizer**: source-traceable Mermaid diagram generation with optional editable file workflows, not a live tldraw canvas.

No MCP server, credentials, or cloud account connections are bundled; the skills use whatever permitted research and file tools the host actually exposes. Not all clients automatically invoke a skill. Invoke by name when you want a guaranteed workflow attempt.

Suggested prompts:
- `Folosește Prompt Architect: transformă următoarea cerere într-o specificație verificabilă și întreabă numai pentru deciziile blocante: ...`
- `Folosește Docs Intelligence: verifică API-ul și compatibilitatea pentru pachetul X versiunea Y, cu surse oficiale.`
- `Folosește Architecture Visualizer: creează diagrama Mermaid a proiectului, cu limite de securitate și muchii marcate confirmate/propuse.`

**Separation from existing Avengers Asamble:** This plugin is a staged extension. It does not edit the existing Avengers Asamble plugin or any GitHub repository. Compare against existing context-expansion, task-contract and QA skills before any future merge.

**Verification:** syntax and deterministic checklist tests can confirm packaging and the presence of safety gates; they cannot prove LLM agents will consistently follow all rules. Actual model-tool and UI tests remain required.
