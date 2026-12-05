import unittest
from concurrent_guard import assess_update

A='a'*64; B='b'*64; C='c'*64; D='d'*64
BASE={'router.py':A,'guardian.py':B,'manifest.json':C}

def check(current=None, proposed=None, **kw):
    args=dict(base=BASE,current=BASE if current is None else current,
              proposed={'router.py':D} if proposed is None else proposed,
              approved_paths=['router.py'],expected_head='r1',observed_head='r1',
              expected_release='v1',observed_release='v1',inventory_complete=True)
    args.update(kw)
    return assess_update(**args)

class ConcurrentGuard(unittest.TestCase):
    def test_clean(self):
        r=check(); self.assertEqual(r['status'],'READY_FOR_GUARDED_WRITE'); self.assertEqual(r['target'],dict(BASE,**{'router.py':D}))
    def test_branch_moved(self):
        self.assertEqual(check(observed_head='r2')['status'],'RECONCILE_REQUIRED')
    def test_release_moved(self):
        self.assertEqual(check(observed_release='v2')['status'],'RECONCILE_REQUIRED')
    def test_disjoint_changes_preserved_but_recheck(self):
        r=check(current=dict(BASE,**{'guardian.py':D}),observed_head='r2')
        self.assertEqual(r['status'],'RECONCILE_REQUIRED'); self.assertEqual(r['conflicts'],[]); self.assertEqual(r['target']['guardian.py'],D)
    def test_overlap_conflict(self):
        r=check(current=dict(BASE,**{'router.py':B}));self.assertEqual(r['conflicts'],['router.py']);self.assertEqual(r['status'],'RECONCILE_REQUIRED');self.assertIsNone(r['target'])
    def test_same_change_not_conflict(self):
        r=check(current=dict(BASE,**{'router.py':D}));self.assertEqual(r['conflicts'],[]);self.assertEqual(r['status'],'RECONCILE_REQUIRED')
    def test_unapproved_change(self):
        r=check(proposed={'guardian.py':D});self.assertEqual(r['status'],'HOLD');self.assertEqual(r['unapproved'],['guardian.py'])
    def test_delete_is_explicit(self):
        r=check(proposed={'router.py':None});self.assertNotIn('router.py',r['target']);self.assertIn('guardian.py',r['target'])
    def test_incomplete_inventory(self):
        self.assertEqual(check(inventory_complete=False)['status'],'HOLD')
    def test_invalid_inputs(self):
        for p in ({'../secret':A},{'router.py':'invalid'},{'/absolute':A},{'a\\b':A}):
            with self.subTest(p=p),self.assertRaises(ValueError):check(proposed=p)
    def test_unknown_revision(self):
        self.assertEqual(check(observed_head=None)['status'],'HOLD')
    def test_no_authority(self):
        self.assertEqual(check()['assurance'],'CALLER_OBSERVATIONS_ADVISORY');self.assertFalse(check()['writes_performed'])
