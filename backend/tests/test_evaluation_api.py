
from fastapi.testclient import TestClient

from app.main import app
from app.api.routes import evaluations


client = TestClient(app)


def test_get_scene_score_success():
    response = client.get(
        "/api/v1/evaluations/scene_00042/score"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["scene_id"] == "scene_00042"
    assert data["provider"] == "gemini"
    assert data["model"] == "gemini-3.8-flash"

    assert data["overall"]["total_questions"] == 7
    assert data["overall"]["correct"] == 5
    assert data["overall"]["accuracy_percent"] == 71.43

    assert "category_accuracy" in data
    assert "question_results" in data
    assert "latency_ms" in data


def test_get_score_invalid_scene_id():
    response = client.get(
        "/api/v1/evaluations/invalid/score"
    )

    assert response.status_code == 400
    assert "Invalid scene ID format" in response.json()["detail"]


def test_get_score_missing_result(monkeypatch, tmp_path):
    monkeypatch.setattr(
        evaluations,
        "RESULTS_DIR",
        tmp_path
    )

    response = client.get(
        "/api/v1/evaluations/scene_99999/score"
    )

    assert response.status_code == 404
    assert "No Gemini evaluation result found" in response.json()["detail"]
