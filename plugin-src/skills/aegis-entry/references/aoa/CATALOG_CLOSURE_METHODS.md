# Final portable evidence methods

Original advisory adaptations. No external runtime, external model calls, packages, credentials or provider execution are imported.

## aoa/executable-example-provenance

Before quoting an executable example, identify its same source file and exact revision, snippet bounds, setup omitted from the display and test prerequisites. Derive the visible excerpt from the tested original rather than maintaining a second copy. Validate both the example and rendering, and distinguish an unexecuted example from a demonstrated one.

Output: Original source and visible-region map, omitted setup and separate execution/render evidence.

## aoa/native-binding-regeneration

Pin the actual native headers, generator version, relevant target ABI and reviewed symbol set together. Compare generated bindings with the committed source instead of hand-editing generated output, then validate the expected target link and first benign call in an approved fixture. Do not mix header/runtime versions or suppress missing ABI evidence when only static analysis passes.

Output: Header/generator/ABI matrix, generated delta and target-specific validation state.

## aoa/constraint-headroom-diff

Keep locked versions, versions allowed by current declared bounds, versions resolvable with compatible coordinated changes, and latest published versions separate. Explain which transitive constraint or runtime floor narrows the actual interval. Recommend the smallest supported change and pin the resulting graph; do not install or widen bounds as part of this advisory check.

Output: Version-range comparison, blocking edges, smallest candidate change and lock-validation requirement.

## aoa/retrieval-budget-receipt

Record offered and retained evidence for material claims, including overall and per-source caps, threshold and truncation where observed. A missing chunk or unqueried source is not proof of absence. Reallocate bounded space only if a material source or counterexample would otherwise be omitted, and preserve exact source locators rather than presenting a rendered selection as complete.

Output: Coverage/cutoff receipt and remaining uncertainty, without hosted retrieval or automatic expansion.

## aoa/benchmark-cohort-gate

Before comparing models or configurations pin the requested task, dataset revision and split, harness, scoring rule, inference backend and decoding conditions. Record candidate and comparator identity by exact commit or package digest and pin the harness and scorer revisions in the receipt. If either identity is unverified, record the missing pin and mark the comparison not comparable rather than supplying a guess. Use a scoped smoke result to validate the harness before scaling. Label comparisons using a mismatched cohort or fallback backend separately; do not blend them into a single ranking or claim measurement from a model card alone.

Output: Matched cohort contract, smoke evidence and reasons to exclude incompatible scores.
