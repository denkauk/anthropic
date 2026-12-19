import unittest

from shapely import LineString, box

from candidates import Candidate, anchor_points, elbow_routes
from drawing import Drawing
from placement import PlacedTags, collide, fill_gaps
from solve import solve
from validation import validate


def parallel_pipes(count, step=4, length=30):
    sheet = [0, 0, 100, 100]
    pipes = []
    for i in range(count):
        line = [[35 - length / 2, 15 + i * step], [35 + length / 2, 15 + i * step]]
        pipes.append({'id': f'pipe{i}', 'source': 'host', 'categoryId': 'pipes', 'viewportId': 'view',
                      'anchor': [35, 15 + i * step], 'geometry': [line], 'anchorRegion': {'segments': [line]}})
    snapshot = {'schemaVersion': 'test', 'snapshotId': 'pipes', 'bounds': sheet,
                'viewports': [{'id': 'view', 'bounds': sheet}], 'elements': pipes}
    settings = {'categories': [{'id': 'pipes', 'enabled': True, 'tagSize': {'width': 8, 'height': 3}}],
                'placement': {'ignoreLinkedElements': False, 'skipAlreadyTaggedElements': True}}
    return snapshot, settings


def tag_at(target_id, x, y=0):
    leader = LineString([(x - 2, y + 1), (x, y + 1)])
    return Candidate(target_id, box(x, y, x + 4, y + 2), leader, (x, y), contacts=0, cost=1)


class CandidateTests(unittest.TestCase):
    def test_anchor_every_five_millimetres(self):
        pipe = {'anchor': [0, 0], 'anchorRegion': {'segments': [[[0, 0], [20, 0]]]}}
        self.assertEqual(anchor_points(pipe), [(0, 0), (5, 0), (10, 0), (15, 0), (20, 0)])

    def test_elbows_go_around_an_obstacle(self):
        obstacle = box(4, 4, 6, 6)
        routes = list(elbow_routes((0, 0), (10, 10)))
        self.assertEqual(len(routes), 2)
        self.assertFalse(any(route.intersects(obstacle) for route in routes))

    def test_no_elbow_for_a_horizontal_leader(self):
        self.assertEqual(list(elbow_routes((0, 0), (10, 0))), [])


class PlacementTests(unittest.TestCase):
    def test_grid_finds_the_same_collisions_as_direct_comparison(self):
        first = tag_at('a', 19, 19)
        for x in (0, 14, 18, 20, 24, 26, 40):
            other = tag_at('b', x, 19)
            self.assertEqual(PlacedTags([first]).is_free(other), not collide(first, other))

    def test_gap_is_filled_when_there_is_room(self):
        a, b = tag_at('a', 0), tag_at('b', 20)
        self.assertEqual(len(fill_gaps({'a': [a], 'b': [b]}, [a])), 2)

    def test_blocking_tag_is_moved(self):
        a, a_elsewhere, b = tag_at('a', 0), tag_at('a', 20), tag_at('b', 1)
        chosen = fill_gaps({'a': [a, a_elsewhere], 'b': [b]}, [a])
        self.assertCountEqual(chosen, [a_elsewhere, b])


class SolveTests(unittest.TestCase):
    def test_all_pipes_get_a_tag(self):
        for count in (1, 4, 8):
            _, metrics = solve(*parallel_pipes(count))
            self.assertEqual((metrics['placed'], metrics['hard_errors']), (count, []))


class GroupingTests(unittest.TestCase):
    def test_last_step_places_more_tags_in_a_dense_bundle(self):
        snapshot, settings = parallel_pipes(16, step=0.5, length=3)
        _, fast = solve(snapshot, settings, fast=True)
        _, full = solve(snapshot, settings)
        self.assertGreater(full['placed'], fast['placed'])
        self.assertEqual(full['hard_errors'], [])


class ValidationTests(unittest.TestCase):
    def setUp(self):
        snapshot, settings = parallel_pipes(3)
        self.drawing = Drawing(snapshot, settings)
        self.placements = solve(snapshot, settings)[0]['placements']

    def errors(self, *placements):
        return validate(self.drawing, {'placements': placements})['hard_errors']

    def test_shifted_tag(self):
        first = self.placements[0]
        x, y = first['position']
        self.assertEqual(self.errors({**first, 'position': [x + 1, y]}), [first['targetId']])

    def test_same_tag_twice(self):
        first = self.placements[0]
        self.assertEqual(self.errors(first, first), [first['targetId']])

    def test_broken_values(self):
        first = self.placements[0]
        for change in ({'position': None}, {'position': ['a', 1]}, {'position': [float('nan'), 0]},
                       {'leader': []}, {'leader': [[0, 0], ['x', 1]]}, {'targetId': 'unknown'}):
            with self.subTest(change):
                self.assertEqual(len(self.errors({**first, **change})), 1)


if __name__ == '__main__':
    unittest.main()
