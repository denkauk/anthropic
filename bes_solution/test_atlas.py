import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from atlas_extractor import extract
from atlas_rules import load_rules, score, validate_rules
from atlas_test import run_all


class AtlasTests(unittest.TestCase):
    def test_solver_has_no_defects_on_any_scene(self):
        for row in run_all():
            with self.subTest(pattern=row['id']):
                self.assertTrue(row['no_defects'], row)

    def test_rules_follow_the_atlas_labels(self):
        scenes = json.loads((Path(__file__).parent / 'atlas_scenes.json').read_text())
        self.assertEqual([r['kind'] for r in load_rules()], [s['atlas_type'] for s in scenes])

    def test_incomplete_rules_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_rules(load_rules()[:-1])


class FakeClient:
    def __init__(self, text):
        self.text = text
        self.messages = self

    def create(self, **request):
        self.request = request
        return SimpleNamespace(content=[SimpleNamespace(type='text', text=self.text)], stop_reason='end_turn',
                               usage=SimpleNamespace(input_tokens=100_000, output_tokens=3_000))


class ExtractorTests(unittest.TestCase):
    def run_extractor(self, text):
        client = FakeClient(text)
        with tempfile.TemporaryDirectory() as folder:
            pdf = Path(folder, 'atlas.pdf')
            pdf.write_bytes(b'%PDF-')
            report = extract(client, 'claude-sonnet-5-5', pdf, Path(folder, 'rules.json'))
            files = sorted(path.name for path in Path(folder).iterdir())
        return client.request, report, files

    def test_good_answer_is_scored(self):
        _, report, files = self.run_extractor(json.dumps({'rules': load_rules()}))
        self.assertEqual((report['status'], report['kind_correct'], report['check_correct']), ('ok', '32/32', '32/32'))
        self.assertEqual(report['cost_usd'], 0.23)
        self.assertEqual(files, ['atlas.pdf', 'rules.json', 'rules.report.json'])

    def test_unusable_answer_is_kept_with_its_cost(self):
        for text in ('', 'Sorry', '[]', '{"rules": []}'):
            with self.subTest(text):
                _, report, files = self.run_extractor(text)
                self.assertEqual((report['status'], report['cost_usd']), ('unusable answer', 0.23))
                self.assertIn('rules.raw.txt', files)

    def test_wrong_reading_lowers_the_score(self):
        rows = [dict(r) for r in load_rules()]
        rows[2]['kind'] = 'preference'
        self.assertEqual(score(rows)['kind_correct'], '31/32')
        self.assertEqual(score(rows)['differences']['kind'], ['P03'])

    def test_request_does_not_contain_the_answers(self):
        request, _, _ = self.run_extractor('')
        sent = json.dumps(request)
        self.assertFalse(any(r['intent'] in sent for r in load_rules()))


if __name__ == '__main__':
    unittest.main()
