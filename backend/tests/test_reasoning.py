
from app.reasoning.counting import (
    count_objects,
    count_objects_by_type
)
from app.reasoning.spatial import (
    get_relationship,
    calculate_distance,
    find_nearest_object
)
from app.reasoning.geometry import (
    object_intersects_zone,
    intersection_area
)
from app.reasoning.obstruction import (
    check_walkway_obstructions
)


def sample_scene():
    return {
        "objects": [
            {
                "id": "forklift_01",
                "type": "forklift",
                "bbox": [100, 100, 200, 150],
                "center": [150, 125],
                "visible": True
            },
            {
                "id": "pallet_01",
                "type": "pallet",
                "bbox": [300, 100, 350, 150],
                "center": [325, 125],
                "visible": True
            },
            {
                "id": "worker_01",
                "type": "worker",
                "bbox": [100, 300, 140, 360],
                "center": [120, 330],
                "visible": True
            }
        ],
        "zones": {
            "pedestrian_walkway": [80, 250, 400, 400]
        }
    }


def test_count_objects():
    scene = sample_scene()

    assert count_objects(scene) == 3
    assert count_objects(scene, "forklift") == 1
    assert count_objects(scene, "pallet") == 1


def test_count_objects_by_type():
    result = count_objects_by_type(sample_scene())

    assert result == {
        "forklift": 1,
        "pallet": 1,
        "worker": 1
    }


def test_get_relationship():
    scene = sample_scene()
    forklift = scene["objects"][0]
    pallet = scene["objects"][1]

    assert get_relationship(forklift, pallet) == "left"


def test_calculate_distance():
    scene = sample_scene()
    forklift = scene["objects"][0]
    pallet = scene["objects"][1]

    assert calculate_distance(forklift, pallet) == 175.0


def test_find_nearest_object():
    scene = sample_scene()
    forklift = scene["objects"][0]

    nearest = find_nearest_object(
        forklift,
        scene["objects"]
    )

    assert nearest["id"] == "pallet_01"


def test_object_intersects_zone():
    scene = sample_scene()
    worker = scene["objects"][2]
    walkway = scene["zones"]["pedestrian_walkway"]

    assert object_intersects_zone(worker, walkway)


def test_object_does_not_intersect_zone():
    scene = sample_scene()
    forklift = scene["objects"][0]
    walkway = scene["zones"]["pedestrian_walkway"]

    assert not object_intersects_zone(forklift, walkway)


def test_intersection_area():
    first = {
        "bbox": [100, 100, 200, 150]
    }

    second = {
        "bbox": [150, 120, 220, 170]
    }

    assert intersection_area(first, second) == 1500.0


def test_walkway_clear():
    result = check_walkway_obstructions(sample_scene())

    assert result["walkway_clear"] is True
    assert result["obstruction_count"] == 0


def test_walkway_obstruction_detected():
    scene = sample_scene()

    scene["objects"].append({
        "id": "forklift_02",
        "type": "forklift",
        "bbox": [200, 300, 300, 360],
        "center": [250, 330],
        "visible": True
    })

    result = check_walkway_obstructions(scene)

    assert result["walkway_clear"] is False
    assert result["obstruction_count"] == 1
    assert result["obstructions"][0]["object_id"] == "forklift_02"
