import json
import math
import re
import sys
from itertools import combinations

import pdfplumber
from shapely import LineString

SCALE = 36 / 14
COLOURS = {'frame': (.761, .8, .847), 'run': (.537, .6, .659), 'block': (.627, .682, .733),
           'fixed': (.694, .506, .149), 'good': (.031, .467, .345), 'anchor': (.153, .388, .631)}


def colour(value):
    if not value or len(value) != 3:
        return None
    return next((k for k, c in COLOURS.items() if max(abs(a - b) for a, b in zip(value, c)) < .01), None)


def panel(page, left):
    inside = lambda o: (o['x0'] < 475) == left
    frame = next(r for r in page.rects if inside(r) and r['stroke'] and colour(r['stroking_color']) == 'frame')
    mm = lambda x, y: (round((x - frame['x0']) / SCALE, 3), round((y - frame['y0']) / SCALE, 3))
    rect = lambda o: [*mm(o['x0'], o['y0']), *mm(o['x1'], o['y1'])]
    points = lambda o: [mm(x, page.height - y) for x, y in o['pts']]
    out = {'size': rect(frame)[2:], 'runs': [], 'points': [], 'blocks': [], 'fixed': [], 'fixed_leaders': [],
           'anchors': [], 'tags': [], 'leaders': []}
    ink = lambda o: o['stroking_color'] if o['stroke'] else None
    for o in filter(inside, page.rects):
        kind = colour(ink(o))
        if not o['fill'] or kind == 'frame' or ink(o) is None:
            continue
        if kind in ('run', 'block', 'fixed'):
            out[{'run': 'runs', 'block': 'blocks', 'fixed': 'fixed'}[kind]].append(rect(o))
        elif abs(o['width'] - 36) < .5 and abs(o['height'] - 10.3) < .5:
            out['tags'].append(rect(o))
    for o in filter(inside, page.curves + page.lines):
        kind = colour(ink(o))
        if o['fill'] and not o['stroke'] and colour(o['non_stroking_color']) == 'anchor':
            out['anchors'].append(mm((o['x0'] + o['x1']) / 2, (o['y0'] + o['y1']) / 2))
        elif kind == 'run' and o['fill'] and o in page.curves:
            out['points'].append(rect(o))
        elif kind == 'fixed':
            out['fixed_leaders'].append(points(o))
        elif o['stroke'] and not o['fill'] and kind not in ('run', 'block', 'frame') and o['linewidth'] > 1.2:
            out['leaders'].append(points(o))
    return out


def printed(text):
    rows = re.findall(r'Placed (\d+)/(\d+) \| Leader intersections (\d+) \| Mean ([\d.]+) mm', text)
    return [dict(placed=int(a), eligible=int(b), intersections=int(c), mean=float(d)) for a, b, c, d in rows]


def check(layout, expected):
    lines = [LineString(p) for p in layout['leaders']]
    mean = sum(x.length for x in lines) / len(lines)
    crossings = sum(a.intersects(b) for a, b in combinations(lines, 2))
    problems = []
    if len(layout['tags']) != expected['placed'] or len(lines) != expected['placed']:
        problems.append(f"tags {len(layout['tags'])}, leaders {len(lines)}, printed {expected['placed']}")
    if abs(mean - expected['mean']) > .1:
        problems.append(f"mean {mean:.1f}, printed {expected['mean']}")
    if crossings != expected['intersections']:
        problems.append(f"intersections {crossings}, printed {expected['intersections']}")
    return problems


def centre_line(r):
    x, y, X, Y = r
    return [[x, (y + Y) / 2], [X, (y + Y) / 2]] if X - x >= Y - y else [[(x + X) / 2, y], [(x + X) / 2, Y]]


def build(page, number):
    text = page.extract_text()
    bad, good = panel(page, True), panel(page, False)
    numbers = printed(text)
    problems = [f'undesirable: {p}' for p in check(bad, numbers[0])] + [f'preferred: {p}' for p in check(good, numbers[1])]
    starts = [p for layout in (bad, good) for line in layout['leaders'] for p in (line[0], line[-1])]
    targets, unused = [], list(good['anchors'])
    for shape, rects in (('run', good['runs']), ('point', good['points'])):
        for r in rects:
            own = [a for a in unused if r[0] - .1 <= a[0] <= r[2] + .1 and r[1] - .1 <= a[1] <= r[3] + .1]
            if not own:
                problems.append(f'{shape} without anchor')
                continue
            unused.remove(own[0])
            target = {'shape': shape, 'rect': r, 'anchor': list(own[0])}
            if shape == 'run':
                line = centre_line(r)
                if any(LineString(line).distance(LineString([p, p])) < .05 and math.dist(p, own[0]) > .5 for p in starts):
                    target['segment'] = line
            targets.append(target)
    if unused:
        problems.append(f'{len(unused)} anchors without element')
    blocks = sorted(good['blocks'], key=lambda r: -(r[2] - r[0]) * (r[3] - r[1]))
    rings = []
    for b in blocks:
        host = next((g for g in rings if g[0][0] < b[0] and g[0][1] < b[1] and g[0][2] > b[2] and g[0][3] > b[3]), None)
        host.append(b) if host else rings.append([b])
    defect = 'GEOMETRIC OR COVERAGE DEFECT' in text
    return {'id': f'P{number:02}', 'title': text.splitlines()[1], 'atlas_type': 'defect' if defect else 'preference',
            'size': good['size'], 'targets': targets, 'blocks': rings, 'fixed': good['fixed'],
            'fixed_leaders': good['fixed_leaders'], 'undesirable': numbers[0], 'preferred': numbers[1],
            'preferred_tags': good['tags'], 'preferred_leaders': good['leaders'], 'extraction_problems': problems}


def main(source, target):
    with pdfplumber.open(source) as pdf:
        scenes = [build(page, n) for n, page in enumerate(pdf.pages[2:34], 1)]
    with open(target, 'w') as f:
        json.dump(scenes, f, indent=1)
    for s in scenes:
        print(s['id'], len(s['targets']), 'targets,', 'OK' if not s['extraction_problems'] else s['extraction_problems'])


if __name__ == '__main__':
    main(*sys.argv[1:3])
