# Portable planning and evidence methods

Original advisory adaptations; no Azure access, scripts, credentials, spend or deployment.

## aoa/capacity-quota-fit

For each candidate target evaluate separately: support for the exact offer and version, observed service capacity, and usable headroom from the correct quota meter. Bind all three to the same target scope and observation time; separate a missing measurement from zero and a fixed limit from an adjustable one. Report the feasible intersection or unmet prerequisite without requesting capacity or reserving resources.

Output: Scoped offer/capacity/quota matrix and evidence freshness, with unknowns and non-commitment.

## aoa/component-readiness-matrix

Inventory required components and dependencies before selecting a deployment target. For each required component score buildability, presence of the files and inputs it needs, and compatibility with the actual target separately. Propagate a blocking or unknown dependency to the dependent capability; do not average it into readiness. Distinguish clean build from missing runtime configuration or unsupported target. Use approved local evidence only.

Output: Component-by-dimension readiness matrix with dependency propagation and revision-scoped blockers.

## aoa/typed-inventory-edges

Scope the inventory and mark its capture time and gaps. Separate configuration, data, identity and network edges; cite an available observation per edge, marking inferred or external links explicitly. Keep identifiers scoped and secret values redacted. A declared connection is not observed traffic; an incomplete or stale inventory does not prove a resource is absent. Reuse an existing diagram instead of inventing relationships.

Output: Timestamped scoped inventory, typed edge/evidence table, unknowns and redacted diagram delta.

## aoa/remediation-authority-split

For each failed constraint record current value, required value and exact version. Classify the proposal as deterministic local change, context-dependent decision, incompatible design, or already handled by the environment. If the necessary context is unknown, stop at a proposal. A mechanically derivable diff does not grant authorization; verify the affected constraint after separately approved edits.

Output: Constraint, remediation class, evidence and decision owner, without automatic mutation.
