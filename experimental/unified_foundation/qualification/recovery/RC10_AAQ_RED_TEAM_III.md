# RC10 AAQ | Red Team III

Date: 2026-12-09. Implementer-side adversarial review; not independent qualification.
GitHub continuity: AcoBenny/AEGIS-Control-Plane, feat/aegis-unified-foundation, head a9e9c7f1dc56a20e1f7a1b980f2ea77514b251cf. Read MISSION_CONTROL.md, RECOVERY_MANIFEST.json, RC10_TEST_SUMMARY.json and the RC10.patch hunk inventory from that commit. Local full archive SHA-256 independently computed in this run and matched the remote manifest: 5c43b8d4c9c05905d14a0787cc35cb1219e0b3ea875eb606f998908e4c87b0a0. Local RC10.patch SHA-256 also matched the remote manifest: f542970cc8205524325b63569c714cd52b7dfb8d677e2d4dcbe17f42d2df49b5. Extracted into a fresh temporary directory. Historical regression suite not rerun. No code change, deployment, GitHub write or CI dispatch performed in this review.

## RT3-01 — Historical revalidation lost on replay (HIGH, R08/R09)

Confirmed in `skills/aegis-entry/scripts/cognitive_guardian.py` lines 48–105. The replay evaluates each earlier verify/PROGRESS against the single current observation per gate (lines 91–97). `checkpoint()` invokes the same replay without any observations (104). Thus a previously valid revalidation cannot be recognized during checkpoint replay; a subsequent polling cycle can hit the prior cycle's limit. A replacement current observation also invalidates the historical digest comparison. This is a legitimate-progress blocker, not just the previously disclosed need for an external anchor.

Actual output from the reproduction with the retained count=4 checkpoint:
```
first cycle ('READY_FOR_REVIEW', 'STOP_READY_FOR_REVIEW')
retained anchor count: 4
new poll: ('BLOCKED', 'HOLD_AAQ_CONTRARY_TRACE')
checkpoint failure: AAQ polling bound reached; reconcile actual status
new proof with retained latest available checkpoint: ('BLOCKED', 'HOLD_INVALID_TRACE')
```
The new poll is correctly unresolved; the incorrect part is that the checkpoint cannot retain the valid new event, and a fresh causally bound proof cannot reconcile it. The original observation and new observation have different hashes and are bound to different verification events. The last proof uses the other frozen strategy, so this is not an exhausted equivalent-attempt retry.

Proposed narrow fix: retain exact historical revalidation observations in the existing trace/receipt envelope or a referenced, independently retained evidence mapping; replay each verification against its own immutable record and bind the current observation to the latest eligible record. Use the same validator for checkpoint and acceptance. Keep cumulative strategy budgets, causal parents and actual latest externally retained anchor; scope poll limit to unresolved episode, reset only after valid revalidation. No automatic PASS or fabricated history. Regression: two legitimate cycles with different proof digests, checkpoint after each event; current stale proof, missing historical proof, digest mismatch, or unlinked contrary event must remain HOLD. Do not waive outstanding failures to restore continuity.

## RT3-02 — Invalid reviewer principal and trust-list membership (HIGH, R01/R02/R05)

Confirmed in `skills/aegis-entry/scripts/discovery.py` lines 103–117; `unified_runtime.py` lines 72–97; `strategy.py` lines 45–51. `_check_completion` uses membership in caller-supplied trusted_sources with no strict identity/type check. `canonical_principal()` returns None for blank/non-string identity, but the AAQ check only tests whether that value belongs to the implementer set. A string supplied as trusted_sources uses substring membership instead of exact principal membership.

Actual new local synthetic fixtures: with otherwise valid metadata and the required genesis anchor, all five cases yielded READY_FOR_REVIEW / STOP_READY_FOR_REVIEW:

| reviewer source | supplied trusted_sources |
|---|---|
| empty string | valid list plus empty string |
| whitespace | valid list plus whitespace |
| integer 17 | valid list plus integer 17 |
| `view` | string `reviewer,executor,author` |
| empty string | string `reviewer,executor,author` |

Proposed narrow fix: require explicit collection of nonblank typed canonical principal identifiers; reject scalar strings, malformed entries and ambiguous identities, use exact membership (not substring); require canonical reviewer and implementer identity, apply canonical exclusion for every implementer in the locked plan, and fail closed at AAQ entry before recommending preparation. Preserve external identity/separation authentication requirement. Regression: all five malformed inputs BLOCKED; exact valid reviewer passes only metadata gate; known implementer, case/whitespace variants, and ambiguous identity remain BLOCKED. No claim of actual external authentication.

## Decision and stop boundary

Two material findings; both reproducible on exact candidate. Neither reproduces final certification, operational authority, or a real ChatGPT-host effect. Do not admit RC10 as hardened; historical UC01 HOLD remains, RC8 remains last previously observed active release (not re-probed in this audit), Stable untouched. Repair only these two defects, test their negative and legitimate positive boundary cases plus affected regression modules, then stop unchanged-source red-team loops unless a new material observation warrants them. Independent exact-revision review and genuine host qualification remain separate. This report is local; it can be committed as a redacted audit artifact in the next authorized experimental batch.