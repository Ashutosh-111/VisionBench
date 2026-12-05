
import json

from app.evaluation.scoring import score_result, score_saved_result


def sample_result():
    """Create a sample evaluation without calling any API."""

    return {
        "scene_id": "test_scene",
        "provider": "gemini",
        "model": "gemini-test",
        "status": "success",
        "latency_ms": 1200.0,
        "raw_answer": """
        {
            "answers": [
                {"question_id": "q_count", "answer": "2"},
                {"question_id": "q_spatial", "answer": "northwest"},
                {"question_id": "q_nearest", "answer": "bottom pallet"},
                {"question_id": "q_walkway", "answer": "no"}
            ]
        }
        """,
        "questions": [
            {
                "question_id": "q_count",
                "category": "counting",
                "ground_truth": 2
            },
            {
                "question_id": "q_spatial",
                "category": "spatial",
                "ground_truth": "below"
            },
            {
                "question_id": "q_nearest",
                "category": "nearest_object",
                "ground_truth": "pallet_01"
            },
            {
                "question_id": "q_walkway",
                "category": "walkway_obstruction",
                "ground_truth": False
            }
        ]
    }


def test_overall_scoring():
    report = score_result(sample_result())

    assert report["overall"]["total_questions"] == 4
    assert report["overall"]["correct"] == 2
    assert report["overall"]["incorrect"] == 1
    assert report["overall"]["unmatched"] == 1
    assert report["overall"]["missing"] == 0
    assert report["overall"]["accuracy_percent"] == 50.0


def test_numeric_answer_normalization():
    report = score_result(sample_result())

    count_result = next(
        q for q in report["question_results"]
        if q["question_id"] == "q_count"
    )

    assert count_result["status"] == "correct"


def test_boolean_answer_normalization():
    report = score_result(sample_result())

    walkway_result = next(
        q for q in report["question_results"]
        if q["question_id"] == "q_walkway"
    )

    assert walkway_result["status"] == "correct"


def test_incorrect_spatial_answer():
    report = score_result(sample_result())

    spatial_result = next(
        q for q in report["question_results"]
        if q["question_id"] == "q_spatial"
    )

    assert spatial_result["status"] == "incorrect"


def test_nearest_object_is_unmatched():
    report = score_result(sample_result())

    nearest_result = next(
        q for q in report["question_results"]
        if q["question_id"] == "q_nearest"
    )

    assert nearest_result["status"] == "unmatched"


def test_missing_model_answer():
    result = sample_result()

    result["raw_answer"] = """
    {
        "answers": [
            {"question_id": "q_count", "answer": "2"}
        ]
    }
    """

    report = score_result(result)

    assert report["overall"]["correct"] == 1
    assert report["overall"]["missing"] == 3
    assert report["overall"]["accuracy_percent"] == 25.0


def test_category_accuracy():
    report = score_result(sample_result())

    assert report["category_accuracy"]["counting"]["accuracy_percent"] == 100.0
    assert report["category_accuracy"]["spatial"]["accuracy_percent"] == 0.0
    assert report["category_accuracy"]["nearest_object"]["accuracy_percent"] == 0.0
    assert report["category_accuracy"]["walkway_obstruction"]["accuracy_percent"] == 100.0


def test_saved_scoring_report(tmp_path):
    result = sample_result()

    result_path = tmp_path / "test_evaluation.json"

    result_path.write_text(
        json.dumps(result),
        encoding="utf-8"
    )

    report = score_saved_result(str(result_path))

    report_path = tmp_path / "test_scene_score.json"

    assert report_path.exists()
    assert report["overall"]["accuracy_percent"] == 50.0

    saved_report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert saved_report["scene_id"] == "test_scene"
