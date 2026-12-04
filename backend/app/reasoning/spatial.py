import math


def get_center(obj: dict) -> tuple[float, float]:
    """Get the centre coordinates of an object."""

    if "center" in obj:
        return tuple(obj["center"])

    x = obj["x"]
    y = obj["y"]
    width = obj["width"]
    height = obj["height"]

    return (
        x + width / 2,
        y + height / 2
    )


def get_relationship(first: dict, second: dict) -> str:
    """Describe the position of first relative to second."""

    x1, y1 = get_center(first)
    x2, y2 = get_center(second)

    dx = x1 - x2
    dy = y1 - y2

    if dx == 0 and dy == 0:
        return "same_position"

    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"

    return "below" if dy > 0 else "above"


def calculate_distance(first: dict, second: dict) -> float:
    """Calculate centre-to-centre Euclidean distance."""

    x1, y1 = get_center(first)
    x2, y2 = get_center(second)

    return round(math.hypot(x2 - x1, y2 - y1), 2)


def find_nearest_object(
    source: dict,
    objects: list[dict],
    object_type: str | None = None
) -> dict | None:
    """Find the nearest visible object to the source."""

    candidates = [
        obj for obj in objects
        if obj.get("id") != source.get("id")
        and obj.get("visible", True)
        and (
            object_type is None
            or obj.get("type") == object_type
        )
    ]

    if not candidates:
        return None

    return min(
        candidates,
        key=lambda obj: calculate_distance(source, obj)
    )