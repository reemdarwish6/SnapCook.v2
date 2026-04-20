"""
Recipe routes
-------------
GET /api/recipes/recommend  — FEFO-scored recommendations
GET /api/recipes/           — all recipes
GET /api/recipes/<id>       — single recipe
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.recommender import get_recommendations
from app.models.recipe import Recipe
from app.models.logs import UsageLog
from app.core.database import db
import json

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.route("/recommend", methods=["GET"])
@jwt_required()
def recommend():
    user_id = int(get_jwt_identity())
    limit = int(request.args.get("limit", 10))
    results = get_recommendations(user_id, limit)
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="recipe_recommendations_viewed",
        event_data=json.dumps({"count": len(results)}),
    ))
    db.session.commit()
    return jsonify({"recommendations": results, "count": len(results)}), 200


@recipes_bp.route("/", methods=["GET"])
@jwt_required()
def list_recipes():
    return jsonify({"recipes": [r.to_dict() for r in Recipe.query.all()]}), 200


@recipes_bp.route("/<int:recipe_id>", methods=["GET"])
@jwt_required()
def get_recipe(recipe_id):
    return jsonify(Recipe.query.get_or_404(recipe_id).to_dict()), 200