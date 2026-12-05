
import json

from app.counterfactuals.scoring import (
    compare_counterfactual_results,
    compare_saved_counterfactual_results,
)


def make_result(scene_id, prefix, answers, ground_truths):
    questions = []
    model_answers = []

    question_data = [
        ("counting", "How many pallets are visible?"),
        ("spatial", "Where is the forklift relative to the pallet?"),
        ("walkway_obstruction", "Is the walkway obstructed?"),
    ]

    for index, (category, question_text) in enumerate(question_data):
        question_id = f"{prefix}_{index}"

        questions.append({
            "question_id": question_id,
            "category": category,
            "question": question_text,
            "ground_truth": ground_truths[index],
            "evidence_object_ids": [],
        })

        model_answers.append({
            "question_id": question_id,
            "answer": answers[index],
        })

    return {
        "scene_id": scene_id,
        "provider": "gemini",
        "model": "gemini-test",
        "status": "success",
        "latency_ms": 1000,
        "questions": questions,
        "raw_answer": json.dumps({
            "answers": model_answers
        }),
    }


def test_counterfactual_metrics():
    original = make_result(
        "scene_original",
        "original",
        ["5", "below", "no"],
        [5, "below", False],
    )

    modified = make_result(
        "scene_modified",
        "modified",
        ["4", "left", "no"],
        [4, "left", False],
    )

    report = compare_counterfactual_results(
        original,
        modified,
    )

    metrics = report["metrics"]

    assert metrics["total_pairs"] == 3
    assert metrics["pair_correct"] == 3
    assert metrics["pair_accuracy_percent"] == 100.0

    assert metrics["changed_ground_truth_pairs"] == 2
    assert metrics["detected_changes"] == 2
    assert metrics["change_detection_percent"] == 100.0

    assert metrics["unchanged_ground_truth_pairs"] == 1
    assert metrics["stable_correct_pairs"] == 1
    assert metrics["stability_percent"] == 100.0


def test_incorrect_modified_answer_reduces_pair_accuracy():
    original = make_result(
        "scene_original",
        "original",
        ["5", "below", "no"],
        [5, "below", False],
    )

    modified = make_result(
        "scene_modified",
        "modified",
        ["4", "northwest", "no"],
        [4, "left", False],
    )

    report = compare_counterfactual_results(
        original,
        modified,
    )

    assert report["metrics"]["pair_correct"] == 2
    assert report["metrics"]["pair_accuracy_percent"] == 66.67


def test_unchanged_answers_remain_stable():
    original = make_result(
        "scene_original",
        "original",
        ["5", "below", "no"],
        [5, "below", False],
    )

    modified = make_result(
        "scene_modified",
        "modified",
        ["4", "left", "no"],
        [4, "left", False],
    )

    report = compare_counterfactual_results(
        original,
        modified,
    )

    walkway = next(
        item for item in report["comparisons"]
        if item["category"] == "walkway_obstruction"
    )

    assert walkway["ground_truth_changed"] is False
    assert walkway["answer_changed"] is False
    assert walkway["both_correct"] is True


def test_saved_counterfactual_report(tmp_path):
    original = make_result(
        "scene_original",
        "original",
        ["5", "below", "no"],
        [5, "below", False],
    )

    modified = make_result(
        "scene_modified",
        "modified",
        ["4", "left", "no"],
        [4, "left", False],
    )

    original_path = tmp_path / "original.json"
    modified_path = tmp_path / "modified.json"

    original_path.write_text(
        json.dumps(original),
        encoding="utf-8",
    )

    modified_path.write_text(
        json.dumps(modified),
        encoding="utf-8",
    )

    report = compare_saved_counterfactual_results(
        original_path,
        modified_path,
    )

    assert report["metrics"]["total_pairs"] == 3

    report_path = tmp_path / (
        "scene_modified_counterfactual_score.json"
    )

    assert report_path.exists()
