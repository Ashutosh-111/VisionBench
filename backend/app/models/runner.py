
import json
from datetime import datetime, timezone
from pathlib import Path

from app.models.base import validate_model_result
from app.questions.generator import generate_questions
from app.models.providers.gemini_adapter import answer_image_questions


BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent

SCENES_DIR = PROJECT_ROOT / "data" / "scenes"
RESULTS_DIR = BACKEND_DIR / "data" / "results"


def resolve_image_path(scene: dict, scene_id: str) -> Path:
    """
    Resolve the image path using scene metadata.
    """

    image_file = scene.get("image_file")

    if image_file:
        image_path = Path(image_file)

        if not image_path.is_absolute():
            image_path = PROJECT_ROOT / image_path

        if image_path.exists():
            return image_path

    # Fallback to the standard generated image location
    fallback = PROJECT_ROOT / "data" / "images" / f"{scene_id}.png"

    if fallback.exists():
        return fallback

    raise FileNotFoundError(
        f"Image for {scene_id} was not found. "
        f"Metadata image_file: {image_file}"
    )


def run_evaluation(scene_id: str) -> dict:
    """
    Generate questions, evaluate the scene using Gemini,
    and save the result as JSON.
    """

    scene_file = SCENES_DIR / f"{scene_id}.json"

    if not scene_file.exists():
        raise FileNotFoundError(f"Scene not found: {scene_file}")

    with open(scene_file, "r", encoding="utf-8") as file:
        scene = json.load(file)

    questions = generate_questions(scene)

    if not questions:
        raise ValueError("No questions generated for this scene.")

    image_path = resolve_image_path(scene, scene_id)

    prompt_lines = [
        "You are evaluating a synthetic warehouse scene.",
        "Answer every question using only visible evidence.",
        "Do not use hidden metadata or external knowledge.",
        "If an answer cannot be determined visually, say uncertain.",
        "",
        "Return your answers as a JSON object with this format:",
        '{"answers": [{"question_id": "ID", "answer": "VALUE"}]}',
        "Use the exact question IDs. Do not skip questions.",
        "",
        "Questions:"
    ]

    for question in questions:
        prompt_lines.append(
            f"{question['question_id']}: {question['question']}"
        )

    prompt_text = "\n".join(prompt_lines)

    model_result = answer_image_questions(
        image_path=str(image_path),
        prompt_text=prompt_text
    )

    if not validate_model_result(model_result):
        raise ValueError("Invalid model result structure.")

    result = {
        "evaluation_id": f"{scene_id}_gemini",
        "scene_id": scene_id,
        "provider": model_result["provider"],
        "model": model_result["model"],
        "status": model_result["status"],
        "latency_ms": model_result["latency_ms"],
        "question_count": len(questions),
        "questions": questions,
        "raw_answer": model_result["answer"],
        "error": model_result["error"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    result_file = RESULTS_DIR / f"{scene_id}_gemini.json"

    with open(result_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    return result


if __name__ == "__main__":
    output = run_evaluation("scene_00042")

    print("\n--- VISIONBENCH EVALUATION ---")
    print("Scene:", output["scene_id"])
    print("Provider:", output["provider"])
    print("Model:", output["model"])
    print("Status:", output["status"])
    print("Latency:", output["latency_ms"], "ms")
    print("Questions:", output["question_count"])
    print("Result saved:", RESULTS_DIR)
    print("Error:", output["error"])
