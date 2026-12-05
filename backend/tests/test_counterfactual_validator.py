
import json
from pathlib import Path

from app.counterfactuals.generator import create_counterfactual
from app.counterfactuals.validator import compare_scene_questions


def load_scene():
    scene_path = Path("../data/scenes/scene_00042.json")

    with scene_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def test_removed_pallet_changes_count():
    scene = load_scene()

    modified = create_counterfactual(
        scene,
        operation="remove",
        object_id="pallet_01",
    )

    result = compare_scene_questions(scene, modified)

    pallet_comparison = next(
        item for item in result["comparisons"]
        if item["category"] == "counting"
        and item["question_id"].endswith("_count_pallet")
    )

    assert pallet_comparison["original_ground_truth"] == 5
    assert pallet_comparison["modified_ground_truth"] == 4
    assert pallet_comparison["changed"] is True


def test_both_question_sets_are_valid():
    scene = load_scene()

    modified = create_counterfactual(
        scene,
        operation="remove",
        object_id="pallet_01",
    )

    result = compare_scene_questions(scene, modified)

    assert result["original_validation"]["valid"] is True
    assert result["modified_validation"]["valid"] is True


def test_unaffected_forklift_count_remains_same():
    scene = load_scene()

    modified = create_counterfactual(
        scene,
        operation="remove",
        object_id="pallet_01",
    )

    result = compare_scene_questions(scene, modified)

    forklift_comparison = next(
        item for item in result["comparisons"]
        if item["question_id"].endswith("_count_forklift")
    )

    assert forklift_comparison["original_ground_truth"] == 2
    assert forklift_comparison["modified_ground_truth"] == 2
    assert forklift_comparison["changed"] is False


def test_original_scene_is_unchanged():
    scene = load_scene()
    original_count = scene["object_count"]

    modified = create_counterfactual(
        scene,
        operation="remove",
        object_id="pallet_01",
    )

    compare_scene_questions(scene, modified)

    assert scene["object_count"] == original_count
