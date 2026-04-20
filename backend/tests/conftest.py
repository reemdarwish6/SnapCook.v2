"""
Pytest configuration.
Creates an isolated in-memory Flask app for every test session.
Tests never interact with the real snapcook.db file.
"""

import pytest
from main import create_app
from app.core.database import db as _db


@pytest.fixture(scope="session")
def app():
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-jwt-secret",
        "UPLOAD_FOLDER": "test_uploads",
    }
    application = create_app(test_config)
    with application.app_context():
        _db.create_all()
        yield application
        _db.drop_all()


@pytest.fixture(scope="session")
def client(app):
    return app.test_client()