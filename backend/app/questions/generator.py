
from app.reasoning.counting import count_objects
from app.reasoning.spatial import (
    get_relationship,
    find_nearest_object
)
from app.reasoning.obstruction import check_walkway_obstructions


def generate_questions(scene: dict) -> list[dict]:
    """
    Generate visual reasoning questions with
    deterministic ground-truth answers.
    """

    questions = []
    objects = [
        obj for obj in scene.get("objects", [])
        if obj.get("visible", True)
    ]

    # 1. Object counting questions
    object_types = ["forklift", "pallet", "worker", "rack"]

    for object_type in object_types:
        count = count_objects(scene, object_type)

        questions.append({
            "question_id": f"{scene['scene_id']}_count_{object_type}",
            "category": "counting",
            "difficulty": "easy",
            "question": f"How many {object_type}s are visible?",
            "ground_truth": count,
            "evidence_object_ids": [
                obj["id"] for obj in objects
                if obj.get("type") == object_type
            ]
        })

    # 2. Spatial relationship question
    forklifts = [
        obj for obj in objects
        if obj.get("type") == "forklift"
    ]

    pallets = [
        obj for obj in objects
        if obj.get("type") == "pallet"
    ]

    if forklifts and pallets:
        forklift = forklifts[0]
        nearest_pallet = find_nearest_object(
            forklift, pallets, "pallet"
        )

        if nearest_pallet:
            relationship = get_relationship(
                forklift, nearest_pallet
            )

            questions.append({
                "question_id": f"{scene['scene_id']}_spatial_01",
                "category": "spatial",
                "difficulty": "medium",
                "question": (
                    "Where is the first forklift relative "
                    "to its nearest pallet?"
                ),
                "ground_truth": relationship,
                "evidence_object_ids": [
                    forklift["id"],
                    nearest_pallet["id"]
                ]
            })

    # 3. Nearest object question
    if forklifts and pallets:
        forklift = forklifts[0]

        nearest_pallet = find_nearest_object(
            forklift, pallets, "pallet"
        )

        if nearest_pallet:
            questions.append({
                "question_id": f"{scene['scene_id']}_nearest_01",
                "category": "nearest_object",
                "difficulty": "medium",
                "question": (
                    "Which pallet is closest to the first forklift?"
                ),
                "ground_truth": nearest_pallet["id"],
                "evidence_object_ids": [
                    forklift["id"],
                    nearest_pallet["id"]
                ]
            })

    # 4. Walkway obstruction question
    obstruction_result = check_walkway_obstructions(scene)

    obstruction_ids = [
        item["object_id"]
        for item in obstruction_result["obstructions"]
    ]

    walkway = next(
        (
            obj for obj in objects
            if obj.get("type") == "walkway"
        ),
        None
    )

    evidence_ids = obstruction_ids.copy()

    if walkway:
        evidence_ids.append(walkway["id"])

    questions.append({
        "question_id": f"{scene['scene_id']}_walkway_01",
        "category": "walkway_obstruction",
        "difficulty": "hard",
        "question": (
            "Is any configured obstruction object "
            "intersecting the pedestrian walkway?"
        ),
        "ground_truth": not obstruction_result["walkway_clear"],
        "evidence_object_ids": evidence_ids
    })

    return questions
