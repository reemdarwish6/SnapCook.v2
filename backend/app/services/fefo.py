"""
FEFO Scoring Algorithm
-----------------------
First Expired, First Out scoring for recipe recommendations.
This module is the single source of truth for the waste-first scoring formula.
Imported by recommender.py and tested directly by test_fefo.py.

Scoring formula per matched ingredient:
    urgency_bonus = max(0, (WARNING_DAYS - days_until_expiry) / WARNING_DAYS)
    score = 1.0 + urgency_bonus * URGENCY_WEIGHT

An ingredient expiring in 0 days scores 2.5.
An ingredient expiring in 5+ days scores 1.0.
"""

# Configuration constants — named so they can be explained in a viva
WARNING_DAYS    = 5    # Days before expiry at which urgency bonus begins
URGENCY_WEIGHT  = 1.5  # Maximum additional score for a same-day expiry match
MIN_MATCH_RATIO = 0.3  # Recipes below 30% ingredient match are excluded


def _normalise(name: str) -> str:
    """Lowercase and strip whitespace for consistent matching."""
    return name.lower().strip()


def _ingredient_match(inv_name: str, recipe_name: str) -> bool:
    """
    Bidirectional substring match.
    'chicken breast' matches recipe ingredient 'chicken', and vice versa.
    This is intentionally permissive to maximise recall.
    """
    inv = _normalise(inv_name)
    req = _normalise(recipe_name)
    return req in inv or inv in req


def score_recipe(recipe, inventory: list) -> dict:
    """
    Score a single recipe against a list of InventoryItem objects.

    Args:
        recipe:     A Recipe model instance with an .ingredients relationship.
        inventory:  List of InventoryItem instances (consumed=False).

    Returns:
        A scoring dict, or None if the recipe has no required ingredients.
    """
    required = [i for i in recipe.ingredients if not i.is_optional]
    if not required:
        return None

    matched = []
    missing = []
    total_score = 0.0
    waste_impact = 0

    for req in required:
        # Find all inventory items that match this ingredient
        candidates = [
            inv for inv in inventory
            if _ingredient_match(inv.name, req.ingredient_name)
        ]

        if not candidates:
            missing.append(req.ingredient_name)
            continue

        # Among matches, pick the one expiring soonest (FEFO principle)
        candidates.sort(key=lambda x: (x.expiry_date is None, x.expiry_date))
        best = candidates[0]

        # Compute urgency bonus
        days = best.days_until_expiry
        if days is not None and days <= WARNING_DAYS:
            urgency_bonus = max(0.0, (WARNING_DAYS - days) / WARNING_DAYS)
            contribution = 1.0 + (urgency_bonus * URGENCY_WEIGHT)
            waste_impact += 1
        else:
            contribution = 1.0

        total_score += contribution
        matched.append({
            "inventory_name": best.name,
            "recipe_requires": req.ingredient_name,
            "days_until_expiry": days,
            "urgency": best.urgency_label,
            "score_contribution": round(contribution, 3),
        })

    match_ratio = len(matched) / len(required) if required else 0.0

    return {
        "recipe": recipe.to_dict(),
        "total_score": round(total_score, 3),
        "match_ratio": round(match_ratio, 3),
        "matched_count": len(matched),
        "missing_count": len(missing),
        "waste_impact": waste_impact,
        "matched_ingredients": matched,
        "missing_ingredients": missing,
    }