# AEGIS Control Plane

Web-first, model-agnostic AI governance, intelligent skill routing, controlled execution and evidence-driven development.

**Status: portable governance prototype; hosted Web integration not deployed.** AEGIS separates model proposals, executable policy decisions, trusted observations and owner-controlled acceptance. It does not claim to intercept arbitrary ChatGPT tool calls.

- [Architecture and research](docs/BLUEPRINT.md)
- [Mission Control / active handoff](docs/MISSION_CONTROL.md)
- [AEGIS-002 runtime probe, evidence and limitations](docs/AEGIS-002.md)
- [Capability catalog](registry/catalog.json)
- [AEGIS-001 historical evidence](labs/concept-001/EVIDENCE.md)

Run the isolated demo (Python standard library):
```sh
cd core
python -m unittest -v
python probe.py probe fixture.db
python probe.py receipts fixture.db public-fixture
```
Router example:
```sh
python probe.py route bugfix "bug code test" --available skill_reader test_runtime
```
Availability flags are prototype inputs, not verified permissions. Missing review remains BLOCKED. No external actions or global tool interception. Keep private profiles, credentials and live databases outside this public repository.
