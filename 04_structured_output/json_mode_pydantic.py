import os
import json
from dotenv import load_dotenv
import anthropic
from pydantic import BaseModel, Field, ValidationError
from typing import List

load_dotenv()


class ProductReview(BaseModel):
    """Pydantic model for structured product review data."""
    sentiment: str = Field(..., description="Sentiment: positive, negative, or neutral")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    pros: List[str] = Field(..., description="List of positive aspects")
    cons: List[str] = Field(..., description="List of negative aspects")
    recommended: bool = Field(..., description="Whether product is recommended")
    target_audience: str = Field(..., description="Primary target audience")


class ProductAnalysis(BaseModel):
    """Complete product analysis structure."""
    review: ProductReview
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    key_topics: List[str]


def main():
    """JSON output with Pydantic validation."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("JSON MODE WITH PYDANTIC VALIDATION")
    print("=" * 80)

    # Generate JSON schema from Pydantic model
    schema = ProductAnalysis.model_json_schema()

    review_text = """
This smartphone exceeded my expectations! The camera quality is phenomenal, especially 
in low light. The processor is lightning fast and handles multitasking with ease. 
Battery easily lasts a full day of heavy use. The only drawbacks are the lack of 
expandable storage and the price point is quite high. I'd rate it 4.5/5. Perfect for 
photography enthusiasts and power users.
"""

    prompt = f"""
Analyze this product review and return a JSON object matching this exact schema:

<schema>
{json.dumps(schema, indent=2)}
</schema>

<review>
{review_text}
</review>

Return ONLY the JSON object, no additional text. Ensure all fields match the schema requirements.
"""

    print("Pydantic Model: ProductAnalysis")
    print(f"Review to analyze:\n{review_text}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text

    # Extract JSON
    if "```json" in response_text:
        json_start = response_text.find("```json") + 7
        json_end = response_text.find("```", json_start)
        json_str = response_text[json_start:json_end].strip()
    elif "```" in response_text:
        json_start = response_text.find("```") + 3
        json_end = response_text.find("```", json_start)
        json_str = response_text[json_start:json_end].strip()
    else:
        json_str = response_text.strip()

    print(f"Raw JSON Response:\n{json_str}\n")

    # Validate with Pydantic
    try:
        parsed_data = json.loads(json_str)
        validated_analysis = ProductAnalysis(**parsed_data)

        print("✓ PYDANTIC VALIDATION SUCCESSFUL\n")
        print("Validated Data Structure:")
        print(validated_analysis.model_dump_json(indent=2))

        print("\n" + "-" * 80)
        print("EXTRACTED FIELDS:")
        print(f"  Sentiment: {validated_analysis.review.sentiment}")
        print(f"  Rating: {validated_analysis.review.rating}/5")
        print(f"  Pros: {', '.join(validated_analysis.review.pros)}")
        print(f"  Cons: {', '.join(validated_analysis.review.cons)}")
        print(f"  Recommended: {validated_analysis.review.recommended}")
        print(f"  Target Audience: {validated_analysis.review.target_audience}")
        print(f"  Confidence: {validated_analysis.confidence_score}")
        print(f"  Key Topics: {', '.join(validated_analysis.key_topics)}")

    except ValidationError as e:
        print("✗ PYDANTIC VALIDATION FAILED")
        print(f"Errors:\n{e}")
    except json.JSONDecodeError as e:
        print(f"✗ JSON PARSE ERROR: {e}")

    print("\n" + "-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()