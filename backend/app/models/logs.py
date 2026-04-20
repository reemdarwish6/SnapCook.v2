"""
UsageLog model
--------------
Records every significant user action for analytics.
event_data stores a JSON string with event-specific context.
Tracked events: item_added, item_consumed, barcode_scanned,
image_uploaded, nlp_query, recipe_recommendations_viewed.
"""

from datetime import datetime
from app.core.database import db


class UsageLog(db.Model):
    __tablename__ = "usage_logs"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    event_type = db.Column(db.String(100), nullable=False)
    event_data = db.Column(db.Text, nullable=True)  # JSON string
    timestamp  = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "event_type": self.event_type,
            "event_data": self.event_data,
            "timestamp": self.timestamp.isoformat(),
        }