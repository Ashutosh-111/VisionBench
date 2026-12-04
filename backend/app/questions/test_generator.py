
import json
from pathlib import Path

from app.questions.generator import generate_questions
from app.questions.validator import validate_questions


PROJECT_ROOT = Path(__file__).resolve().parents[3]

scene_path = (
    PROJECT_ROOT
    / "data"
    / "scenes"
    / "scene_00042.json"
)

with open(scene_path, "r", encoding="utf-8") as file:
    scene = json.load(file)

questions = generate_questions(scene)

print("\n========== GENERATED QUESTIONS ==========")

for question in questions:
    print("\nQuestion ID:", question["question_id"])
    print("Category:", question["category"])
    print("Question:", question["question"])
    print("Ground truth:", question["ground_truth"])
    print("Evidence IDs:", question["evidence_object_ids"])

print("\n========== SUMMARY ==========")
print("Total questions:", len(questions))
print(
    "Categories:",
    sorted(set(q["category"] for q in questions))
)
print("\n========== QUESTION VALIDATION ==========")

validation_result = validate_questions(
    scene,
    questions
)

print("Valid:", validation_result["valid"])
print(
    "Validated questions:",
    validation_result["validated_questions"]
)
print("Errors:", validation_result["errors"])