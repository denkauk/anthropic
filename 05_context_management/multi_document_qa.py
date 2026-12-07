import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Multi-document question answering with source attribution."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("MULTI-DOCUMENT Q&A WITH SOURCE ATTRIBUTION")
    print("=" * 80)

    # Multiple source documents
    doc1 = """
SOURCE: Engineering Handbook v2.3

Deployment Process:
All production deployments must follow our blue-green deployment strategy. This involves:
1. Deploy to green environment
2. Run automated test suite (minimum 95% pass rate required)
3. Perform manual smoke testing
4. Gradually shift traffic (10%, 50%, 100% over 30 minutes)
5. Monitor error rates and latency
6. Rollback if error rate exceeds 0.1% or p99 latency increases >20%

Deployments are only permitted during business hours (9 AM - 5 PM PST) unless approved 
by VP of Engineering for emergency hotfixes.
"""

    doc2 = """
SOURCE: Security Policy Document

Production Access:
Access to production systems is granted based on the principle of least privilege. 
Developers have read-only access by default. Write access requires:
- Manager approval
- Security team review
- Completion of production access training
- MFA enabled on all accounts

All production access is logged and audited quarterly. Access is automatically revoked 
after 90 days and must be re-requested with business justification.
"""

    doc3 = """
SOURCE: Incident Response Playbook

Severity Levels:
- SEV1: Complete service outage or data breach - Page on-call immediately
- SEV2: Partial degradation affecting >20% users - Notify on-call within 15 mins
- SEV3: Minor issues affecting <5% users - Create ticket, address in next sprint

For SEV1 incidents:
1. Page on-call engineer and engineering manager
2. Create incident channel in Slack
3. Notify customer support team
4. Begin incident timeline documentation
5. Establish communication cadence (every 30 mins)
6. Do NOT deploy new changes until incident resolved
"""

    documents = {
        "Engineering Handbook": doc1,
        "Security Policy": doc2,
        "Incident Response Playbook": doc3
    }

    print(f"Loaded {len(documents)} documents:\n")
    for doc_name in documents.keys():
        print(f"  - {doc_name}")

    # Question requiring multi-document synthesis
    question = """
An engineer needs to deploy a critical security patch during a SEV2 incident. 
What are the requirements and considerations they need to be aware of across 
our policies? Please cite specific sources.
"""

    print(f"\n{'=' * 80}")
    print(f"QUESTION:\n{question}")
    print('=' * 80)

    # Construct prompt with all documents
    docs_section = "\n\n".join([
        f"<document name='{name}'>\n{content}\n</document>"
        for name, content in documents.items()
    ])

    prompt = f"""
{docs_section}

<question>
{question}
</question>

<instructions>
Answer the question by synthesizing information from the provided documents.
For each point you make, cite the specific source document.
If documents have conflicting information or policies, note the conflict.
</instructions>
"""

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=3000,
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"\nAnswer:\n{response.content[0].text}\n")

    print("-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print(f"  Total Tokens: {response.usage.input_tokens + response.usage.output_tokens}")

    # Estimate cost (pricing as of knowledge cutoff)
    # Claude 3.5 Sonnet: $3 per MTok input, $15 per MTok output
    input_cost = (response.usage.input_tokens / 1_000_000) * 3
    output_cost = (response.usage.output_tokens / 1_000_000) * 15
    total_cost = input_cost + output_cost

    print(f"\nESTIMATED COST:")
    print(f"  Input: ${input_cost:.6f}")
    print(f"  Output: ${output_cost:.6f}")
    print(f"  Total: ${total_cost:.6f}")
    print("=" * 80)


if __name__ == "__main__":
    main()