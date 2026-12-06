import unittest
from context_guardian import assess, compact, integrity, seal


class ContextGuardianTests(unittest.TestCase):
    def test_local_passive(self):
        self.assertEqual(assess('local', workload_bytes=100, workload_limit=10)['mode'], 'PASSIVE')

    def test_warning_overrides_local(self):
        self.assertEqual(assess('local', warning=True)['action'], 'CHECKPOINT_AND_RECOVER_LOCAL')

    def test_unknown_no_fake_counter(self):
        self.assertEqual(assess('unknown')['risk'], 'UNKNOWN')
        self.assertEqual(assess('web')['action'], 'CHECKPOINT_BEFORE_LARGE_BATCH')

    def test_measured_reserve_and_next_batch(self):
        self.assertEqual(assess('api', used=65, capacity=100, reserve=10, upcoming=5)['risk'], 'ELEVATED')
        self.assertEqual(assess('local', used=80, capacity=100, reserve=10, upcoming=10)['risk'], 'HIGH')
        self.assertEqual(assess('api', used=5, capacity=100)['risk'], 'LOW')

    def test_workload_not_context(self):
        self.assertEqual(assess('web', workload_bytes=50, workload_limit=100)['risk'], 'ELEVATED')
        self.assertEqual(assess('web', workload_bytes=100, workload_limit=100)['basis'], 'WORKLOAD_POLICY_NOT_CONTEXT')
        self.assertEqual(assess('web', workload_bytes=10, workload_limit=100)['risk'], 'LOW')

    def test_compaction_no_false_web_exemption(self):
        self.assertEqual(assess('api', compaction=True)['mode'], 'PASSIVE')
        self.assertEqual(assess('web', compaction=True)['mode'], 'ESTIMATE')
        self.assertEqual(assess('api', compaction=True, used=90, capacity=100, reserve=10)['risk'], 'HIGH')

    def test_next_workload_batch(self):
        self.assertEqual(assess('web', workload_bytes=10, workload_limit=100, upcoming_bytes=90)['risk'], 'HIGH')
        self.assertEqual(assess('web', workload_bytes=10, workload_limit=100, upcoming_bytes=40)['risk'], 'ELEVATED')
        self.assertEqual(assess('local', workload_bytes=10, workload_limit=100, upcoming_bytes=90)['mode'], 'PASSIVE')
        self.assertEqual(assess('local', used=90, capacity=100, reserve=10)['action'], 'CHECKPOINT_AND_RECOVER_LOCAL')
        with self.assertRaises(ValueError):
            assess('web', upcoming_bytes=-1)

    def test_bad_inputs(self):
        for host, kw in [('web', {'used':1}), ('web', {'used':True,'capacity':100}), ('api', {'used':0,'capacity':0}), ('unknown', {'workload_bytes':1}), ('web', {'warning':'yes'}), ('web', {'used':5,'capacity':10,'reserve':10}), ('other', {})]:
            with self.subTest(host=host,kw=kw), self.assertRaises(ValueError):
                assess(host, **kw)

    def test_protected_integrity(self):
        original = {'revision':'r8','permission':'no release','proof_kind':'download','requirements':['A','B'],'budget':0.1}
        digest = seal(original)
        self.assertTrue(integrity(original, dict(original), digest))
        for field in original:
            candidate = dict(original)
            del candidate[field]
            self.assertFalse(integrity(original, candidate, digest))
        self.assertFalse(integrity(original, dict(original, permission='release'), digest))
        self.assertFalse(integrity(original, original, 'wrong'))

    def test_dedup_only_exact_optional(self):
        row = {'kind':'advisory','id':'A','scope':'p','revision':'r1','text':'Review evidence.'}
        protected = dict(row, kind='protected')
        blocks = [row,row,protected,protected,dict(row,revision='r2'),dict(row,scope='q'),dict(row,text='Do not review evidence.')]
        result = compact(blocks)
        self.assertEqual(result['blocks'], [blocks[i] for i in [0,2,3,4,5,6]])
        self.assertEqual(result['removed'], 1)
        self.assertLess(result['output_bytes'],result['input_bytes'])
        self.assertEqual(len(blocks),7)

    def test_bad_block(self):
        with self.assertRaises(ValueError):
            compact([{'kind':'advisory'}])


if __name__ == '__main__':
    unittest.main()
