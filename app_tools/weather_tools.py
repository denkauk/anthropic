import json
from typing import Dict, Any, List


def get_weather_tool_definition() -> Dict[str, Any]:
    """Returns the weather tools definition for Claude API."""
    return {
        "name": "get_weather",
        "description": "Retrieves current weather information for a specified location. Returns temperature, conditions, humidity, and wind speed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g., 'San Francisco, CA' or 'London, UK'"
                },
                "unit": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "The temperature unit to use. Defaults to fahrenheit.",
                    "default": "fahrenheit"
                }
            },
            "required": ["location"]
        }
    }


def get_forecast_tool_definition() -> Dict[str, Any]:
    """Returns the forecast tools definition for Claude API."""
    return {
        "name": "get_forecast",
        "description": "Retrieves weather forecast for the next specified number of days for a location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g., 'San Francisco, CA'"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days to forecast (1-7)",
                    "minimum": 1,
                    "maximum": 7,
                    "default": 3
                }
            },
            "required": ["location"]
        }
    }


def get_air_quality_tool_definition() -> Dict[str, Any]:
    """Returns the air quality tools definition for Claude API."""
    return {
        "name": "get_air_quality",
        "description": "Retrieves current air quality index (AQI) and pollutant information for a location.",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The city and state, e.g., 'Los Angeles, CA'"
                }
            },
            "required": ["location"]
        }
    }


def execute_weather_tool(tool_name: str, tool_input: Dict[str, Any]) -> str:
    """
    Mock implementation of weather app_tools.
    In production, this would call actual weather APIs.
    """
    if tool_name == "get_weather":
        location = tool_input.get("location")
        unit = tool_input.get("unit", "fahrenheit")

        mock_data = {
            "location": location,
            "temperature": 72 if unit == "fahrenheit" else 22,
            "unit": unit,
            "conditions": "Partly cloudy",
            "humidity": 65,
            "wind_speed": 8,
            "wind_unit": "mph" if unit == "fahrenheit" else "km/h"
        }
        return json.dumps(mock_data)

    elif tool_name == "get_forecast":
        location = tool_input.get("location")
        days = tool_input.get("days", 3)

        forecast = []
        for i in range(days):
            forecast.append({
                "day": i + 1,
                "high": 75 - i,
                "low": 55 + i,
                "conditions": ["Sunny", "Cloudy", "Rainy"][i % 3],
                "precipitation_chance": [10, 30, 60][i % 3]
            })

        mock_data = {
            "location": location,
            "forecast": forecast
        }
        return json.dumps(mock_data)

    elif tool_name == "get_air_quality":
        location = tool_input.get("location")

        mock_data = {
            "location": location,
            "aqi": 42,
            "category": "Good",
            "primary_pollutant": "PM2.5",
            "health_advice": "Air quality is satisfactory for most individuals."
        }
        return json.dumps(mock_data)

    else:
        return json.dumps({"error": f"Unknown tools: {tool_name}"})


def get_all_weather_tools() -> List[Dict[str, Any]]:
    """Returns all weather tools definitions as a list."""
    return [
        get_weather_tool_definition(),
        get_forecast_tool_definition(),
        get_air_quality_tool_definition()
    ]