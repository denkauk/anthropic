import json
import zipfile

from shapely import GeometryCollection, LineString, Polygon, STRtree, box, make_valid


def load(path):
    with zipfile.ZipFile(path) as archive:
        snapshot = json.loads(archive.read('snapshot.json'))
        settings = json.loads(archive.read('settings/challenge.json'))
    for key in ('schemaVersion', 'snapshotId'):
        if snapshot[key] != settings[key]:
            raise ValueError(f'{key} differs between snapshot and settings')
    return snapshot, settings


def element_shape(element):
    parts = [LineString(line) for line in element.get('geometry', []) if len(line) >= 2]
    for fill in element.get('fills', []):
        rings = fill['rings']
        if rings and len(rings[0]) >= 3:
            parts.append(make_valid(Polygon(rings[0], rings[1:])))
    return GeometryCollection(parts)


class Drawing:
    def __init__(self, snapshot, settings):
        self.rules = settings['placement']
        self.categories = {c['id']: c for c in settings['categories']}
        self.elements = {e['id']: e for e in snapshot['elements']}

        sheet = box(*snapshot['bounds'])
        self.views = {v['id']: box(*v['bounds']).intersection(sheet) for v in snapshot['viewports']}

        self.obstacles = []
        self.owners = []
        for element in snapshot['elements']:
            if element['source'] == 'link' and self.rules['ignoreLinkedElements']:
                continue
            shape = element_shape(element)
            if not shape.is_empty:
                self.obstacles.append(shape)
                self.owners.append(element['id'])
        self.tree = STRtree(self.obstacles)

        self.annotations = []
        self.tagged = set()
        self._read_annotations(snapshot)

    def _read_annotations(self, snapshot):
        lines = []
        for tag in snapshot.get('existingTags', []):
            self.tagged.update(tag.get('targetIds', []))
            if tag.get('targetId'):
                self.tagged.add(tag['targetId'])
            bounds = tag.get('box') or tag.get('bounds')
            if bounds:
                self.annotations.append(box(*bounds))
            self.annotations += [Polygon(corners) for corners in tag.get('textBoxes', [])]
            lines.append(tag.get('leader', []))
            lines += tag.get('annotationPaths', [])
        for text in snapshot.get('textBoxes', []):
            if text.get('corners'):
                self.annotations.append(Polygon(text['corners']))
        for path in snapshot.get('annotationPaths', []):
            lines.append(path.get('points', []) if isinstance(path, dict) else path)
        self.annotations += [LineString(line) for line in lines if len(line) >= 2]

    def targets(self):
        return [e for e in self.elements.values() if self._needs_tag(e)]

    def _needs_tag(self, element):
        if element['source'] != 'host':
            return False
        if not self.categories.get(element['categoryId'], {}).get('enabled'):
            return False
        return not (self.rules['skipAlreadyTaggedElements'] and element['id'] in self.tagged)

    def view(self, element):
        return self.views[element['viewportId']]

    def tag_size(self, element):
        size = self.categories[element['categoryId']]['tagSize']
        return size['width'], size['height']

    def tag_box(self, element, x, y):
        width, height = self.tag_size(element)
        return box(x, y, x + width, y + height)

    def touches_geometry(self, shape):
        return len(self.tree.query(shape, predicate='intersects')) > 0

    def touches_annotation(self, shape):
        return any(shape.intersects(other) for other in self.annotations)

    def count_contacts(self, leader, target_id):
        touched = self.tree.query(leader, predicate='intersects')
        return sum(self.owners[i] != target_id for i in touched)
