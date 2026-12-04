
from app.questions.generator import generate_questions
from app.questions.validator import validate_questions


def sample_scene():
    return {
        "scene_id": "test_scene_001",
        "objects": [
            {
                "id": "forklift_01",
                "type": "forklift",
                "bbox": [100, 100, 200, 150],
                "center": [150, 125],
                "visible": True
            },
            {
                "id": "pallet_01",
                "type": "pallet",
                "bbox": [300, 100, 350, 150],
                "center": [325, 125],
                "visible": True
            },
            {
                "id": "worker_01",
                "type": "worker",
                "bbox": [100, 300, 140, 360],
                "center": [120, 330],
                "visible": True
            },
            {
                "id": "rack_01",
                "type": "rack",
                "bbox": [400, 100, 500, 200],
                "center": [450, 150],
                "visible": True
            }
        ],
        "zones": {
            "pedestrian_walkway": [80, 250, 400, 400]
        }
    }


def test_generate_questions():
    questions = generate_questions(sample_scene())

    assert len(questions) == 7


def test_question_categories():
    questions = generate_questions(sample_scene())

    categories = {
        question["category"] for question in questions
    }

    assert categories == {
        "counting",
        "spatial",
        "nearest_object",
        "walkway_obstruction"
    }


def test_question_ids_are_unique():
    questions = generate_questions(sample_scene())

    question_ids = [
        question["question_id"] for question in questions
    ]

    assert len(question_ids) == len(set(question_ids))


def test_all_evidence_ids_exist():
    scene = sample_scene()
    questions = generate_questions(scene)

    scene_ids = {
        obj["id"] for obj in scene["objects"]
    }

    for question in questions:
        assert set(
            question["evidence_object_ids"]
        ).issubset(scene_ids)


def test_valid_questions():
    scene = sample_scene()
    questions = generate_questions(scene)

    result = validate_questions(scene, questions)

    assert result["valid"] is True
    assert result["validated_questions"] == 7
    assert result["errors"] == []


def test_incorrect_answer_is_rejected():
    scene = sample_scene()
    questions = generate_questions(scene)

    questions[0]["ground_truth"] = 999

    result = validate_questions(scene, questions)

    assert result["valid"] is False
    assert result["validated_questions"] == 6


def test_unknown_evidence_is_rejected():
    scene = sample_scene()
    questions = generate_questions(scene)

    questions[0]["evidence_object_ids"] = [
        "unknown_object"
    ]

    result = validate_questions(scene, questions)

    assert result["valid"] is False
    assert any(
        "unknown evidence IDs" in error
        for error in result["errors"]
    )


def test_duplicate_question_id_is_rejected():
    scene = sample_scene()
    questions = generate_questions(scene)

    questions.append(questions[0].copy())

    result = validate_questions(scene, questions)

    assert result["valid"] is False
    assert any(
        "Duplicate question ID" in error
        for error in result["errors"]
    )
