"""Synthetic offline learning queue; no external dependencies."""
import hashlib
import json
import random


class Queue:
    def __init__(self, ids, seed, state=None):
        if isinstance(ids, (str, bytes)):
            raise ValueError('invalid pool')
        try:
            self.ids = tuple(ids)
        except TypeError as exc:
            raise ValueError('invalid pool') from exc
        if (not self.ids or any(not isinstance(i, str) or not i for i in self.ids)
                or len(set(self.ids)) != len(self.ids) or type(seed) is not int):
            raise ValueError('invalid pool or seed')
        self.seed = seed
        self.identity = hashlib.sha256(json.dumps([self.ids, seed], ensure_ascii=True,
                                                    separators=(',', ':')).encode()).hexdigest()
        self.position = 0
        if state is not None:
            if (not isinstance(state, dict) or set(state) != {'identity', 'position'}
                    or state['identity'] != self.identity or type(state['position']) is not int
                    or state['position'] < 0):
                raise ValueError('invalid snapshot')
            self.position = state['position']
        self.cycle = None
        self.order = []

    def next(self):
        cycle, offset = divmod(self.position, len(self.ids))
        if cycle != self.cycle:
            self.order = list(self.ids)
            random.Random(f'{self.seed}:{cycle}').shuffle(self.order)
            self.cycle = cycle
        result = self.order[offset]
        self.position += 1
        return result

    def snapshot(self):
        return {'identity': self.identity, 'position': self.position}
