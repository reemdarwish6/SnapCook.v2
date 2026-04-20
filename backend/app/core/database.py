"""
database.py
-----------
Flask-SQLAlchemy database instance.
Imported by models and the app factory. Never imported by route handlers directly.
"""

from flask_sqlalchemy import SQLAlchemy

# Single shared db instance — bound to the app inside create_app()
db = SQLAlchemy()