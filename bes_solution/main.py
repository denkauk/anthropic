import argparse
import json
import sys
from pathlib import Path

import anthropic

from agent import improve
from atlas_extractor import extract
from claude_api import DEFAULT_MODEL, PRICES, connect, explain
from solve import solve_file

DATA = Path('data')
RESULTS = Path('results')
CLAUDE_RESULTS = Path('results_claude')


def drawings(data):
    found = {path.name.split('_')[0]: path for path in sorted(data.glob('*_snapshot.zip'))}
    if not found:
        sys.exit(f'no *_snapshot.zip files in {data.resolve()}')
    return found


def run_solver(data, results, fast=False):
    for name, snapshot in drawings(data).items():
        print(f'{name}: solving, this can take several minutes', flush=True)
        metrics = solve_file(snapshot, results / f'{name}_result.json', fast)
        print(f"{name}: placed {metrics['placed']} of {metrics['eligible']}, errors: {len(metrics['hard_errors'])}")


def run_claude(client, model, data, results, output, max_steps=40, max_usd=1.0):
    output.mkdir(parents=True, exist_ok=True)
    summary = {'model': model, 'atlas': None, 'drawings': {}}

    atlas = data / 'Annotation_Pattern_Atlas.pdf'
    if atlas.is_file():
        print('atlas: Claude reads the PDF', flush=True)
        summary['atlas'] = extract(client, model, atlas, output / 'atlas_rules.json')
    else:
        print(f'atlas: {atlas} not found, skipped')

    for name, snapshot in drawings(data).items():
        start = results / f'{name}_result.json'
        if start.is_file():
            print(f'{name}: starting from {start}', flush=True)
        else:
            print(f'{name}: no result yet, solving first, this can take several minutes', flush=True)
            solve_file(snapshot, start)
        report = improve(client, snapshot, start, output / f'{name}_result.json', model, max_steps, max_usd)
        summary['drawings'][name] = {key: value for key, value in report.items() if key not in ('steps', 'model')}

    (output / 'summary.json').write_text(json.dumps(summary, indent=2))
    return summary


def has_permission():
    print('The atlas, pictures of the drawings and element ids will be sent to the Claude API. '
          'Use --no-claude to stay local.', flush=True)
    try:
        answer = input('Has BES allowed this? (y/n) ')
    except EOFError:
        return False
    return answer.strip().lower() in ('y', 'yes')


def show(summary):
    print()
    atlas = summary['atlas']
    if atlas and atlas['status'] == 'ok':
        print(f"atlas: type {atlas['kind_correct']}, check {atlas['check_correct']}, cost ${atlas['cost_usd']}")
    elif atlas:
        print(f"atlas: {atlas['status']}, cost ${atlas['cost_usd']}")
    for name, report in summary['drawings'].items():
        print(f"{name}: {report['placed_before']} -> {report['placed_after']} of {report['eligible']}, "
              f"errors: {report['hard_errors']}, cost: ${report['spent_usd']}, stopped: {report['stopped']}")


def main():
    parser = argparse.ArgumentParser(description='Run the whole project on the drawings in data/')
    parser.add_argument('--model', choices=sorted(PRICES), default=DEFAULT_MODEL)
    parser.add_argument('--max-steps', type=int, default=40, help='agent steps per drawing')
    parser.add_argument('--max-usd', type=float, default=1.0, help='agent budget per drawing')
    parser.add_argument('--no-claude', action='store_true',
                        help='recalculate the drawings with the solver only; nothing is sent anywhere')
    parser.add_argument('--fast', action='store_true', help='with --no-claude: skip the last solver step')
    args = parser.parse_args()

    if args.no_claude:
        run_solver(DATA, RESULTS, args.fast)
        return
    if args.fast:
        parser.error('--fast works only with --no-claude')

    client = connect()
    if not has_permission():
        sys.exit('nothing was sent')
    try:
        summary = run_claude(client, args.model, DATA, RESULTS, CLAUDE_RESULTS, args.max_steps, args.max_usd)
    except anthropic.APIError as error:
        sys.exit(explain(error))
    show(summary)
    print(f'saved to {CLAUDE_RESULTS}/')


if __name__ == '__main__':
    main()
