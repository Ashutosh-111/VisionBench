
import json
import re
from pathlib import Path
from collections import defaultdict


def parse_model_response(raw_answer: str) -> dict:
    """Extract JSON answers from a model response."""

    if not raw_answer or not raw_answer.strip():
        raise ValueError("Model response is empty.")

    text = raw_answer.strip()
    text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)
    text = text.replace("```", "").strip()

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


def normalize_boolean(value):
    """Convert common yes/no answers into Boolean values."""

    if isinstance(value, bool):
        return value

    text = str(value).strip().lower()

    if text in {"true", "yes", "y", "1"}:
        return True

    if text in {"false", "no", "n", "0"}:
        return False

    return None


def normalize_answer(actual, expected):
    """Normalize model answers based on ground-truth type."""

    if isinstance(expected, bool):
        return normalize_boolean(actual)

    if isinstance(expected, int) and not isinstance(expected, bool):
        match = re.search(r"-?\d+", str(actual))
        return int(match.group()) if match else None

    if isinstance(expected, str):
        return str(actual).strip().lower().rstrip(" .,!?:;")

    return actual


def score_result(result: dict) -> dict:
    """Compare model answers with deterministic ground truth."""

    parsed = parse_model_response(result["raw_answer"])

    questions = result["questions"]
    model_answers = parsed["answers"]

    answer_map = {}

    for item in model_answers:
        if not isinstance(item, dict):
            continue

        question_id = item.get("question_id")

        if question_id:
            answer_map[question_id] = item.get("answer")

    scored_questions = []

    category_stats = defaultdict(
        lambda: {
            "total": 0,
            "correct": 0,
            "incorrect": 0,
            "unmatched": 0,
            "missing": 0
        }
    )

    total_correct = 0

    for question in questions:
        question_id = question["question_id"]
        category = question["category"]
        expected = question["ground_truth"]

        stats = category_stats[category]
        stats["total"] += 1

        actual = answer_map.get(question_id)

        if actual is None:
            status = "missing"
            stats["missing"] += 1

        else:
            normalized_actual = normalize_answer(actual, expected)
            normalized_expected = normalize_answer(expected, expected)

            if normalized_actual == normalized_expected:
                status = "correct"
                stats["correct"] += 1
                total_correct += 1

            elif category == "nearest_object":
                # Do not guess whether a natural-language
                # description identifies the expected object.
                status = "unmatched"
                stats["unmatched"] += 1

            else:
                status = "incorrect"
                stats["incorrect"] += 1

        scored_questions.append({
            "question_id": question_id,
            "category": category,
            "ground_truth": expected,
            "model_answer": actual,
            "status": status
        })

    total_questions = len(questions)

    accuracy = (
        total_correct / total_questions * 100
        if total_questions else 0
    )

    category_accuracy = {}

    for category, stats in category_stats.items():
        category_accuracy[category] = {
            **stats,
            "accuracy_percent": round(
                stats["correct"] / stats["total"] * 100, 2
            ) if stats["total"] else 0
        }

    return {
        "scene_id": result["scene_id"],
        "provider": result["provider"],
        "model": result["model"],
        "overall": {
            "total_questions": total_questions,
            "correct": total_correct,
            "incorrect": sum(
                stats["incorrect"] for stats in category_stats.values()
            ),
            "unmatched": sum(
                stats["unmatched"] for stats in category_stats.values()
            ),
            "missing": sum(
                stats["missing"] for stats in category_stats.values()
            ),
            "accuracy_percent": round(accuracy, 2)
        },
        "category_accuracy": category_accuracy,
        "question_results": scored_questions,
        "latency_ms": result["latency_ms"]
    }


def score_saved_result(result_path: str) -> dict:
    """Score a saved evaluation and write its scoring report."""

    path = Path(result_path)

    with open(path, "r", encoding="utf-8") as file:
        result = json.load(file)

    report = score_result(result)

    report_path = path.parent / f"{result['scene_id']}_score.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report


if __name__ == "__main__":
    result_file = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "results"
        / "scene_00042_gemini.json"
    )

    report = score_saved_result(str(result_file))

    print("\n--- VISIONBENCH SCORING REPORT ---")
    print("Scene:", report["scene_id"])
    print("Model:", report["model"])
    print("Total questions:", report["overall"]["total_questions"])
    print("Correct:", report["overall"]["correct"])
    print("Incorrect:", report["overall"]["incorrect"])
    print("Unmatched:", report["overall"]["unmatched"])
    print("Missing:", report["overall"]["missing"])
    print("Accuracy:", report["overall"]["accuracy_percent"], "%")
    print("Report saved successfully.")
