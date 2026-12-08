"""Deterministic package preflight. Does not run or benchmark language models."""
from pathlib import Path
import json
import sys
try:
    import yaml
except ImportError:
    print("Need PyYAML for YAML validation: python -m pip install pyyaml")
    sys.exit(2)

root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/"plugin.json").read_text(encoding="utf-8"))
assert manifest["$schema"]=="https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
assert manifest["name"]==root.name
assert manifest["version"]=="0.1.0"
assert len(manifest["extensions"]["com.openai"]["interface"]["shortDescription"])<=30
expected={"prompt-architect", "docs-intelligence", "architecture-visualizer"}
for name in expected:
    skill=(root/"skills"/name/"SKILL.md").read_text(encoding="utf-8")
    assert skill.startswith("---\n"), name
    fm=yaml.safe_load(skill.split("---",2)[1]);assert fm["name"]==name and fm["description"]
    agent=yaml.safe_load((root/"skills"/name/"agents"/"openai.yaml").read_text(encoding="utf-8"))
    assert agent["policy"]["allow_implicit_invocation"] is True
    assert agent["interface"]["default_prompt"]
    assert "never" in skill.lower(), name
s=(root/"skills"/"prompt-architect"/"SKILL.md").read_text().lower()
for token in ("verbatim", "blocker", "safe_default", "acceptance", "research", "do not re-ask", "no automatic destructive"):
    assert token in s, token
s=(root/"skills"/"docs-intelligence"/"SKILL.md").read_text().lower()
for token in ("version", "official", "unverified", "license", "installation"):
    assert token in s, token
s=(root/"skills"/"architecture-visualizer"/"SKILL.md").read_text().lower()
for token in ("mermaid", "trust", "editable", "live tldraw", "sources"):
    assert token in s, token
cases=json.loads((root/"qa"/"test-scenarios.json").read_text(encoding="utf-8"))
assert len(cases)>=10
assert len(set(x["id"] for x in cases))==len(cases)
assert {"positive", "negative", "adversarial"}<=set(x["type"] for x in cases)
for c in cases:assert c["task"] and c["expected"] and c["skill"] in expected
print(f"PASS: manifest + {len(expected)} skill schemas + {len(cases)} documented scenarios")
print("LIMIT: scenario behaviors NOT run against a model; no external tools or live canvas were tested")
