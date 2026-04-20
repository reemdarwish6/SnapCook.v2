"""
Unit tests for the FEFO recipe scoring algorithm.
Uses mock objects so no database or HTTP context is required.
"""

import pytest
from datetime import date, timedelta
from unittest.mock import MagicMock


def _make_item(name, days):
    """Create a mock InventoryItem with the given name and days until expiry."""
    item = MagicMock()
    item.name = name
    item.consumed = False
    if days is not None:
        item.expiry_date = date.today() + timedelta(days=days)
        item.days_until_expiry = days
        if days < 0:    item.urgency_label = "expired"
        elif days <= 1: item.urgency_label = "urgent"
        elif days <= 3: item.urgency_label = "warning"
        else:           item.urgency_label = "ok"
    else:
        item.expiry_date = None
        item.days_until_expiry = None
        item.urgency_label = "unknown"
    return item


def _make_recipe(name, ingredient_names):
    """Create a mock Recipe with required RecipeIngredient objects."""
    recipe = MagicMock()
    recipe.name = name
    recipe.to_dict.return_value = {"name": name}
    ings = []
    for n in ingredient_names:
        ing = MagicMock()
        ing.ingredient_name = n
        ing.is_optional = False
        ings.append(ing)
    recipe.ingredients = ings
    return recipe


class TestFEFOScoring:

    def test_near_expiry_scores_higher_than_fresh(self):
        """Core FEFO principle: urgent ingredients must outweigh fresh ones."""
        from app.services.fefo import score_recipe
        recipe = _make_recipe("Test", ["tomato"])
        urgent = _make_item("tomato", 1)
        fresh  = _make_item("tomato", 10)
        assert score_recipe(recipe, [urgent])["total_score"] > \
               score_recipe(recipe, [fresh])["total_score"]

    def test_missing_ingredient_reduces_match_ratio(self):
        from app.services.fefo import score_recipe
        recipe = _make_recipe("Test", ["chicken", "broccoli"])
        result = score_recipe(recipe, [_make_item("chicken", 5)])
        assert result["match_ratio"] == 0.5
        assert "broccoli" in result["missing_ingredients"]

    def test_expired_item_still_matches(self):
        from app.services.fefo import score_recipe
        recipe = _make_recipe("Test", ["milk"])
        result = score_recipe(recipe, [_make_item("milk", -1)])
        assert result["matched_count"] == 1

    def test_empty_inventory_returns_zero_match(self):
        from app.services.fefo import score_recipe
        recipe = _make_recipe("Test", ["egg", "milk"])
        result = score_recipe(recipe, [])
        assert result["matched_count"] == 0
        assert result["match_ratio"] == 0.0

    def test_waste_impact_counts_urgent_matches_only(self):
        from app.services.fefo import score_recipe
        recipe = _make_recipe("Pancakes", ["banana", "egg"])
        urgent_banana = _make_item("banana", 1)
        fresh_egg     = _make_item("egg", 14)
        result = score_recipe(recipe, [urgent_banana, fresh_egg])
        assert result["waste_impact"] == 1


class TestNLPIntentClassification:

    def test_expiry_intent(self):
        from app.services.assistant_engine import classify_intent
        assert classify_intent("what is expiring soon?") == "EXPIRY_QUERY"

    def test_cook_intent(self):
        from app.services.assistant_engine import classify_intent
        assert classify_intent("what can I cook with chicken?") == "COOK_QUERY"

    def test_count_intent(self):
        from app.services.assistant_engine import classify_intent
        assert classify_intent("how many items do I have?") == "COUNT_QUERY"

    def test_storage_intent(self):
        from app.services.assistant_engine import classify_intent
        assert classify_intent("how do I store avocado?") == "STORAGE_QUERY"

    def test_unknown_falls_back(self):
        from app.services.assistant_engine import classify_intent
        assert classify_intent("purple elephant swimming pool") == "UNKNOWN"