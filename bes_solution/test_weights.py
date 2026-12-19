import contextlib
import io
import json
import unittest
from concurrent.futures import Future
from types import SimpleNamespace
from unittest.mock import patch

import candidates
import weights
from test_solver import parallel_pipes

BETTER = {**weights.CURRENT, 'CONTACT_COST': 20.0}


class FakePool:
    def submit(self, function, *arguments):
        future = Future()
        future.set_result(function(*arguments))
        return future


class FakeClient:
    def __init__(self, *answers):
        self.answers = list(answers)
        self.requests = []
        self.messages = self

    def create(self, **request):
        self.requests.append(request)
        usage = SimpleNamespace(input_tokens=1_000, output_tokens=1_000)
        return SimpleNamespace(content=[SimpleNamespace(type='text', text=self.answers.pop(0))], usage=usage)


def fake_example(values, seed):
    return {'placed': 5 if values == BETTER else 4, 'eligible': 5, 'hard_errors': [],
            'unrelated_geometry_contacts': 0, 'mean_leader_mm': 10}


class WeightTests(unittest.TestCase):
    def search(self, *answers):
        client = FakeClient(*answers)
        with patch('weights.solve_example', fake_example), contextlib.redirect_stdout(io.StringIO()):
            report = weights.search(FakePool(), weights.Claude(client, 'claude-sonnet-5-5'), len(answers))
        return client, report

    def test_wrong_weights_are_rejected(self):
        for change in ({'CONTACT_COST': -1}, {'CONTACT_COST': 101}, {'ELBOW_COST': float('nan')},
                       {'ELBOW_COST': '1'}, {'ELBOW_COST': True}, {'EXTRA': 1}):
            with self.subTest(change), self.assertRaises(ValueError):
                weights.check_weights({**weights.CURRENT, **change})

    def test_better_weights_are_chosen(self):
        client, report = self.search(json.dumps({'sets': [BETTER]}))
        self.assertEqual(report['best'], BETTER)
        self.assertEqual(report['spent_usd'], 0.012)
        self.assertIn('CONTACT_COST', client.requests[0]['messages'][0]['content'])

    def test_current_weights_stay_when_nothing_is_better(self):
        wrong, worse = {**BETTER, 'CONTACT_COST': 1000}, {**BETTER, 'CONTACT_COST': 30}
        _, report = self.search(json.dumps({'sets': [wrong, worse, weights.CURRENT]}))
        self.assertEqual(report['best'], weights.CURRENT)
        self.assertEqual((len(report['rejected']), len(report['tests'])), (1, 2))

    def test_unusable_answer_stops_the_search(self):
        _, report = self.search('not json')
        self.assertEqual(report['best'], weights.CURRENT)
        self.assertIn('unusable answer', report['stopped'])

    def test_solver_gets_its_own_weights_back(self):
        snapshot, settings = parallel_pipes(1)
        weights.solve_with(BETTER, snapshot, settings)
        self.assertEqual(candidates.CONTACT_COST, weights.CURRENT['CONTACT_COST'])


if __name__ == '__main__':
    unittest.main()
