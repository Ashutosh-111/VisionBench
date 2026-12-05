
import re
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.evaluation.scoring import score_saved_result


router = APIRouter(
    prefix="/api/v1/evaluations",
    tags=["Evaluations"]
)

# backend/data/results
RESULTS_DIR = Path(__file__).resolve().parents[3] / "data" / "results"


@router.get("/{scene_id}/score")
def get_scene_score(scene_id: str):
    """Return the saved model evaluation score for a warehouse scene."""

    # Validate scene ID to prevent invalid file paths
    if not re.fullmatch(r"scene_\d{5}", scene_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid scene ID format. Expected format: scene_00042"
        )

    # Gemini is the active provider for the current MVP
    result_path = RESULTS_DIR / f"{scene_id}_gemini.json"

    if not result_path.is_file():
        raise HTTPException(
            status_code=404,
            detail=f"No Gemini evaluation result found for {scene_id}"
        )

    try:
        report = score_saved_result(str(result_path))
        return report

    except (ValueError, KeyError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=f"Could not score evaluation result: {error}"
        ) from error
