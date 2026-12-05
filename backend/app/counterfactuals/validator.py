
from app.questions.generator import generate_questions
from app.questions.validator import validate_questions


def compare_scene_questions(
    original_scene: dict,
    modified_scene: dict,
) -> dict:
    """
    Generate and validate questions for both scenes,
    then compare ground-truth answers using stable question content.
    """

    original_questions = generate_questions(original_scene)
    modified_questions = generate_questions(modified_scene)

    original_validation = validate_questions(
        original_scene,
        original_questions,
    )

    modified_validation = validate_questions(
        modified_scene,
        modified_questions,
    )

    # Match questions using category and question text.
    # IDs are intentionally different between scenes.
    modified_by_key = {
        (question["category"], question["question"]): question
        for question in modified_questions
    }

    comparisons = []

    for question in original_questions:
        key = (
            question["category"],
            question["question"],
        )

        modified_question = modified_by_key.get(key)

        if modified_question is None:
            comparisons.append({
                "question_id": question["question_id"],
                "original_question_id": question["question_id"],
                "modified_question_id": None,
                "category": question["category"],
                "original_ground_truth": question["ground_truth"],
                "modified_ground_truth": None,
                "changed": True,
                "status": "question_removed",
            })
            continue

        original_answer = question["ground_truth"]
        modified_answer = modified_question["ground_truth"]

        comparisons.append({
            "question_id": question["question_id"],
            "original_question_id": question["question_id"],
            "modified_question_id": modified_question["question_id"],
            "category": question["category"],
            "original_ground_truth": original_answer,
            "modified_ground_truth": modified_answer,
            "changed": original_answer != modified_answer,
            "status": (
                "changed"
                if original_answer != modified_answer
                else "unchanged"
            ),
        })

    return {
        "original_scene_id": original_scene["scene_id"],
        "modified_scene_id": modified_scene["scene_id"],
        "original_validation": original_validation,
        "modified_validation": modified_validation,
        "total_comparisons": len(comparisons),
        "changed_answers": sum(
            item["changed"] for item in comparisons
        ),
        "unchanged_answers": sum(
            not item["changed"] for item in comparisons
        ),
        "comparisons": comparisons,
    }
