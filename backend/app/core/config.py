"""
config.py
---------
Application configuration loaded from environment variables.
All values fall back to the safe defaults.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "snapcook-dev-secret-change-in-prod")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///snapcook.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "snapcook-jwt-secret-change-in-prod")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 86400))
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    OPENFOODFACTS_BASE_URL = os.getenv(
        "OPENFOODFACTS_BASE_URL",
        "https://world.openfoodfacts.org/api/v0/product"
    )
    YOLO_MODEL_PATH = os.getenv("YOLO_MODEL_PATH", "ml_pipeline/weights/best.pt")
    YOLO_CONFIDENCE_THRESHOLD = float(os.getenv("YOLO_CONFIDENCE_THRESHOLD", 0.45))
    EXPIRY_WARNING_DAYS = int(os.getenv("EXPIRY_WARNING_DAYS", 3))