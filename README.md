# AEGIS Control Plane

Web-first, model-agnostic AI governance, intelligent skill routing, controlled execution and evidence-driven development.

**Status: private guided Web Entry 0.1.7; unified offline arsenal selector and adaptive prompt controls. Native ChatGPT tool interception and independent semantic improvement remain unvalidated.** AEGIS separates model proposals, executable policy decisions, trusted observations and owner-controlled acceptance. It does not claim to intercept arbitrary ChatGPT tool calls.

- [Architecture](docs/BLUEPRINT.md)
- [Mission Control](docs/MISSION_CONTROL.md)
- [AEGIS-004 evidence and limitations](docs/AEGIS-004.md)
- [Comparative evaluation plan](docs/BENCHMARK.md)
- [Capability catalog](registry/catalog.json)
- [Public plugin source](plugin-src/README.md)

Run the isolated demo from core/ using Python standard library:
```sh
python pilot.py init <scratch-state> --anchor <separate-anchor.db>
python pilot.py execute <scratch-state> --anchor <separate-anchor.db> --value wrong
python pilot.py execute <scratch-state> --anchor <separate-anchor.db>
python pilot.py status <scratch-state> --anchor <separate-anchor.db>
```
A separately trusted latest checkpoint can be supplied via --expect-checkpoint; a matching rollback of both files is otherwise undetectable. Only local synthetic effects. No production authorization or independent review claim. Keep private profiles, credentials, keys and live databases outside this public repository.
