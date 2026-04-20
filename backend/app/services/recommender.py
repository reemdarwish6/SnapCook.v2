"""
Recipe Recommendation Service
------------------------------
Implements the Waste-First / FEFO recipe recommendation algorithm.
Imports scoring constants from fefo.py to keep the algorithm in one place.

Algorithm summary:
  For each recipe, match required ingredients against the user's inventory.
  Ingredients expiring sooner contribute a higher weighted score than fresh ones.
  Recipes are ranked by total score descending.
  Only recipes with >= 30% ingredient match are returned.

See fefo.py for the scoring formula details.
"""

from app.models.inventory import InventoryItem
from app.models.recipe import Recipe
from app.services.fefo import score_recipe, MIN_MATCH_RATIO


def get_recommendations(user_id: int, limit: int = 10) -> list:
    """
    Return scored and ranked recipe recommendations for the given user.

    Fetches active inventory, scores every recipe in the database using
    the FEFO algorithm, filters by minimum match ratio, and returns the
    top `limit` results sorted by waste-first score descending.
    """
    inventory = InventoryItem.query.filter_by(
        user_id=user_id, consumed=False
    ).all()

    if not inventory:
        return []

    all_recipes = Recipe.query.all()
    scored = []

    for recipe in all_recipes:
        result = score_recipe(recipe, inventory)
        if result and result["match_ratio"] >= MIN_MATCH_RATIO:
            scored.append(result)

    scored.sort(key=lambda x: x["total_score"], reverse=True)
    return scored[:limit]