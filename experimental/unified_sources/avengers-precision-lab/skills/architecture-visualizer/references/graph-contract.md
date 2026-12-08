# Graph contract v0.1

Node registry: `node_id`, `label`, `role`, `runtime`, `trust_zone`, `origin`, `status`; edge registry: `from`, `to`, `event_or_data`, `direction`, `permission`, `evidence`, `status`. Statuses: `CONFIRMED` (source/verified design), `PROPOSED` (new design), `UNKNOWN` (unresolved).

Stable unique IDs and defined endpoints; evidence references include applicable revision/scope. On revision reuse the authorized graph as an index, update only affected nodes/edges and dependent conclusions, including newly discovered contrary/missing relations. Unknown impact expands inspection; do not silently delete unresolved edges. Revalidate trust boundaries and graph integrity, distinguish stale evidence from current. No fabricated execution. Original drawing fidelity first, explicit changes second; annotate source/diagram mismatch rather than silently changing it.
