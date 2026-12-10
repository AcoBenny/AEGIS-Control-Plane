"""Apply the review-only prospective guidance to the exact EI002 source tree.
No installed plugin changes, host admission, or automatic migration.
"""
import argparse, hashlib, json
from pathlib import Path

ENTRY='skills/aegis-entry/SKILL.md'
REG='skills/aegis-entry/references/UNIFIED_REGISTRY.json'
REF='skills/aegis-entry/references/EI_PROSPECTIVE_ACTIVATION.md'
OLD_ENTRY='4e4d1de1fa9444443a4c2d02938fda6633666d26b10c3e546488daf8d279b75e'
OLD_REG='4720e7722262b2f54714b69575dd13c52c31dbe3e5bdea4ed150ba1d0a3cdd43'
MARK='## Adaptive Context & Semantic Control (GUIDED)'
ADD='''## Execution Integrity (EI1, prospective review-only candidate)

For newly authorized substantial work with declared non-read-only effects, select the existing AAQ `AAQ-HARDENED-1-EI1` policy before consequential action **only after exact candidate admission and scoped owner authorization**. Read [Execution Integrity activation](references/EI_PROSPECTIVE_ACTIVATION.md), freeze effect coverage and exact skill prerequisites in the same owner contract, and retain the original anchor. In this unadmitted draft, only bounded local preparation is eligible; missing prerequisite or unavailable execution evidence is HOLD for the affected work. Routine direct read-only questions stay direct. Historical contracts keep their original policy and source or HOLD; no silent upgrade, downgrade, or retrospective activation. Existing AAQ proof, independence, authority and budget rules remain mandatory. GUIDED is not interception or MEDIATED enforcement.

'''
GUIDE='''# EI1 prospective activation | review-only, DO NOT INSTALL

This candidate is not the installed 0.3.1 Stable. Preserve the Stable release, the historical ACP alias HOLD, five v031 identities and all formal UC01/AAQ decisions. No generic admission, deployment, operational authority, or independent certification is granted here.

## One decision, one existing contract

| Scope | Admission decision |
|---|---|
| Routine direct read-only question | Existing direct path; no forced EI trace or unrelated roles. |
| Exact existing historical contract | Retain its frozen policy, revision, proof and previous checkpoint; never silently migrate. If exact source is unavailable, HOLD. |
| New owner-approved substantial task with declared non-read-only effects | After independent qualification and scoped candidate admission, select AAQ-HARDENED-1-EI1 before executing; if the relevant prerequisites or source cannot be established, HOLD affected work. During review-only development, only authorized isolated preparation is eligible. |

## Use the existing compiler and evidence path

1. Classify real effects and cumulative risk; retain the owner lock, budget, authorization, exact requirements, and independent semantic-review gate for critical changes. Before execution, freeze `aaq.chronology.actions` for every non-read-only task completion gate and `aaq.chronology.skills` with exact logical/physical ID, body SHA-256 and attempt. Prerequisites must already be declared direct or common dependencies. Semantic completeness of the map is an owner/reviewer responsibility, not proven by a hash. Do not list post-execution independent review as preflight.
2. Reuse DCR/HSR and the canonical registry. Load only relevant exact bodies; join real LOADED/APPLIED references and typed output to the same causal trace, and use `aaq_progress` for scoped preparation and `guarded_complete` for acceptance metadata. Reuse existing dynamic/alias receipts; `direct_receipts` only fills a direct/static gap. No second trace or extra controller. If an effect is uncertain, reconcile before another affected write. A changed attempt or pin requires contract reconciliation, not silent replacement.
3. Activity Monitor derives observed references and explicit gaps from that trace. Missing receipt, unclassified effect, stale evidence, or invalid prerequisite remains HOLD; report unknown cost and actual host assurance. READY_FOR_REVIEW is not acceptance, certification or permission to merge. In native ChatGPT this remains GUIDED/MIXED_HOST unless independently proven otherwise. An unavailable local helper does not license fabricated receipts or claims of enforcement. The separate runtime pilot is needed to mediate all in-scope effects.

## Review boundary

The new guidance is bound to the changed physical coordinator body in this draft; the historical `aegis-control-plane/aegis-entry` alias keeps null review_ref and is not admitted. No unchanged skill body or versioned review_ref is repinned. Historical scope notes are retained as history; do not interpret them as review of this changed candidate. Independent semantic review must cover the new entry/registry delta, the three EI002 executable changes, frozen policy/route chronology, current and historical suite boundaries, and real limitations of caller-supplied traces before admission. Do not update Stable or automatically deploy this source tree.
'''

def sha(data):return hashlib.sha256(data).hexdigest()
def once(s,old,new):
    if s.count(old)!=1:raise ValueError('source anchor mismatch: '+old[:90])
    return s.replace(old,new,1)

def apply(root):
    root=Path(root).resolve()
    entry=root/ENTRY;reg=root/REG;ref=root/REF
    if sha(entry.read_bytes())!=OLD_ENTRY or sha(reg.read_bytes())!=OLD_REG or ref.exists():raise ValueError('exact unmodified EI002 entry/registry required')
    m=json.loads((root/'plugin.json').read_text());assert m['name']=='aegis-unified' and m['version']=='0.3.1'
    if not (root/'skills/aegis-entry/scripts/routing_integrity.py').is_file():raise ValueError('missing runtime')
    body=once(entry.read_text(),MARK,ADD+MARK).encode('utf-8');new_hash=sha(body)
    before=reg.read_text();after=once(before,'"revision": "'+OLD_ENTRY+'"','"revision": "'+new_hash+'"')
    after=once(after,'"status": "OWNER_ACCEPTED_STABLE_GUIDED"','"status": "EI003_REVIEW_ONLY_NOT_RELEASE"')
    old=json.loads(before);new=json.loads(after)
    row=next(e for e in new['entries'] if e['id']=='aegis-control-plane/aegis-entry')
    assert row['review_ref'] is None and row['physical_id']=='aegis-unified/aegis-entry' and row['revision']==new_hash
    assert len(old['entries'])==len(new['entries'])==33
    assert sum(a!=b for a,b in zip(old['entries'],new['entries']))==1
    assert all(a==b for a,b in zip(old['entries'],new['entries']) if a['id']!=row['id'])
    for e in new['entries']:
        if e['id']!=row['id']:assert sha((root/e['path']).read_bytes())==e['revision'],e['id']
    entry.write_bytes(body);reg.write_bytes(after.encode('utf-8'));ref.write_bytes(GUIDE.encode('utf-8'))
    print(json.dumps({'status':'REVIEW_ONLY_NOT_RELEASE','entry_sha256':new_hash,'registry_sha256':sha(reg.read_bytes()),'reference_sha256':sha(ref.read_bytes()),'changed_registry_rows':1,'historical_alias_review_ref':None,'qualification':'NOT_GRANTED'},sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True);a=p.parse_args();apply(a.root)
