import os
import time
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL")

if not API_KEY:
    raise ValueError("OPENAI_API_KEY is missing from .env")

client = OpenAI(api_key=API_KEY)

# Load the same scene image used for the Gemini test
PROJECT_ROOT = Path(__file__).resolve().parents[3]
IMAGE_PATH = PROJECT_ROOT / "data" / "images" / "scene_00042.png"

if not IMAGE_PATH.exists():
    raise FileNotFoundError(f"Scene image not found: {IMAGE_PATH}")

image_bytes = IMAGE_PATH.read_bytes()
image_base64 = base64.b64encode(image_bytes).decode("utf-8")

prompt = """
Analyze this warehouse image using only visible visual evidence.

Answer these questions:
1. How many forklifts are visible?
2. How many pallets are visible?
3. How many workers are visible?

Return the answers clearly and concisely.
If you are uncertain about a count, say so.
"""

start_time = time.perf_counter()

try:
    response = client.responses.create(
        model=MODEL,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": prompt},
                    {
                        "type": "input_image",
                        "image_url": f"data:image/png;base64,{image_base64}",
                        "detail": "high",
                    },
                ],
            }
        ],
    )

    latency_ms = (time.perf_counter() - start_time) * 1000

    print("\n--- OPENAI TEST RESULT ---")
    print("Provider: openai")
    print("Model:", MODEL)
    print("Status: success")
    print(f"Latency: {latency_ms:.2f} ms")
    print("Answer:")
    print(response.output_text)

except Exception as error:
    latency_ms = (time.perf_counter() - start_time) * 1000

    print("\n--- OPENAI TEST RESULT ---")
    print("Provider: openai")
    print("Model:", MODEL)
    print("Status: error")
    print(f"Latency: {latency_ms:.2f} ms")
    print("Error:", str(error))