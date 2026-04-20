"""
Vision route
------------
POST /api/vision/detect  — upload image, return YOLO detections
User confirms detections before any are saved to inventory.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.vision_service import run_detection, save_upload
from app.models.logs import UsageLog
from app.core.database import db
import json

vision_bp = Blueprint("vision", __name__)


@vision_bp.route("/detect", methods=["POST"])
@jwt_required()
def detect():
    user_id = int(get_jwt_identity())
    if "image" not in request.files:
        return jsonify({"error": "No image provided. Use field name 'image'."}), 400
    try:
        path = save_upload(request.files["image"])
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    result, status = run_detection(path)
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="image_uploaded",
        event_data=json.dumps({"detections": result.get("count", 0) if status == 200 else 0}),
    ))
    db.session.commit()
    return jsonify(result), status