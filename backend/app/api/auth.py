"""
Auth routes
-----------
POST /api/auth/register  — create account, return JWT
POST /api/auth/login     — verify credentials, return JWT
GET  /api/auth/me        — return current user profile
PATCH /api/auth/preferences — update accessibility settings
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
from app.core.database import db
from app.models.user import User
from datetime import datetime

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not all(k in data for k in ["email", "username", "password"]):
        return jsonify({"error": "email, username and password are required."}), 400
    if len(data["password"]) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400
    if User.query.filter_by(email=data["email"].lower()).first():
        return jsonify({"error": "An account with this email already exists."}), 409
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "This username is already taken."}), 409

    user = User(email=data["email"].lower(), username=data["username"])
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body required."}), 400
    user = User.query.filter_by(email=data.get("email", "").lower()).first()
    if not user or not user.check_password(data.get("password", "")):
        return jsonify({"error": "Invalid email or password."}), 401
    user.last_login = datetime.utcnow()
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user = User.query.get_or_404(int(get_jwt_identity()))
    return jsonify(user.to_dict()), 200


@auth_bp.route("/preferences", methods=["PATCH"])
@jwt_required()
def update_preferences():
    user = User.query.get_or_404(int(get_jwt_identity()))
    data = request.get_json() or {}
    for key in ["high_contrast", "large_text", "minimalist_mode"]:
        if key in data:
            setattr(user, key, bool(data[key]))
    db.session.commit()
    return jsonify(user.to_dict()), 200