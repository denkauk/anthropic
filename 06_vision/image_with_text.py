import os
import base64
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Combined image and text analysis for complex workflows."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("COMBINED IMAGE + TEXT ANALYSIS")
    print("=" * 80)

    # Sample image (1x1 pixel for demo)
    sample_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="

    # Use case: Product design feedback
    design_context = """
DESIGN BRIEF:
This is a mockup for our new mobile app login screen. 
Target audience: 25-45 year old professionals
Brand colors: Blue (#0066CC) and White
Requirements: Clean, modern, accessible (WCAG AA compliant)

FEEDBACK NEEDED:
1. Does the design align with our brand guidelines?
2. Is the visual hierarchy clear?
3. Are there any accessibility concerns?
4. Suggestions for improvement?
"""

    print("Use Case: Product Design Review")
    print(f"Context:\n{design_context}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=3000,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": design_context
                    },
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": sample_image,
                        },
                    },
                    {
                        "type": "text",
                        "text": "Please review the design mockup based on the brief above and provide detailed feedback."
                    }
                ],
            }
        ],
    )

    print(f"Design Review:\n{response.content[0].text}\n")

    print("-" * 80)
    print("METADATA:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")

    # Use case 2: Document extraction
    print("\n" + "=" * 80)
    print("USE CASE 2: DOCUMENT DATA EXTRACTION")
    print("=" * 80)

    extraction_context = """
Extract all text and data from this document image.
Structure the output as:
- Document Type
- Key Fields (name, date, amounts, etc.)
- Tables (if any)
- Additional notes or observations

Return the data in a structured JSON format.
"""

    response_extraction = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": sample_image,
                        },
                    },
                    {
                        "type": "text",
                        "text": extraction_context
                    }
                ],
            }
        ],
    )

    print(f"Extracted Data:\n{response_extraction.content[0].text}\n")

    print(f"Metadata:")
    print(f"  Stop Reason: {response_extraction.stop_reason}")
    print(f"  Output Tokens: {response_extraction.usage.output_tokens}")

    # Use case 3: Multi-turn with image context
    print("\n" + "=" * 80)
    print("USE CASE 3: MULTI-TURN CONVERSATION WITH IMAGE")
    print("=" * 80)

    # First turn
    conversation = [
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": sample_image,
                    },
                },
                {
                    "type": "text",
                    "text": "What colors do you see in this image?"
                }
            ],
        }
    ]

    response_turn1 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    print(f"Turn 1 - User: What colors do you see in this image?")
    print(f"Turn 1 - Assistant: {response_turn1.content[0].text}\n")

    # Add assistant response to conversation
    conversation.append({
        "role": "assistant",
        "content": response_turn1.content
    })

    # Second turn - reference previous discussion
    conversation.append({
        "role": "user",
        "content": "Based on those colors, what mood or feeling does the image convey?"
    })

    response_turn2 = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=conversation
    )

    print(f"Turn 2 - User: Based on those colors, what mood or feeling does the image convey?")
    print(f"Turn 2 - Assistant: {response_turn2.content[0].text}\n")

    print("-" * 80)
    print("MULTI-TURN SUMMARY:")
    print(f"  Turn 1 Tokens: {response_turn1.usage.input_tokens + response_turn1.usage.output_tokens}")
    print(f"  Turn 2 Tokens: {response_turn2.usage.input_tokens + response_turn2.usage.output_tokens}")
    print(
        f"  Total: {response_turn1.usage.input_tokens + response_turn1.usage.output_tokens + response_turn2.usage.input_tokens + response_turn2.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()