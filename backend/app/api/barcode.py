"""
Barcode route
-------------
GET /api/barcode/<barcode>  — two-layer lookup (cache → Open Food Facts)
"""

from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.barcode_service import lookup_barcode
from app.models.logs import UsageLog
from app.core.database import db
import json

barcode_bp = Blueprint("barcode", __name__)


@barcode_bp.route("/<barcode_str>", methods=["GET"])
@jwt_required()
def scan(barcode_str):
    user_id = int(get_jwt_identity())
    result, status = lookup_barcode(barcode_str.strip())
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="barcode_scanned",
        event_data=json.dumps({"barcode": barcode_str, "found": status == 200}),
    ))
    db.session.commit()
    return jsonify(result), status