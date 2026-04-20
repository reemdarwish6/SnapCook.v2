"""
Validation script — evaluates the trained model on the val set.
"""

from ultralytics import YOLO
from pathlib import Path


def validate():
    weights = "weights/best.pt"
    if not Path(weights).exists():
        print("No trained weights found. Run train.py first.")
        return
    model = YOLO(weights)
    metrics = model.val(data="data.yaml", verbose=True)
    print("\n── Validation Results ──────────────────")
    print(f"mAP50:     {metrics.box.map50:.4f}")
    print(f"mAP50-95:  {metrics.box.map:.4f}")
    print(f"Precision: {metrics.box.mp:.4f}")
    print(f"Recall:    {metrics.box.mr:.4f}")


if __name__ == "__main__":
    validate()