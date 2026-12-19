import random

SHEET = [0, 0, 160, 120]
TAG = {'width': 14, 'height': 4}


def line_element(element_id, category, line):
    (x1, y1), (x2, y2) = line
    return {'id': element_id, 'source': 'host', 'categoryId': category, 'viewportId': 'view',
            'anchor': [(x1 + x2) / 2, (y1 + y2) / 2], 'geometry': [line], 'anchorRegion': {'segments': [line]}}


def block_element(element_id, x, y, width, height):
    ring = [[x, y], [x + width, y], [x + width, y + height], [x, y + height], [x, y]]
    return {'id': element_id, 'source': 'host', 'categoryId': 'blocks', 'viewportId': 'view',
            'anchor': [x, y], 'geometry': [], 'fills': [{'rings': [ring]}]}


def synthetic_drawing(seed):
    rng = random.Random(seed)
    elements = []
    for bundle in range(6):
        horizontal = rng.random() < 0.5
        step, length = rng.uniform(0.8, 2.5), rng.uniform(8, 35)
        x, y = rng.uniform(10, 110), rng.uniform(10, 85)
        for i in range(rng.randint(6, 12)):
            offset = i * step
            line = [[x, y + offset], [x + length, y + offset]] if horizontal else [[x + offset, y], [x + offset, y + length]]
            elements.append(line_element(f'pipe{bundle}_{i}', 'pipes', line))
    for i in range(6):
        elements.append(block_element(f'block{i}', rng.uniform(5, 140), rng.uniform(5, 105),
                                      rng.uniform(4, 14), rng.uniform(4, 10)))
    snapshot = {'schemaVersion': 'synthetic', 'snapshotId': f'synthetic{seed}', 'bounds': SHEET,
                'viewports': [{'id': 'view', 'bounds': SHEET}], 'elements': elements}
    settings = {'categories': [{'id': 'pipes', 'enabled': True, 'tagSize': TAG},
                               {'id': 'blocks', 'enabled': False, 'tagSize': TAG}],
                'placement': {'ignoreLinkedElements': False, 'skipAlreadyTaggedElements': True}}
    return snapshot, settings
