
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.questions.generator import generate_questions
from app.questions.validator import validate_questions


router = APIRouter(
    prefix="/api/v1/questions",
    tags=["Questions"]
)

PROJECT_ROOT = Path(__file__).resolve().parents[4]

DATA_DIR = PROJECT_ROOT / "data" / "scenes"


def load_scene(scene_id: str) -> dict:
    scene_path = DATA_DIR / f"{scene_id}.json"

    if not scene_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Scene '{scene_id}' not found"
        )

    try:
        with open(scene_path, "r", encoding="utf-8") as file:
            scene = json.load(file)
    except (OSError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to read scene metadata"
        )

    return scene


@router.post("/generate/{scene_id}")
def generate_scene_questions(scene_id: str):
    scene = load_scene(scene_id)

    questions = generate_questions(scene)

    validation = validate_questions(scene, questions)

    if not validation["valid"]:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Question validation failed",
                "validation": validation
            }
        )

    return {
        "scene_id": scene_id,
        "total_questions": len(questions),
        "validation": validation,
        "questions": questions
    }


@router.get("/{scene_id}")
def get_scene_questions(scene_id: str):
    scene = load_scene(scene_id)

    questions = generate_questions(scene)

    validation = validate_questions(scene, questions)

    if not validation["valid"]:
        raise HTTPException(
            status_code=500,
            detail="Question validation failed"
        )

    return {
        "scene_id": scene_id,
        "total_questions": len(questions),
        "validation": validation,
        "questions": questions
    }
