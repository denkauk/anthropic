import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KINDS = ('defect', 'preference')
CHECKS = {
    'locality': 'leaders are longer than needed or tags are far from their targets',
    'alignment': 'tags of one group are not aligned or not orthogonal',
    'geometry_contacts': 'a leader or tag touches model geometry of other elements',
    'anchor': 'the leader does not start at a permitted point of its own target',
    'fixed': 'contact with an existing annotation',
    'leader_collision': 'leaders cross or share a segment',
    'body_geometry': 'a tag covers its own target',
    'body_collision': 'tags overlap each other',
    'viewport': 'a tag or leader leaves its viewport',
    'midpoint': 'the leader does not end at the midpoint of a tag side',
    'leader_body': 'a leader passes through another tag',
    'fill_hole': 'solid fill is treated as free space, or an opening as solid',
    'landing': 'the leader reaches the tag without a short horizontal landing',
    'bends': 'the leader has unnecessary bends',
    'coverage': 'an eligible target has no tag',
}


def validate_rules(rows):
    if not isinstance(rows, list) or len(rows) != 32:
        raise ValueError('Expected 32 rules')
    for number, row in enumerate(rows, 1):
        valid = (isinstance(row, dict) and row.get('id') == f'P{number:02}' and row.get('page') == number + 2
                 and row.get('check') in CHECKS and row.get('kind') in KINDS
                 and isinstance(row.get('intent'), str) and row['intent'].strip())
        if not valid:
            raise ValueError(f'Invalid rule {number}')
    return rows


def load_rules(path=ROOT / 'rules.json'):
    return validate_rules(json.loads(Path(path).read_text(encoding='utf-8')))


def score(rows, reviewed=None):
    reviewed = reviewed or load_rules()
    wrong = {field: [a['id'] for a, b in zip(rows, reviewed) if a[field] != b[field]] for field in ('kind', 'check')}
    return {f'{field}_correct': f'{32 - len(ids)}/32' for field, ids in wrong.items()} | {'differences': wrong}
