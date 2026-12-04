# Reviewed offline methods: Design Delivery (AEGIS-015)

Original narrow adaptations from inspected workflow sections at garrytan/gstack dd97420b5355ede9e149d023e5f4cf40ad6f0f27; MIT LICENSE blob 35029511144443297cad2d26e4bac17d0e352f93, see GSTACK_LICENSE.txt. Source-to-method and overlap decisions: GSTACK_REVIEW.json. No upstream tools, execution, external models, telemetry, browser adapters, installations or independent reviewers are bundled or invoked. Existing workflow owners, ACE limits and owner authority remain unchanged.

## aoa/design-intent

Recover the product audience, usage context, approved design rules and explicit feedback. Identify the single intended first impression or key user outcome before varying design; derive it from evidence or label a proposed assumption. Treat past taste as scoped preference, not authority; do not invent preference from variant choice or silently persist new preferences. Explain how each design decision serves the intended impression.

Output: Grounded design brief with first-impression criterion and explicit preference provenance.

## aoa/viewport-proof

Freeze representative narrow, medium and wide widths and relevant state transitions. Compare rendered evidence for overflow, lost controls, overlapping elements and text clipping. Separate a visual-only change from a behavioral change; use the relevant interaction regression for the latter. Apply one bounded correction to evidenced failures, preserving approved design decisions; lack of rendering infrastructure remains NOT_RUN.

Pin the actual browser engine/runtime and required API compatibility, distinct from the SDK or fixture. Measure geometry and interaction in the isolated rendered target; compare with the embedded host and physical target as separate evidence kinds. Missing browser launch is an environment hold until evidence shows a product defect.

Output: Viewport/state evidence matrix and affected visual or interaction regression results.

## aoa/motion-replay

Establish reference still and unchanged layout before motion. Specify phases, static regions, expected rest state and reduced-motion behavior. Where a suitable runtime exists, step a fixed clock through a whole cycle and compare initial/seam/rest frames plus regions intended to stay static. Check reset of state, clipping and visible discontinuities. Do not count visual similarity as behavior or run unavailable export tools.

Output: Motion phase plan and seam/rest/overflow checks with scope limits.

## aoa/variant-contrast

Keep the same user objective, required behavior and primary action in every variant. If tokens or brand rules are locked, vary layout hierarchy and composition rather than them. Name genuinely different archetypes and compare each against the same realistic content and tasks. Eliminate cosmetic duplicates; distinguish user preference from measured usability. No generation service or spending permission.

Output: Alternative design matrix with protected invariants and distinct rationale.

## aoa/documentation-surface

Enumerate changed commands, flags, types, settings and capabilities from the exact diff. Map each to reference, how-to, tutorial and explanation coverage where useful; distinguish critical missing coverage from optional debt. Check navigation links, code examples and named diagram entities against current code. Record examples that were actually executed and rendering/assets that remain unverified. Do not turn a documentation audit into unauthorized publication.

Output: Public-surface documentation coverage map, link/example receipts and debt.

## aoa/device-state-replay

Capture a permitted reproducible pre-failure state with exact app revision, device/runtime and expected behavior. Trace mutation to the responsible code. After an authorized rebuild restore only safe fixture state and repeat the same observation on the target device. Preserve the regression fixture and distinguish no-device skip from PASS. No remote bridge, token collection or device-control grant.

Output: Pre/post state replay and target-device evidence with limitations.

## aoa/delivery-path

Define how the intended user obtains, verifies, installs or runs the final artifact, with exact identity and prerequisites. Compare minimal viable delivery with a durable distribution path and record any explicitly deferred channel. Treat build success, retrievable artifact and installation as separate observations. Do not publish, deploy or spend without authorization.

Output: Delivery-path contract and separate build/download/runtime acceptance evidence.

