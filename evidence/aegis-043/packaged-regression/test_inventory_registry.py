"""Packaged regression-only fixture for reviewed inventory batch IDs.
The six names are pinned to public registry blob 16be0e9f7f98ed02d6396b3395f3629178f05d54.
No runtime routing, file discovery, network, or provider execution.
"""
import json
REVIEWS = ("DATADOG_REVIEW.json", "DATADOG_CLOSURE_REVIEW.json", "AZURE_REVIEW.json", "WORKSPACE_REVIEW.json", "EDGE_REVIEW.json", "CATALOG_CLOSURE_REVIEW.json")
def registered_batches(aoa):
    return [row for name in REVIEWS for row in json.loads((aoa/name).read_text(encoding='utf-8'))['records']]
