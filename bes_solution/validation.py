import math

from shapely import LineString, Point

from candidates import Candidate
from placement import collide

EPS = 1e-7


def is_point(value):
    return (isinstance(value, (list, tuple)) and len(value) == 2
            and all(type(v) in (int, float) and math.isfinite(v) for v in value))


def is_well_formed(placement):
    leader = placement.get('leader')
    return (isinstance(leader, list) and len(leader) >= 2
            and all(is_point(p) for p in leader) and is_point(placement.get('position')))


def find_problem(drawing, element, item, others):
    tag, leader, view = item.tag, item.leader, drawing.view(element)
    start, end = Point(leader.coords[0]), Point(leader.coords[-1])

    if not view.covers(tag) or not view.covers(leader):
        return 'outside viewport'
    if drawing.touches_geometry(tag):
        return 'tag covers geometry'

    segments = element.get('anchorRegion', {}).get('segments', [])
    allowed = [Point(element['anchor'])] + [LineString(s) for s in segments]
    if min(shape.distance(start) for shape in allowed) > EPS:
        return 'leader starts off the anchor'

    left, bottom, right, top = tag.bounds
    middle_x, middle_y = (left + right) / 2, (bottom + top) / 2
    sides = [Point(left, middle_y), Point(right, middle_y), Point(middle_x, bottom), Point(middle_x, top)]
    if min(side.distance(end) for side in sides) > EPS:
        return 'leader does not end at a side midpoint'

    if leader.intersection(tag).length > EPS or not leader.is_simple:
        return 'leader crosses its own tag or itself'
    if drawing.touches_annotation(tag) or drawing.touches_annotation(leader):
        return 'touches an existing annotation'
    if any(collide(item, other) for other in others):
        return 'collides with another tag'
    return None


def validate(drawing, result):
    expected = {e['id'] for e in drawing.targets()}
    errors, checked, seen = [], [], set()

    for placement in result['placements']:
        target_id = placement.get('targetId')
        if target_id not in expected or not is_well_formed(placement):
            errors.append(str(target_id))
            continue
        element = drawing.elements[target_id]
        leader = LineString(placement['leader'])
        item = Candidate(target_id, drawing.tag_box(element, *placement['position']), leader,
                         placement['position'], drawing.count_contacts(leader, target_id), 0)
        if target_id in seen or find_problem(drawing, element, item, checked):
            errors.append(target_id)
        seen.add(target_id)
        checked.append(item)

    return {
        'eligible': len(expected),
        'placed': len(seen),
        'omitted': sorted(expected - seen),
        'hard_errors': errors,
        'unrelated_geometry_contacts': sum(item.contacts for item in checked),
        'mean_leader_mm': sum(item.leader.length for item in checked) / max(1, len(checked)),
    }
