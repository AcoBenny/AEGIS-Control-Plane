# Source-reviewed offline authoring and engineering methods (AEGIS-016)

Original, narrow adaptations of selected workflow sections from pinned Anthropic and OpenAI skill catalogs. See AUTHORING_ENGINEERING_REVIEW.json for exact per-entry source, revision, line ranges, license and overlap. Apache-2.0 and MIT notices are in AUTHORING_LICENSES.txt and APACHE-2.0.txt. No upstream scripts, APIs, external service, install, agent dispatch or host privilege changes are part of these methods. All methods are advisory; the existing owner contract, ACE, mandatory review and PPE gates remain authoritative.

## aoa/seeded-variation

Separate the invariant generation mechanism and intended aesthetic from a small bounded parameter space. Record the seed, algorithm version, parameter values and reset behavior. Compare multiple deliberately distinct seeds under identical rendering constraints, and test that the same seed and parameters reproduce the expected result within stated runtime limits. Do not copy a living artist or require a particular generation service.

Output: Seed and parameter manifest, variation examples and repeatability evidence.

## aoa/theme-fidelity

Recover approved visual identity and semantic roles for colors, text, backgrounds and emphasis. Define a small theme token map and installed fallback fonts before editing; preserve content and hierarchy. Apply the roles consistently across each format, including dark or light states if required. Inspect representative rendered pages for substituted font metrics, clipping, contrast and lost semantics. Use only user-authorized brand assets; no template or font installation.

Output: Theme role map with fallback and representative render checks.

## aoa/subject-led-design

Identify the product subject, intended audience, primary message and one memorable visual choice. Compare the proposed token/layout plan against a deliberately different subject: choices that fit both equally should be justified or revised unless the user pinned them. Keep semantic structure, accessible controls and required content intact. Review a rendered result for the intended hierarchy, avoid repeated decorative flourishes and change only evidenced issues.

Output: Subject-to-design rationale and counterfactual distinction check.

## aoa/tracked-edit-integrity

Freeze an original copy and declared editing scope. Use a format-aware authorized editor; distinguish visually contiguous text from fragmented XML runs and preserve unrelated relationships and styles. For redlines, compare accepted and rejected views to the intended old/new text, and confirm every material change is represented as a revision by the intended author. Validate the final package and render affected pages when tools exist. Do not unpack or run untrusted content outside isolation.

Output: Exact change map, tracked-edit and package/readability verification receipts.

## aoa/audience-report

Determine who will act on the communication and what decision or awareness it serves. For progress use three distinct fields: verified movement, next planned work, and unresolved problems or decisions. For incidents separate observed timeline, current impact, mitigation status and next update conditions. Link evidence and distinguish actual from planned results; adapt the length and details to the audience. No automatic external send or confidential disclosure.

Output: Audience-appropriate draft with evidence and action-owner fields.

## aoa/tool-contract

Map realistic user jobs to narrow tool names, typed required inputs and structured success/error results. Compare broad primitive coverage with task-composed operations; include bounded pagination and recoverable errors. Classify read, mutation, idempotency and external effects separately from permission; declared hints alone prove none of them. Freeze independent read-only multi-step tasks with stable expected answers and negative cases; validate exact schemas and actual receipts when the host permits. No server, API or dispatch is required by this method.

Output: Intent-to-tool schema matrix and bounded task/negative evaluation contract.

## aoa/document-evidence

Preserve page identity and exact source version. Choose text or table extraction for machine-readable content and page rendering for spatial layout, scans and ambiguous objects. Reconcile extracted values with visible page locations where material; distinguish missing text layer from missing evidence. For an edited artifact compare page order, affected regions and readability, and mark unavailable render/extraction checks explicitly. Use approved local capabilities only.

Output: Page-indexed source/extraction map and visual concordance or explicit gap.

## aoa/presentation-file-qa

Record template identity, slide order and editable elements the user expects. Preserve native chart/data relationships and notes when required; inspect package references and content types alongside rendered slide content. Baseline inherited template anomalies separately from new structural defects. Check intended text and charts for omissions and leftover placeholders; compare each affected visual slide for clipped content, overlapping labels and legibility. A render alone does not establish that the editable file opens correctly.

Output: Slide/content matrix, package validation and affected render evidence.

## aoa/trigger-contrast

Freeze a realistic activation test set with paraphrases of genuine needs and close negative cases that share vocabulary but need a different skill. Keep tuning cases distinct from held-out cases; include overlapping candidates and mandatory explicit skill requests. Compare original and candidate routing at identical settings, recording missed activations and unnecessary loads separately from task quality. Do not optimize the trigger on held-out answers or drop mandatory capability coverage; PPE approval gates remain unchanged.

Output: Frozen positive/near-miss dataset and matched routing evaluation with scope.

## aoa/animation-delivery

Identify the actual target format, dimensions, duration, frame rate, color/alpha and size envelope before creating variants. Use representative motion frames and optimize palette or cadence only within the intended animation behavior. Inspect a complete loop at target display size, decode the saved artifact and verify duration, geometry and measured file size rather than relying on generator settings. Recheck after a single material encoding change; no platform-specific upload or external image generation is implied.

Output: Asset specification, decoded playback checks and measured delivery envelope.

## aoa/rendered-state-locator

Inspect the actual rendered state and a task-relevant readiness signal before selecting a control; static source can be insufficient. Use stable accessible labels or scoped identifiers verified in that state. Refresh the locator map after navigation, modal changes or rerendering; reconcile any uncertain action effect before retrying. Capture the intended state transition plus screenshot or functional observation, and distinguish missing runtime from a failed assertion. No browser setup, private-page access or network call is granted.

Output: State-to-locator and transition receipt with stale-reference recovery.

## aoa/spreadsheet-formula-qa

Freeze the original sheet structure, input cells and protected formulas. Inspect formula text and computed values separately; evaluate representative cells against independently derived expected results, including reference-range boundaries and empty/error cases. Use an authorized compatible recalculation engine when available and record actual results. Detect external links and unresolved calculation dependencies before modifying them; preserve existing connections or hold destructive conversions. A clean calculation is not proof of correct financial or analytical logic.

Output: Formula/value and expected-result checks with dependency and recalculation status.

