# AEGIS-033 | Canonical evidence and fresh handoff review
Plan frozen on rc.9 at 5c1b4bcbc135230348f13adcc54dca4d5c0f7b21:
1. Reproduce duplicate admissions under renamed identical bytes and the legacy unreviewed packet path.
2. Keep ref IDs as pointers, deduplicate per obligation using a coordinator-verified SHA-256, and make structured review the sole public packet-producing path. Recheck the exact previously recorded recommendation with current context, dependency and recipient scope; don't increment the counter.
3. Re-run local regressions and package smoke; no host dispatch, account plugin update, new runtime or dependency.

DRP + ARD: the rc.9 probe changed the question from renaming a gap to renaming its evidence. [OCI Content Descriptors](https://github.com/opencontainers/image-spec/blob/main/descriptor.md#digests) shows why bytes, not a handle, identify content. [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts#when-approval-lives-outside-the-graph) recommends checking current scope after resuming. ACP adapts only those two ideas: exact content equality and a fresh coordinator recheck. Neither mechanism authenticates observations or automatically launches an agent. Semantically equivalent but differently encoded data still requires coordinator judgment.

## Candidate rc.10
- Dedup is scoped to the same frozen obligation and exact verified receipt bytes. Two names for the same bytes consume one admission. Missing or unverified coordinates cannot drive a packet. Keep scope and provenance checking separate; byte identity does not authorize sharing.
- The legacy public helper returns REVIEW_REQUIRED instead of a packet. A structured review binds the snapshot, scoped recipient, assignment, and fingerprints of all packet inputs. A second call with fresh observations and recheck:true must match the recorded draft; it does not consume another round. Stale replacement, denied permissions or an unmet dependency return no packet.
- The two-admission history remains coordinator-maintained; nonempty rc.9 history needs verified migration with preserved count, not a reset. There is still no dispatch, self-expiring approval, persistent host enforcement, semantic dedup, native ChatGPT test or model comparison.

## Verified
Five new tests went failing-to-passing. Full current suite: 342/342 PASS. Extracted 76-file ZIP: byte agreement, 10 CLI starts, seven fresh feedback cases. The package smoke used real bytes copied under a new filename and changed an allowed input in place before rechecking. Exact evidence is in evidence/aegis-033. Stable and private test identity remain unchanged.
