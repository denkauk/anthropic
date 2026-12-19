import argparse
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import anthropic

import candidates
from claude_api import DEFAULT_MODEL, PRICES, connect, cost_usd, explain
from drawing import Drawing, load
from solve import solve
from synthetic import synthetic_drawing
from validation import validate

LIMITS = {'CONTACT_COST': (0, 100), 'ANCHOR_SHIFT_COST': (0, 5), 'DIAGONAL_COST': (0, 50), 'ELBOW_COST': (0, 50)}
CURRENT = {name: float(getattr(candidates, name)) for name in LIMITS}
EXAMPLES = range(1, 7)
SETS_PER_ROUND = 4

ANSWER = {
    'type': 'object',
    'properties': {'sets': {'type': 'array', 'items': {
        'type': 'object',
        'properties': {name: {'type': 'number'} for name in LIMITS},
        'required': list(LIMITS),
        'additionalProperties': False,
    }}},
    'required': ['sets'],
    'additionalProperties': False,
}

PROMPT = f'''A solver places tags with leaders on drawings. Every possible place of a tag has a cost, and cheap places are used first:

cost = leader length in mm
     + CONTACT_COST for every foreign element the leader touches
     + ANCHOR_SHIFT_COST for every mm between the default anchor and the start of the leader
     + DIAGONAL_COST if the tag stands diagonally from its anchor
     + ELBOW_COST if the leader has a bend

Tags and leaders may not touch each other, so the weights also change how many tags fit.
The goal is to place more tags. With the same number of tags, fewer contacts are better, then shorter leaders.
The solver is tested on synthetic drawings with dense bundles of parallel pipes and a few solid blocks.

Allowed ranges: {', '.join(f'{name} {low} to {high}' for name, (low, high) in LIMITS.items())}.
Propose {SETS_PER_ROUND} new sets of weights that differ from the tested ones. Tested so far, best first:
'''


def check_weights(weights):
    if not isinstance(weights, dict) or set(weights) != set(LIMITS):
        raise ValueError(f'expected exactly {", ".join(LIMITS)}')
    for name, (low, high) in LIMITS.items():
        value = weights[name]
        if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f'{name} must be a number from {low} to {high}')
    return {name: float(weights[name]) for name in LIMITS}


def solve_with(weights, snapshot, settings, fast=False):
    for name, value in weights.items():
        setattr(candidates, name, value)
    try:
        return solve(snapshot, settings, fast)
    finally:
        for name, value in CURRENT.items():
            setattr(candidates, name, value)


def solve_example(weights, seed):
    return solve_with(weights, *synthetic_drawing(seed), fast=True)[1]


def solve_drawing(weights, path):
    return solve_with(weights, *load(path))


def score(row):
    return row['placed'], -row['contacts'], -row['mean_leader_mm']


def describe(metrics):
    return {'placed': metrics['placed'], 'eligible': metrics['eligible'], 'errors': len(metrics['hard_errors']),
            'contacts': metrics['unrelated_geometry_contacts'], 'mean_leader_mm': round(metrics['mean_leader_mm'], 2)}


def test_sets(pool, sets, source):
    jobs = [[pool.submit(solve_example, weights, seed) for seed in EXAMPLES] for weights in sets]
    rows = []
    for weights, futures in zip(sets, jobs):
        metrics = [future.result() for future in futures]
        placed = sum(m['placed'] for m in metrics)
        row = {
            'source': source, 'weights': weights, 'placed': placed,
            'eligible': sum(m['eligible'] for m in metrics),
            'errors': sum(len(m['hard_errors']) for m in metrics),
            'contacts': sum(m['unrelated_geometry_contacts'] for m in metrics),
            'mean_leader_mm': round(sum(m['mean_leader_mm'] * m['placed'] for m in metrics) / max(1, placed), 2),
        }
        values = ' / '.join(f'{v:g}' for v in weights.values())
        print(f"{source:8} {values:24} {placed}/{row['eligible']} tags, contacts {row['contacts']}, "
              f"mean leader {row['mean_leader_mm']} mm", flush=True)
        rows.append(row)
    return rows


class Random:
    name = 'random'
    spent = 0.0

    def __init__(self, seed=1):
        self.rng = random.Random(seed)

    def propose(self, rows):
        return [{name: round(self.rng.uniform(0, 4 * value), 2) for name, value in CURRENT.items()}
                for _ in range(SETS_PER_ROUND)]


class Claude:
    name = 'claude'

    def __init__(self, client, model):
        self.client, self.model, self.spent = client, model, 0.0

    def propose(self, rows):
        tested = '\n'.join(json.dumps({key: row[key] for key in ('weights', 'placed', 'contacts', 'mean_leader_mm')})
                           for row in sorted(rows, key=score, reverse=True))
        response = self.client.messages.create(
            model=self.model, max_tokens=8000, messages=[{'role': 'user', 'content': PROMPT + tested}],
            output_config={'format': {'type': 'json_schema', 'schema': ANSWER}})
        self.spent += cost_usd(self.model, response.usage)
        text = ''.join(block.text for block in response.content if block.type == 'text')
        return json.loads(text)['sets']


def search(pool, proposer, rounds):
    rows, rejected, stopped = test_sets(pool, [CURRENT], 'current'), [], 'all rounds done'
    for _ in range(rounds):
        try:
            proposals = proposer.propose(rows)
        except anthropic.APIError as error:
            stopped = explain(error)
            break
        except (ValueError, KeyError, TypeError) as error:
            stopped = f'unusable answer: {error}'
            break
        new = []
        for proposal in proposals[:SETS_PER_ROUND]:
            try:
                weights = check_weights(proposal)
            except ValueError as error:
                rejected.append({'proposal': proposal, 'reason': str(error)})
                continue
            if weights not in new and weights not in [row['weights'] for row in rows]:
                new.append(weights)
        rows += test_sets(pool, new, proposer.name)
    best = max((row for row in rows if not row['errors']), key=score, default=rows[0])
    return {'best': best['weights'], 'stopped': stopped, 'spent_usd': round(proposer.spent, 4),
            'rejected': rejected, 'tests': rows}


def check_on_drawings(pool, weights, data, results, output):
    paths = {path.name.split('_')[0]: path for path in sorted(data.glob('*_snapshot.zip'))}
    jobs = {name: pool.submit(solve_drawing, weights, path) for name, path in paths.items()}
    report = {}
    for name, job in jobs.items():
        current = json.loads((results / f'{name}_result.json').read_text())
        before = validate(Drawing(*load(paths[name])), current)
        proposed, after = job.result()
        better = not after['hard_errors'] and score(describe(after)) > score(describe(before))
        (output / f'{name}_result.json').write_text(json.dumps(proposed if better else current, indent=2))
        report[name] = {'current': describe(before), 'proposed': describe(after), 'kept': 'proposed' if better else 'current'}
        print(f"{name}: current weights {before['placed']}, new weights {after['placed']} of {after['eligible']}, "
              f"kept: {report[name]['kept']}", flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description='Look for better weights of the score on synthetic drawings')
    parser.add_argument('--model', choices=sorted(PRICES), default=DEFAULT_MODEL)
    parser.add_argument('--rounds', type=int, default=3, help=f'{SETS_PER_ROUND} sets of weights per round')
    parser.add_argument('--random', action='store_true', help='random sets instead of Claude, for comparison')
    parser.add_argument('--output', type=Path, default=Path('results_weights'))
    args = parser.parse_args()

    proposer = Random() if args.random else Claude(connect(), args.model)
    args.output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with ProcessPoolExecutor() as pool:
        report = {'proposer': proposer.name, 'model': None if args.random else args.model,
                  **search(pool, proposer, args.rounds)}
        if report['best'] == CURRENT:
            print('no better weights on the synthetic drawings, the current ones are kept')
        else:
            print(f"best on the synthetic drawings: {report['best']}")
            print('checking them on the real drawings, this takes several minutes', flush=True)
            report['drawings'] = check_on_drawings(pool, report['best'], Path('data'), Path('results'), args.output)
    report['runtime_seconds'] = round(time.perf_counter() - started, 1)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2))
    print(f"stopped: {report['stopped']}, cost: ${report['spent_usd']}, saved to {args.output}/")


if __name__ == '__main__':
    main()
