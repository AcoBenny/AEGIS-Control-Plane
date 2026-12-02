# AEGIS Control Plane

Web-first, model-agnostic AI governance, intelligent skill routing, controlled execution and evidence-driven development.

**Status: experimental concept baseline, not deployed.** AEGIS separates model proposals, executable policy decisions, trusted observations and owner-controlled acceptance. It does not claim to intercept arbitrary ChatGPT tool calls.

- [Architecture and research](docs/BLUEPRINT.md)
- [Mission Control / active handoff](docs/MISSION_CONTROL.md)
- [Concept Lab evidence](labs/concept-001/EVIDENCE.md)

Reproduce the abstract model tests:
```sh
cd labs/concept-001
python -m unittest -v
```

No external Python dependencies for this lab. Do not use the model as a security boundary. Public core only; keep private project profiles, credentials and sensitive evidence outside this repository.
