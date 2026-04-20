"""
User model
----------
Stores registered accounts. Passwords are bcrypt-hashed, never plain text.
Accessibility preference flags are stored here so they persist across sessions.
"""

from datetime import datetime
from app.core.database import db
import bcrypt


class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    email         = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username      = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime, nullable=True)

    # Accessibility settings
    high_contrast    = db.Column(db.Boolean, default=False)
    large_text       = db.Column(db.Boolean, default=False)
    minimalist_mode  = db.Column(db.Boolean, default=False)

    # A user owns their inventory items; deleting the user cleans them up
    inventory_items = db.relationship(
        "InventoryItem", backref="owner", lazy=True, cascade="all, delete-orphan"
    )
    usage_logs = db.relationship(
        "UsageLog", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, plain: str) -> None:
        """Hash and store a plain-text password using bcrypt."""
        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(plain.encode("utf-8"), salt).decode("utf-8")

    def check_password(self, plain: str) -> bool:
        """Return True if plain matches the stored hash."""
        return bcrypt.checkpw(
            plain.encode("utf-8"),
            self.password_hash.encode("utf-8")
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "created_at": self.created_at.isoformat(),
            "preferences": {
                "high_contrast": self.high_contrast,
                "large_text": self.large_text,
                "minimalist_mode": self.minimalist_mode,
            },
        }