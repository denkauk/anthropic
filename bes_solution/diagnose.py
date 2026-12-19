import json
import sys
from collections import Counter
from pathlib import Path

from shapely import LineString

from candidates import MAX_CANDIDATES, Candidate, find_candidates
from drawing import Drawing, load
from placement import PlacedTags


def explain(drawing, placed, element):
    pool = find_candidates(drawing, element)
    row = {'targetId': element['id'], 'category': element['categoryId'], 'candidates': len(pool)}
    if not pool:
        return {**row, 'reason': 'no candidates'}
    blockers = min((placed.blockers(c) for c in pool), key=len)
    if not blockers:
        reason = 'free candidate missed'
    elif len(pool) == MAX_CANDIDATES:
        reason = 'blocked by tags, candidate list was cut'
    else:
        reason = 'blocked by tags'
    return {**row, 'reason': reason, 'blockers': blockers}


def main(snapshot_path, result_path):
    drawing = Drawing(*load(snapshot_path))
    placements = json.loads(Path(result_path).read_text())['placements']
    placed = PlacedTags()
    for p in placements:
        tag = drawing.tag_box(drawing.elements[p['targetId']], *p['position'])
        placed.add(Candidate(p['targetId'], tag, LineString(p['leader']), p['position'], 0, 0))

    done = {p['targetId'] for p in placements}
    rows = [explain(drawing, placed, e) for e in drawing.targets() if e['id'] not in done]
    output = Path(result_path).with_suffix('.diagnosis.json')
    output.write_text(json.dumps(rows, indent=2))

    print(f'{len(rows)} tags left out, details in {output}')
    for reason, count in Counter(row['reason'] for row in rows).most_common():
        print(f'  {count:4} {reason}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
