
import json
import re


def parse_model_response(raw_answer: str) -> dict:
    """
    Extract JSON answers from a Gemini response.
    Supports JSON inside Markdown code fences or explanatory text.
    """

    if not raw_answer or not raw_answer.strip():
        raise ValueError("Model response is empty.")

    text = raw_answer.strip()

    # Remove Markdown code fences
    text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
    text = text.replace("```", "").strip()

    # Find the first JSON object
    start = text.find("{")

    if start == -1:
        raise ValueError("No JSON object found in model response.")

    try:
        parsed, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON response: {error}") from error

    if not isinstance(parsed, dict):
        raise ValueError("Response must be a JSON object.")

    if not isinstance(parsed.get("answers"), list):
        raise ValueError("Response must contain an answers list.")

    return parsed
