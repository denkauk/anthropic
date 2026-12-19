import argparse
import json
import time
from pathlib import Path

from drawing import Drawing, load
from editor import SIDES, Editor
from validation import validate

MAX_GROUP = 12


def place_one_by_one(editor, distances):
    calls = 0
    for target_id in editor.missing():
        for distance in distances:
            group = [target_id] + editor.neighbours([target_id], distance)
            if len(group) > MAX_GROUP:
                continue
            for side in SIDES:
                if target_id not in editor.tags:
                    calls += 1
                    editor.stack_tags(group, side)
    return calls


def main():
    parser = argparse.ArgumentParser(description='Repeat the agent task with the same tools and no model')
    parser.add_argument('snapshot', help='snapshot archive (.zip)')
    parser.add_argument('start', type=Path, help='result to start from (.json)')
    args = parser.parse_args()

    drawing = Drawing(*load(args.snapshot))
    editor = Editor(drawing, json.loads(args.start.read_text())['placements'])
    print(f'start: {len(editor.tags)} tags')
    for name, distances in (('each tag alone', (0,)), ('with neighbours', (3, 6))):
        started = time.perf_counter()
        calls = place_one_by_one(editor, distances)
        metrics = validate(drawing, {'placements': editor.placements()})
        print(f"{name}: {metrics['placed']} tags, errors: {len(metrics['hard_errors'])}, "
              f"calls: {calls}, time: {time.perf_counter() - started:.0f} s")


if __name__ == '__main__':
    main()
