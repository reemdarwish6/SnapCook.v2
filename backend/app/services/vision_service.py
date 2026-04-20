"""
YOLO Food Detection Service
-----------------------------
Loads trained YOLOv8 weights once at module level (singleton pattern).
Handles the freshness-labelled classes from Dataset 2 by extracting
the food name and freshness status as separate fields.
"""

import os
import uuid
from pathlib import Path
from ultralytics import YOLO

MODEL_PATH           = os.getenv("YOLO_MODEL_PATH", "ml_pipeline/weights/best.pt")
CONFIDENCE_THRESHOLD = float(os.getenv("YOLO_CONFIDENCE_THRESHOLD", 0.45))
UPLOAD_FOLDER        = os.getenv("UPLOAD_FOLDER", "uploads")

if Path(MODEL_PATH).exists():
    _model = YOLO(MODEL_PATH)
    print(f"[YOLO] Loaded custom model from {MODEL_PATH}")
else:
    _model = YOLO("yolov8n.pt")
    print("[YOLO] Custom weights not found — using base YOLOv8n.")


def _parse_label(label: str) -> dict:
    """
    Parse a detection label into food name and freshness status.
    Handles the freshness dataset's fresh_/rotten_ prefixes.

    Examples:
        'fresh_apple'   -> { name: 'apple',   freshness: 'fresh',  is_rotten: False }
        'rotten_banana' -> { name: 'banana',  freshness: 'rotten', is_rotten: True  }
        'chicken'       -> { name: 'chicken', freshness: None,     is_rotten: False }
    """
    label_lower = label.lower()
    if label_lower.startswith("fresh_"):
        return {
            "name": label_lower[6:].replace("_", " ").title(),
            "freshness": "fresh",
            "is_rotten": False,
        }
    elif label_lower.startswith("rotten_"):
        return {
            "name": label_lower[7:].replace("_", " ").title(),
            "freshness": "rotten",
            "is_rotten": True,
        }
    else:
        return {
            "name": label_lower.replace("_", " ").title(),
            "freshness": None,
            "is_rotten": False,
        }


def save_upload(file_storage) -> str:
    """Save uploaded image with UUID filename. Returns saved path."""
    allowed = {".jpg", ".jpeg", ".png", ".webp"}
    ext = Path(file_storage.filename).suffix.lower()
    if ext not in allowed:
        raise ValueError(f"Unsupported file type: {ext}. Use JPG, PNG, or WEBP.")
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    filename  = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file_storage.save(save_path)
    return save_path


def run_detection(image_path: str) -> tuple:
    """
    Run YOLO inference on a saved image.
    Returns deduplicated detections with parsed freshness metadata.
    """
    if not Path(image_path).exists():
        return {"error": "Image file not found."}, 404

    try:
        results = _model.predict(
            source=image_path,
            conf=CONFIDENCE_THRESHOLD,
            verbose=False,
        )
    except Exception as e:
        return {"error": f"Model inference failed: {str(e)}"}, 500

    detections = []
    for result in results:
        for box in result.boxes:
            class_id   = int(box.cls[0])
            confidence = float(box.conf[0])
            label      = result.names.get(class_id, f"class_{class_id}")
            if confidence >= CONFIDENCE_THRESHOLD:
                parsed = _parse_label(label)
                detections.append({
                    "label":          label,
                    "name":           parsed["name"],
                    "freshness":      parsed["freshness"],
                    "is_rotten":      parsed["is_rotten"],
                    "confidence":     round(confidence, 3),
                    "confidence_pct": f"{confidence * 100:.1f}%",
                    "class_id":       class_id,
                    "bbox":           [round(float(v), 1) for v in box.xyxy[0].tolist()],
                })

    # Deduplicate by food name — keep highest confidence per item
    seen = {}
    for d in detections:
        key = d["name"]
        if key not in seen or d["confidence"] > seen[key]["confidence"]:
            seen[key] = d

    unique = sorted(seen.values(), key=lambda x: x["confidence"], reverse=True)

    return {
        "detections":   unique,
        "count":        len(unique),
        "rotten_count": sum(1 for d in unique if d["is_rotten"]),
        "model_used":   "custom" if Path(MODEL_PATH).exists() else "base_yolov8n",
    }, 200