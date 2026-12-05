import copy
import unittest
from review_delta import impact, pulse


def diff(changes, complete=True):
    return dict(base='a'*40, head='b'*40, inventory_complete=complete, changes=changes,
                rules=[dict(prefix='src',obligations=['R-build']),dict(prefix='src/ui',obligations=['R-render'])])


def row(ident, digest='a'*64, published='2026-11-20', observed='2026-12-04', state='INSPECTED'):
    return dict(id=ident,digest=digest,published=published,observed=observed,state=state)


def research(previous,current):
    return dict(as_of='2026-12-04',window_days=30,previous=previous,current=current)


class ReviewDeltaTests(unittest.TestCase):
    def test_exact_and_nested_prefix(self):
        x=impact(diff([dict(status='M',paths=['src/ui/a.js'])])); self.assertEqual(x['affected'],['R-build','R-render'])
    def test_prefix_boundary(self):
        x=impact(diff([dict(status='A',paths=['src-other/a'])])); self.assertEqual(x['unknown'],['src-other/a'])
    def test_rename_both_sides(self):
        x=impact(diff([dict(status='R',paths=['src/ui/old','other/new'])])); self.assertEqual(x['affected'],['R-build','R-render']); self.assertEqual(x['unknown'],['other/new'])
    def test_copy_both_sides(self):
        self.assertEqual(len(impact(diff([dict(status='C',paths=['src/a','src/b'])]))['entries']),2)
    def test_partial_inventory(self):
        self.assertEqual(impact(diff([],False))['status'],'REVIEW_REQUIRED')
    def test_empty_never_accepts(self):
        x=impact(diff([])); self.assertEqual(x['acceptance'],'NOT_RUN'); self.assertFalse(x['waives_obligations'])
    def test_invalid_pin(self):
        d=diff([]); d['base']='HEAD'; self.assertRaises(ValueError,impact,d)
    def test_bad_path(self):
        for p in ['../x','/src/x','src//x','C:/x','src\\x']:
            with self.subTest(p=p): self.assertRaises(ValueError,impact,diff([dict(status='M',paths=[p])]))
    def test_bad_rename(self):
        self.assertRaises(ValueError,impact,diff([dict(status='R',paths=['src/a'])]))
    def test_unknown_status(self):
        self.assertRaises(ValueError,impact,diff([dict(status='?',paths=['src/a'])]))
    def test_unchanged(self):
        self.assertEqual(pulse(research([row('a')],[row('a')]))['sources'][0]['status'],'UNCHANGED_BYTES')
    def test_changed(self):
        self.assertEqual(pulse(research([row('a')],[row('a','b'*64)]))['sources'][0]['status'],'CHANGED_REVIEW')
    def test_new_unknown_date(self):
        x=pulse(research([],[row('a',published=None)]))['sources'][0]; self.assertEqual(x['status'],'NEW_INSPECTED'); self.assertEqual(x['publication_recency'],'UNKNOWN')
    def test_blocked_not_removed(self):
        x=pulse(research([row('a')],[row('a',digest=None,state='BLOCKED')]))['sources'][0]; self.assertEqual(x['status'],'HOLD_UNINSPECTED')
    def test_not_reobserved(self):
        self.assertEqual(pulse(research([row('a')],[]))['sources'][0]['status'],'NOT_REOBSERVED')
    def test_stale(self):
        self.assertEqual(pulse(research([row('a')],[row('a',observed='2026-12-01')]))['sources'][0]['status'],'STALE_OBSERVATION')
    def test_window(self):
        x=pulse(research([],[row('a',published='2026-11-04'),row('b',published='2026-11-05')]))['sources']; self.assertEqual([r['publication_recency'] for r in x],['OLDER','IN_WINDOW'])
    def test_future_date(self):
        self.assertRaises(ValueError,pulse,research([],[row('a',published='2026-12-05')]))
    def test_future_observation(self):
        self.assertRaises(ValueError,pulse,research([],[row('a',observed='2026-12-05')]))
    def test_duplicate_identity(self):
        self.assertRaises(ValueError,pulse,research([],[row('a'),row('a')]))
    def test_uninspected_digest(self):
        self.assertRaises(ValueError,pulse,research([],[row('a',state='FAILED')]))
    def test_never_waives(self):
        x=pulse(research([],[])); self.assertFalse(x['waives_obligations']); self.assertEqual(x['acceptance'],'NOT_RUN')


if __name__=='__main__': unittest.main()
