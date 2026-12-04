from shapely.geometry import box


def object_polygon(obj: dict):
    """Convert an object's bounding box into a Shapely rectangle."""

    x1, y1, x2, y2 = obj["bbox"]

    return box(x1, y1, x2, y2)


def zones_intersect(first: list, second: list) -> bool:
    """Check whether two rectangular zones intersect."""

    return box(*first).intersects(box(*second))


def object_intersects_zone(obj: dict, zone: list) -> bool:
    """Check whether an object has positive-area overlap with a zone."""

    object_shape = object_polygon(obj)
    zone_shape = box(*zone)

    return object_shape.intersection(zone_shape).area > 0


def intersection_area(first: dict, second: dict) -> float:
    """Calculate the overlapping area between two objects."""

    overlap = object_polygon(first).intersection(
        object_polygon(second)
    )

    return round(overlap.area, 2)