
import pytest

from app.evaluation.scoring import parse_model_response
from app.models.base import validate_model_result


def test_parse_valid_json_response():
    raw = '{"answers": [{"question_id": "q1", "answer": "2"}]}'

    result = parse_model_response(raw)

    assert len(result["answers"]) == 1
    assert result["answers"][0]["answer"] == "2"


def test_parse_markdown_json_response():
    raw = '''
    Here is the result:
    ```json
    {"answers": [{"question_id": "q1", "answer": "2"}]}
    ```
    '''

    result = parse_model_response(raw)

    assert result["answers"][0]["question_id"] == "q1"


def test_parse_empty_response():
    with pytest.raises(ValueError):
        parse_model_response("")


def test_parse_invalid_json():
    with pytest.raises(ValueError):
        parse_model_response('{"answers": [invalid]}')


def test_parse_missing_answers():
    with pytest.raises(ValueError):
        parse_model_response('{"result": "success"}')


def test_validate_valid_model_result():
    result = {
        "provider": "gemini",
        "model": "gemini-3.8-flash",
        "answer": '{"answers": []}',
        "latency_ms": 1500.0,
        "status": "success",
        "error": None
    }

    assert validate_model_result(result) is True


def test_validate_missing_fields():
    result = {
        "provider": "gemini",
        "answer": "test"
    }

    assert validate_model_result(result) is False


def test_validate_invalid_status():
    result = {
        "provider": "gemini",
        "model": "gemini-3.8-flash",
        "answer": "test",
        "latency_ms": 1500.0,
        "status": "pending",
        "error": None
    }

    assert validate_model_result(result) is False
