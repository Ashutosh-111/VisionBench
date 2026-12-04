from app.reasoning.geometry import object_intersects_zone


OBSTRUCTION_TYPES = {
    "forklift",
    "pallet",
    "rack",
    "safety_barrier"
}


def check_walkway_obstructions(scene: dict) -> dict:
    """Check configured obstruction types against the pedestrian walkway."""

    walkway = scene.get("zones", {}).get("pedestrian_walkway")

    if not walkway:
        raise ValueError(
            "Scene has no pedestrian walkway zone"
        )

    obstructions = []

    for obj in scene.get("objects", []):

        if not obj.get("visible", True):
            continue

        if obj.get("type") not in OBSTRUCTION_TYPES:
            continue

        if object_intersects_zone(obj, walkway):
            obstructions.append({
                "object_id": obj["id"],
                "object_type": obj["type"]
            })

    return {
        "walkway_clear": len(obstructions) == 0,
        "obstruction_count": len(obstructions),
        "obstructions": obstructions
    }