"""
NLP assistant route
-------------------
POST /api/nlp/query  — natural language pantry queries
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.assistant_engine import handle_nlp_query
from app.models.logs import UsageLog
from app.core.database import db
import json

assistant_bp = Blueprint("assistant", __name__)


@assistant_bp.route("/query", methods=["POST"])
@jwt_required()
def query():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    query_text = (data or {}).get("query", "")
    result, status = handle_nlp_query(user_id, query_text)
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="nlp_query",
        event_data=json.dumps({"query": query_text, "intent": result.get("intent", "unknown")}),
    ))
    db.session.commit()
    return jsonify(result), status