import os
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Prompt caching for repeated context - cost optimization."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("PROMPT CACHING - BASIC USAGE")
    print("=" * 80)

    # Large static context that doesn't change
    knowledge_base = """
COMPANY KNOWLEDGE BASE - PRODUCT INFORMATION

Product: CloudSync Enterprise
Version: 3.5.2
Release Date: October 2024

FEATURES:
- Real-time file synchronization across unlimited devices
- End-to-end AES-256 encryption
- Version history (30-day retention on Pro, unlimited on Enterprise)
- Selective sync with smart bandwidth management
- Offline mode with automatic conflict resolution
- Admin dashboard with user analytics
- SSO integration (SAML 2.0, OAuth 2.0)
- Compliance: SOC 2 Type II, GDPR, HIPAA
- API access with rate limiting (1000 req/hour Pro, 10000 req/hour Enterprise)
- 99.9% uptime SLA

PRICING:
- Personal: $9.99/month (100GB, 1 user)
- Professional: $19.99/month (1TB, 1 user, advanced features)
- Team: $12.99/user/month (Unlimited storage, 5+ users, team management)
- Enterprise: Custom pricing (All features, dedicated support, custom integrations)

SYSTEM REQUIREMENTS:
- Windows 10/11, macOS 11+, Linux (Ubuntu 20.04+, Fedora 34+)
- Mobile: iOS 14+, Android 10+
- Minimum 4GB RAM, 500MB free disk space
- Internet connection: 1 Mbps minimum, 10 Mbps recommended

SUPPORT:
- Personal/Pro: Email support (24-48 hour response)
- Team: Priority email + chat (12-hour response)
- Enterprise: 24/7 phone + dedicated account manager

INTEGRATIONS:
- Microsoft Office 365, Google Workspace
- Slack, Microsoft Teams
- Salesforce, HubSpot
- Adobe Creative Cloud
- Custom integrations via REST API

SECURITY:
- Zero-knowledge encryption
- Two-factor authentication (TOTP, SMS, hardware keys)
- Remote wipe capability
- Granular sharing permissions
- Audit logs (Enterprise only)
- Data residency options (US, EU, APAC)
"""

    print("Setting up cached context...")
    print(f"Knowledge Base Size: {len(knowledge_base)} characters\n")

    # First request - creates cache
    print("REQUEST 1: Creating cache")
    print("-" * 80)

    question1 = "What are the pricing tiers and what's included in each?"

    response1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a helpful customer support agent for CloudSync Enterprise. Answer questions based on the knowledge base provided."
            },
            {
                "type": "text",
                "text": knowledge_base,
                "cache_control": {"type": "ephemeral"}  # Mark for caching
            }
        ],
        messages=[{"role": "user", "content": question1}]
    )

    print(f"Question: {question1}")
    print(f"Answer: {response1.content[0].text}\n")

    print("Token Usage:")
    print(f"  Input Tokens: {response1.usage.input_tokens}")
    print(f"  Cache Creation Tokens: {getattr(response1.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache Read Tokens: {getattr(response1.usage, 'cache_read_input_tokens', 0)}")
    print(f"  Output Tokens: {response1.usage.output_tokens}")

    # Second request - uses cache
    print("\n" + "=" * 80)
    print("REQUEST 2: Using cached context")
    print("-" * 80)

    question2 = "What security features are available?"

    response2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a helpful customer support agent for CloudSync Enterprise. Answer questions based on the knowledge base provided."
            },
            {
                "type": "text",
                "text": knowledge_base,
                "cache_control": {"type": "ephemeral"}  # Same cached content
            }
        ],
        messages=[{"role": "user", "content": question2}]
    )

    print(f"Question: {question2}")
    print(f"Answer: {response2.content[0].text}\n")

    print("Token Usage:")
    print(f"  Input Tokens: {response2.usage.input_tokens}")
    print(f"  Cache Creation Tokens: {getattr(response2.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache Read Tokens: {getattr(response2.usage, 'cache_read_input_tokens', 0)}")
    print(f"  Output Tokens: {response2.usage.output_tokens}")

    # Third request - continues using cache
    print("\n" + "=" * 80)
    print("REQUEST 3: Continued cache usage")
    print("-" * 80)

    question3 = "What are the system requirements for Windows?"

    response3 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": "You are a helpful customer support agent for CloudSync Enterprise. Answer questions based on the knowledge base provided."
            },
            {
                "type": "text",
                "text": knowledge_base,
                "cache_control": {"type": "ephemeral"}
            }
        ],
        messages=[{"role": "user", "content": question3}]
    )

    print(f"Question: {question3}")
    print(f"Answer: {response3.content[0].text}\n")

    print("Token Usage:")
    print(f"  Input Tokens: {response3.usage.input_tokens}")
    print(f"  Cache Creation Tokens: {getattr(response3.usage, 'cache_creation_input_tokens', 0)}")
    print(f"  Cache Read Tokens: {getattr(response3.usage, 'cache_read_input_tokens', 0)}")
    print(f"  Output Tokens: {response3.usage.output_tokens}")

    # Calculate savings
    print("\n" + "=" * 80)
    print("CACHING EFFICIENCY SUMMARY:")
    print("-" * 80)

    total_cache_creation = getattr(response1.usage, 'cache_creation_input_tokens', 0)
    total_cache_reads = (getattr(response2.usage, 'cache_read_input_tokens', 0) +
                         getattr(response3.usage, 'cache_read_input_tokens', 0))
    total_regular_input = (response1.usage.input_tokens +
                           response2.usage.input_tokens +
                           response3.usage.input_tokens)

    # Cache read tokens cost 10% of regular input tokens
    cost_savings_tokens = total_cache_reads * 0.9  # 90% savings on cached tokens

    print(f"  Total Cache Creation Tokens: {total_cache_creation}")
    print(f"  Total Cache Read Tokens: {total_cache_reads}")
    print(f"  Total Regular Input Tokens: {total_regular_input}")
    print(f"  Effective Token Savings: ~{int(cost_savings_tokens)} tokens")
    print(
        f"  Caching Benefit: {(cost_savings_tokens / (total_regular_input + total_cache_creation + total_cache_reads)) * 100:.1f}% cost reduction")
    print("=" * 80)


if __name__ == "__main__":
    main()