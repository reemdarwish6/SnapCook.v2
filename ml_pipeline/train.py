"""
SnapCook YOLOv8 Custom Training Script
----------------------------------------
Fine-tunes YOLOv8n on the custom food detection dataset.
"""

from ultralytics import YOLO

CONFIG = {
    "model":   "yolov8n.pt",
    "data":    "data.yaml",
    "epochs":  50,
    "imgsz":   640,
    "batch":   16,
    "name":    "snapcook_food",
    "project": "runs/detect",
    "patience": 10,
    "optimizer": "Adam",
    "lr0":     0.001,
    "augment": True,
    "cache":   False,
    "device":  "cpu",
}


def train():
    print("SnapCook Custom Food Detection — Training")
    print(f"Model:   {CONFIG['model']}")
    print(f"Epochs:  {CONFIG['epochs']}")
    print(f"Device:  {CONFIG['device']}")
    model = YOLO(CONFIG["model"])
    model.train(**{k: v for k, v in CONFIG.items() if k != "model"})
    best = f"{CONFIG['project']}/{CONFIG['name']}/weights/best.pt"
    print(f"\nTraining complete. Copy {best} to ml_pipeline/weights/best.pt")


if __name__ == "__main__":
    train()