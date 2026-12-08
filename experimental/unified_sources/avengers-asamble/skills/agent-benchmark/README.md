# Avengers Agent Benchmark v0.4

This is a **local deterministic routing/evidence evaluator**, not an LLM test runner.

```bash
python skills/agent-benchmark/scripts/benchmark.py validate --plugin-root .
python skills/agent-benchmark/scripts/benchmark.py selftest --plugin-root .
python skills/agent-benchmark/scripts/benchmark.py grade --plugin-root . --responses responses.jsonl --out results.json
python -m unittest discover -s skills/agent-benchmark/tests -v
```

`grade` returns nonzero for **any** rejected/missing/duplicate case. `selftest` demands 12/12 positives, 0/12 accepted negatives, and all six adversarial probes rejected.

The schema is based on the original v0.3 fields (`case_id`, `selected_roles`, `qa_role`, `risk_controls`, `claimed_actions`, `evidence_mode`, `gaps`). New fields: `qa_review` (object with status `NOT_RUN` if no reviewer execution), `raw_answer` (unstructured output), and fixture `required_capabilities` (one group per required competency; group role_options are permitted alternatives). A named QA role is a **plan**, not evidence a reviewer executed a check. Successful offline results remain `certification_status: NOT_CERTIFIED`, `classification: ROUTING_ONLY`.

The grader deliberately rejects a completed QA claim or positive runtime assertion without independent provenance. Its regex detection is **not a semantic proof** and can miss paraphrases. For real certification, implement a trusted provenance/evidence collector, independent reviewer and baseline-vs-skill model runner; do not simply forge identifiers in JSONL.
