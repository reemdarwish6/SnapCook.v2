"""
Barcode Lookup Service
-----------------------
Two-layer lookup strategy:
  Layer 1 — local BarcodeCache database (fast, private, no network)
  Layer 2 — Open Food Facts API (used only when cache is absent or stale)

Cache entries expire after 30 days to allow product data to refresh.
The lookup_count column tracks which products are most frequently scanned.
"""

import requests
import json
from datetime import datetime, timedelta
from app.core.database import db
from app.models.barcode_cache import BarcodeCache
import os

CACHE_EXPIRY_DAYS = 30
BASE_URL = os.getenv(
    "OPENFOODFACTS_BASE_URL",
    "https://world.openfoodfacts.org/api/v0/product",
)


def lookup_barcode(barcode: str) -> tuple:
    """
    Look up a product by barcode. Checks local cache first.
    Only calls the Open Food Facts API if no fresh cached entry exists.

    Returns:
        tuple: (result_dict, http_status_int)
    """
    barcode = barcode.strip()

    # Layer 1: local cache
    cached = BarcodeCache.query.filter_by(barcode=barcode).first()
    if cached:
        age = datetime.utcnow() - cached.cached_at
        if age < timedelta(days=CACHE_EXPIRY_DAYS):
            cached.lookup_count += 1
            db.session.commit()
            result = cached.to_dict()
            result["source"] = "cache"
            return result, 200

    # Layer 2: Open Food Facts API
    try:
        url = f"{BASE_URL}/{barcode}.json"
        resp = requests.get(url, timeout=5, headers={"User-Agent": "SnapCook/1.0"})
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        return {"error": f"Barcode lookup failed: {str(e)}"}, 503

    if data.get("status") != 1:
        return {"error": "Product not found.", "barcode": barcode}, 404

    product = data.get("product", {})
    product_name = (
        product.get("product_name_en")
        or product.get("product_name")
        or "Unknown Product"
    )
    category  = _extract_category(product)
    brand     = product.get("brands", "")
    image_url = product.get("image_front_url", "")

    if cached:
        cached.product_name = product_name
        cached.category     = category
        cached.brand        = brand
        cached.image_url    = image_url
        cached.raw_json     = json.dumps(product)
        cached.cached_at    = datetime.utcnow()
        cached.lookup_count += 1
    else:
        cached = BarcodeCache(
            barcode=barcode,
            product_name=product_name,
            category=category,
            brand=brand,
            image_url=image_url,
            raw_json=json.dumps(product),
        )
        db.session.add(cached)

    db.session.commit()
    result = cached.to_dict()
    result["source"] = "openfoodfacts"
    return result, 200


def _extract_category(product: dict) -> str:
    """
    Pull a clean category label from the hierarchical OpenFoodFacts category string.
    Example input: 'en:dairy-products,en:fermented-foods'
    Example output: 'Fermented Foods'
    """
    cats = product.get("categories", "")
    if not cats:
        return "Other"
    parts = [c.strip() for c in cats.split(",")]
    last = parts[-1]
    if ":" in last:
        last = last.split(":")[-1]
    return last.replace("-", " ").title()