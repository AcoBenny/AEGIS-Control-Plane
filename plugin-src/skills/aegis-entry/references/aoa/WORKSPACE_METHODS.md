# Portable collaboration boundary methods

Original advisory adaptations; no Workspace access, identity, authorization, remote reads, sharing, writes or sending.

## aoa/outbound-audience-delta

Resolve the effective recipients for a proposed reply, forward, or notification. Compare the final To, Cc and Bcc sets against the approved audience; make additions, removals, inherited recipients and hidden recipients visible to the authorized reviewer. Preserve the separate approval boundary for the exact audience, text and attachments. Explicitly account for original attachments that a forward may include by default. A known thread or group is not consent to contact everyone. Cite the source revision, file and line range for default, inherited and conditional behavior. If a locator or behavior is unknown, record that gap instead of presenting it as verified.

Output: Frozen audience delta with source anchors and review requirement; no send.

## aoa/access-notice-separation

Resolve the exact artifact and effective target audience, including inherited access and indirect links. Record the least access needed separately from any proposed notification. Independently validate the intended scope and approval for each effect. If a previous effect is partial or uncertain, reconcile actual access before claiming completion or proposing a retry. A calendar invitation is not file-sharing approval.

Output: Access and notice matrix, idempotent reconciliation plan and redacted evidence scope; no mutation.

## aoa/derived-context-transfer

Map each needed input field to a destination field before creating any derived brief, task or document. Keep stable source references where the destination audience can access them; otherwise mark the dependency unavailable, rather than copying all source material. Explicitly decide whether subject, body, snippet and attachments are needed and authorized for that audience. Return a local preview with omissions noted.

Output: Field-to-destination map, retained references, audience proof and local preview only.

## aoa/row-to-effect-reconciliation

Freeze the input range and its revision. Assign a stable identity to each intended action and include normalized time or target data where it affects the result. Surface duplicate, ambiguous and incomplete rows before any separately approved commit. After a partial attempt, map confirmed, failed and uncertain outcomes back to input identities before proposing any retry; do not infer completion from an aggregate count.

Output: Row-to-effect preview plus per-row reconciliation and duplicate holds; no batch execution.
