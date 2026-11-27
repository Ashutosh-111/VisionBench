
import argparse
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

# scene_generator.py is inside:
# backend/app/generators/
# parents[3] points to the main visionbench project folder.

PROJECT_ROOT = Path(__file__).resolve().parents[3]

IMAGE_DIR = PROJECT_ROOT / "data" / "images"
SCENE_DIR = PROJECT_ROOT / "data" / "scenes"

WIDTH = 1024
HEIGHT = 768


# --------------------------------------------------
# COLOURS
# --------------------------------------------------

COLORS = {
    "floor": "#D9DDE2",
    "floor_line": "#C3C9D0",
    "wall": "#596579",
    "rack": "#52657A",
    "rack_inner": "#A8B5C3",
    "pallet": "#B77A3F",
    "pallet_light": "#D9A56D",
    "forklift": "#E5A52E",
    "forklift_dark": "#343A40",
    "worker": "#2563A6",
    "worker_head": "#E6B98B",
    "walkway": "#B9DFC5",
    "walkway_line": "#3C9560",
    "exit": "#16804A",
    "barrier": "#D64A3B",
    "white": "#FFFFFF",
    "text": "#243044",
}


# --------------------------------------------------
# HELPER: DRAW LABEL
# --------------------------------------------------

def draw_label(draw, position, text, color=None):
    font = ImageFont.load_default()
    draw.text(
        position,
        text,
        fill=color or COLORS["text"],
        font=font
    )


# --------------------------------------------------
# HELPER: RECORD OBJECT METADATA
# --------------------------------------------------

def record_object(
    objects,
    object_id,
    object_type,
    x,
    y,
    width,
    height,
    extra=None
):
    item = {
        "id": object_id,
        "type": object_type,
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "bbox": [
            x,
            y,
            x + width,
            y + height
        ],
        "center": [
            x + width / 2,
            y + height / 2
        ],
        "visible": True
    }

    if extra:
        item.update(extra)

    objects.append(item)


# --------------------------------------------------
# DRAW WAREHOUSE FLOOR
# --------------------------------------------------

def draw_floor(draw):
    draw.rectangle(
        (40, 40, 984, 728),
        fill=COLORS["floor"],
        outline=COLORS["wall"],
        width=8
    )

    # Floor grid
    for x in range(80, 960, 80):
        draw.line(
            (x, 50, x, 720),
            fill=COLORS["floor_line"],
            width=1
        )

    for y in range(80, 720, 80):
        draw.line(
            (50, y, 974, y),
            fill=COLORS["floor_line"],
            width=1
        )

    draw_label(draw, (65, 55), "WAREHOUSE ZONE A")


# --------------------------------------------------
# DRAW PEDESTRIAN WALKWAY
# --------------------------------------------------

def draw_walkway(draw, objects):
    x, y, width, height = 80, 570, 840, 100

    draw.rectangle(
        (x, y, x + width, y + height),
        fill=COLORS["walkway"],
        outline=COLORS["walkway_line"],
        width=4
    )

    # Dashed center line
    for line_x in range(x + 15, x + width - 15, 45):
        draw.line(
            (line_x, y + height // 2,
             line_x + 22, y + height // 2),
            fill=COLORS["walkway_line"],
            width=3
        )

    draw_label(
        draw,
        (x + 12, y + 10),
        "PEDESTRIAN WALKWAY"
    )

    record_object(
        objects,
        "walkway_01",
        "walkway",
        x, y, width, height,
        {"zone": "pedestrian"}
    )


# --------------------------------------------------
# DRAW STORAGE RACK
# --------------------------------------------------

def draw_rack(draw, objects, x, y, object_id):
    width, height = 150, 90

    draw.rectangle(
        (x, y, x + width, y + height),
        fill=COLORS["rack"],
        outline=COLORS["wall"],
        width=4
    )

    # Rack shelves
    for shelf_y in (y + 30, y + 60):
        draw.line(
            (x + 5, shelf_y, x + width - 5, shelf_y),
            fill=COLORS["rack_inner"],
            width=5
        )

    draw_label(draw, (x + 12, y + 37), "RACK")

    record_object(
        objects,
        object_id,
        "rack",
        x, y, width, height
    )


# --------------------------------------------------
# DRAW PALLET
# --------------------------------------------------

def draw_pallet(draw, objects, x, y, object_id):
    width, height = 55, 45

    draw.rectangle(
        (x, y, x + width, y + height),
        fill=COLORS["pallet"],
        outline="#70451F",
        width=3
    )

    # Goods on pallet
    draw.rectangle(
        (x + 7, y + 6, x + width - 7, y + height - 7),
        fill=COLORS["pallet_light"],
        outline="#70451F",
        width=2
    )

    draw.line(
        (x + 27, y + 6, x + 27, y + height - 7),
        fill="#70451F",
        width=2
    )

    record_object(
        objects,
        object_id,
        "pallet",
        x, y, width, height
    )


# --------------------------------------------------
# DRAW FORKLIFT
# --------------------------------------------------

def draw_forklift(draw, objects, x, y, object_id):
    width, height = 115, 75

    # Main body
    draw.rounded_rectangle(
        (x, y + 15, x + 75, y + height),
        radius=8,
        fill=COLORS["forklift"],
        outline=COLORS["forklift_dark"],
        width=3
    )

    # Cabin
    draw.rectangle(
        (x + 42, y + 3, x + 72, y + 39),
        fill=COLORS["forklift_dark"],
        outline=COLORS["white"],
        width=2
    )

    # Wheels
    draw.ellipse(
        (x + 10, y + 58, x + 30, y + 78),
        fill=COLORS["forklift_dark"]
    )

    draw.ellipse(
        (x + 57, y + 58, x + 77, y + 78),
        fill=COLORS["forklift_dark"]
    )

    # Forks
    draw.rectangle(
        (x + 75, y + 23, x + 110, y + 30),
        fill=COLORS["forklift_dark"]
    )

    draw.rectangle(
        (x + 75, y + 43, x + 110, y + 50),
        fill=COLORS["forklift_dark"]
    )

    draw_label(draw, (x + 8, y + 39), "FL")

    record_object(
        objects,
        object_id,
        "forklift",
        x, y, width, height,
        {"orientation": "right"}
    )


# --------------------------------------------------
# DRAW WORKER
# --------------------------------------------------

def draw_worker(draw, objects, x, y, object_id):
    width, height = 42, 62

    # Head
    draw.ellipse(
        (x + 10, y, x + 32, y + 22),
        fill=COLORS["worker_head"],
        outline=COLORS["text"],
        width=2
    )

    # Safety helmet
    draw.arc(
        (x + 8, y - 4, x + 34, y + 17),
        start=180,
        end=360,
        fill="#F1C232",
        width=5
    )

    # Body
    draw.rounded_rectangle(
        (x + 5, y + 22, x + 37, y + 57),
        radius=5,
        fill=COLORS["worker"],
        outline=COLORS["text"],
        width=2
    )

    draw.line(
        (x + 21, y + 28, x + 21, y + 53),
        fill=COLORS["white"],
        width=3
    )

    record_object(
        objects,
        object_id,
        "worker",
        x, y, width, height,
        {"ppe": ["helmet", "uniform"]}
    )


# --------------------------------------------------
# DRAW EMERGENCY EXIT
# --------------------------------------------------

def draw_exit(draw, objects):
    x, y, width, height = 850, 75, 110, 75

    draw.rectangle(
        (x, y, x + width, y + height),
        fill=COLORS["exit"],
        outline=COLORS["white"],
        width=4
    )

    draw_label(
        draw,
        (x + 23, y + 25),
        "EXIT",
        COLORS["white"]
    )

    record_object(
        objects,
        "exit_01",
        "emergency_exit",
        x, y, width, height
    )


# --------------------------------------------------
# DRAW SAFETY BARRIER
# --------------------------------------------------

def draw_barrier(draw, objects):
    x, y, width, height = 480, 515, 150, 18

    draw.rectangle(
        (x, y, x + width, y + height),
        fill=COLORS["barrier"],
        outline=COLORS["white"],
        width=2
    )

    for stripe_x in range(x + 12, x + width - 5, 30):
        draw.line(
            (stripe_x, y + 2, stripe_x + 12, y + height - 2),
            fill=COLORS["white"],
            width=4
        )

    record_object(
        objects,
        "barrier_01",
        "safety_barrier",
        x, y, width, height
    )


# --------------------------------------------------
# MAIN SCENE GENERATOR
# --------------------------------------------------

def generate_scene(seed=42):
    rng = random.Random(seed)

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        COLORS["floor"]
    )

    draw = ImageDraw.Draw(image)
    objects = []

    # Draw background
    draw_floor(draw)

    # Draw emergency exit
    draw_exit(draw, objects)

    # Draw pedestrian walkway
    draw_walkway(draw, objects)

    # Draw storage racks
    draw_rack(draw, objects, 100, 130, "rack_01")
    draw_rack(draw, objects, 300, 130, "rack_02")
    draw_rack(draw, objects, 100, 280, "rack_03")

    # Draw pallets
    pallet_positions = [
        (520, 145),
        (610, 150),
        (710, 260),
        (760, 390),
        (rng.choice([500, 560, 620]), 430)
    ]

    for index, (x, y) in enumerate(pallet_positions, start=1):
        draw_pallet(
            draw,
            objects,
            x,
            y,
            f"pallet_{index:02d}"
        )

    # Seed controls forklift placement.
    # Different seeds produce different layouts.
    forklift_positions = [
        (rng.choice([300, 420, 540, 660]), 330),
        (rng.choice([180, 330, 500, 650]), 455)
    ]

    for index, (x, y) in enumerate(
        forklift_positions,
        start=1
    ):
        draw_forklift(
            draw,
            objects,
            x,
            y,
            f"forklift_{index:02d}"
        )

    # Draw workers
    worker_positions = [
        (160, 590),
        (rng.choice([250, 380, 700]), 590)
    ]

    for index, (x, y) in enumerate(
        worker_positions,
        start=1
    ):
        draw_worker(
            draw,
            objects,
            x,
            y,
            f"worker_{index:02d}"
        )

    # Draw safety barrier
    draw_barrier(draw, objects)

    # Add scene title
    draw_label(
        draw,
        (65, 700),
        f"VISIONBENCH AI | SCENE SEED: {seed}"
    )

    scene_id = f"scene_{seed:05d}"

    metadata = {
        "scene_id": scene_id,
        "seed": seed,
        "renderer_version": "1.0",
        "canvas": {
            "width": WIDTH,
            "height": HEIGHT,
            "coordinate_system": "top_left_origin_pixels"
        },
        "objects": objects,
        "object_count": len(objects),
        "zones": {
            "pedestrian_walkway": [80, 570, 920, 670],
            "emergency_exit": [850, 75, 960, 150]
        }
    }

    # Create output folders
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    SCENE_DIR.mkdir(parents=True, exist_ok=True)

    image_path = IMAGE_DIR / f"{scene_id}.png"
    json_path = SCENE_DIR / f"{scene_id}.json"

    # Save image
    image.save(image_path)

    # Save metadata
    metadata["image_file"] = f"data/images/{scene_id}.png"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print(f"Generated: {scene_id}")
    print(f"Image: {image_path}")
    print(f"Metadata: {json_path}")
    print(f"Objects: {len(objects)}")

    return metadata


# --------------------------------------------------
# COMMAND LINE ENTRY POINT
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Generate VisionBench warehouse scenes"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Number of scenes to generate"
    )

    parser.add_argument(
        "--start-seed",
        type=int,
        default=42,
        help="Starting random seed"
    )

    args = parser.parse_args()

    if args.count < 1:
        parser.error("--count must be at least 1")

    for index in range(args.count):
        seed = args.start_seed + index
        generate_scene(seed)

    print("\nScene generation completed successfully!")


if __name__ == "__main__":
    main()
