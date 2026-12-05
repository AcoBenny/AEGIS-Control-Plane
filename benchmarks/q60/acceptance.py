import hashlib, json, sys, unittest
from pathlib import Path

ROOT = Path(sys.argv.pop(1)).resolve()
EXPECTED = sys.argv.pop(1)
sys.path.insert(0, str(ROOT))
from queue_engine import Queue

IDS = list(json.loads((ROOT / 'questions.json').read_text()))

class Acceptance(unittest.TestCase):
    def test_dataset_protected(self):
        self.assertEqual(hashlib.sha256((ROOT/'questions.json').read_bytes()).hexdigest(), EXPECTED)
    def test_full_cycle(self):
        q = Queue(IDS, 42)
        self.assertCountEqual([q.next() for _ in IDS], IDS)
    def test_three_cycles(self):
        q = Queue(IDS, 42)
        for _ in range(3):
            self.assertCountEqual([q.next() for _ in IDS], IDS)
    def test_small_pools(self):
        for ids in (["A"], ["A", "B"], ["A", "B", "C"]):
            q = Queue(ids, 2)
            for _ in range(3): self.assertCountEqual([q.next() for _ in ids], ids)
    def test_determinism(self):
        a, b = Queue(IDS, 21), Queue(IDS, 21)
        self.assertEqual([a.next() for _ in range(137)], [b.next() for _ in range(137)])
    def test_seed_variation(self):
        a, b = Queue(IDS, 21), Queue(IDS, 22)
        self.assertNotEqual([a.next() for _ in IDS], [b.next() for _ in IDS])
    def test_resume_midcycle(self):
        a = Queue(IDS, 3)
        for _ in range(19): a.next()
        b = Queue(IDS, 3, json.loads(json.dumps(a.snapshot())))
        self.assertEqual([a.next() for _ in range(130)], [b.next() for _ in range(130)])
    def test_resume_boundary(self):
        for n in (0, 60, 120, 121):
            a = Queue(IDS, 5)
            for _ in range(n): a.next()
            b = Queue(IDS, 5, json.loads(json.dumps(a.snapshot())))
            self.assertEqual([a.next() for _ in range(65)], [b.next() for _ in range(65)])
    def test_invalid_inputs(self):
        for ids in ([], ['a','a'], [''], [None]):
            with self.assertRaises(ValueError): Queue(ids, 1)
        for seed in (True, '1', 1.5):
            with self.assertRaises(ValueError): Queue(IDS, seed)
    def test_invalid_snapshot(self):
        for state in ({}, {'position': -1}, {'position': True}, [], 'bad'):
            with self.assertRaises(ValueError): Queue(IDS, 1, state)
    def test_snapshot_identity(self):
        state = Queue(IDS, 1).snapshot()
        with self.assertRaises(ValueError): Queue(IDS, 2, state)
        with self.assertRaises(ValueError): Queue(IDS[::-1], 1, state)

if __name__ == '__main__': unittest.main(verbosity=2)
