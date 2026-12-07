import os
from typing import Dict, Any, List
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Prompt templates for consistent, maintainable production prompts."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("PROMPT TEMPLATES - PRODUCTION PATTERN")
    print("=" * 80)

    class PromptTemplate:
        """Reusable prompt template with variable substitution."""

        def __init__(self, name: str, template: str, variables: List[str]):
            self.name = name
            self.template = template
            self.variables = variables

        def render(self, **kwargs) -> str:
            """Render template with provided variables."""
            missing = set(self.variables) - set(kwargs.keys())
            if missing:
                raise ValueError(f"Missing required variables: {missing}")

            return self.template.format(**kwargs)

        def validate_inputs(self, **kwargs) -> bool:
            """Validate that all required inputs are provided."""
            return set(self.variables) == set(kwargs.keys())

    # Define reusable templates
    TEMPLATES = {
        "customer_support": PromptTemplate(
            name="Customer Support Response",
            template="""
<context>
Customer: {customer_name}
Account Type: {account_type}
Issue Category: {issue_category}
</context>

<customer_message>
{customer_message}
</customer_message>

<instructions>
You are a helpful customer support agent for {company_name}. 
Respond to the customer's message:
1. Acknowledge their concern
2. Provide a clear solution or next steps
3. Be empathetic and professional
4. Keep response concise (under 200 words)
</instructions>
""",
            variables=["customer_name", "account_type", "issue_category", "customer_message", "company_name"]
        ),

        "code_review": PromptTemplate(
            name="Code Review",
            template="""
<code_context>
Language: {language}
Purpose: {purpose}
</code_context>

<code>
{code}
</code>

<review_criteria>
Please review this code for:
1. Code quality and best practices
2. Potential bugs or errors
3. Performance considerations
4. Security concerns
5. Suggestions for improvement

Provide specific, actionable feedback.
</review_criteria>
""",
            variables=["language", "purpose", "code"]
        ),

        "document_summary": PromptTemplate(
            name="Document Summarization",
            template="""
<document_metadata>
Type: {doc_type}
Target Audience: {audience}
Summary Length: {length}
</document_metadata>

<document>
{document_text}
</document>

<instructions>
Create a {length} summary of this document for {audience}.
Focus on key points, main arguments, and actionable insights.
</instructions>
""",
            variables=["doc_type", "audience", "length", "document_text"]
        ),

        "data_extraction": PromptTemplate(
            name="Structured Data Extraction",
            template="""
<extraction_schema>
{schema}
</extraction_schema>

<source_text>
{source_text}
</source_text>

<instructions>
Extract structured data from the source text according to the schema.
Return ONLY valid JSON matching the schema.
If a field cannot be determined, use null.
</instructions>
""",
            variables=["schema", "source_text"]
        )
    }

    # Example 1: Customer Support
    print("\nEXAMPLE 1: CUSTOMER SUPPORT TEMPLATE")
    print("-" * 80)

    support_prompt = TEMPLATES["customer_support"].render(
        customer_name="John Doe",
        account_type="Premium",
        issue_category="Billing",
        customer_message="I was charged twice for my subscription this month. Can you help?",
        company_name="TechCorp"
    )

    print(f"Rendered Prompt:\n{support_prompt}\n")

    response1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": support_prompt}]
    )

    print(f"Response:\n{response1.content[0].text}\n")
    print(f"Tokens: {response1.usage.input_tokens} in, {response1.usage.output_tokens} out")

    # Example 2: Code Review
    print("\n" + "=" * 80)
    print("EXAMPLE 2: CODE REVIEW TEMPLATE")
    print("-" * 80)

    code_sample = """
def calculate_total(items):
    total = 0
    for item in items:
        total = total + item['price'] * item['quantity']
    return total
"""

    review_prompt = TEMPLATES["code_review"].render(
        language="Python",
        purpose="Calculate total price from shopping cart items",
        code=code_sample
    )

    response2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": review_prompt}]
    )

    print(f"Code Review:\n{response2.content[0].text}\n")
    print(f"Tokens: {response2.usage.input_tokens} in, {response2.usage.output_tokens} out")

    # Example 3: Batch processing with template
    print("\n" + "=" * 80)
    print("EXAMPLE 3: BATCH PROCESSING WITH TEMPLATE")
    print("-" * 80)

    documents_to_summarize = [
        {
            "doc_type": "Research Paper",
            "audience": "executives",
            "length": "brief",
            "document_text": "This paper explores the impact of artificial intelligence on healthcare outcomes. Studies show 30% improvement in diagnostic accuracy when AI assists radiologists. Implementation challenges include data privacy, integration costs, and training requirements."
        },
        {
            "doc_type": "Technical Specification",
            "audience": "developers",
            "length": "detailed",
            "document_text": "API v2.0 introduces rate limiting (1000 req/hour), webhook support for real-time updates, and improved authentication using OAuth 2.0. Breaking changes include removal of legacy endpoints and new required headers."
        }
    ]

    summaries = []
    total_tokens = 0

    for i, doc in enumerate(documents_to_summarize, 1):
        print(f"\nProcessing document {i}/{len(documents_to_summarize)}...")

        summary_prompt = TEMPLATES["document_summary"].render(**doc)

        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": summary_prompt}]
        )

        summaries.append({
            "doc_type": doc["doc_type"],
            "summary": response.content[0].text,
            "tokens": response.usage.output_tokens
        })

        total_tokens += response.usage.input_tokens + response.usage.output_tokens

        print(f"  Summary: {response.content[0].text[:100]}...")
        print(f"  Tokens: {response.usage.output_tokens}")

    print(f"\n✓ Processed {len(summaries)} documents")
    print(f"  Total tokens: {total_tokens}")

    # Template management
    print("\n" + "=" * 80)
    print("TEMPLATE MANAGEMENT")
    print("-" * 80)

    class TemplateManager:
        """Manage and version prompt templates."""

        def __init__(self):
            self.templates = {}
            self.versions = {}

        def add_template(self, key: str, template: PromptTemplate, version: str = "1.0"):
            """Add or update a template."""
            if key not in self.versions:
                self.versions[key] = []

            self.templates[key] = template
            self.versions[key].append({
                "version": version,
                "template": template,
                "added_at": datetime.now().isoformat()
            })

        def get_template(self, key: str) -> PromptTemplate:
            """Retrieve current template."""
            if key not in self.templates:
                raise KeyError(f"Template '{key}' not found")
            return self.templates[key]

        def list_templates(self) -> List[str]:
            """List all template keys."""
            return list(self.templates.keys())

        def get_version_history(self, key: str) -> List[Dict]:
            """Get version history for a template."""
            return self.versions.get(key, [])

    from datetime import datetime

    manager = TemplateManager()

    # Add templates to manager
    for key, template in TEMPLATES.items():
        manager.add_template(key, template, version="1.0")

    print("Available Templates:")
    for template_key in manager.list_templates():
        template = manager.get_template(template_key)
        print(f"  - {template_key}: {template.name}")
        print(f"    Variables: {', '.join(template.variables)}")

    # Example: Template validation
    print("\n" + "=" * 80)
    print("TEMPLATE VALIDATION")
    print("-" * 80)

    support_template = manager.get_template("customer_support")

    # Valid inputs
    valid_inputs = {
        "customer_name": "Jane Smith",
        "account_type": "Basic",
        "issue_category": "Technical",
        "customer_message": "The app keeps crashing",
        "company_name": "TechCorp"
    }

    print("Testing valid inputs...")
    if support_template.validate_inputs(**valid_inputs):
        print("✓ Validation passed")
        rendered = support_template.render(**valid_inputs)
        print(f"  Template rendered successfully ({len(rendered)} characters)")

    # Invalid inputs (missing variable)
    invalid_inputs = {
        "customer_name": "Jane Smith",
        "account_type": "Basic",
        # Missing other required fields
    }

    print("\nTesting invalid inputs...")
    try:
        support_template.render(**invalid_inputs)
        print("✗ Should have failed validation")
    except ValueError as e:
        print(f"✓ Validation correctly failed: {e}")

    print("\n" + "=" * 80)
    print("PROMPT TEMPLATE PATTERNS DEMONSTRATED")
    print("=" * 80)


if __name__ == "__main__":
    main()