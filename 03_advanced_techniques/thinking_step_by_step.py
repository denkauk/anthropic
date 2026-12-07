import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Extended thinking technique for complex problem solving."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("THINKING STEP BY STEP (EXTENDED THINKING)")
    print("=" * 80)

    complex_problem = """
A software company is deciding between two cloud providers:

Provider A:
- Base cost: $1000/month
- $0.10 per GB storage
- $0.05 per GB bandwidth
- Free support

Provider B:
- Base cost: $800/month
- $0.12 per GB storage
- $0.04 per GB bandwidth
- Support: $200/month

The company uses 5TB storage and 10TB bandwidth monthly.
Which provider is more cost-effective and by how much annually?
"""

    prompt = f"""
<problem>
{complex_problem}
</problem>

<instructions>
Before answering, think through this problem step by step inside <thinking> tags:
1. Convert TB to GB
2. Calculate Provider A total monthly cost
3. Calculate Provider B total monthly cost
4. Compare and determine annual savings

After your thinking, provide a clear final answer.
</instructions>
"""

    print(f"Complex Problem:\n{complex_problem}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=3000,
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"Response with Thinking:\n{response.content[0].text}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)

    # Extended thinking with explicit reasoning chain
    print("\n" + "=" * 80)
    print("EXTENDED THINKING: MULTI-STEP REASONING")
    print("=" * 80)

    reasoning_prompt = """
You are tasked with designing a caching strategy for a high-traffic e-commerce site.

Requirements:
- 1M daily active users
- Product catalog: 100K items
- 70% of traffic goes to top 1000 products
- Average session: 5 page views
- Budget: $5000/month for caching infrastructure

Think through:
1. Cache architecture (layers, technologies)
2. What to cache and cache invalidation strategy
3. Cost-benefit analysis
4. Potential risks and mitigations

Use <thinking> tags to work through each aspect, then provide your recommendation.
"""

    response_2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": reasoning_prompt}]
    )

    print(f"Extended Reasoning Response:\n{response_2.content[0].text}\n")

    print("-" * 80)
    print("METADATA:")
    print(f"  Stop Reason: {response_2.stop_reason}")
    print(f"  Output Tokens: {response_2.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()