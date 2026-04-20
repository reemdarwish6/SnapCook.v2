"""
init_db.py
----------
Creates all database tables and runs the recipe seeder.
Called once during initial setup, not at runtime.
"""

from main import create_app
from app.core.database import db


def init():
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created.")


if __name__ == "__main__":
    init()