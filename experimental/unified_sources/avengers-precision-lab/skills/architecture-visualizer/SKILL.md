---
name: architecture-visualizer
description: Use to visualize architectures, data flow, trust boundaries, module dependencies or project plans. Build traceable, editable diagrams (Mermaid by default, diagram file where supported) with evidence-linked nodes, labeled uncertainties, QA, and revisions. A tldraw-like diagram planning workflow, not a live canvas app.
---

# Architecture Visualizer | Traceable Diagrams v0.1

## Purpose and limits
Create useful diagrams from actual system requirements and source evidence, not pretty but ungrounded sketches. Output Mermaid code by default because it is text-editable and version-control-friendly. When available and requested, create `.drawio` XML, SVG, or other supported editable file through tools; verify an exact generated file path and render before linking. A skills-only plugin cannot read or operate a live tldraw canvas, share canvas state, perform pointer interactions, or replace its SDK. Never claim it did.

## Build graph
1. Identify diagram type: flowchart, sequence, component/dependency, data flow, deployment, or trust-boundary. Choose minimal useful scope and relevant user decision.
2. Extract components and directional edges from requirements/source. Classify each `CONFIRMED`, `PROPOSED`, or `UNKNOWN`; never assume an edge because two technologies seem compatible.
3. Write a small node registry: `id`, `name`, `role`, `runtime`, `trust zone`, `evidence`, `state`. Include external systems and data stores; mark user-data and credential boundaries.
4. Build the diagram in Mermaid, stable IDs, explicit arrow directions, short labels, distinct trust boundaries; visually distinguish proposed edges if the format supports it. Avoid massive tangled output: split into overview and one zoom-in only when needed.
5. Validate all referenced node IDs and edge endpoints, Mermaid syntax as far as available parser supports, flow consistency, lifecycle, failure paths, secret/data access, and whether constraints are captured. No fabricated security controls, tool results or performance.
6. Emit both diagram and a concise legend + source/assumption table. If editing a previous drawing, preserve IDs, supply revision notes and mention incompatibilities. Invite the user to change the diagram where choices remain.

## Default output
```mermaid
flowchart TD
  U[User] --> R[Request Router]
  R --> L[Local LLM]
  R --> P{Permission Gate}
  P -->|approved| T[Scoped Tool]
  P -->|denied| D[Report denial]
```
This is a synthetic illustrative example, NOT evidence of any installed system.

## Quality checks
- If a diagram displays 'OS-enforced' security but source only supports a userspace confirmation, correct the trust boundary and add a risk note.
- If the user wants a system installation map, mark real commands and dependencies separate from conceptual options.
- If user asks for a live drag-and-drop canvas, state a real app/SDK is required; offer Mermaid, Draw.io or a static visual as appropriate. Do not silently substitute a rendered image for an editable format.
- Connect facts to exact sources when research is used; release notes or code evidence outrank an uncited architecture claim.
- Never expose credentials in node labels. Preserve reproducibility in Git-friendly text files.

See `references/graph-contract.md`.
