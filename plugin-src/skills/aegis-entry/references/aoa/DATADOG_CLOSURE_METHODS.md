# Portable verification-chain and migration methods

Offline advisory adaptations. No vendor execution, credentials, collection or provisioning.

## aoa/signal-stage-receipt

Use the same probe identity and revision to verify intended configuration, configuration applied to the actual process, emission at the producer, collector receipt, and visibility at the intended sink. Check the first unverified handoff before blaming later stages. Record incomplete coverage as unknown; a running process or accepted config is not delivery. Work from approved local or supplied redacted observations only.

Output: Stage-by-stage receipt with probe identity, first unverified edge and next discriminating check.

## aoa/effective-default-parity

Record previous effective behavior, not just explicit config keys, for each in-scope default. Compare both defaults and changed semantics of retained settings; map each difference to an explicit setting, a local behavioral check, or an approved exception. Include relevant privacy, sampling, and degraded-mode behavior. Do not copy all old settings, silently expand collection, or equate a successful compile with parity.

Output: Old effective behavior, new behavior, deliberate exceptions and parity evidence.

## aoa/served-diagnostic-asset

Match a served artifact, its diagnostic counterpart, and a representative event using application scope, build or content identity, and normalized served path. Verify with a local representative event that resolves to the intended artifact, or retain an unverified end-to-end status. Local discovery and an upload receipt do not prove a match. Keep egress and uploads out of this check.

Output: Artifact-to-event join keys, mismatches and evidence of resolution or an explicit hold.
