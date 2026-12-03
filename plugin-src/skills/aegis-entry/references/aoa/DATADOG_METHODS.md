# Portable observability and diagnostic methods

Advisory offline adaptations. No vendor tools, credentials, data transfers or runtime commands.

## aoa/evaluator-evidence-boundary

Map each rubric judgment to a field the evaluator actually receives. Mark missing fields unobservable; account for excluded rows and distinguish task error, evaluator error and ambiguity. Change evidence mapping or the rubric for the diagnosed fault, not both at once. Preserve case IDs and compare over the same cases and frozen split. Small or missing holdout slices remain unmeasured.

Output: Evidence-to-rubric map, exclusion counts, error attribution and paired denominator.

## aoa/isolated-replay-slice

From a redacted local trace identify the smallest callable branch that carries the symptom. Pin its actual input and compare at the same boundary. Stub side-effecting connectors and show isolation where actions would occur; a dry-run label is not proof. Remove intentionally stubbed subtrees from both sides of any structural comparison. If a replay remains nondeterministic, distinguish observed run variation from a change effect.

Output: Local boundary and input receipt, mocked effects, aligned comparison and uncertainty.

## aoa/flaky-test-lineage

Group records by stable test identity and matching failure signature. A matching failure on an earlier comparable baseline defeats a new-regression claim based only on changed files. Count distinct impacted runs instead of duplicate log events. Incomplete history stays undetermined; a green retry alone is not a fix. Recommend retry only with a documented transient cause and explicit intended scope.

Output: Lineage classification, compared run IDs, evidence limits and next action; no rerun or quarantine.

## aoa/identity-remap-impact

Before mapping an old identifier to a new one, verify representative local records actually match it. Inventory each consumer by reference type, including readers or filters outside the scanned files. Check overlapping mappings and precedence. Mark unseen consumers unknown rather than safe. After any separately authorized change, validate one representative consumer of each in-scope type.

Output: Old/new identity, consumer impact and conflict matrix, unknowns and evidence required.

## aoa/evidence-window-coverage

Compare the requested audit window and system boundary with the coverage of the available records. Distinguish an empty result from a missing interval, source or outside-scope system. Never promote non-observation to a negative finding over unverified coverage; report covered intervals and unresolved gaps next to any event count.

Output: Coverage inventory, actual observation window, scope exclusions and limits of negative findings.
