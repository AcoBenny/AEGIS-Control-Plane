# Public Web Entry source
Version 0.1.2. Manifest and skill are the public source; account ingestion may add private owner metadata. Do not copy private account metadata into Git.

To build a single standalone plugin archive, copy plugin-src/plugin.json and plugin-src/skills to a fresh staging directory, then copy core/core.py, core/governed.py, core/runtime.py, core/pilot.py and core/routes.json to staging/skills/aegis-entry/scripts/. Zip the staging contents at archive root (exclude this README). The canonical Python files live in core; do not maintain a second copy in this repo. Verify manifests and script hashes before saving an update to the existing private plugin. No remote endpoint or hook is declared. Selecting the skill is guided unless a real runtime is demonstrated.
