"""
BarcodeCache model
------------------
Stores Open Food Facts lookup results locally.
Layer 1 of the two-layer barcode lookup strategy: check here first,
only hit the external API if no fresh entry exists (< 30 days old).
"""

from datetime import datetime
from app.core.database import db


class BarcodeCache(db.Model):
    __tablename__ = "barcode_cache"

    id           = db.Column(db.Integer, primary_key=True)
    barcode      = db.Column(db.String(50), unique=True, nullable=False, index=True)
    product_name = db.Column(db.String(300), nullable=True)
    category     = db.Column(db.String(100), nullable=True)
    brand        = db.Column(db.String(200), nullable=True)
    image_url    = db.Column(db.String(500), nullable=True)
    raw_json     = db.Column(db.Text, nullable=True)
    cached_at    = db.Column(db.DateTime, default=datetime.utcnow)
    lookup_count = db.Column(db.Integer, default=1)

    def to_dict(self):
        return {
            "barcode": self.barcode,
            "product_name": self.product_name,
            "category": self.category,
            "brand": self.brand,
            "image_url": self.image_url,
            "cached_at": self.cached_at.isoformat(),
        }