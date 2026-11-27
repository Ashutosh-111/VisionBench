
import json
import re

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.generators.scene_generator import (
    IMAGE_DIR,
    SCENE_DIR,
    generate_scene,
)

router = APIRouter(
    prefix="/api/v1/scenes",
    tags=["Scenes"]
)


# Request body for generating a scene
class SceneGenerateRequest(BaseModel):
    seed: int = Field(default=42, ge=0, le=999999)


# Generate a new warehouse scene
@router.post("/generate")
def create_scene(request: SceneGenerateRequest):

    try:
        metadata = generate_scene(seed=request.seed)

        metadata["image_url"] = (
            f"/api/v1/scenes/{metadata['scene_id']}/image"
        )

        return {
            "success": True,
            "message": "Warehouse scene generated successfully",
            "scene": metadata
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Scene generation failed: {str(error)}"
        )


# List all generated warehouse scenes
@router.get("")
def list_scenes():

    SCENE_DIR.mkdir(parents=True, exist_ok=True)

    scenes = []

    for json_file in sorted(SCENE_DIR.glob("scene_*.json")):

        try:
            with open(json_file, "r", encoding="utf-8") as file:
                metadata = json.load(file)

            metadata["image_url"] = (
                f"/api/v1/scenes/{metadata['scene_id']}/image"
            )

            scenes.append(metadata)

        except (OSError, json.JSONDecodeError, KeyError):
            continue

    return {
        "total": len(scenes),
        "scenes": scenes
    }


# Retrieve one scene's metadata
@router.get("/{scene_id}")
def get_scene(scene_id: str):

    if not re.fullmatch(r"scene_\d{5,6}", scene_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid scene ID"
        )

    json_path = SCENE_DIR / f"{scene_id}.json"

    if not json_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Scene not found"
        )

    with open(json_path, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    metadata["image_url"] = (
        f"/api/v1/scenes/{scene_id}/image"
    )

    return metadata


# Retrieve the actual PNG image
@router.get("/{scene_id}/image")
def get_scene_image(scene_id: str):

    if not re.fullmatch(r"scene_\d{5,6}", scene_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid scene ID"
        )

    image_path = IMAGE_DIR / f"{scene_id}.png"

    if not image_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Scene image not found"
        )

    return FileResponse(
        path=image_path,
        media_type="image/png",
        filename=f"{scene_id}.png"
    )
