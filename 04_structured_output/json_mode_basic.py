import json
import os
import anthropic
from dotenv import load_dotenv

load_dotenv()


def main():
    """Basic JSON mode for structured output."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("JSON MODE - BASIC STRUCTURED OUTPUT")
    print("=" * 80)

    prompt = """
Analyze this customer review and extract structured information:

"I bought this laptop last week and I'm really impressed! The battery life is amazing - 
easily 12 hours. The screen is bright and crisp. Only downside is it's a bit heavy. 
Overall, I'd give it 4 out of 5 stars. Definitely recommend for students."

Return a JSON object with:
- sentiment (positive/negative/neutral)
- rating (1-5)
- pros (array of strings)
- cons (array of strings)
- recommended (boolean)
- target_audience (string)
"""

    print(f"Prompt:\n{prompt}\n")

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )

    response_text = response.content[0].text
    print(f"Raw Response:\n{response_text}\n")

    # Parse and validate JSON
    try:
        # Extract JSON from potential markdown code blocks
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

        parsed_json = json.loads(json_str)
        print("Parsed JSON:")
        print(json.dumps(parsed_json, indent=2))

        # Validate expected fields
        expected_fields = [
            "sentiment",
            "rating",
            "pros",
            "cons",
            "recommended",
            "target_audience",
        ]
        missing_fields = [
            field for field in expected_fields if field not in parsed_json
        ]

        if missing_fields:
            print(f"\nWarning: Missing fields: {missing_fields}")
        else:
            print("\n✓ All expected fields present")

    except json.JSONDecodeError as e:
        print(f"JSON Parse Error: {e}")

    print("\n" + "-" * 80)
    print("RESPONSE METADATA:")
    print(f"  Model: {response.model}")
    print(f"  Stop Reason: {response.stop_reason}")
    print(f"  Input Tokens: {response.usage.input_tokens}")
    print(f"  Output Tokens: {response.usage.output_tokens}")
    print("=" * 80)


if __name__ == "__main__":
    main()
