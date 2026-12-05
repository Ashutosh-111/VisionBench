
from pathlib import Path

from app.models.providers.gemini_adapter import answer_image_questions


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent

# Find the first generated warehouse image.
possible_paths = [
    BACKEND_DIR / "data" / "images" / "scene_00042.png",
    PROJECT_DIR / "data" / "images" / "scene_00042.png",
]

image_path = next(
    (path for path in possible_paths if path.exists()),
    None,
)

if image_path is None:
    raise FileNotFoundError(
        "Could not find scene_00042.png in the expected data/images folders."
    )

prompt = """
You are evaluating a synthetic warehouse scene.

Answer these questions using only visible evidence in the image:
1. How many forklifts are visible?
2. How many pallets are visible?
3. How many workers are visible?

Return your answers clearly as:
Forklifts: number
Pallets: number
Workers: number

If you cannot determine an answer from the image, say uncertain.
"""

result = answer_image_questions(str(image_path), prompt)

print("\n--- GEMINI TEST RESULT ---")
print("Provider:", result["provider"])
print("Model:", result["model"])
print("Status:", result["status"])
print("Latency:", result["latency_ms"], "ms")
print("Answer:")
print(result["answer"])

if result["error"]:
    print("Error:", result["error"])
