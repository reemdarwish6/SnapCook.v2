"""
main.py
-------
SnapCook Flask application factory and development server entry point.
"""

from flask import Flask
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.core.database import db
from app.core.config import Config
import os


def create_app(config_override=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if config_override:
        app.config.update(config_override)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialise extensions
    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    # Import models so Flask-Migrate can detect them
    from app.models import User, InventoryItem, Recipe, RecipeIngredient, BarcodeCache, UsageLog  # noqa

    # Register blueprints
    from app.api.auth      import auth_bp
    from app.api.inventory import inventory_bp
    from app.api.recipes   import recipes_bp
    from app.api.analytics import analytics_bp
    from app.api.assistant import assistant_bp
    from app.api.barcode   import barcode_bp
    from app.api.vision    import vision_bp

    app.register_blueprint(auth_bp,       url_prefix="/api/auth")
    app.register_blueprint(inventory_bp,  url_prefix="/api/inventory")
    app.register_blueprint(recipes_bp,    url_prefix="/api/recipes")
    app.register_blueprint(analytics_bp,  url_prefix="/api/analytics")
    app.register_blueprint(assistant_bp,  url_prefix="/api/nlp")
    app.register_blueprint(barcode_bp,    url_prefix="/api/barcode")
    app.register_blueprint(vision_bp,     url_prefix="/api/vision")

    @app.route("/api/health")
    def health():
        return {"status": "ok", "app": "SnapCook API"}, 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)