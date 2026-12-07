import os
import time
from dotenv import load_dotenv
import anthropic
from anthropic import APIError, APIConnectionError, RateLimitError, APIStatusError

load_dotenv()


def main():
    """Robust error handling with retry logic."""

    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    print("=" * 80)
    print("ERROR HANDLING WITH RETRY LOGIC")
    print("=" * 80)

    def make_request_with_retry(prompt, max_retries=3, initial_delay=1):
        """Make API request with exponential backoff retry logic."""

        for attempt in range(max_retries):
            try:
                print(f"\nAttempt {attempt + 1}/{max_retries}")
                print("-" * 40)

                response = client.messages.create(
                    model="claude-haiku-4-5",
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt}]
                )

                print(f"✓ Success!")
                print(f"  Stop Reason: {response.stop_reason}")
                print(f"  Tokens: {response.usage.output_tokens}")

                return response

            except RateLimitError as e:
                print(f"✗ Rate Limit Error: {e}")
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)  # Exponential backoff
                    print(f"  Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    print(f"  Max retries reached. Failing.")
                    raise

            except APIConnectionError as e:
                print(f"✗ Connection Error: {e}")
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    print(f"  Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    print(f"  Max retries reached. Failing.")
                    raise

            except APIStatusError as e:
                print(f"✗ API Status Error: {e}")
                print(f"  Status Code: {e.status_code}")

                # Don't retry on client errors (4xx)
                if 400 <= e.status_code < 500:
                    print(f"  Client error - not retrying.")
                    raise

                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    print(f"  Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    print(f"  Max retries reached. Failing.")
                    raise

            except APIError as e:
                print(f"✗ API Error: {e}")
                if attempt < max_retries - 1:
                    delay = initial_delay * (2 ** attempt)
                    print(f"  Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    print(f"  Max retries reached. Failing.")
                    raise

            except Exception as e:
                print(f"✗ Unexpected Error: {type(e).__name__}: {e}")
                raise

    # Test successful request
    print("\nTEST 1: Successful Request")
    print("=" * 80)

    try:
        response = make_request_with_retry(
            "What are the three laws of robotics?",
            max_retries=3
        )
        print(f"\nResponse: {response.content[0].text[:200]}...")

    except Exception as e:
        print(f"\nFinal Error: {e}")

    # Test with validation
    print("\n\n" + "=" * 80)
    print("TEST 2: Request with Response Validation")
    print("=" * 80)

    def make_validated_request(prompt, validator_func, max_retries=3):
        """Make request with response validation."""

        for attempt in range(max_retries):
            try:
                print(f"\nValidation Attempt {attempt + 1}/{max_retries}")
                print("-" * 40)

                response = client.messages.create(
                    model="claude-haiku-4-5",
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt}]
                )

                # Validate response
                if validator_func(response):
                    print(f"✓ Response validated successfully!")
                    return response
                else:
                    print(f"✗ Response validation failed")
                    if attempt < max_retries - 1:
                        print(f"  Retrying...")
                    else:
                        raise ValueError("Response validation failed after max retries")

            except APIError as e:
                print(f"✗ API Error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(1 * (2 ** attempt))
                else:
                    raise

    def validate_json_response(response):
        """Validate that response contains valid JSON."""
        import json
        text = response.content[0].text
        try:
            # Check if response contains JSON
            if "{" in text and "}" in text:
                # Extract JSON portion
                start = text.find("{")
                end = text.rfind("}") + 1
                json_str = text[start:end]
                json.loads(json_str)
                return True
        except:
            pass
        return False

    try:
        json_prompt = """
Return a JSON object with information about Python:
- name
- year_created
- creator
- paradigms (array)

Return ONLY the JSON object.
"""
        response = make_validated_request(
            json_prompt,
            validate_json_response,
            max_retries=3
        )
        print(f"\nValidated Response:\n{response.content[0].text}")

    except Exception as e:
        print(f"\nValidation Error: {e}")

    # Test error categorization
    print("\n\n" + "=" * 80)
    print("TEST 3: Error Categorization and Handling")
    print("=" * 80)

    def categorize_error(error):
        """Categorize errors and return appropriate handling strategy."""

        if isinstance(error, RateLimitError):
            return {
                "category": "Rate Limit",
                "severity": "Medium",
                "retry": True,
                "action": "Apply exponential backoff",
                "http_status": getattr(error, 'status_code', 429)
            }
        elif isinstance(error, APIConnectionError):
            return {
                "category": "Connection",
                "severity": "High",
                "retry": True,
                "action": "Check network connectivity",
                "http_status": None
            }
        elif isinstance(error, APIStatusError):
            status = error.status_code
            if 400 <= status < 500:
                return {
                    "category": "Client Error",
                    "severity": "High",
                    "retry": False,
                    "action": "Fix request parameters",
                    "http_status": status
                }
            else:
                return {
                    "category": "Server Error",
                    "severity": "Medium",
                    "retry": True,
                    "action": "Retry with backoff",
                    "http_status": status
                }
        elif isinstance(error, APIError):
            return {
                "category": "API Error",
                "severity": "Medium",
                "retry": True,
                "action": "Retry with backoff",
                "http_status": getattr(error, 'status_code', None)
            }
        else:
            return {
                "category": "Unknown",
                "severity": "High",
                "retry": False,
                "action": "Manual investigation required",
                "http_status": None
            }

    # Demonstrate error categorization with example scenarios
    print("\nError Handling Strategies:")
    print("-" * 40)

    example_scenarios = [
        {
            "name": "Rate Limit Scenario",
            "description": "Too many requests in short time",
            "error_type": "RateLimitError",
            "typical_status": 429
        },
        {
            "name": "Connection Scenario",
            "description": "Network unavailable",
            "error_type": "APIConnectionError",
            "typical_status": None
        },
        {
            "name": "Invalid Request Scenario",
            "description": "Missing required parameter",
            "error_type": "APIStatusError (400)",
            "typical_status": 400
        },
        {
            "name": "Authentication Scenario",
            "description": "Invalid API key",
            "error_type": "APIStatusError (401)",
            "typical_status": 401
        },
        {
            "name": "Server Error Scenario",
            "description": "Claude service temporarily unavailable",
            "error_type": "APIStatusError (500)",
            "typical_status": 500
        }
    ]

    for scenario in example_scenarios:
        print(f"\n{scenario['name']}:")
        print(f"  Description: {scenario['description']}")
        print(f"  Error Type: {scenario['error_type']}")
        print(f"  HTTP Status: {scenario['typical_status']}")

        # Simulate strategy (without actually creating error objects)
        if "RateLimitError" in scenario['error_type']:
            strategy = {
                "category": "Rate Limit",
                "severity": "Medium",
                "retry": True,
                "action": "Apply exponential backoff"
            }
        elif "APIConnectionError" in scenario['error_type']:
            strategy = {
                "category": "Connection",
                "severity": "High",
                "retry": True,
                "action": "Check network connectivity"
            }
        elif "400" in scenario['error_type']:
            strategy = {
                "category": "Client Error",
                "severity": "High",
                "retry": False,
                "action": "Fix request parameters"
            }
        elif "401" in scenario['error_type']:
            strategy = {
                "category": "Authentication Error",
                "severity": "Critical",
                "retry": False,
                "action": "Verify API key"
            }
        elif "500" in scenario['error_type']:
            strategy = {
                "category": "Server Error",
                "severity": "Medium",
                "retry": True,
                "action": "Retry with backoff"
            }
        else:
            strategy = {
                "category": "Unknown",
                "severity": "High",
                "retry": False,
                "action": "Manual investigation"
            }

        print(f"  → Category: {strategy['category']}")
        print(f"  → Severity: {strategy['severity']}")
        print(f"  → Retry: {'Yes' if strategy['retry'] else 'No'}")
        print(f"  → Action: {strategy['action']}")

    # Test real error handling with invalid model
    print("\n\n" + "=" * 80)
    print("TEST 4: Real Error Handling (Invalid Model)")
    print("=" * 80)

    def test_invalid_request():
        """Test handling of actual API error."""
        try:
            print("\nAttempting request with invalid model...")
            response = client.messages.create(
                model="invalid-model-name",  # This will fail
                max_tokens=100,
                messages=[{"role": "user", "content": "Hello"}]
            )
        except APIStatusError as e:
            print(f"\n✓ Caught APIStatusError as expected")
            print(f"  Status Code: {e.status_code}")
            print(f"  Message: {str(e)[:100]}...")

            strategy = categorize_error(e)
            print(f"\n  Categorization:")
            print(f"    Category: {strategy['category']}")
            print(f"    Severity: {strategy['severity']}")
            print(f"    Should Retry: {strategy['retry']}")
            print(f"    Recommended Action: {strategy['action']}")
        except Exception as e:
            print(f"\n✗ Unexpected error type: {type(e).__name__}")
            print(f"  Message: {e}")

    test_invalid_request()

    # Best practices summary
    print("\n\n" + "=" * 80)
    print("ERROR HANDLING BEST PRACTICES")
    print("=" * 80)

    print("""
1. RETRY STRATEGY:
   ✓ Use exponential backoff (1s, 2s, 4s, 8s...)
   ✓ Max 3-5 retries for transient errors
   ✗ Don't retry 4xx client errors (fix the request)
   ✓ Retry 429 (rate limit) and 5xx (server errors)

2. ERROR TYPES TO HANDLE:
   - RateLimitError (429): Slow down, use backoff
   - APIConnectionError: Network issues, retry
   - APIStatusError (4xx): Client error, don't retry
   - APIStatusError (5xx): Server error, retry
   - APIError: Generic API issue, retry cautiously

3. LOGGING:
   ✓ Log all errors with context
   ✓ Track retry attempts
   ✓ Monitor error rates
   ✓ Alert on repeated failures

4. GRACEFUL DEGRADATION:
   ✓ Provide fallback responses
   ✓ Cache successful results
   ✓ Use circuit breakers for repeated failures
   ✓ Return partial results when possible

5. COST CONTROL:
   ✓ Implement rate limiting on your side
   ✓ Use exponential backoff to avoid rapid retries
   ✓ Set maximum retry limits
   ✓ Monitor token usage across retries
""")

    print("\n" + "=" * 80)
    print("ERROR HANDLING PATTERNS DEMONSTRATED")
    print("=" * 80)


if __name__ == "__main__":
    main()