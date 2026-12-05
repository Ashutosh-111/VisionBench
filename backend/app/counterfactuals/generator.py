
from copy import deepcopy


SUPPORTED_OBJECTS = {
    "forklift": (115, 75),
    "pallet": (55, 45),
    "worker": (42, 62),
    "rack": (150, 90),
}


def _update_geometry(obj: dict, x: int, y: int) -> None:
    """Update an object's position and derived geometry."""
    width = obj["width"]
    height = obj["height"]

    obj["x"] = x
    obj["y"] = y
    obj["bbox"] = [x, y, x + width, y + height]
    obj["center"] = [
        x + width / 2,
        y + height / 2
    ]


def _validate_position(
    scene: dict,
    x: int,
    y: int,
    width: int,
    height: int
) -> None:
    """Ensure an object remains inside the scene canvas."""
    canvas = scene["canvas"]
    canvas_width = canvas["width"]
    canvas_height = canvas["height"]

    if (
        x < 0
        or y < 0
        or x + width > canvas_width
        or y + height > canvas_height
    ):
        raise ValueError("Object position is outside the scene canvas.")




def _refresh_object_count(scene: dict) -> None:
    """Recalculate visible object counts using the existing metadata format."""

    visible_objects = [
        obj for obj in scene["objects"]
        if obj.get("visible", True)
    ]

    current_count = scene.get("object_count")

    # Preserve dictionary format if used by tests or other callers.
    if isinstance(current_count, dict):
        counts = {
            object_type: 0
            for object_type in current_count
        }

        for obj in visible_objects:
            object_type = obj["type"]
            counts[object_type] = counts.get(object_type, 0) + 1

        scene["object_count"] = counts

    else:
        # Actual generated scenes use an integer total.
        scene["object_count"] = len(visible_objects)



def create_counterfactual(
    scene: dict,
    operation: str,
    object_id: str | None = None,
    object_type: str | None = None,
    x: int | None = None,
    y: int | None = None,
) -> dict:
    """
    Create a modified scene without changing the original.

    Supported operations: remove, add, move.
    """

    modified = deepcopy(scene)

    objects = modified.get("objects", [])

    if operation not in {"remove", "add", "move"}:
        raise ValueError("Operation must be remove, add, or move.")

    if operation == "remove":
        if not object_id:
            raise ValueError("object_id is required for remove.")

        target = next(
            (obj for obj in objects if obj["id"] == object_id),
            None
        )

        if target is None:
            raise ValueError(f"Object not found: {object_id}")

        if not target.get("visible", True):
            raise ValueError("Cannot remove an already invisible object.")

        target["visible"] = False

        change = {
            "operation": "remove",
            "object_id": object_id,
        }

    elif operation == "add":
        if object_type not in SUPPORTED_OBJECTS:
            raise ValueError(
                f"Unsupported object type: {object_type}"
            )

        if x is None or y is None:
            raise ValueError("x and y are required for add.")

        width, height = SUPPORTED_OBJECTS[object_type]

        _validate_position(modified, x, y, width, height)

        existing_ids = {obj["id"] for obj in objects}

        if not object_id:
            number = 1
            while f"{object_type}_cf_{number:02d}" in existing_ids:
                number += 1
            object_id = f"{object_type}_cf_{number:02d}"

        if object_id in existing_ids:
            raise ValueError(f"Object ID already exists: {object_id}")

        new_object = {
            "id": object_id,
            "type": object_type,
            "x": x,
            "y": y,
            "width": width,
            "height": height,
            "bbox": [x, y, x + width, y + height],
            "center": [
                x + width / 2,
                y + height / 2
            ],
            "visible": True,
        }

        objects.append(new_object)

        change = {
            "operation": "add",
            "object_id": object_id,
            "object_type": object_type,
            "new_position": [x, y],
        }

    else:  # move
        if not object_id:
            raise ValueError("object_id is required for move.")

        if x is None or y is None:
            raise ValueError("x and y are required for move.")

        target = next(
            (obj for obj in objects if obj["id"] == object_id),
            None
        )

        if target is None:
            raise ValueError(f"Object not found: {object_id}")

        if not target.get("visible", True):
            raise ValueError("Cannot move an invisible object.")

        _validate_position(
            modified,
            x,
            y,
            target["width"],
            target["height"]
        )

        old_position = [target["x"], target["y"]]

        _update_geometry(target, x, y)

        change = {
            "operation": "move",
            "object_id": object_id,
            "old_position": old_position,
            "new_position": [x, y],
        }

    _refresh_object_count(modified)

    modified["scene_id"] = (
    f"{scene['scene_id']}_cf_{operation}_{object_id}"
    )

    modified["counterfactual"] = {
        "parent_scene_id": scene["scene_id"],
        "operation": operation,
        "change": change,
    }

    return modified
