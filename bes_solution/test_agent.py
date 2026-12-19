import contextlib
import io
import unittest
from types import SimpleNamespace

from agent import Toolbox, run_agent
from drawing import Drawing
from editor import Editor
from test_solver import parallel_pipes
from validation import validate


class ScriptedClient:
    def __init__(self, *calls):
        self.calls = list(calls)
        self.requests = []
        self.messages = self

    def create(self, **request):
        self.requests.append({**request, 'messages': list(request['messages'])})
        usage = SimpleNamespace(input_tokens=100_000, output_tokens=1_000)
        if not self.calls:
            return SimpleNamespace(content=[], stop_reason='end_turn', usage=usage)
        name, arguments = self.calls.pop(0)
        block = SimpleNamespace(type='tool_use', id=f'call{len(self.requests)}', name=name, input=arguments)
        return SimpleNamespace(content=[block], stop_reason='tool_use', usage=usage)


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.drawing = Drawing(*parallel_pipes(5, step=1))
        self.editor = Editor(self.drawing, [])
        self.ids = self.editor.missing()

    def run_calls(self, *calls, max_steps=10, max_usd=10):
        client = ScriptedClient(*calls)
        with contextlib.redirect_stdout(io.StringIO()):
            report = run_agent(client, 'claude-sonnet-5-5', self.editor, max_steps, max_usd)
        return client, report

    def metrics(self):
        return validate(self.drawing, {'placements': self.editor.placements()})

    def test_agent_places_a_bundle(self):
        region = {'left': 0, 'bottom': 0, 'right': 100, 'top': 100}
        client, report = self.run_calls(('list_problems', {}), ('view_region', region),
                                        ('stack_tags', {'target_ids': self.ids, 'side': 'right'}),
                                        ('finish', {'reason': 'all placed'}))
        self.assertEqual((self.metrics()['placed'], self.metrics()['hard_errors']), (5, []))
        self.assertEqual(report['stopped'], 'finished: all placed')
        self.assertEqual(report['spent_usd'], 0.84)
        picture = client.requests[2]['messages'][-1]['content'][0]['content'][0]
        self.assertEqual(picture['type'], 'image')

    def test_bad_calls_do_not_stop_the_agent(self):
        _, report = self.run_calls(('stack_tags', {'target_ids': ['nope'], 'side': 'right'}),
                                   ('stack_tags', {'target_ids': self.ids, 'side': 'up'}),
                                   ('move_tag', {'target_id': self.ids[0]}), ('move_tag', {'target_id': self.ids[0], 'x': 'a', 'y': 1}),
                                   ('view_region', {'left': 0, 'bottom': 0, 'right': 5, 'top': 5}),
                                   ('_check', {'target_ids': []}), ('undo', {}))
        self.assertEqual([step['ok'] for step in report['steps']], [False] * 7)
        self.assertEqual(report['stopped'], 'end_turn')

    def test_worse_changes_are_rejected(self):
        self.editor.place_missing()
        placed = len(self.editor.tags)
        ok, _ = self.editor.move_tag(self.ids[0], 90, 90)
        self.assertFalse(ok)
        self.assertEqual(len(self.editor.tags), placed)

    def test_undo_at_the_end_does_not_lose_the_best_result(self):
        self.run_calls(('stack_tags', {'target_ids': self.ids, 'side': 'right'}), ('undo', {}))
        self.assertEqual(self.metrics()['placed'], 5)

    def test_limits(self):
        calls = [('list_problems', {})] * 20
        self.assertEqual(self.run_calls(*calls, max_steps=3)[1]['stopped'], 'step limit')
        self.assertEqual(self.run_calls(*calls, max_usd=0.4)[1]['stopped'], 'budget limit')

    def test_only_listed_tools_can_run(self):
        self.assertEqual(Toolbox(self.editor).run('run', {}), (False, 'unknown tool run'))


if __name__ == '__main__':
    unittest.main()
