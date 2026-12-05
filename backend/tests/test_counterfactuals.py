
from copy import deepcopy

import pytest

from app.counterfactuals.generator import create_counterfactual


@pytest.fixture
def sample_scene():
    return {
        "scene_id": "scene_00042",
        "canvas": {
            "width": 1024,
            "height": 768,
            "coordinate_system": "top_left_origin_pixels",
        },
        "objects": [
            {
                "id": "forklift_01",
                "type": "forklift",
                "x": 300,
                "y": 330,
                "width": 115,
                "height": 75,
                "bbox": [300, 330, 415, 405],
                "center": [357.5, 367.5],
                "visible": True,
            },
            {
                "id": "pallet_01",
                "type": "pallet",
                "x": 520,
                "y": 145,
                "width": 55,
                "height": 45,
                "bbox": [520, 145, 575, 190],
                "center": [547.5, 167.5],
                "visible": True,
            },
        ],
        "object_count": {
            "forklift": 1,
            "pallet": 1,
        },
    }


def test_remove_object(sample_scene):
    modified = create_counterfactual(
        sample_scene,
        operation="remove",
        object_id="pallet_01",
    )

    assert modified["objects"][1]["visible"] is False
    assert modified["object_count"]["pallet"] == 0
    assert sample_scene["objects"][1]["visible"] is True


def test_add_object(sample_scene):
    modified = create_counterfactual(
        sample_scene,
        operation="add",
        object_type="pallet",
        x=700,
        y=300,
    )

    assert len(modified["objects"]) == 3
    assert modified["object_count"]["pallet"] == 2
    assert modified["objects"][-1]["id"] == "pallet_cf_01"


def test_move_object(sample_scene):
    modified = create_counterfactual(
        sample_scene,
        operation="move",
        object_id="forklift_01",
        x=500,
        y=400,
    )

    moved = modified["objects"][0]

    assert moved["x"] == 500
    assert moved["y"] == 400
    assert moved["bbox"] == [500, 400, 615, 475]
    assert moved["center"] == [557.5, 437.5]

    # Original scene must remain unchanged.
    assert sample_scene["objects"][0]["x"] == 300


def test_original_scene_is_not_modified(sample_scene):
    original = deepcopy(sample_scene)

    create_counterfactual(
        sample_scene,
        operation="remove",
        object_id="pallet_01",
    )

    assert sample_scene == original


def test_invalid_operation(sample_scene):
    with pytest.raises(ValueError):
        create_counterfactual(
            sample_scene,
            operation="rotate",
        )


def test_move_outside_canvas_fails(sample_scene):
    with pytest.raises(ValueError):
        create_counterfactual(
            sample_scene,
            operation="move",
            object_id="forklift_01",
            x=1000,
            y=700,
        )


def test_duplicate_object_id_fails(sample_scene):
    with pytest.raises(ValueError):
        create_counterfactual(
            sample_scene,
            operation="add",
            object_id="forklift_01",
            object_type="pallet",
            x=700,
            y=300,
        )
