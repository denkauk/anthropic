import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Document analysis with context management."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("DOCUMENT ANALYSIS WITH CONTEXT MANAGEMENT")
    print("=" * 80)

    # Long document for analysis
    document = """
EXECUTIVE SUMMARY: Q4 2024 PERFORMANCE REVIEW

Financial Performance:
Our Q4 2024 results demonstrate strong momentum across all business segments. Total revenue 
reached $125M, representing a 32% year-over-year increase. EBITDA margins improved to 28%, 
up from 24% in Q4 2023, driven by operational efficiencies and improved pricing power.

Product Development:
We launched three major product updates during the quarter:
1. Enterprise AI Platform v2.0 - featuring improved latency (down 40%) and expanded model support
2. Mobile SDK Beta - enabling on-device inference for privacy-sensitive applications
3. Analytics Dashboard Pro - real-time monitoring with custom alerting

Customer Metrics:
- Total customers: 12,450 (up 2,100 from Q3)
- Enterprise customers: 850 (up 150 from Q3)
- Net Revenue Retention: 142%
- Average deal size: $45,000 (up from $38,000)
- Customer satisfaction (NPS): 72

Operational Highlights:
- Expanded engineering team by 35 people
- Opened new EMEA headquarters in London
- Achieved SOC 2 Type II compliance
- Reduced average support response time to under 2 hours

Challenges and Risks:
- Increased competition in the mid-market segment
- Higher customer acquisition costs (+15% vs Q3)
- Ongoing talent retention challenges in AI/ML roles
- Dependency on third-party API providers

Strategic Priorities for Q1 2025:
1. Launch self-service tier to reduce CAC
2. Expand into APAC markets (Japan, Singapore)
3. Develop strategic partnerships with system integrators
4. Invest in developer community and open-source initiatives
5. Enhance security and compliance offerings for regulated industries

Financial Outlook:
We are raising our FY 2025 revenue guidance to $550-575M (from $520-550M), reflecting 
strong pipeline growth and improved retention metrics. We expect to maintain EBITDA 
margins in the 26-29% range while investing in growth initiatives.
"""

    print(f"Document Length: {len(document)} characters\n")

    # Multiple analysis tasks
    questions = [
        "What were the key financial metrics and how did they compare to last year?",
        "Summarize the main challenges and risks mentioned.",
        "What are the strategic priorities for Q1 2025?",
        "Extract all numerical KPIs into a structured format."
    ]

    for i, question in enumerate(questions, 1):
        print(f"\n{'=' * 80}")
        print(f"QUESTION {i}: {question}")
        print('=' * 80)

        prompt = f"""
<document>
{document}
</document>

<question>
{question}
</question>

Analyze the document and provide a comprehensive answer to the question.
"""

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )

        print(f"\nAnswer:\n{response.content[0].text}")

        print(f"\nMetadata:")
        print(f"  Stop Reason: {response.stop_reason}")
        print(f"  Input Tokens: {response.usage.input_tokens}")
        print(f"  Output Tokens: {response.usage.output_tokens}")

    print("\n" + "=" * 80)
    print("DOCUMENT ANALYSIS COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()