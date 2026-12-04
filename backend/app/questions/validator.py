
from app.questions.generator import generate_questions


REQUIRED_FIELDS = {
    "question_id",
    "category",
    "difficulty",
    "question",
    "ground_truth",
    "evidence_object_ids"
}


def validate_questions(scene: dict, questions: list[dict]) -> dict:
    """
    Validate generated questions against the scene
    and the deterministic question-generation rules.
    """

    errors = []

    if not isinstance(questions, list):
        return {
            "valid": False,
            "total_questions": 0,
            "validated_questions": 0,
            "errors": ["Questions must be a list."]
        }

    expected_questions = generate_questions(scene)

    expected_by_id = {
        question["question_id"]: question
        for question in expected_questions
    }

    scene_object_ids = {
        obj["id"]
        for obj in scene.get("objects", [])
        if "id" in obj
    }

    seen_ids = set()
    validated_count = 0

    for index, question in enumerate(questions):

        if not isinstance(question, dict):
            errors.append(
                f"Question at index {index} must be a dictionary."
            )
            continue

        missing_fields = REQUIRED_FIELDS - set(question.keys())

        if missing_fields:
            errors.append(
                f"Question {index} is missing fields: "
                f"{sorted(missing_fields)}"
            )
            continue

        question_id = question["question_id"]

        if question_id in seen_ids:
            errors.append(
                f"Duplicate question ID: {question_id}"
            )
            continue

        seen_ids.add(question_id)

        if question_id not in expected_by_id:
            errors.append(
                f"Unexpected question ID: {question_id}"
            )
            continue

        evidence_ids = question["evidence_object_ids"]

        if not isinstance(evidence_ids, list):
            errors.append(
                f"{question_id}: evidence_object_ids must be a list."
            )
            continue

        unknown_evidence = set(evidence_ids) - scene_object_ids

        if unknown_evidence:
            errors.append(
                f"{question_id}: unknown evidence IDs: "
                f"{sorted(unknown_evidence)}"
            )
            continue

        expected = expected_by_id[question_id]

        fields_to_compare = [
            "category",
            "difficulty",
            "question",
            "ground_truth",
            "evidence_object_ids"
        ]

        mismatched_fields = [
            field
            for field in fields_to_compare
            if question[field] != expected[field]
        ]

        if mismatched_fields:
            errors.append(
                f"{question_id}: incorrect values for "
                f"{mismatched_fields}"
            )
            continue

        validated_count += 1

    missing_questions = (
        set(expected_by_id.keys()) - seen_ids
    )

    for missing_id in sorted(missing_questions):
        errors.append(
            f"Missing expected question: {missing_id}"
        )

    return {
        "valid": len(errors) == 0,
        "total_questions": len(questions),
        "validated_questions": validated_count,
        "errors": errors
    }
