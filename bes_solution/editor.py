import math

from shapely import LineString, box

from candidates import TAG_CLEARANCE, Candidate, elbow_routes, leader_cost
from placement import PlacedTags, quality

SIDES = ('left', 'right', 'above', 'below')
SLOT_STEP = 0.5
TAG_SPACING = 0.4
COLUMN_OFFSETS = (3, 6, 10, 15, 20, 26, 33, 41, 50, 60, 72, 85)
COLUMN_REACH = 45
ZONE_DISTANCE = 12
NEIGHBOUR_DISTANCES = (0, 4, 8)
MAX_GROUP = 30
EPS = 1e-7


def fine_anchors(element, step=1.5, limit=14):
    points = [tuple(element['anchor'])]
    for segment in element.get('anchorRegion', {}).get('segments', []):
        line = LineString(segment)
        steps = min(limit, max(1, math.ceil(line.length / step)))
        points += [line.interpolate(i / steps, normalized=True).coords[0] for i in range(steps + 1)]
    return list(dict.fromkeys(points))


def side_midpoints(tag):
    left, bottom, right, top = tag.bounds
    x, y = (left + right) / 2, (bottom + top) / 2
    return {'left': (left, y), 'right': (right, y), 'below': (x, bottom), 'above': (x, top)}


class Editor:
    def __init__(self, drawing, placements):
        self.drawing = drawing
        self.tags = {}
        for p in placements:
            element = drawing.elements[p['targetId']]
            leader = LineString(p['leader'])
            contacts = drawing.count_contacts(leader, element['id'])
            (x1, y1), (x2, y2) = leader.coords[0], leader.coords[-1]
            diagonal = abs(x1 - x2) > EPS and abs(y1 - y2) > EPS
            self.tags[element['id']] = Candidate(
                element['id'], drawing.tag_box(element, *p['position']), leader, tuple(p['position']),
                contacts, leader_cost(element, leader, contacts, diagonal))
        self.targets = {e['id']: e for e in drawing.targets()}
        self.history = []

    def missing(self):
        return sorted(self.targets.keys() - self.tags.keys())

    def score(self):
        return quality(list(self.tags.values()))

    def placements(self):
        return [tag.as_placement() for tag in self.tags.values()]

    def zones(self):
        left, zones = self.missing(), []
        while left:
            zone, queue = [], [left.pop(0)]
            while queue:
                current = queue.pop()
                zone.append(current)
                here = self.targets[current]['anchor']
                near = [t for t in left if math.dist(here, self.targets[t]['anchor']) <= ZONE_DISTANCE]
                left = [t for t in left if t not in near]
                queue += near
            zones.append(sorted(zone))
        return sorted(zones, key=lambda zone: (-len(zone), zone))

    def leaders_to(self, element, tag, end, anchors, placed):
        drawing, view = self.drawing, self.drawing.view(element)
        found = []
        for anchor in anchors:
            if math.dist(anchor, end) < EPS:
                continue
            for leader in (LineString([anchor, end]), *elbow_routes(anchor, end)):
                candidate = Candidate(element['id'], tag, leader, tag.bounds[:2], 0, 0)
                if leader.intersection(tag).length > EPS or not placed.is_free(candidate):
                    continue
                if not view.covers(leader) or drawing.touches_annotation(leader):
                    continue
                candidate.contacts = drawing.count_contacts(leader, element['id'])
                diagonal = abs(anchor[0] - end[0]) > EPS and abs(anchor[1] - end[1]) > EPS
                candidate.cost = leader_cost(element, leader, candidate.contacts, diagonal)
                found.append(candidate)
        return sorted(found, key=lambda c: c.cost)

    def tag_fits(self, element, tag):
        return (self.drawing.view(element).covers(tag)
                and not self.drawing.touches_geometry(tag.buffer(TAG_CLEARANCE))
                and not self.drawing.touches_annotation(tag))

    def move_tag(self, target_id, x, y):
        element = self.targets[target_id]
        width, height = self.drawing.tag_size(element)
        tag = self.drawing.tag_box(element, x - width / 2, y - height / 2)
        if not self.tag_fits(element, tag):
            return False, 'the tag would cover geometry, an annotation or leave the viewport'
        others = PlacedTags(t for t in self.tags.values() if t.target_id != target_id)
        options = [c for end in side_midpoints(tag).values()
                   for c in self.leaders_to(element, tag, end, fine_anchors(element), others)]
        if not options:
            return False, 'blocked by neighbouring tags or their leaders'
        choice = min(options, key=lambda c: c.cost)
        return self._accept({**self.tags, target_id: choice})

    def stack_tags(self, target_ids, side):
        group = [self.targets[t] for t in dict.fromkeys(target_ids)]
        kept = {t: tag for t, tag in self.tags.items() if t not in set(target_ids)}
        best = None
        for offset in COLUMN_OFFSETS:
            column = self._column(group, side, offset, kept)
            if column and (best is None or quality(column) > quality(best)):
                best = column
        if not best:
            return False, 'no free column on this side'
        return self._accept({**kept, **{c.target_id: c for c in best}})

    def _column(self, group, side, offset, kept):
        anchors = {e['id']: fine_anchors(e) for e in group}
        xs = [p[0] for points in anchors.values() for p in points]
        ys = [p[1] for points in anchors.values() for p in points]
        sizes = [self.drawing.tag_size(e) for e in group]
        width, height = max(w for w, _ in sizes), max(h for _, h in sizes)
        placed_before = PlacedTags(kept.values())

        sideways = side in ('left', 'right')
        low, high = (min(ys), max(ys)) if sideways else (min(xs), max(xs))
        pitch = (height if sideways else width) + TAG_SPACING
        slots, position = [], low - COLUMN_REACH
        while position <= high + COLUMN_REACH:
            if side == 'right':
                corner = (max(xs) + offset, position)
            elif side == 'left':
                corner = (min(xs) - offset - width, position)
            elif side == 'above':
                corner = (position, max(ys) + offset)
            else:
                corner = (position, min(ys) - offset - height)
            spot = box(*corner, corner[0] + width, corner[1] + height)
            if self.tag_fits(group[0], spot) and not any(
                    spot.buffer(0.2).intersects(t.tag) or spot.intersects(t.leader)
                    for t in placed_before.near(spot)):
                slots.append(corner)
                position += pitch
            else:
                position += SLOT_STEP

        facing = {'right': 'left', 'left': 'right', 'above': 'below', 'below': 'above'}[side]
        options = {}

        def options_for(element, corner):
            key = element['id'], corner
            if key not in options:
                tag = self.drawing.tag_box(element, *corner)
                end = side_midpoints(tag)[facing]
                options[key] = self.leaders_to(element, tag, end, anchors[element['id']], placed_before)
            return options[key]

        middle = (low + high) / 2
        axis = 1 if sideways else 0
        slots.sort(key=lambda corner: abs(corner[axis] - middle))
        across = 0 if sideways else 1
        best = []
        for size in (len(group), len(group) + 3, len(group) + 8):
            chosen_slots = sorted(slots[:size], key=lambda corner: corner[axis])
            for order in (sorted(group, key=lambda e: (e['anchor'][across], e['anchor'][axis])),
                          sorted(group, key=lambda e: (-e['anchor'][across], e['anchor'][axis])),
                          sorted(group, key=lambda e: e['anchor'][axis])):
                column = self._fill(order, chosen_slots, options_for)
                if quality(column) > quality(best):
                    best = column
        return best

    def _fill(self, order, slots, options_for):
        placed, column, free = PlacedTags(), [], list(slots)
        for element in order:
            for corner in free:
                choice = placed.first_free(options_for(element, corner))
                if choice:
                    placed.add(choice)
                    column.append(choice)
                    free.remove(corner)
                    break
        return column

    def _accept(self, tags):
        before, after = self.score(), quality(list(tags.values()))
        if after <= before:
            lost = before[0] - after[0]
            return False, f'rejected: {lost} tags fewer' if lost > 0 else 'rejected: not better than now'
        self.history.append(self.tags)
        self.tags = tags
        return True, f'accepted: {after[0]} tags placed, {after[0] - before[0]:+d}'

    def neighbours(self, zone, distance):
        anchors = [self.targets[t]['anchor'] for t in zone]
        return [t for t in self.tags
                if min(math.dist(self.targets[t]['anchor'], a) for a in anchors) < distance]

    def place_missing(self):
        for distance in NEIGHBOUR_DISTANCES:
            for zone in self.zones():
                for side in SIDES:
                    group = [t for t in zone if t not in self.tags]
                    nearby = self.neighbours(zone, distance)
                    if group and len(group) + len(nearby) <= MAX_GROUP:
                        self.stack_tags(group + nearby, side)

    def undo(self):
        if not self.history:
            return False, 'nothing to undo'
        self.tags = self.history.pop()
        return True, f'undone: {len(self.tags)} tags placed'
