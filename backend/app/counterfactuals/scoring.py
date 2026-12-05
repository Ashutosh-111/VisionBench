
import json
from pathlib import Path

from app.evaluation.scoring import score_result



def _build_scored_question_map(
    original_result: dict,
    scored_result: dict,
) -> dict:
    """Match scored questions with their original question text."""

    questions_by_id = {
        question["question_id"]: question
        for question in original_result["questions"]
    }

    question_map = {}

    for scored in scored_result["question_results"]:
        source = questions_by_id.get(scored["question_id"])

        if source is None:
            continue

        key = (
            scored["category"],
            source["question"].strip().lower(),
        )

        if key in question_map:
            raise ValueError(
                f"Duplicate question key detected: {key}"
            )

        question_map[key] = scored

    return question_map



def compare_counterfactual_results(
    original_result: dict,
    modified_result: dict,
) -> dict:
    """
    Compare original and counterfactual model evaluations.

    Pair accuracy requires both answers to be correct.
    Change detection measures whether the model answer changes
    when the ground truth changes.
    Stability measures whether the answer remains correct
    when the ground truth remains unchanged.
    """

    original_score = score_result(original_result)
    modified_score = score_result(modified_result)

    original_questions = _build_scored_question_map(
    original_result,
    original_score,
    )

    modified_questions = _build_scored_question_map(
    modified_result,
    modified_score,
    )

    shared_keys = (
        original_questions.keys() & modified_questions.keys()
    )

    comparisons = []

    pair_correct = 0
    changed_ground_truth = 0
    detected_changes = 0
    unchanged_ground_truth = 0
    stable_correct = 0

    for key in sorted(shared_keys):
        original = original_questions[key]
        modified = modified_questions[key]

        original_gt = original["ground_truth"]
        modified_gt = modified["ground_truth"]

        original_answer = original["model_answer"]
        modified_answer = modified["model_answer"]

        ground_truth_changed = original_gt != modified_gt

        answer_changed = (
            original_answer is not None
            and modified_answer is not None
            and str(original_answer).strip().lower()
            != str(modified_answer).strip().lower()
        )

        both_correct = (
            original["status"] == "correct"
            and modified["status"] == "correct"
        )

        if both_correct:
            pair_correct += 1

        if ground_truth_changed:
            changed_ground_truth += 1

            if answer_changed:
                detected_changes += 1

        else:
            unchanged_ground_truth += 1

            if both_correct and not answer_changed:
                stable_correct += 1

        comparisons.append({
            "category": original["category"],
            "original_question_id": original["question_id"],
            "modified_question_id": modified["question_id"],
            "original_ground_truth": original_gt,
            "modified_ground_truth": modified_gt,
            "original_answer": original_answer,
            "modified_answer": modified_answer,
            "original_status": original["status"],
            "modified_status": modified["status"],
            "ground_truth_changed": ground_truth_changed,
            "answer_changed": answer_changed,
            "both_correct": both_correct,
        })

    total_pairs = len(comparisons)

    return {
        "original_scene_id": original_result["scene_id"],
        "modified_scene_id": modified_result["scene_id"],
        "provider": original_result["provider"],
        "model": original_result["model"],
        "metrics": {
            "total_pairs": total_pairs,
            "pair_correct": pair_correct,
            "pair_accuracy_percent": round(
                pair_correct / total_pairs * 100, 2
            ) if total_pairs else 0,
            "changed_ground_truth_pairs": changed_ground_truth,
            "detected_changes": detected_changes,
            "change_detection_percent": round(
                detected_changes / changed_ground_truth * 100, 2
            ) if changed_ground_truth else None,
            "unchanged_ground_truth_pairs": unchanged_ground_truth,
            "stable_correct_pairs": stable_correct,
            "stability_percent": round(
                stable_correct / unchanged_ground_truth * 100, 2
            ) if unchanged_ground_truth else None,
        },
        "comparisons": comparisons,
    }


def compare_saved_counterfactual_results(
    original_path: str | Path,
    modified_path: str | Path,
) -> dict:
    """Load two saved evaluations and save their comparison."""

    original_path = Path(original_path)
    modified_path = Path(modified_path)

    with open(original_path, "r", encoding="utf-8") as file:
        original_result = json.load(file)

    with open(modified_path, "r", encoding="utf-8") as file:
        modified_result = json.load(file)

    report = compare_counterfactual_results(
        original_result,
        modified_result,
    )

    report_path = (
        modified_path.parent
        / f"{modified_result['scene_id']}_counterfactual_score.json"
    )

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    report["report_path"] = str(report_path)

    return report
