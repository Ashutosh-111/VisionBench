
from pathlib import Path

from PIL import Image, ImageDraw

from app.generators.scene_generator import (
    PROJECT_ROOT,
    WIDTH,
    HEIGHT,
    COLORS,
    draw_floor,
    draw_walkway,
    draw_rack,
    draw_pallet,
    draw_forklift,
    draw_worker,
    draw_exit,
    draw_barrier,
    draw_label,
)


IMAGE_DIR = PROJECT_ROOT / "data" / "images"


def render_counterfactual(
    scene: dict,
    output_path: str | Path | None = None,
) -> Path:
    """
    Render a counterfactual warehouse scene from its metadata.

    The original scene image is never overwritten.
    """

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        COLORS["floor"],
    )

    draw = ImageDraw.Draw(image)

    # Draw the warehouse background.
    draw_floor(draw)

    objects = [
        obj for obj in scene.get("objects", [])
        if obj.get("visible", True)
    ]

    # Draw fixed warehouse infrastructure when present.
    infrastructure = []

    if any(obj["type"] == "emergency_exit" for obj in objects):
        draw_exit(draw, infrastructure)

    if any(obj["type"] == "walkway" for obj in objects):
        draw_walkway(draw, infrastructure)

    # Draw objects using their current metadata positions.
    for obj in objects:
        object_type = obj["type"]
        object_id = obj["id"]
        x = obj["x"]
        y = obj["y"]

        if object_type == "rack":
            draw_rack(draw, infrastructure, x, y, object_id)

        elif object_type == "pallet":
            draw_pallet(draw, infrastructure, x, y, object_id)

        elif object_type == "forklift":
            draw_forklift(draw, infrastructure, x, y, object_id)

        elif object_type == "worker":
            draw_worker(draw, infrastructure, x, y, object_id)

        elif object_type == "safety_barrier":
            draw_barrier(draw, infrastructure)

    draw_label(
        draw,
        (20, 20),
        "VISIONBENCH AI - COUNTERFACTUAL SCENE",
        COLORS["text"],
    )

    # Generate a separate filename for the modified image.
    if output_path is None:
        change = scene.get("counterfactual", {})
        operation = change.get("operation", "modified")
        details = change.get("change", {})
        object_id = details.get("object_id", "object")

        safe_object_id = "".join(
            character if character.isalnum() or character in "_-"
            else "_"
            for character in object_id
        )

        parent_id = change.get(
            "parent_scene_id",
            scene["scene_id"],
        )

        output_path = (
            IMAGE_DIR
            / f"{parent_id}_cf_{operation}_{safe_object_id}.png"
        )

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    image.save(output_path, format="PNG")

    return output_path
