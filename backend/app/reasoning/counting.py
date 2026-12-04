def count_objects(scene: dict, object_type: str | None = None) -> int:
    """Count visible objects, optionally filtered by type."""

    objects = scene.get("objects", [])

    visible_objects = [
        obj for obj in objects
        if obj.get("visible", True)
    ]

    if object_type is None:
        return len(visible_objects)

    return sum(
        1 for obj in visible_objects
        if obj.get("type") == object_type
    )


def count_objects_by_type(scene: dict) -> dict:
    """Return visible object counts grouped by type."""

    counts = {}

    for obj in scene.get("objects", []):
        if not obj.get("visible", True):
            continue

        object_type = obj.get("type", "unknown")
        counts[object_type] = counts.get(object_type, 0) + 1

    return counts