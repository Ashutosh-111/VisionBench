
import json
from pathlib import Path

from app.counterfactuals.generator import create_counterfactual
from app.counterfactuals.renderer import render_counterfactual


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCENES_DIR = PROJECT_ROOT / "data" / "scenes"
IMAGE_DIR = PROJECT_ROOT / "data" / "images"


def create_and_save_counterfactual(
    parent_scene_id: str,
    operation: str,
    object_id: str | None = None,
    object_type: str | None = None,
    x: int | None = None,
    y: int | None = None,
) -> dict:
    """Create, render, and persist a counterfactual scene."""

    original_file = SCENES_DIR / f"{parent_scene_id}.json"

    if not original_file.exists():
        raise FileNotFoundError(
            f"Original scene not found: {original_file}"
        )

    with open(original_file, "r", encoding="utf-8") as file:
        original_scene = json.load(file)

    modified_scene = create_counterfactual(
        scene=original_scene,
        operation=operation,
        object_id=object_id,
        object_type=object_type,
        x=x,
        y=y,
    )

    modified_scene_id = modified_scene["scene_id"]

    image_path = IMAGE_DIR / f"{modified_scene_id}.png"

    render_counterfactual(
        scene=modified_scene,
        output_path=image_path,
    )

    modified_scene["image_file"] = (
        f"data/images/{modified_scene_id}.png"
    )

    scene_file = SCENES_DIR / f"{modified_scene_id}.json"
    scene_file.parent.mkdir(parents=True, exist_ok=True)

    with open(scene_file, "w", encoding="utf-8") as file:
        json.dump(
            modified_scene,
            file,
            indent=4,
            ensure_ascii=False,
        )

    return {
        "parent_scene_id": parent_scene_id,
        "counterfactual_scene_id": modified_scene_id,
        "operation": operation,
        "image_path": str(image_path),
        "metadata_path": str(scene_file),
        "object_count": modified_scene["object_count"],
    }
