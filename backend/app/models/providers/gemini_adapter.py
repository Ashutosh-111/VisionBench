
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load API settings from backend/.env
BACKEND_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BACKEND_DIR / ".env")


def answer_image_questions(image_path: str, prompt_text: str) -> dict:
    """
    Send one warehouse image and a set of questions to Gemini.
    Returns a standard result dictionary.
    """

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing from backend/.env")

    if not model:
        raise ValueError("GEMINI_MODEL is missing from backend/.env")

    image_file = Path(image_path)

    if not image_file.exists():
        raise FileNotFoundError(f"Image not found: {image_file}")

    image_bytes = image_file.read_bytes()

    client = genai.Client(api_key=api_key)

    start_time = time.perf_counter()

    try:
        response = client.models.generate_content(
            model=model,
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/png",
                ),
                prompt_text,
            ],
        )

        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        return {
            "provider": "gemini",
            "model": model,
            "answer": response.text or "",
            "latency_ms": latency_ms,
            "status": "success",
            "error": None,
        }

    except Exception as error:
        latency_ms = round(
            (time.perf_counter() - start_time) * 1000, 2
        )

        return {
            "provider": "gemini",
            "model": model,
            "answer": "",
            "latency_ms": latency_ms,
            "status": "error",
            "error": str(error),
        }
