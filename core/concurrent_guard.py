"""Read-only three-way inventory comparison; no host access or write authority."""
import re

HEX = re.compile(r'[0-9a-f]{64}\Z')

def _path(s):
    return isinstance(s,str) and bool(s) and '\\' not in s and ':' not in s and not any(ord(c)<32 for c in s) and all(part not in ('','.','..') for part in s.split('/'))

def _inventory(obj, *, deletion=False):
    if not isinstance(obj,dict) or len(obj)>20000 or any(not _path(p) or not ((deletion and h is None) or (isinstance(h,str) and HEX.fullmatch(h))) for p,h in obj.items()):
        raise ValueError('invalid inventory')
    return obj

def assess_update(*, base, current, proposed, approved_paths, expected_head, observed_head, expected_release, observed_release, inventory_complete):
    """Use complete reviewed base/current digests and an explicit path->digest/delete delta.
    READY_FOR_GUARDED_WRITE is only a comparison result. Caller must use host CAS,
    reconcile uncertain effects and validate the resulting target before promotion.
    """
    base=_inventory(base); current=_inventory(current); proposed=_inventory(proposed,deletion=True)
    if type(inventory_complete) is not bool or not isinstance(approved_paths,(list,tuple)) or any(not _path(p) for p in approved_paths):
        raise ValueError('invalid approved scope or completeness')
    unapproved=sorted(set(proposed)-set(approved_paths))
    changed=sorted(p for p in set(base)|set(current) if base.get(p)!=current.get(p))
    conflicts=sorted(p for p in proposed if base.get(p)!=current.get(p) and current.get(p)!=proposed[p])
    refs=(expected_head,observed_head,expected_release,observed_release)
    known=all(isinstance(r,str) and bool(r.strip()) and r.upper() not in ('UNKNOWN','NOT_RUN','UNVERIFIED') for r in refs)
    drift=known and (expected_head!=observed_head or expected_release!=observed_release)
    status='HOLD' if not inventory_complete or not known or unapproved else 'RECONCILE_REQUIRED' if changed or conflicts or drift else 'READY_FOR_GUARDED_WRITE'
    target=None
    if not conflicts and not unapproved and inventory_complete and known:
        target=dict(current)
        for p,h in proposed.items():
            if h is None: target.pop(p,None)
            else: target[p]=h
    return {'status':status,'changed':changed,'conflicts':conflicts,'unapproved':unapproved,
            'revision_drift':bool(drift),'target':target,'writes_performed':False,'assurance':'CALLER_OBSERVATIONS_ADVISORY'}
