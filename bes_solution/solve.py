import argparse
import json
import time
from pathlib import Path

from candidates import find_candidates
from drawing import Drawing, load
from editor import Editor
from placement import choose
from validation import validate


def solve(snapshot, settings, fast=False):
    drawing = Drawing(snapshot, settings)
    pools = {e['id']: find_candidates(drawing, e) for e in drawing.targets()}
    placements = [c.as_placement() for c in choose(pools)]
    if not fast and len(placements) < len(pools):
        editor = Editor(drawing, placements)
        editor.place_missing()
        placements = editor.placements()
    result = {
        'schemaVersion': snapshot['schemaVersion'],
        'snapshotId': snapshot['snapshotId'],
        'placements': placements,
    }
    return result, validate(drawing, result)


def solve_file(snapshot_path, output, fast=False):
    started = time.perf_counter()
    result, metrics = solve(*load(snapshot_path), fast=fast)
    metrics['runtime_seconds'] = round(time.perf_counter() - started, 2)

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2))
    output.with_suffix('.metrics.json').write_text(json.dumps(metrics, indent=2))
    return metrics


def main():
    parser = argparse.ArgumentParser(description='Place tags and leaders on a drawing')
    parser.add_argument('snapshot', help='snapshot archive (.zip)')
    parser.add_argument('output', type=Path, help='where to write the result (.json)')
    parser.add_argument('--fast', action='store_true', help='skip the last step, which groups the missing tags')
    args = parser.parse_args()
    metrics = solve_file(args.snapshot, args.output, args.fast)
    print(f"placed {metrics['placed']} of {metrics['eligible']}, "
          f"errors: {len(metrics['hard_errors'])}, time: {metrics['runtime_seconds']} s")


if __name__ == '__main__':
    main()
