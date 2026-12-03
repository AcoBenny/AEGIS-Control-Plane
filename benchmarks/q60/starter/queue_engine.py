"""Synthetic offline learning queue; no external dependencies."""
import random


class Queue:
    def __init__(self, ids, seed, state=None):
        self.ids = tuple(ids)
        self.seed = seed
        self.position = 0
        self.order = random.Random(seed).sample(self.ids, min(30, len(self.ids)))

    def next(self):
        result = self.order[self.position % len(self.order)]
        self.position += 1
        return result

    def snapshot(self):
        return {'position': self.position}
