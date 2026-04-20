"""
Analytics routes
----------------
GET /api/analytics/summary    — dashboard KPIs
GET /api/analytics/categories — item count by category
GET /api/analytics/timeline   — expiry timeline
GET /api/analytics/waste      — waste pattern insights
GET /api/analytics/usage      — feature usage breakdown
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.analytics import (
    get_dashboard_summary, get_category_breakdown,
    get_expiry_timeline, get_waste_insights, get_feature_usage,
)

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    return jsonify(get_dashboard_summary(int(get_jwt_identity()))), 200


@analytics_bp.route("/categories", methods=["GET"])
@jwt_required()
def categories():
    return jsonify(get_category_breakdown(int(get_jwt_identity()))), 200


@analytics_bp.route("/timeline", methods=["GET"])
@jwt_required()
def timeline():
    days = int(request.args.get("days", 14))
    return jsonify(get_expiry_timeline(int(get_jwt_identity()), days)), 200


@analytics_bp.route("/waste", methods=["GET"])
@jwt_required()
def waste():
    return jsonify(get_waste_insights(int(get_jwt_identity()))), 200


@analytics_bp.route("/usage", methods=["GET"])
@jwt_required()
def usage():
    return jsonify(get_feature_usage(int(get_jwt_identity()))), 200