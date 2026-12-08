"""SDA-002 experimental overlay; retain all frozen gates and skill identities."""
import argparse
import json
from pathlib import Path
from build_cognitive_candidate import stage, pack
from build_public_candidate import patch, sha, desc

GROUPS = {
    'coordination': ('ACP HSR/DCR', 'agent-router', 'Project presets, ANRE source/field/terminology/option gates, Precision bridge, QA roles'),
    'context': ('ACP Adaptive Context', 'context-budget-optimizer', 'Dependency-impact invalidation, ambiguity rings, protected exact context'),
    'handoff': ('ACP existing checkpoint', 'project-handoff', 'Branch/file/test readback, portable checkpoint, NOT_RUN distinctions'),
    'research': ('DRP/ARD', 'research-evidence-triangulation', 'Falsifiable claim matrix, causal context, contrary evidence, minimum-disclosure tests'),
    'contract': ('ACP strategy', 'task-contract-planner', 'Reverse-engineered deliverable, minimal demonstrable milestone, explicit exclusions'),
    'acceptance': ('ACP frozen acceptance', 'qa-evidence-gate', 'Native tests, links/artifacts, ANRE negative gates, independent review'),
}


def policy():
    lines = ['# SDA-002 | Single generic workflow owner', '',
             'Use the existing ACP contract, route, budget, journal and evidence gates. This is a GUIDED ownership boundary, not a second router or an acceptance mechanism.', '',
             '| Generic output | Primary owner | Avengers specialist | Distinct contribution |', '|---|---|---|---|']
    for key, (owner, skill, delta) in GROUPS.items():
        lines.append(f'| {key} | {owner} | avengers-asamble/{skill} | {delta} |')
    lines += ['', 'Before starting a generic step, identify its exact output, scope, revision, prerequisites and evidence requirement. If a valid inspected result already covers that same output, reuse it through the existing ACP evidence procedure; do not execute a second generic workflow or make a second checkpoint. Apply the specialist contribution when its trigger is met. Distinct outputs or changed scope, source, revision, evidence, prerequisites, or uncertainty reopen only affected work.', '',
              'Never suppress a mandatory gate, exact user pin, independent reviewer, blocked capability, distinct proof kind, physical activation receipt, or domain-specific test. Load the actual required skill body, including a pinned specialist, and apply all applicable unique obligations. Do not equate reuse with activation or independent verification. If the owner cannot perform an obligation, retain HOLD or use the existing reviewed fallback route. No automatic equivalence, alias approval, or skill deletion.', '',
              'The coordinator uses this boundary once per substantial task. Precision Lab remains the owner of its distinct editable diagram, version-specific documentation or requirements-engineering output when selected; do not run a parallel generic contract or research cycle. All 33 identities and 28 static profiles remain.']
    return '\n'.join(lines) + '\n'


def build(repo, out):
    out = Path(out)
    reg = stage(repo, out)
    refs = out/'skills/aegis-entry/references'
    (refs/'SDA_OWNERSHIP.md').write_text(policy(), encoding='utf-8')
    entry = out/'skills/aegis-entry/SKILL.md'
    with entry.open('a', encoding='utf-8') as f:
        f.write('\n\n## SDA-002 experimental ownership boundary\nUse references/SDA_OWNERSHIP.md for substantial work. One generic output has one primary owner; merge distinct specialist contributions, not whole redundant workflows. Reuse inspected applicable evidence only. Keep all frozen obligations, exact pins, independent QA and physical receipts. This does not certify equivalent skill bodies or permit deleting them.\n')
    strategy = out/'skills/aegis-entry/scripts/strategy.py'
    patch(strategy, "        output['cognitive_guardian']={'mode':'GUIDED_OBSERVATIONS_ONLY','method':'references/COGNITIVE_GUARDIAN.md','auto_execution':False}",
          "        output['cognitive_guardian']={'mode':'GUIDED_OBSERVATIONS_ONLY','method':'references/COGNITIVE_GUARDIAN.md','auto_execution':False}\n        if phase in ('pre','execute','correct'):\n            output['ownership_policy']='references/SDA_OWNERSHIP.md'\n            output['directive']+=' Reuse one generic owner per exact output; apply distinct required specialist contributions, preserve pins, proof and independent review.'")
    for name in ('plugin.json', '.codex-plugin/plugin.json'):
        p = out/name
        data = json.loads(p.read_text())
        data['version'] = '0.3.0-rc.2'
        p.write_text(json.dumps(data, indent=2)+'\n')
    patch(out/'qa/precision_preflight.py', 'assert manifest["version"]=="0.3.0-rc.1"', 'assert manifest["version"]=="0.3.0-rc.2"')
    row = next(e for e in reg['entries'] if e['id']=='aegis-control-plane/aegis-entry')
    row.update(revision=sha(entry), description=desc(entry), review_ref=None)
    reg['ownership_boundary']={'status':'GUIDED_EXPERIMENTAL','groups':list(GROUPS),'reference':'SDA_OWNERSHIP.md','auto_suppression':False,'performance':'NOT_RUN'}
    (refs/'UNIFIED_REGISTRY.json').write_text(json.dumps(reg,indent=2)+'\n')
    return reg


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--out',required=True);p.add_argument('--archive');a=p.parse_args()
    build(a.repo,a.out)
    if a.archive: print(json.dumps(pack(a.out,a.archive),sort_keys=True))
