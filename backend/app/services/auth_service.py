"""
Authentication Service
-----------------------
Business logic for registration and login.
Separated from the route handler so it can be unit-tested independently.
"""

from datetime import datetime
from flask_jwt_extended import create_access_token
from app.core.database import db
from app.models.user import User


def register_user(email: str, username: str, password: str) -> tuple:
    """
    Register a new user account.
    Returns (response_dict, http_status_int).
    """
    if User.query.filter_by(email=email.lower()).first():
        return {"error": "An account with this email already exists."}, 409
    if User.query.filter_by(username=username).first():
        return {"error": "This username is already taken."}, 409

    user = User(email=email.lower(), username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return {"token": token, "user": user.to_dict()}, 201


def login_user(email: str, password: str) -> tuple:
    """
    Authenticate a user by email and password.
    Returns (response_dict, http_status_int).
    """
    user = User.query.filter_by(email=email.lower()).first()
    if not user or not user.check_password(password):
        return {"error": "Invalid email or password."}, 401

    user.last_login = datetime.utcnow()
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return {"token": token, "user": user.to_dict()}, 200