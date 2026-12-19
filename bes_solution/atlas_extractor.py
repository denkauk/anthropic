import argparse
import base64
import json
import sys
import time
from pathlib import Path

import anthropic

from atlas_rules import CHECKS, KINDS, score, validate_rules
from claude_api import DEFAULT_MODEL, connect, cost_usd, explain

RULE = {
    'type': 'object',
    'properties': {
        'id': {'type': 'string', 'description': 'P01 to P32'},
        'page': {'type': 'integer', 'description': 'physical PDF page number'},
        'kind': {'type': 'string', 'enum': list(KINDS)},
        'check': {'type': 'string', 'enum': list(CHECKS)},
        'intent': {'type': 'string', 'description': 'the rule in one sentence, in your own words'},
    },
    'required': ['id', 'page', 'kind', 'check', 'intent'],
    'additionalProperties': False,
}
ANSWER = {
    'type': 'object',
    'properties': {'rules': {'type': 'array', 'items': RULE}},
    'required': ['rules'],
    'additionalProperties': False,
}


def build_prompt():
    checks = '\n'.join(f'- {name}: {meaning}' for name, meaning in CHECKS.items())
    return f'''The PDF compares an undesirable and a preferred annotation layout for patterns P01 to P32, one per page.
For every pattern look at both drawings and the text, then decide what is wrong with the undesirable layout.
Return 32 rules ordered from P01 to P32.

kind: whether the atlas treats the problem as a defect or as a layout preference.
check: the one identifier that fits best:
{checks}'''


def ask_claude(client, model, pdf_bytes):
    document = {'type': 'base64', 'media_type': 'application/pdf', 'data': base64.b64encode(pdf_bytes).decode()}
    return client.messages.create(
        model=model,
        max_tokens=16000,
        messages=[{'role': 'user', 'content': [
            {'type': 'document', 'source': document},
            {'type': 'text', 'text': build_prompt()},
        ]}],
        output_config={'format': {'type': 'json_schema', 'schema': ANSWER}},
    )


def extract(client, model, pdf_path, output):
    started = time.perf_counter()
    response = ask_claude(client, model, Path(pdf_path).read_bytes())
    cost = cost_usd(model, response.usage)
    report = {
        'model': model,
        'seconds': round(time.perf_counter() - started, 1),
        'input_tokens': response.usage.input_tokens,
        'output_tokens': response.usage.output_tokens,
        'cost_usd': None if cost is None else round(cost, 4),
        'stop_reason': response.stop_reason,
    }

    text = ''.join(block.text for block in response.content if block.type == 'text')
    output = Path(output)
    try:
        rules = validate_rules(json.loads(text)['rules'])
    except (ValueError, KeyError, TypeError) as error:
        output.with_suffix('.raw.txt').write_text(text, encoding='utf-8')
        report.update(status='unusable answer', reason=str(error))
    else:
        output.write_text(json.dumps(rules, indent=2, ensure_ascii=False), encoding='utf-8')
        report.update(status='ok', **score(rules))
    output.with_suffix('.report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description='Classify the atlas patterns with Claude')
    parser.add_argument('pdf', help='path to Annotation_Pattern_Atlas.pdf')
    parser.add_argument('--authorized', action='store_true', help='BES allows sending the atlas to the Claude API')
    parser.add_argument('--model', default=DEFAULT_MODEL)
    parser.add_argument('--output', default='claude_rules.json')
    args = parser.parse_args()

    if not args.authorized:
        parser.error('the atlas is sent to the Claude API; add --authorized if BES allows it')
    if not Path(args.pdf).is_file():
        parser.error(f'file not found: {args.pdf}')

    try:
        report = extract(connect(), args.model, args.pdf, args.output)
    except anthropic.APIError as error:
        sys.exit(explain(error))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
