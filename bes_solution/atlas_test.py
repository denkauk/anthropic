import json
from pathlib import Path

from shapely import LineString, Point

from drawing import Drawing
from solve import solve

HERE = Path(__file__).resolve().parent
TAG = {'width': 14, 'height': 4}


def ring(r):
    x, y, X, Y = r
    return [[x, y], [X, y], [X, Y], [x, Y], [x, y]]


def snapshot(scene):
    bounds = [0, 0, *scene['size']]
    element = lambda i, category, **k: {'id': i, 'source': 'host', 'categoryId': category, 'viewportId': 'v', **k}
    elements = []
    for n, t in enumerate(scene['targets'], 1):
        if t['shape'] == 'point':
            x, y, X, Y = t['rect']
            fill = [list(p) for p in Point((x + X) / 2, (y + Y) / 2).buffer((X - x) / 2).exterior.coords]
        else:
            fill = ring(t['rect'])
        region = {'anchorRegion': {'segments': [t['segment']]}} if 'segment' in t else {}
        elements.append(element(f't{n}', 'target', anchor=t['anchor'], geometry=[], fills=[{'rings': [fill]}], **region))
    for n, rings in enumerate(scene['blocks'], 1):
        x, y, X, Y = rings[0]
        elements.append(element(f'b{n}', 'block', anchor=[x, y], geometry=[], fills=[{'rings': [ring(r) for r in rings]}]))
    fixed = [{'box': b} for b in scene['fixed']] + [{'leader': p} for p in scene['fixed_leaders']]
    s = {'schemaVersion': 'atlas', 'snapshotId': scene['id'], 'bounds': bounds,
         'viewports': [{'id': 'v', 'bounds': bounds}], 'elements': elements, 'existingTags': fixed}
    c = {'schemaVersion': 'atlas', 'snapshotId': scene['id'],
         'categories': [{'id': 'target', 'enabled': True, 'tagSize': TAG}, {'id': 'block', 'enabled': False, 'tagSize': TAG}],
         'placement': {'ignoreLinkedElements': False, 'skipAlreadyTaggedElements': True}}
    return s, c


def run(scene):
    s, c = snapshot(scene)
    result, m = solve(s, c)
    drawing = Drawing(s, c)
    touching = sum(drawing.count_contacts(LineString(p['leader']), p['targetId']) > 0 for p in result['placements'])
    row = {'id': scene['id'], 'title': scene['title'], 'atlas_type': scene['atlas_type'], 'placed': m['placed'],
           'eligible': m['eligible'], 'hard_errors': len(m['hard_errors']), 'leaders_touching_geometry': touching,
           'mean_leader_mm': round(m['mean_leader_mm'], 1), 'preferred_mean_mm': scene['preferred']['mean']}
    row['no_defects'] = m['placed'] == m['eligible'] and not m['hard_errors'] and not touching
    return row, result


def run_all():
    return [run(scene)[0] for scene in json.loads((HERE / 'atlas_scenes.json').read_text())]


if __name__ == '__main__':
    rows = run_all()
    for r in rows:
        print(f"{r['id']} {'OK  ' if r['no_defects'] else 'FAIL'} placed {r['placed']}/{r['eligible']} "
              f"errors {r['hard_errors']} touching {r['leaders_touching_geometry']} "
              f"mean {r['mean_leader_mm']} (atlas {r['preferred_mean_mm']}) {r['title']}")
    print(f"without defects: {sum(r['no_defects'] for r in rows)}/{len(rows)}")
    (HERE / 'atlas_report.json').write_text(json.dumps(rows, indent=1))
