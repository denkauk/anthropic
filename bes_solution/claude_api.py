import sys

import anthropic

DEFAULT_MODEL = 'claude-sonnet-5-5'
PRICES = {
    'claude-sonnet-5-5': {'input': 2, 'output': 10, 'cache_write': 2.5, 'cache_read': 0.1},
    'claude-opus-5-5': {'input': 4, 'output': 20, 'cache_write': 5, 'cache_read': 0.2},
}


def cost_usd(model, usage):
    price = PRICES.get(model)
    if price is None:
        return None
    total = usage.input_tokens * price['input'] + usage.output_tokens * price['output']
    total += (getattr(usage, 'cache_creation_input_tokens', 0) or 0) * price['cache_write']
    total += (getattr(usage, 'cache_read_input_tokens', 0) or 0) * price['cache_read']
    return total / 1e6


def connect():
    client = anthropic.Anthropic()
    if not client.api_key:
        sys.exit('ANTHROPIC_API_KEY is not set in this terminal')
    return client


def explain(error):
    if isinstance(error, anthropic.AuthenticationError):
        return 'Claude API rejected the key, check ANTHROPIC_API_KEY'
    if isinstance(error, anthropic.APIStatusError):
        return f'Claude API error {error.status_code}: {error.message}'
    if isinstance(error, anthropic.APIConnectionError):
        return f'No connection to the Claude API: {error.__cause__ or error}'
    return str(error)
