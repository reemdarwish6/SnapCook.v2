"""
InventoryItem model
-------------------
One row per food item in a user's pantry.
The expiry_date drives the FEFO scoring algorithm in the recipe recommender.
Items are soft-deleted (consumed=True) to preserve analytics history.
"""

from datetime import datetime, date
from app.core.database import db


class InventoryItem(db.Model):
    __tablename__ = "inventory_items"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name        = db.Column(db.String(200), nullable=False)
    quantity    = db.Column(db.Float, default=1.0)
    unit        = db.Column(db.String(50), default="item")
    category    = db.Column(db.String(100), default="Other")
    expiry_date = db.Column(db.Date, nullable=True)
    added_date  = db.Column(db.DateTime, default=datetime.utcnow)

    # Records how the item entered the inventory — important for analytics
    source                = db.Column(db.String(50), default="manual")
    barcode               = db.Column(db.String(50), nullable=True)
    detection_confidence  = db.Column(db.Float, nullable=True)

    # Soft delete — marking consumed preserves history for waste analytics
    consumed    = db.Column(db.Boolean, default=False)
    consumed_at = db.Column(db.DateTime, nullable=True)

    @property
    def days_until_expiry(self):
        if self.expiry_date is None:
            return None
        return (self.expiry_date - date.today()).days

    @property
    def urgency_label(self):
        days = self.days_until_expiry
        if days is None: return "unknown"
        if days < 0:     return "expired"
        if days <= 1:    return "urgent"
        if days <= 3:    return "warning"
        return "ok"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "quantity": self.quantity,
            "unit": self.unit,
            "category": self.category,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
            "added_date": self.added_date.isoformat(),
            "days_until_expiry": self.days_until_expiry,
            "urgency_label": self.urgency_label,
            "source": self.source,
            "barcode": self.barcode,
            "detection_confidence": self.detection_confidence,
            "consumed": self.consumed,
        }