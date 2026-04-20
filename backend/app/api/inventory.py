"""
Inventory routes
----------------
GET    /api/inventory/          — list items, FEFO sorted
POST   /api/inventory/          — add item
PATCH  /api/inventory/<id>      — update item
POST   /api/inventory/<id>/consume — soft delete (mark used)
DELETE /api/inventory/<id>      — hard delete
GET    /api/inventory/expiring  — items expiring in N days
GET    /api/inventory/export    — CSV download
"""

from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.core.database import db
from app.models.inventory import InventoryItem
from app.models.logs import UsageLog
from datetime import datetime, date, timedelta
import csv
import io
import json

inventory_bp = Blueprint("inventory", __name__)


@inventory_bp.route("/", methods=["GET"])
@jwt_required()
def list_items():
    user_id = int(get_jwt_identity())
    include_consumed = request.args.get("include_consumed", "false").lower() == "true"
    q = InventoryItem.query.filter_by(user_id=user_id)
    if not include_consumed:
        q = q.filter_by(consumed=False)
    items = q.all()
    # FEFO sort: soonest expiry first, no-date items last
    items.sort(key=lambda x: (x.expiry_date is None, x.expiry_date))
    return jsonify({"items": [i.to_dict() for i in items], "count": len(items)}), 200


@inventory_bp.route("/", methods=["POST"])
@jwt_required()
def add_item():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "Item name is required."}), 400

    expiry = None
    if data.get("expiry_date"):
        try:
            expiry = date.fromisoformat(data["expiry_date"])
        except ValueError:
            return jsonify({"error": "Invalid expiry_date. Use YYYY-MM-DD."}), 400

    item = InventoryItem(
        user_id=user_id,
        name=data["name"].strip().title(),
        quantity=float(data.get("quantity", 1.0)),
        unit=data.get("unit", "item"),
        category=data.get("category", "Other"),
        expiry_date=expiry,
        source=data.get("source", "manual"),
        barcode=data.get("barcode"),
        detection_confidence=data.get("detection_confidence"),
    )
    db.session.add(item)
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="item_added",
        event_data=json.dumps({"name": item.name, "source": item.source}),
    ))
    db.session.commit()
    return jsonify(item.to_dict()), 201


@inventory_bp.route("/<int:item_id>", methods=["PATCH"])
@jwt_required()
def update_item(item_id):
    user_id = int(get_jwt_identity())
    item = InventoryItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    data = request.get_json() or {}
    for field in ["name", "quantity", "unit", "category"]:
        if field in data:
            setattr(item, field, data[field])
    if "expiry_date" in data:
        item.expiry_date = date.fromisoformat(data["expiry_date"]) if data["expiry_date"] else None
    db.session.commit()
    return jsonify(item.to_dict()), 200


@inventory_bp.route("/<int:item_id>/consume", methods=["POST"])
@jwt_required()
def consume_item(item_id):
    user_id = int(get_jwt_identity())
    item = InventoryItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    item.consumed = True
    item.consumed_at = datetime.utcnow()
    db.session.add(UsageLog(
        user_id=user_id,
        event_type="item_consumed",
        event_data=json.dumps({"name": item.name, "days_to_expiry": item.days_until_expiry}),
    ))
    db.session.commit()
    return jsonify({"message": f"{item.name} marked as consumed."}), 200


@inventory_bp.route("/<int:item_id>", methods=["DELETE"])
@jwt_required()
def delete_item(item_id):
    user_id = int(get_jwt_identity())
    item = InventoryItem.query.filter_by(id=item_id, user_id=user_id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    return jsonify({"message": "Item deleted."}), 200


@inventory_bp.route("/expiring", methods=["GET"])
@jwt_required()
def expiring_items():
    user_id = int(get_jwt_identity())
    days = int(request.args.get("days", 3))
    threshold = date.today() + timedelta(days=days)
    items = InventoryItem.query.filter(
        InventoryItem.user_id == user_id,
        InventoryItem.consumed == False,
        InventoryItem.expiry_date != None,
        InventoryItem.expiry_date <= threshold
    ).order_by(InventoryItem.expiry_date).all()
    return jsonify({"items": [i.to_dict() for i in items], "count": len(items)}), 200


@inventory_bp.route("/export", methods=["GET"])
@jwt_required()
def export_csv():
    user_id = int(get_jwt_identity())
    items = InventoryItem.query.filter_by(user_id=user_id).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "Quantity", "Unit", "Category",
                     "Expiry Date", "Days Until Expiry", "Status", "Source", "Added Date"])
    for i in items:
        writer.writerow([
            i.name, i.quantity, i.unit, i.category,
            i.expiry_date or "N/A", i.days_until_expiry or "N/A",
            i.urgency_label, i.source, i.added_date.strftime("%Y-%m-%d"),
        ])
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=snapcook_inventory.csv"},
    )