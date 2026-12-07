import os
import base64
from dotenv import load_dotenv
import anthropic

load_dotenv()


def main():
    """Image analysis using Claude's vision capabilities."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("IMAGE ANALYSIS WITH CLAUDE VISION")
    print("=" * 80)

    # Create a simple base64 encoded image (1x1 red pixel PNG for demonstration)
    # In production, you would load an actual image file
    sample_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg=="

    print("Note: This example uses a sample 1x1 pixel image.")
    print("In production, replace with actual image data.\n")

    # Example 1: Basic image analysis
    print("EXAMPLE 1: BASIC IMAGE DESCRIPTION")
    print("-" * 80)

    response = client.messages.create(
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
                            "data": sample_image_base64,
                        },
                    },
                    {
                        "type": "text",
                        "text": "Describe this image in detail. What do you see?"
                    }
                ],
            }
        ],
    )

    print(f"Response:\n{response.content[0].text}\n")

    print(f"Metadata:")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")

    # Example 2: Structured analysis
    print("\n" + "=" * 80)
    print("EXAMPLE 2: STRUCTURED IMAGE ANALYSIS")
    print("-" * 80)

    structured_prompt = """
Analyze this image and provide a structured response with:

1. Main Subject: What is the primary focus?
2. Colors: Dominant colors present
3. Composition: Layout and arrangement
4. Text: Any visible text (OCR)
5. Objects: List of identifiable objects
6. Suggested Use Cases: Where this image might be used

Return your analysis in a clear, structured format.
"""

    response_structured = client.messages.create(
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
                            "data": sample_image_base64,
                        },
                    },
                    {
                        "type": "text",
                        "text": structured_prompt
                    }
                ],
            }
        ],
    )

    print(f"Structured Analysis:\n{response_structured.content[0].text}\n")

    print(f"Metadata:")
    print(f"  Stop Reason: {response_structured.stop_reason}")
    print(f"  Output Tokens: {response_structured.usage.output_tokens}")

    # Example 3: Image comparison
    print("\n" + "=" * 80)
    print("EXAMPLE 3: MULTIPLE IMAGE COMPARISON")
    print("-" * 80)

    response_multi = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Compare these two images. What are the similarities and differences?"
                    },
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": sample_image_base64,
                        },
                    },
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": sample_image_base64,
                        },
                    },
                ],
            }
        ],
    )

    print(f"Comparison:\n{response_multi.content[0].text}\n")

    print(f"Metadata:")
    print(f"  Stop Reason: {response_multi.stop_reason}")
    print(f"  Input Tokens: {response_multi.usage.input_tokens}")
    print(f"  Output Tokens: {response_multi.usage.output_tokens}")

    print("\n" + "=" * 80)
    print("TOTAL USAGE ACROSS ALL EXAMPLES:")
    total_input = (response.usage.input_tokens +
                   response_structured.usage.input_tokens +
                   response_multi.usage.input_tokens)
    total_output = (response.usage.output_tokens +
                    response_structured.usage.output_tokens +
                    response_multi.usage.output_tokens)
    print(f"  Total Input Tokens: {total_input}")
    print(f"  Total Output Tokens: {total_output}")
    print(f"  Total Tokens: {total_input + total_output}")
    print("=" * 80)


if __name__ == "__main__":
    main()