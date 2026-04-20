"""
SnapCook Dataset Merger
------------------------
Merges three Roboflow datasets into a single unified dataset
with consistent class numbering.

Design decisions:
- The freshness dataset's fresh/rotten distinction is preserved as
  separate classes, not collapsed into a single class per food item.
  This allows the model to detect food spoilage directly, which is
  directly relevant to the food waste reduction aims of the project.
- Classes from Dataset 1 that appear in Dataset 2 in fresh/rotten form
  (carrot, tomato, cucumber, potato) are kept in both forms from D2.
  The plain versions from D1 are also retained to maximise data volume.
- All class names are normalised to lowercase with underscores.

"""

import os
import shutil
import yaml
from pathlib import Path


# ── Unified class list ────────────────────────────────────────────────────────
# Built by reviewing all three datasets and deduplicating.
# Freshness classes kept separate for maximum academic value.
UNIFIED_CLASSES = [
    # From Dataset 1 — food ingredients
    "tomato", "carrot", "chicken", "egg", "potato", "onion",
    "cucumber", "cabbage", "eggplant", "beef", "leek", "pork", "radish",
    # From Dataset 2 — freshness (fresh items)
    "fresh_apple", "fresh_banana", "fresh_bellpepper", "fresh_carrot",
    "fresh_cucumber", "fresh_mango", "fresh_orange", "fresh_potato",
    # From Dataset 2 — freshness (rotten items — critical for waste detection)
    "rotten_apple", "rotten_banana", "rotten_carrot", "rotten_cucumber",
    "rotten_mango", "rotten_orange", "rotten_potato", "rotten_tomato",
    "rotten_bellpepper",
    # From Dataset 3 — grocery/packaged
    "bread", "milk_carton", "cheese", "butter", "yoghurt",
    "pasta_packet", "rice_bag", "cereal_box", "juice_bottle",
]


def normalise_class_name(name: str) -> str:
    """Normalise class name to lowercase with underscores."""
    return name.lower().strip().replace(" ", "_").replace("-", "_")


def load_dataset_classes(data_yaml_path: str) -> dict:
    """
    Load class names from a data.yaml file.
    Returns {original_class_name: normalised_name}
    """
    with open(data_yaml_path) as f:
        config = yaml.safe_load(f)
    names = config.get("names", {})
    if isinstance(names, list):
        return {i: normalise_class_name(n) for i, n in enumerate(names)}
    return {int(k): normalise_class_name(v) for k, v in names.items()}


def build_class_mapping(source_classes: dict, unified: list) -> dict:
    """
    Build a mapping from source class index to unified class index.
    Returns {source_idx: unified_idx} for classes that exist in unified list.
    Skips classes not found in the unified list (logs a warning).
    """
    mapping = {}
    unified_lower = [c.lower() for c in unified]
    for src_idx, src_name in source_classes.items():
        norm = normalise_class_name(src_name)
        if norm in unified_lower:
            mapping[src_idx] = unified_lower.index(norm)
        else:
            # Try partial match for freshness dataset
            # e.g. "fresh apple" -> "fresh_apple"
            norm_underscored = norm.replace(" ", "_")
            if norm_underscored in unified_lower:
                mapping[src_idx] = unified_lower.index(norm_underscored)
            else:
                print(f"  WARNING: class '{src_name}' not in unified list — skipping")
    return mapping


def remap_label_file(src_path: str, dst_path: str, class_mapping: dict):
    """
    Read a YOLO label file, remap class indices, write to destination.
    Lines with unmapped classes are dropped.
    """
    lines_out = []
    with open(src_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            src_class = int(parts[0])
            if src_class in class_mapping:
                parts[0] = str(class_mapping[src_class])
                lines_out.append(" ".join(parts))
    with open(dst_path, "w") as f:
        f.write("\n".join(lines_out))


def merge_split(dataset_path: str, split: str, class_mapping: dict,
                out_img_dir: str, out_lbl_dir: str, copied: list):
    """
    Copy images and remapped label files for one dataset split (train/val/test).
    Prefixes filenames with the dataset name to avoid collisions.
    """
    dataset_name = Path(dataset_path).name

    # Roboflow exports use either 'valid' or 'val' — handle both
    for split_name in [split, "valid" if split == "val" else split]:
        img_dir = Path(dataset_path) / split_name / "images"
        lbl_dir = Path(dataset_path) / split_name / "labels"
        if img_dir.exists():
            break
    else:
        print(f"  No '{split}' split found in {dataset_path}")
        return

    img_files = list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.png")) + \
                list(img_dir.glob("*.jpeg"))

    os.makedirs(out_img_dir, exist_ok=True)
    os.makedirs(out_lbl_dir, exist_ok=True)

    count = 0
    for img_path in img_files:
        stem = img_path.stem
        ext  = img_path.suffix
        new_stem = f"{dataset_name}__{stem}"

        # Copy image
        dst_img = os.path.join(out_img_dir, new_stem + ext)
        shutil.copy2(str(img_path), dst_img)

        # Remap and copy label
        lbl_path = lbl_dir / (stem + ".txt")
        dst_lbl  = os.path.join(out_lbl_dir, new_stem + ".txt")
        if lbl_path.exists():
            remap_label_file(str(lbl_path), dst_lbl, class_mapping)
        else:
            # Create empty label file (background image — valid for training)
            open(dst_lbl, "w").close()
        count += 1

    copied.append(count)
    print(f"    {split}: {count} images")


def merge_all():
    datasets = [
        "raw_datasets/food_ingredients",
        "raw_datasets/freshness",
        "raw_datasets/grocery",
    ]

    out_base = "datasets"
    total_copied = {"train": [], "val": [], "test": []}

    print("=" * 60)
    print("SnapCook Dataset Merger")
    print(f"Unified class count: {len(UNIFIED_CLASSES)}")
    print("=" * 60)

    for dataset_path in datasets:
        yaml_candidates = [
            os.path.join(dataset_path, "data.yaml"),
            os.path.join(dataset_path, "dataset.yaml"),
        ]
        yaml_path = next((p for p in yaml_candidates if os.path.exists(p)), None)
        if not yaml_path:
            print(f"\nSKIPPING {dataset_path} — data.yaml not found")
            print("  Make sure download_datasets.py ran successfully first.")
            continue

        print(f"\nProcessing: {dataset_path}")
        src_classes = load_dataset_classes(yaml_path)
        print(f"  Source classes: {list(src_classes.values())}")

        class_mapping = build_class_mapping(src_classes, UNIFIED_CLASSES)
        print(f"  Mapped {len(class_mapping)} / {len(src_classes)} classes")

        for split in ["train", "val", "test"]:
            merge_split(
                dataset_path, split, class_mapping,
                out_img_dir=f"{out_base}/{split}/images",
                out_lbl_dir=f"{out_base}/{split}/labels",
                copied=total_copied[split],
            )

    print("\n── Final dataset summary ──────────────────────────────")
    for split in ["train", "val", "test"]:
        total = sum(total_copied[split])
        print(f"  {split}: {total} images")
    print(f"  Classes: {len(UNIFIED_CLASSES)}")
    print("\nNow run: python train.py")


if __name__ == "__main__":
    merge_all()