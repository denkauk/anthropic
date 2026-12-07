import os
import json
from datetime import datetime
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Production cost tracking and monitoring."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("PRODUCTION COST TRACKING")
    print("=" * 80)

    # Pricing (as of knowledge cutoff - verify current pricing)
    PRICING = {
        "claude-haiku-4-5": {
            "input": 3.00,  # per MTok
            "output": 15.00,  # per MTok
            "cache_write": 3.75,  # per MTok
            "cache_read": 0.30,  # per MTok
        },
        "claude-3-haiku-20240307": {
            "input": 0.25,
            "output": 1.25,
            "cache_write": 0.30,
            "cache_read": 0.03,
        }
    }

    class CostTracker:
        """Track API costs across requests."""

        def __init__(self):
            self.requests = []
            self.total_cost = 0.0

        def track_request(self, model, usage, request_type="standard"):
            """Track a single request's cost."""

            pricing = PRICING.get(model, PRICING["claude-haiku-4-5"])

            # Calculate costs
            input_cost = (usage.input_tokens / 1_000_000) * pricing["input"]
            output_cost = (usage.output_tokens / 1_000_000) * pricing["output"]

            cache_write_cost = 0
            cache_read_cost = 0

            if hasattr(usage, 'cache_creation_input_tokens') and usage.cache_creation_input_tokens:
                cache_write_cost = (usage.cache_creation_input_tokens / 1_000_000) * pricing["cache_write"]

            if hasattr(usage, 'cache_read_input_tokens') and usage.cache_read_input_tokens:
                cache_read_cost = (usage.cache_read_input_tokens / 1_000_000) * pricing["cache_read"]

            request_cost = input_cost + output_cost + cache_write_cost + cache_read_cost
            self.total_cost += request_cost

            request_data = {
                "timestamp": datetime.now().isoformat(),
                "model": model,
                "type": request_type,
                "tokens": {
                    "input": usage.input_tokens,
                    "output": usage.output_tokens,
                    "cache_write": getattr(usage, 'cache_creation_input_tokens', 0),
                    "cache_read": getattr(usage, 'cache_read_input_tokens', 0),
                },
                "costs": {
                    "input": input_cost,
                    "output": output_cost,
                    "cache_write": cache_write_cost,
                    "cache_read": cache_read_cost,
                    "total": request_cost,
                }
            }

            self.requests.append(request_data)
            return request_data

        def get_summary(self):
            """Get cost summary."""
            if not self.requests:
                return {"total_requests": 0, "total_cost": 0}

            total_tokens = sum(
                r["tokens"]["input"] + r["tokens"]["output"] +
                r["tokens"]["cache_write"] + r["tokens"]["cache_read"]
                for r in self.requests
            )

            return {
                "total_requests": len(self.requests),
                "total_cost": self.total_cost,
                "total_tokens": total_tokens,
                "average_cost_per_request": self.total_cost / len(self.requests),
                "cost_breakdown": {
                    "input": sum(r["costs"]["input"] for r in self.requests),
                    "output": sum(r["costs"]["output"] for r in self.requests),
                    "cache_write": sum(r["costs"]["cache_write"] for r in self.requests),
                    "cache_read": sum(r["costs"]["cache_read"] for r in self.requests),
                }
            }

        def export_to_json(self, filename="cost_report.json"):
            """Export tracking data to JSON."""
            report = {
                "generated_at": datetime.now().isoformat(),
                "summary": self.get_summary(),
                "requests": self.requests
            }

            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)

            return filename

    # Initialize tracker
    tracker = CostTracker()

    # Simulate multiple requests
    print("\nSimulating production requests...")
    print("-" * 80)

    requests_to_make = [
        ("User query: Product information", "What are the main features of your product?"),
        ("User query: Technical support", "How do I integrate the API?"),
        ("User query: Pricing", "What are the pricing tiers?"),
        ("Document analysis", "Analyze this: " + "Sample document content. " * 50),
        ("Code review", "Review this code:\n\ndef example():\n    pass\n" * 10),
    ]

    for i, (request_type, prompt) in enumerate(requests_to_make, 1):
        print(f"\nRequest {i}/{len(requests_to_make)}: {request_type}")

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        # Track cost
        cost_data = tracker.track_request(
            model=response.model,
            usage=response.usage,
            request_type=request_type
        )

        print(f"  Tokens: {cost_data['tokens']['input']} in, {cost_data['tokens']['output']} out")
        print(f"  Cost: ${cost_data['costs']['total']:.6f}")
        print(f"  Running Total: ${tracker.total_cost:.6f}")

    # Print summary
    print("\n" + "=" * 80)
    print("COST SUMMARY")
    print("=" * 80)

    summary = tracker.get_summary()

    print(f"\nTotal Requests: {summary['total_requests']}")
    print(f"Total Tokens: {summary['total_tokens']:,}")
    print(f"\nCost Breakdown:")
    print(f"  Input Tokens:        ${summary['cost_breakdown']['input']:.6f}")
    print(f"  Output Tokens:       ${summary['cost_breakdown']['output']:.6f}")
    print(f"  Cache Write Tokens:  ${summary['cost_breakdown']['cache_write']:.6f}")
    print(f"  Cache Read Tokens:   ${summary['cost_breakdown']['cache_read']:.6f}")
    print(f"\nTotal Cost:            ${summary['total_cost']:.6f}")
    print(f"Average Cost/Request:  ${summary['average_cost_per_request']:.6f}")

    # Export report
    report_file = tracker.export_to_json()
    print(f"\n✓ Detailed report exported to: {report_file}")

    # Budget alerting
    print("\n" + "=" * 80)
    print("BUDGET MONITORING")
    print("=" * 80)

    monthly_budget = 100.00  # Example budget
    projected_monthly = summary['total_cost'] * 30  # Rough projection

    print(f"\nMonthly Budget: ${monthly_budget:.2f}")
    print(f"Today's Cost: ${summary['total_cost']:.6f}")
    print(f"Projected Monthly (rough): ${projected_monthly:.2f}")

    if projected_monthly > monthly_budget:
        print(f"\n⚠ WARNING: Projected cost exceeds budget by ${projected_monthly - monthly_budget:.2f}")
    else:
        print(f"\n✓ Within budget (${monthly_budget - projected_monthly:.2f} remaining)")

    # Cost optimization suggestions
    print("\n" + "=" * 80)
    print("COST OPTIMIZATION SUGGESTIONS")
    print("=" * 80)

    avg_output_tokens = sum(r["tokens"]["output"] for r in tracker.requests) / len(tracker.requests)
    cache_usage = sum(r["tokens"]["cache_read"] for r in tracker.requests)

    print("\n1. Token Usage:")
    print(f"   Average output tokens: {avg_output_tokens:.0f}")
    if avg_output_tokens > 1000:
        print("   → Consider reducing max_tokens for shorter responses")

    print(f"\n2. Caching:")
    print(f"   Cache read tokens: {cache_usage}")
    if cache_usage == 0:
        print("   → Consider implementing prompt caching for repeated context")
    else:
        savings = summary['cost_breakdown']['cache_read'] * 9  # 90% savings
        print(f"   → Cache savings: ~${savings:.6f}")

    print(f"\n3. Model Selection:")
    haiku_cost_estimate = summary['total_tokens'] / 1_000_000 * 0.75  # Approximate Haiku cost
    potential_savings = summary['total_cost'] - haiku_cost_estimate
    print(f"   Estimated cost with Claude 3 Haiku: ${haiku_cost_estimate:.6f}")
    if potential_savings > 0:
        print(
            f"   → Potential savings: ${potential_savings:.6f} ({potential_savings / summary['total_cost'] * 100:.1f}%)")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()