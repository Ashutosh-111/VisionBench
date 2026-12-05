
from typing import Any, TypedDict


class ModelResult(TypedDict):
    provider: str
    model: str
    answer: str
    latency_ms: float
    status: str
    error: str | None


def validate_model_result(result: dict[str, Any]) -> bool:
    """
    Check whether a model response contains the required fields.
    """

    required_fields = {
        "provider",
        "model",
        "answer",
        "latency_ms",
        "status",
        "error",
    }

    if not required_fields.issubset(result.keys()):
        return False

    if result["status"] not in {"success", "error"}:
        return False

    if not isinstance(result["latency_ms"], (int, float)):
        return False

    return True
