import math
from dataclasses import dataclass

from shapely import LineString, Polygon

DISTANCES = (1, 2, 5, 9, 15, 24, 38, 60)
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1))
TAG_CLEARANCE = 0.15
ANCHOR_STEP = 5
MAX_ANCHOR_STEPS = 24
MAX_CANDIDATES = 200

CONTACT_COST = 12.0
ANCHOR_SHIFT_COST = 0.12
DIAGONAL_COST = 2.0
ELBOW_COST = 1


@dataclass(eq=False)
class Candidate:
    target_id: str
    tag: Polygon
    leader: LineString
    position: tuple
    contacts: int
    cost: float

    def as_placement(self):
        return {
            'targetId': self.target_id,
            'position': list(self.position),
            'leader': [list(point) for point in self.leader.coords],
        }


def anchor_points(element):
    points = [tuple(element['anchor'])]
    for segment in element.get('anchorRegion', {}).get('segments', []):
        line = LineString(segment)
        steps = min(MAX_ANCHOR_STEPS, max(1, math.ceil(line.length / ANCHOR_STEP)))
        for i in range(steps + 1):
            points.append(line.interpolate(i / steps, normalized=True).coords[0])
    return list(dict.fromkeys(points))


def elbow_routes(start, end):
    if start[0] != end[0] and start[1] != end[1]:
        yield LineString([start, (start[0], end[1]), end])
        yield LineString([start, (end[0], start[1]), end])


def leader_cost(element, leader, contacts, diagonal):
    cost = leader.length + contacts * CONTACT_COST
    cost += math.dist(leader.coords[0], element['anchor']) * ANCHOR_SHIFT_COST
    if diagonal:
        cost += DIAGONAL_COST
    if len(leader.coords) > 2:
        cost += ELBOW_COST
    return cost


def find_candidates(drawing, element):
    found = []
    for anchor in anchor_points(element):
        for distance in DISTANCES:
            for direction in DIRECTIONS:
                found += candidates_at(drawing, element, anchor, distance, direction)
    found.sort(key=lambda c: c.cost)
    return found[:MAX_CANDIDATES]


def candidates_at(drawing, element, anchor, distance, direction):
    width, height = drawing.tag_size(element)
    dx, dy = direction
    center_x = anchor[0] + dx * (width / 2 + distance)
    center_y = anchor[1] + dy * (height / 2 + distance)
    x, y = center_x - width / 2, center_y - height / 2
    tag = drawing.tag_box(element, x, y)
    view = drawing.view(element)

    if not view.covers(tag):
        return
    if drawing.touches_geometry(tag.buffer(TAG_CLEARANCE)) or drawing.touches_annotation(tag):
        return

    side_midpoints = [(x, center_y), (x + width, center_y), (center_x, y), (center_x, y + height)]
    end = min(side_midpoints, key=lambda point: math.dist(anchor, point))
    straight = LineString([anchor, end])
    diagonal = dx != 0 and dy != 0

    leaders = [straight]
    if diagonal and drawing.count_contacts(straight, element['id']):
        leaders += elbow_routes(anchor, end)

    for leader in leaders:
        crosses_own_tag = leader.intersection(tag).length > 1e-7
        if crosses_own_tag or not view.covers(leader) or drawing.touches_annotation(leader):
            continue
        contacts = drawing.count_contacts(leader, element['id'])
        cost = leader_cost(element, leader, contacts, diagonal)
        yield Candidate(element['id'], tag, leader, (x, y), contacts, cost)
