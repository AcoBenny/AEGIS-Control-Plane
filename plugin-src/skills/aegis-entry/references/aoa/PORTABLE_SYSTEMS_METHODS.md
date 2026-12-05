# Portable system design and verification methods

Original advisory adaptations. No vendor runtime, cloud provisioning, SDK, credentials, deployment or installation is required.

## aoa/native-host-handoff

Compare an isolated feature artifact with sources built into the existing host. Identify who owns navigation, release cadence and lifecycle before choosing. Exercise the actual release host offline: open with input, return a result, dismiss, reopen with fresh input and check listener cleanup. A stand-alone feature preview is not host proof.

Output: Host ownership decision and release-host lifecycle receipt.

## aoa/update-eligibility-matrix

Separate installed build identity and embedded channel from server-side routing and candidate runtime compatibility. Make a platform-by-runtime eligibility table with at least one expected match and mismatch. If native capabilities changed, mark the data-only update ineligible. Scope approval to the actual destination; no publishing or channel change is implied.

Output: Installed-build eligibility matrix with explicit incompatible rows and target identity.

## aoa/stale-content-recovery

Separate initial loading, a resolved empty result, background refresh failure with cached content, and unhydrated persisted state. Preserve entered values on save failure and avoid duplicate submits; clear only on a verified success. Exercise offline open, reconnect, failed save and retry as one observed user journey.

Output: Hydration and refresh state table with draft-preservation proof.

## aoa/embedded-bridge-contract

For an already approved embedded web surface, define serializable inputs and explicit asynchronous native actions. Keep authority in the native host, deny unlisted actions and validate typed payloads. Test rejected inputs, missing host behavior, closing while a call is pending and ignoring the stale callback after reopening. Do not expand permission or introduce an embedded runtime to use this method.

For event-driven agent UI, bind events to source, run and sequence; detect duplicates, gaps, stale events, and reconnect with authoritative snapshots before applying deltas. Keep permission and durable effect owners native; a terminal UI event cannot prove an authorized effect.

Output: Boundary schema plus invalid, disposed and fresh-instance acceptance receipts.

## aoa/shard-atomicity

List coupled keys and state mutations per invariant; identify which truly require a single partition transaction. Compare co-location by meaningful entity with an explicit cross-partition coordination design. Verify partition distribution and at least a same-partition success, false success across partitions, and lagged-replica read where applicable. Do not infer cross-partition atomicity from batching.

Output: Invariant-to-partition matrix plus state and distribution evidence.

## aoa/connection-load-envelope

Estimate peak connections across concurrent workers rather than per process alone. Compare reuse and bounded request batches, separate connection from operation deadlines, and test saturation and recovery at the intended concurrency. Track command and connection load separately so fewer round trips cannot hide overload.

Output: Connection, concurrency and deadline envelope with saturation observations.

## aoa/turn-trace-receipt

For an authorized local test turn, correlate fetched IDs, the subset actually included, and the final outcome. Record missing spans or lost continuation across owned workers rather than inferring success; use redacted fixture IDs and never carry private trace state to a third party. Do not add a tracing provider merely to run the check.

Output: Redacted turn receipt distinguishing retrieved, used, dropped and unobserved evidence.

## aoa/migration-environment-proof

Rehearse the same migration on a disposable, approved environment with representative schema and synthetic or masked fixtures. Distinguish schema parity from realistic data shape and match the production connection mode where lock or session behavior depends on it. Capture both forward and restore checks before recommending production work. Do not copy production data or apply remotely as part of this method.

Output: Environment parity matrix and scoped migration/restore receipts.

## aoa/artifact-record-pairing

Map artifact bytes and their metadata row to the same environment and lifecycle; store stable scoped references rather than reusable access URLs. Test a write interrupted between object and record, dangling references and orphans, and restoration across both stores. Do not assume one atomic transaction or expose a bearer link.

Output: Artifact/record lifecycle table and drift, failure and restore checks.

## aoa/subscription-session-fence

Bind live subscriptions and renewal to the active session and explicit dataset scope. On session replacement, discard prior rows and pending actions before opening a fresh subscription. Test logout during retry, revocation during renewal, and reconnect with a different identity; do not broaden existing access controls or disable any authorized security policy.

Output: Session transition matrix showing scoped data, cleared stale state and refused renewals.

## aoa/federation-composition-gate

Map entity keys and field ownership per subgraph and locate computed fields whose inputs cross boundaries. Compose the actual candidate schemas against their supported baseline and validate existing dependent operations; a locally valid component is not a composed-schema pass. If the supported validator is unavailable, record the missing proof without remote publication.

Output: Entity and field ownership map with composition and dependent-operation receipts.

## aoa/operation-field-budget

For already authorized operations, name each query or mutation and map each returned field to a consuming behavior. Separate typed variables from operation text; avoid unnecessary nested selections and choose bounded representative payload fixtures. Compare against schema and observed client use, not the mere availability of a field.

Output: Operation-to-field ledger with scoped payload and no-unused-sensitive-field checks.
