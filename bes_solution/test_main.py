import contextlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import main
from solve import solve_file
from test_agent import ScriptedClient
from test_solver import parallel_pipes


class MainTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.data, self.results = self.root / 'data', self.root / 'results'
        self.data.mkdir()
        snapshot, settings = parallel_pipes(4)
        settings.update(schemaVersion=snapshot['schemaVersion'], snapshotId=snapshot['snapshotId'])
        with zipfile.ZipFile(self.data / '01_snapshot.zip', 'w') as archive:
            archive.writestr('snapshot.json', json.dumps(snapshot))
            archive.writestr('settings/challenge.json', json.dumps(settings))

    def run_claude(self, *calls):
        client = ScriptedClient(*calls)
        with contextlib.redirect_stdout(io.StringIO()):
            summary = main.run_claude(client, 'claude-sonnet-5-5', self.data, self.results, self.root / 'claude')
        return client, summary['drawings']['01']

    def test_claude_uses_the_finished_result_without_solving_again(self):
        start = self.results / '01_result.json'
        solve_file(self.data / '01_snapshot.zip', start)
        result = json.loads(start.read_text())
        removed = result['placements'].pop()['targetId']
        start.write_text(json.dumps(result))
        with patch('main.solve_file') as solver:
            _, report = self.run_claude(('stack_tags', {'target_ids': [removed], 'side': 'right'}),
                                        ('finish', {'reason': 'done'}))
        solver.assert_not_called()
        self.assertEqual((report['placed_before'], report['placed_after'], report['hard_errors']), (3, 4, 0))

    def test_missing_result_is_solved_once_and_full_drawing_needs_no_request(self):
        client, report = self.run_claude()
        self.assertEqual((report['placed_after'], report['stopped']), (4, 'no tags are missing'))
        self.assertEqual(client.requests, [])

    def test_nothing_is_sent_without_permission(self):
        for answer in ('n', '', EOFError()):
            with (self.subTest(answer=answer), patch('sys.argv', ['main.py']), patch('main.connect'),
                  patch('builtins.input', side_effect=[answer]), patch('main.run_claude') as claude,
                  contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit)):
                main.main()
            claude.assert_not_called()

    def test_claude_starts_after_permission(self):
        with (patch('sys.argv', ['main.py']), patch('main.connect'), patch('main.show'),
              patch('builtins.input', return_value='y'), patch('main.run_claude') as claude,
              contextlib.redirect_stdout(io.StringIO())):
            main.main()
        claude.assert_called_once()


if __name__ == '__main__':
    unittest.main()
