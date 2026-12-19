import math

TAG_GAP = 0.2
CELL = 20
PASSES = 12


def collide(a, b):
    return (a.tag.buffer(TAG_GAP).intersects(b.tag)
            or a.tag.intersects(b.leader)
            or a.leader.intersects(b.tag)
            or a.leader.intersects(b.leader))


class PlacedTags:
    def __init__(self, candidates=()):
        self.cells = {}
        for candidate in candidates:
            self.add(candidate)

    def _cells_of(self, candidate):
        tag, leader = candidate.tag.bounds, candidate.leader.bounds
        left = math.floor((min(tag[0], leader[0]) - TAG_GAP) / CELL)
        bottom = math.floor((min(tag[1], leader[1]) - TAG_GAP) / CELL)
        right = math.floor((max(tag[2], leader[2]) + TAG_GAP) / CELL)
        top = math.floor((max(tag[3], leader[3]) + TAG_GAP) / CELL)
        return [(i, j) for i in range(left, right + 1) for j in range(bottom, top + 1)]

    def add(self, candidate):
        for cell in self._cells_of(candidate):
            self.cells.setdefault(cell, {})[candidate.target_id] = candidate

    def _neighbours(self, candidate):
        found = {}
        for cell in self._cells_of(candidate):
            found.update(self.cells.get(cell, {}))
        return found.values()

    def near(self, shape):
        left, bottom, right, top = shape.bounds
        found = {}
        for i in range(math.floor((left - TAG_GAP) / CELL), math.floor((right + TAG_GAP) / CELL) + 1):
            for j in range(math.floor((bottom - TAG_GAP) / CELL), math.floor((top + TAG_GAP) / CELL) + 1):
                found.update(self.cells.get((i, j), {}))
        return found.values()

    def is_free(self, candidate):
        return not any(collide(candidate, other) for other in self._neighbours(candidate))

    def blockers(self, candidate):
        return [other.target_id for other in self._neighbours(candidate) if collide(candidate, other)]

    def first_free(self, candidates):
        return next((c for c in candidates if self.is_free(c)), None)


def quality(chosen):
    return len(chosen), -sum(c.cost for c in chosen)


def place_in_order(pools, order):
    chosen, placed = [], PlacedTags()
    for target_id in order:
        candidate = placed.first_free(pools[target_id])
        if candidate:
            chosen.append(candidate)
            placed.add(candidate)
    return chosen


def fill_gaps(pools, chosen):
    chosen = {c.target_id: c for c in chosen}
    placed = PlacedTags(chosen.values())
    for target_id in sorted(pools.keys() - chosen.keys()):
        for candidate in pools[target_id]:
            blockers = placed.blockers(candidate)
            if len(blockers) > 1:
                continue
            if not blockers:
                chosen[target_id] = candidate
                placed.add(candidate)
                break
            blocker = blockers[0]
            others = [c for c in chosen.values() if c.target_id != blocker]
            moved = PlacedTags(others + [candidate]).first_free(pools[blocker])
            if moved:
                chosen[blocker] = moved
                chosen[target_id] = candidate
                placed = PlacedTags(chosen.values())
                break
    return list(chosen.values())


def choose(pools):
    def fewest_options(target_id):
        return len(pools[target_id]), target_id

    def most_expensive(target_id):
        pool = pools[target_id]
        return len(pool) // 10, -pool[0].cost if pool else 0, target_id

    starts = [place_in_order(pools, sorted(pools, key=key)) for key in (fewest_options, most_expensive)]
    first = fill_gaps(pools, max(starts, key=quality))

    missing = pools.keys() - {c.target_id for c in first}
    priority = {target_id: 5 if target_id in missing else 0 for target_id in pools}
    best = []
    for _ in range(PASSES if missing else 0):
        chosen = place_in_order(pools, sorted(pools, key=lambda t: (-priority[t], *fewest_options(t))))
        for target_id in pools.keys() - {c.target_id for c in chosen}:
            priority[target_id] += 1
        best = max(best, chosen, key=quality)

    return max(first, fill_gaps(pools, best), key=quality)
