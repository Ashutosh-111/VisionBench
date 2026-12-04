import json
from pathlib import Path

from app.reasoning.counting import count_objects_by_type
from app.reasoning.obstruction import check_walkway_obstructions


PROJECT_ROOT = Path(__file__).resolve().parents[3]

scene_path = (
    PROJECT_ROOT
    / "data"
    / "scenes"
    / "scene_00042.json"
)

with open(scene_path, "r", encoding="utf-8") as file:
    scene = json.load(file)


print("\n========== OBJECT COUNTS ==========")
print(count_objects_by_type(scene))

print("\n========== WALKWAY ANALYSIS ==========")
print(check_walkway_obstructions(scene))