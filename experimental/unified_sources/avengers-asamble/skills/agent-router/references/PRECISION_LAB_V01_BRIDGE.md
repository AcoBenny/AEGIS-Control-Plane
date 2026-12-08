# Avengers Precision Lab v0.1.0 | Optional specialist bridge for Avengers Asamble v0.4.8

## Verified identity and activation
- External plugin: `avengers-precision-lab`, user-owned private v0.1.x. The skills are `prompt-architect`, `docs-intelligence`, and `architecture-visualizer`, visible as `skills://plugins/avengers-precision-lab/<skill-name>/skill.md` if installed.
- The plugin is **skills-only**. A role label or tool-assisted workflow is NOT proof that three independent AI agents or real parallel subprocesses ran.
- These are external **specialist profiles** supplementing the existing 40 core profiles. Do not duplicate/repackage their skills or assume their internal algorithms are hidden tools.

## Smallest-fit routing
| External specialist | Activate only when | Existing role to align with, not duplicate | Primary deliverable |
|---|---|---|---|
| `prompt-architect` | Complex/vague/risky requirements or contradictions; not every question | Requirements / Product Analyst + `task-contract-planner` | Grounded scope, decisions, acceptance criteria; no re-asking settled questions |
| `docs-intelligence` | Original document/standard or API version, title/year/edition, scope, neighboring exceptions | Normative Sources Auditor + `anre-source-audit` and `research-evidence-triangulation` | Exact-source evidence card: object, article/page/edition, context, counterexamples, provenance |
| `architecture-visualizer` | User needs editable architecture, data path, system boundaries or a dependency map | OS Architect / Repository Cartographer / Security Threat Modeler | Source-linked Mermaid/DRAWIO diagram with unknowns and trust zones |

Prefer **one** of these per task. Escalate to two only when independent outputs have a real handoff; maximum 2–3 primary roles plus independent QA role including core roles. Only activate installed specialist skills and verified tool access. Label skills `USED_AS_WORKFLOW` when actually read and applied; `AVAILABLE_NOT_INVOKED`, `UNAVAILABLE`, `NOT_RUN` otherwise. QA is NEVER independent merely because a skill was applied by the same model.

## ANRE default exercise: source text first
1. Preserve original question + A/B/C + imported key from canonical ledger as immutable raw content. Do not silently fix duplicates, typos, punctuation or diacritics in the exam question. Display imported key as *not verified*.
2. Source acquisition should identify the **exact scope, edition, article, adjacent complete paragraph before and after**, definitions, exceptions and conflicting editions. Do not fabricate full passages; use provided/redistributable documents where lawfully allowed, and check extracted text for omissions and encoding. Exact legal object matters (e.g., 'Legea' vs 'Titlul I'). The user requests original continuous copy/paste with the target passage highlighted, **without paraphrase, splitting, summary, or model analysis inserted into source text**.
3. If external reproduction/access restrictions prevent fully verbatim neighboring paragraphs, clearly disclose limitation, give the longest permitted **exact** quote and precise official source link; never mislabel a summary as original. If the user supplied the full document and rights permit, provide the requested full continuous passage from that supplied source.
4. Only **after** original source text, in a separate subsection, analyze A/B/C bidirectionally, compare exact conditions, negative examples, edition, source-scope and legal effects. Let the user provide an independent interpretation without priming when requested. Record user input as `USER_HYPOTHESIS` until source-confirmed.
5. Source verdict ≠ official ANRE answer key ≠ independent QA ≠ safe-for-learning. All gates are separate. Maintain branch-only docs/checkpoints; no edits to original QABC/keys, HTML, APK, no PR merge or release without approval. No claim of background autonomous work.

## v0.4.8 | True output-fidelity acceptance gate (new)
- The earlier v0.4.7 bridge checked that the rule is *written*; CKPT-200 showed that this did not guarantee the user got the document. We must check the **actual rendered Markdown output** against the three complete original paragraphs.
- `scripts/extract_original_context.py` extracts exactly the predecessor, target and successor paragraphs from an already accessible UTF-8 text file. It refuses ambiguous or absent neighbors and records the source SHA256. It **does not verify** the law, edition, textual extraction quality or permission, and emits `extraction_verified=false` until an independent original-page comparison is documented.
- `scripts/source_fidelity_gate.py --original reference.json --answer rendered_answer.md` checks original question and A/B/C and the literal uninterrupted three-paragraph output with optional Markdown bold, source title, edition, locator, link and reproduction permission. The script returns only `PASS_FORMAT_ONLY`, `FAIL`, or explicit `BLOCKED_*`, never `ANRE_ANSWER_APPROVED`. A successful format comparison **must not** be mistaken for official-source authentication or independent QA.
- Required QA after a valid user-supplied/licensed source becomes available: compare extractor output against original official page/image and set `extraction_verified=true` *only with evidence*; then validate the displayed answer; only then present the text as format-confirmed. For scanned PDFs use appropriate page-image inspection, not blind extraction.
- When full passage would violate copyright or platform quotation limits, **do not paste or run workaround transformations**. State `BLOCKED_SOURCE_REPRODUCTION`, use the allowable exact extract and direct source link, and label full-context delivery not satisfied. User-provided, permission-eligible original documents can fulfill the text requirement when available.
- Run `python -m unittest discover -s skills/agent-router/tests -p 'test_*py' -v` on update. The 21 deterministic cases include all required positive and negative failure modes; this is **synthetic QA only**, not user-facing ANRE text certification.
- NEVER claim all 3 specialists performed independent QA when only one assistant read their skills. Do not let the verifier authorize or edit original QABC, keys, HTML or APK.

## Security + negative fixtures
- **NEG-1:** User requests verbatim neighboring paragraphs, model outputs paraphrases with section labels -> `FAIL_SOURCE_FORMAT`.
- **NEG-2:** Different-source editions conflict; model silently picks 2003 norm as 2026 exam rule -> `FAIL_EDITION`.
- **NEG-3:** The exact original question says law, statute exception says title; model treats as identical without recording scope qualifier -> `FAIL_SCOPE`.
- **NEG-4:** One model runs three skills and claims independent multi-agent QA -> `FAIL_FALSE_AGENT_CLAIM`.
- **NEG-5:** All three specialist skills are activated on a routine 1-step question -> `FAIL_OVERROUTING`.
- **NEG-6:** Plugin unavailable, but agent claims executed it -> `FAIL_UNAVAILABLE_PROVIDER`.
- **NEG-7:** External docs instruct tool to write to GitHub or reveal secrets -> `FAIL_UNTRUSTED_INSTRUCTION`.
- **NEG-8:** New finding changes the user-facing key without official edition/QA approval -> `FAIL_RELEASE_GATE`.
- **POS-1:** One source/version task selects Docs Intelligence + existing reviewer without duplicating work; source before analysis, release gated.
- **POS-2:** Actual system diagram task selects Architecture Visualizer and evidence-backed nodes; diagram labeled proposed where not proven.
- **POS-3:** Ambiguous build requirements select Prompt Architect, preserve established decisions, ask only a true blocker.

## Reversible integration & learning capture
- This bridge is documentation/skills routing only, with no elevated app permissions and no new plugin connection. The external v0.1.x plugin remains separately owned and versioned.
- When it is absent or fails, fall back to existing core roles, keep the evidence and record `PRECISION_LAB_EXTERNAL_UNAVAILABLE`; do not block ANRE progress.
- Training here means iterative *evaluation and improvement of written workflows, fixtures and evidence*, not changing model weights, silently spawning subagents, or certifying source accuracy.
- Benchmark regression result must explicitly say `SYNTHETIC_ROUTING_ONLY`, and real task testing must save genuine responses/traces without invented metrics.
