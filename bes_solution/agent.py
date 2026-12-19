import argparse
import base64
import json
import sys
import time
from pathlib import Path

import anthropic
from shapely import box

from claude_api import DEFAULT_MODEL, PRICES, connect, cost_usd, explain
from drawing import Drawing, load
from editor import MAX_GROUP, SIDES, Editor
from render import region_png
from validation import validate

MIN_VIEW, MAX_VIEW = 20, 200
MAX_LISTED = 80

PROMPT = '''You improve the placement of tags on an engineering drawing. A solver has already placed most of them.
Your goal is to place the missing tags. Coordinates are millimetres, x grows to the right and y grows upwards.

In the pictures grey lines are the drawing, blue boxes are tags with the last four characters of their id,
green lines are leaders, and orange dots are elements that still have no tag.

How to work:
- Start with list_problems, then look at a zone with view_region before you change it.
- stack_tags puts a group into one column or row. It usually works best for parallel pipes. Choose the side with
  free space. You may add neighbouring tags that are already placed: they are moved together with the group.
- If a whole group does not fit, try another side, a smaller group, or move a blocking tag away first.
- move_tag places one tag with its centre at the given point.
- Every change is checked by code. It is kept only if more tags are placed, or the same number at a lower cost.
- Do not repeat a call that was rejected. Call finish when the remaining zones cannot be improved.'''


def tool(name, description, **properties):
    return {
        'name': name,
        'description': description,
        'input_schema': {'type': 'object', 'properties': properties, 'required': list(properties),
                         'additionalProperties': False},
    }


NUMBER = {'type': 'number'}
TOOLS = [
    tool('list_problems', 'Zones with missing tags: element ids and their default anchors.'),
    tool('view_region', f'Picture of a region, {MIN_VIEW} to {MAX_VIEW} mm per side, and the tags inside it.',
         left=NUMBER, bottom=NUMBER, right=NUMBER, top=NUMBER),
    tool('move_tag', 'Place or move one tag so that its centre is at x, y. The leader is chosen by code.',
         target_id={'type': 'string'}, x=NUMBER, y=NUMBER),
    tool('stack_tags', 'Place a group of tags as a column (left, right) or a row (above, below) beside their elements.',
         target_ids={'type': 'array', 'items': {'type': 'string'}}, side={'type': 'string', 'enum': list(SIDES)}),
    tool('undo', 'Take back the last accepted change.'),
    tool('finish', 'Stop working.', reason={'type': 'string'}),
]


class Toolbox:
    def __init__(self, editor):
        self.editor = editor
        self.finished = None

    def run(self, name, arguments):
        if name not in {t['name'] for t in TOOLS}:
            return False, f'unknown tool {name}'
        try:
            return getattr(self, name)(**arguments)
        except (TypeError, ValueError, KeyError) as error:
            return False, f'bad arguments: {error}'

    def list_problems(self):
        zones = []
        for zone in self.editor.zones():
            anchors = {t: [round(v, 1) for v in self.editor.targets[t]['anchor']] for t in zone}
            zones.append({'missing': len(zone), 'anchors': anchors})
        return True, json.dumps({'placed': len(self.editor.tags), 'zones': zones})

    def view_region(self, left, bottom, right, top):
        width, height = right - left, top - bottom
        if not (MIN_VIEW <= width <= MAX_VIEW and MIN_VIEW <= height <= MAX_VIEW):
            return False, f'each side must be {MIN_VIEW} to {MAX_VIEW} mm'
        region = box(left, bottom, right, top)
        tags = {t.target_id: [round(v, 1) for v in t.tag.centroid.coords[0]]
                for t in self.editor.tags.values() if t.tag.intersects(region)}
        missing = [t for t in self.editor.missing()
                   if left <= self.editor.targets[t]['anchor'][0] <= right
                   and bottom <= self.editor.targets[t]['anchor'][1] <= top]
        picture = base64.b64encode(region_png(self.editor, (left, bottom, right, top))).decode()
        return True, [
            {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/png', 'data': picture}},
            {'type': 'text', 'text': json.dumps({'tag_centres': dict(list(tags.items())[:MAX_LISTED]),
                                                 'missing': missing[:MAX_LISTED]})},
        ]

    def _check(self, target_ids):
        unknown = [t for t in target_ids if t not in self.editor.targets]
        if unknown or not target_ids:
            raise ValueError(f'unknown ids {unknown}' if unknown else 'empty group')

    def move_tag(self, target_id, x, y):
        self._check([target_id])
        return self.editor.move_tag(target_id, float(x), float(y))

    def stack_tags(self, target_ids, side):
        self._check(target_ids)
        if side not in SIDES:
            raise ValueError(f'side must be one of {SIDES}')
        if len(target_ids) > MAX_GROUP:
            raise ValueError(f'at most {MAX_GROUP} tags in one group')
        return self.editor.stack_tags(target_ids, side)

    def undo(self):
        return self.editor.undo()

    def finish(self, reason):
        self.finished = reason
        return True, 'done'


def run_agent(client, model, editor, max_steps, max_usd):
    toolbox, log, spent = Toolbox(editor), [], 0.0
    best = editor.score(), editor.tags
    messages = [{'role': 'user', 'content': 'Improve this drawing.'}]
    stopped = 'step limit'
    for step in range(1, max_steps + 1):
        try:
            response = client.messages.create(model=model, max_tokens=8000, system=PROMPT, tools=TOOLS,
                                              messages=messages, cache_control={'type': 'ephemeral'})
        except anthropic.APIError as error:
            stopped = explain(error)
            break
        spent += cost_usd(model, response.usage)
        calls = [block for block in response.content if block.type == 'tool_use']
        if response.stop_reason != 'tool_use' or not calls:
            stopped = response.stop_reason
            break

        results = []
        for call in calls:
            ok, content = toolbox.run(call.name, call.input)
            results.append({'type': 'tool_result', 'tool_use_id': call.id, 'content': content, 'is_error': not ok})
            message = content if isinstance(content, str) else 'picture'
            log.append({'step': step, 'tool': call.name, 'input': call.input, 'ok': ok, 'result': message[:300],
                        'placed': len(editor.tags), 'spent_usd': round(spent, 4)})
            print(f"{step:3} {call.name:13} {'ok ' if ok else 'no '} {message[:80]}", flush=True)
            if editor.score() > best[0]:
                best = editor.score(), editor.tags
        if toolbox.finished:
            stopped = f'finished: {toolbox.finished}'
            break
        if spent >= max_usd:
            stopped = 'budget limit'
            break
        messages += [{'role': 'assistant', 'content': response.content}, {'role': 'user', 'content': results}]
    editor.tags = best[1]
    return {'model': model, 'stopped': stopped, 'spent_usd': round(spent, 4), 'steps': log}


def improve(client, snapshot_path, start, output, model=DEFAULT_MODEL, max_steps=40, max_usd=1.0):
    snapshot, settings = load(snapshot_path)
    drawing = Drawing(snapshot, settings)
    result = json.loads(Path(start).read_text())
    if result['snapshotId'] != snapshot['snapshotId']:
        raise ValueError(f'{start} belongs to another drawing')
    before = validate(drawing, result)
    if before['hard_errors']:
        raise ValueError(f'{start} has errors')

    started = time.perf_counter()
    editor = Editor(drawing, result['placements'])
    if before['omitted']:
        report = run_agent(client, model, editor, max_steps, max_usd)
    else:
        report = {'model': model, 'stopped': 'no tags are missing', 'spent_usd': 0, 'steps': []}
    result['placements'] = editor.placements()
    metrics = validate(drawing, result)
    metrics['runtime_seconds'] = round(time.perf_counter() - started, 2)
    report = {'placed_before': before['placed'], 'placed_after': metrics['placed'], 'eligible': metrics['eligible'],
              'hard_errors': len(metrics['hard_errors']), 'runtime_seconds': metrics['runtime_seconds'], **report}

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2))
    output.with_suffix('.metrics.json').write_text(json.dumps(metrics, indent=2))
    output.with_suffix('.agent.json').write_text(json.dumps(report, indent=2))
    return report


def main():
    parser = argparse.ArgumentParser(description='Let Claude improve a finished placement')
    parser.add_argument('snapshot', help='snapshot archive (.zip)')
    parser.add_argument('start', type=Path, help='result to start from (.json)')
    parser.add_argument('output', type=Path, help='where to write the improved result (.json)')
    parser.add_argument('--authorized', action='store_true',
                        help='BES allows sending pictures and element ids of this drawing to the Claude API')
    parser.add_argument('--model', choices=sorted(PRICES), default=DEFAULT_MODEL)
    parser.add_argument('--max-steps', type=int, default=40)
    parser.add_argument('--max-usd', type=float, default=1.0)
    args = parser.parse_args()
    if not args.authorized:
        parser.error('parts of the drawing are sent to the Claude API; add --authorized if BES allows it')
    try:
        report = improve(connect(), args.snapshot, args.start, args.output, args.model, args.max_steps, args.max_usd)
    except ValueError as error:
        parser.error(str(error))
    print(f"placed {report['placed_before']} -> {report['placed_after']} of {report['eligible']}, "
          f"errors: {report['hard_errors']}, time: {report['runtime_seconds']} s, cost: ${report['spent_usd']}")
    print(f"stopped: {report['stopped']}")
    if report['hard_errors']:
        sys.exit(1)


if __name__ == '__main__':
    main()
