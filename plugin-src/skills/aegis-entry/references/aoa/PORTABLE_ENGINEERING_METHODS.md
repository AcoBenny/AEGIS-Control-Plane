# Source-reviewed offline authoring and engineering methods (AEGIS-016)

Original, narrow adaptations of selected workflow sections from pinned Anthropic and OpenAI skill catalogs. See AUTHORING_ENGINEERING_REVIEW.json for exact per-entry source, revision, line ranges, license and overlap. Apache-2.0 and MIT notices are in AUTHORING_LICENSES.txt and APACHE-2.0.txt. No upstream scripts, APIs, external service, install, agent dispatch or host privilege changes are part of these methods. All methods are advisory; the existing owner contract, ACE, mandatory review and PPE gates remain authoritative.

## aoa/framework-pipeline

Identify the exact framework/SDK, application model and current host configuration. Preserve existing project conventions and choose built-in middleware, dependency injection and feature boundaries before additional infrastructure. Trace the relevant request path, middleware order, validation, authentication and service lifetime to observable outcomes; distinguish old and new major-version assumptions. Inspect the actual version-specific references for implementation details when needed. Test a representative request and a denied/invalid path in the authorized environment.

Output: Versioned app-model/pipeline map and targeted request-path evidence.

## aoa/app-surface-boundary

Choose one minimal primary app shape: data-only, simple interactive view, or separate data and rendering surfaces. Trace the user intent through typed tools, structured data, view resources and action callbacks; keep read and mutation semantics distinct. Prefer reusing an existing compatible scaffold and stable interfaces instead of adopting another framework. Validate exact allowed host capabilities, view lifecycle, state transitions and security boundary before claiming a working integration. No host connector, submission, external service or package install is implicit.

Output: App shape decision and data/render/action interface acceptance matrix.

## aoa/cli-contract

Decide whether a durable CLI is justified over an existing short script. Define discovery, exact-ID resolution, read, narrow preview/write, help and diagnostics interfaces, with stable machine-readable errors, bounded output and no credentials. Keep offline fixture mode explicit and isolate auth-dependent actions. Verify the approved executable or script from a different working directory, including help, missing configuration, one meaningful fixture and denied mutation. No automatic PATH changes, installation or API call.

Output: CLI surface and working-directory-independent smoke evidence.

## aoa/review-thread-scope

Resolve exact PR and candidate revision through approved observations; enumerate relevant unresolved threads and attach file/location, reviewer request, evidence and applicability. Separate current findings, previously addressed issues, optional suggestions and outdated comments; reconcile overlapping root causes without suppressing a real defect. Change only selected or already authorized scope, map each result to a revision-bound fix/test and leave unapproved replies/resolution actions untouched.

Output: Review-thread disposition and exact fix/test map.

## aoa/ci-receipt

Map each failed check to exact provider, run/job identity and tested revision; distinguish queued, cancelled, environment failure and actual code/test failure. Inspect authorized logs and preserve the first material failing assertion or error with locator. Do not treat a different provider, missing log or passing later unrelated run as resolution. Reproduce the smallest supported cause locally when feasible, then define only affected checks. No dispatch, broad authentication escalation or paid rerun is implied.

Output: Revision-bound failing check receipt and smallest justified verification plan.

## aoa/sprite-atlas-integrity

Freeze a canonical character reference and the target atlas geometry, state order and frame counts from the actual consumer contract. Review state-specific poses against the same identity; keep each frame inside its cell and preserve transparent unused cells. Distinguish idle from waiting, working, success and failure according to the product semantics. Check the assembled contact sheet, loop playback and decoded frame geometry; repair only defective rows. No image API, worker dispatch or host-specific pet installation is included.

Output: State/frame manifest, contact-sheet and atlas decode/loop checks.

## aoa/notebook-replay

Choose experiment or tutorial intent and preserve the original notebook structure when editing. Make each cell a focused step with explicit inputs, expected result and minimal necessary output. Identify hidden state, out-of-order execution dependencies and unavailable data; when an authorized runtime exists, execute from a clean kernel in order and compare expected results or assertions. Never equate stored outputs with a successful fresh run.

Output: Notebook execution order and reproducibility receipt or missing-runtime status.

## aoa/migration-surface

Inventory active and inactive source instruction, skill, tool, hook and configuration surfaces without executing them. Map each selected item to a supported target representation, distinguish incompatible/manual-review items and preserve unrelated target settings and original source. Freeze a proposed diff and validate target syntax, references, authority and actual host compatibility separately. No hook activation, overwrite, deletion, connection or migration command without explicit scope.

Output: Source-to-target disposition and read-only dry-run/validation receipts.

## aoa/decision-pre-read

Specify the decision or outcome expected, attendees by role, time envelope and approved source materials. Link only relevant evidence and prior decisions; distinguish facts, options, unresolved assumptions and the person authorized to decide. Assign each agenda item an expected output and timebox; end with proposed follow-ups, not invented decisions or task assignments. No calendar, meeting capture, workspace write or external send.

For asynchronous review, collect only material owner decisions into the existing tracker with exact scope/revision, options, recommendation, expiry and consequence of deferral. Separate comments from authority, preserve urgent alerts, and continue unaffected authorized work. No new inbox runtime or background scheduling is implied.

Output: Decision pre-read, agenda and proposed action-owner matrix.

## aoa/qa-claim-matrix

Build the acceptance inventory from requested requirements, implemented user-visible behaviors and claims planned for delivery. Map every material control to initial, transition, error and restored states; assign distinct functional and visual checks with expected evidence. Add a bounded relevant off-happy-path case. Use the actual authorized runtime, preserving process ownership and sandbox constraints. Distinguish unobserved modes and visual-only evidence from completed functional assertions.

Output: Requirement/claim/control-state coverage matrix and observed checks.

## aoa/ownership-topology

Define authorized repository paths and time window; identify sensitive areas from explicit evidence, not secrets. Build a minimal pseudonymous contributor-to-file touch map and compare with declared ownership; group co-change relationships using a stated measure and exclude large mechanical commits only under declared rules. Distinguish commit activity from current authorization or competence, note missing history and do not infer personal characteristics. Export only approved aggregate or scoped references; no graph database required.

Output: Bounded ownership/co-change graph and sensitive maintenance-risk observations.

## aoa/threat-coverage

Separate actual runtime components and exposed entry points from build, test and example artifacts. For each in-scope boundary identify assets, existing evidenced controls, plausible attacker capabilities and limitations, and a concrete defensive concern. Record assumptions affecting priority and condition recommendations on unresolved exposure or auth facts. Cross-check entry-point/boundary coverage and legitimate behavior before closure. No exploit execution or privilege expansion.

Output: Boundary/asset/entry-point coverage matrix, assumptions and defensive priorities.

## aoa/audio-output-manifest

Freeze original text or authorized audio input, chosen local engine/version, locale, delivery instructions, output format and stable job/segment identities. Preserve verbatim text and distinguish spoken content from style instructions. For batch jobs verify one-to-one output mapping, missing/duplicate segments, pronunciation and intelligibility or transcription boundaries and optional speaker labels against evidence. Change only one material setting per comparison. Never switch offline work to a paid or remote audio API.

Output: Input/job/output manifest and scoped listening/transcription checks.

## aoa/desktop-launch-proof

Recover intended packaging model, platform/SDK and actual launch path before scaffold or repair. Preserve the existing native UI conventions and prefer available stock controls where suitable. Distinguish compilation, process spawn, package registration and responsive top-level window as separate evidence. For opaque generated-tool errors compare a minimal version-matched template or known-good fixture rather than inventing a new build path. Test dark/light and shell/page responsiveness where required; absence of Windows runtime is NOT_RUN. No automatic machine configuration or installation.

Output: Packaging/launch contract, build receipt and observed target-window behavior.

