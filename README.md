# AEGIS Control Plane

Web-first, model-agnostic AI governance, intelligent skill routing, controlled execution and evidence-driven development.

**Status: private guided Web Entry saved; portable local gated fixture verified. Hosted Web enforcement not deployed.** AEGIS separates model proposals, executable policy decisions, trusted observations and owner-controlled acceptance. It does not claim to intercept arbitrary ChatGPT tool calls.

- [Architecture](docs/BLUEPRINT.md)
- [Mission Control](docs/MISSION_CONTROL.md)
- [AEGIS-003 evidence and limitations](docs/AEGIS-003.md)
- [AEGIS-002](docs/AEGIS-002.md)
- [Capability catalog](registry/catalog.json)
- [Public plugin source](plugin-src/README.md)

Run the isolated demo from core/ using Python standard library:
```sh
python pilot.py init <new-scratch-dir>
python pilot.py execute <scratch-dir> --value wrong
python pilot.py execute <scratch-dir>
python pilot.py status <scratch-dir>
```
Only local synthetic effects. No production authorization or independent review claim. Keep private profiles, credentials, keys and live databases outside this public repository.
