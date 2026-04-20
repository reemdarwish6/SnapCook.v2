"""
SnapCook NLP Query Handler
---------------------------
Custom intent classification and entity extraction using spaCy.
All processing runs locally — no external API calls are made.
This is intentional as user queries never leave the device.

Supported intents:
  EXPIRY_QUERY   — what is expiring soon?
  COOK_QUERY     — what can I cook with chicken?
  COUNT_QUERY    — how many items do I have?
  STORAGE_QUERY  — how do I store avocado?
  WASTE_QUERY    — what have I wasted?
  UNKNOWN        — fallback for unrecognised queries
"""

import spacy
from datetime import date, timedelta
from app.models.inventory import InventoryItem

# Load spaCy model once at module level (singleton pattern).
# Run: python -m spacy download en_core_web_sm
nlp = spacy.load("en_core_web_sm")

# Intent keyword patterns.
# Rule-based matching is used instead of a neural classifier because it is
# transparent, auditable, fast, and sufficiently accurate for five intents.
INTENT_PATTERNS = {
    "EXPIRY_QUERY": [
        "expir", "expire", "expiring", "about to go", "going off",
        "use up", "use soon", "going bad", "fresh", "run out",
    ],
    "COOK_QUERY": [
        "cook", "make", "recipe", "what can i", "what should i",
        "meal", "dish", "prepare", "ideas for", "using",
    ],
    "COUNT_QUERY": [
        "how many", "how much", "count", "total", "number of",
        "what do i have",
    ],
    "STORAGE_QUERY": [
        "store", "storage", "keep", "preserve", "freeze", "refrigerate",
        "how long", "shelf life", "last",
    ],
    "WASTE_QUERY": [
        "wasted", "waste", "expired", "thrown away", "threw away",
        "gone off",
    ],
}

# Built-in food storage knowledge base.
# Grounded in UK Food Standards Agency guidance.
STORAGE_ADVICE = {
    "avocado": "Store unripe avocados at room temperature. Once ripe, refrigerate for up to 3 days. Keep cut avocados with the stone in and wrap tightly.",
    "banana": "Keep at room temperature away from other fruit. Once ripe, move to the fridge — the skin darkens but the fruit stays good for 5 more days.",
    "milk": "Refrigerate at or below 4°C. Consume within 3 to 5 days of opening. Store at the back of the fridge, not in the door.",
    "chicken": "Refrigerate raw chicken and use within 2 days, or freeze for up to 3 months. Store on the bottom shelf below other foods.",
    "bread": "Keep in its bag in a cool, dry place. For longer life, slice and freeze — toast straight from frozen.",
    "egg": "Store in the fridge in the original box. Use within 3 weeks of purchase.",
    "cheese": "Wrap in wax paper rather than cling film. Hard cheeses last 3 to 4 weeks refrigerated; soft cheeses 1 to 2 weeks.",
    "lettuce": "Store unwashed in a damp paper towel inside a sealed bag in the crisper drawer. Use within 7 to 10 days.",
    "tomato": "Store at room temperature for best flavour — the fridge ruins the texture. Use within 5 to 7 days.",
    "default": "Store perishables below 5°C and use within the manufacturer's recommended time. When in doubt, check the use-by date.",
}


def classify_intent(text: str) -> str:
    """
    Classify a query into one of the supported intents.
    Returns the first matching intent, or UNKNOWN if none match.
    """
    lower = text.lower()
    for intent, keywords in INTENT_PATTERNS.items():
        if any(kw in lower for kw in keywords):
            return intent
    return "UNKNOWN"


def extract_food_entities(doc) -> list:
    """
    Extract likely food item names from a parsed spaCy document.
    Returns a list of lowercase noun strings, excluding common stopwords.
    """
    stopwords = {
        "i", "me", "my", "what", "can", "make", "with", "have",
        "do", "to", "the", "a", "an", "some", "any",
    }
    entities = []
    for token in doc:
        if token.pos_ in ("NOUN", "PROPN") and token.text.lower() not in stopwords:
            entities.append(token.text.lower())
    return list(set(entities))


def handle_nlp_query(user_id: int, query_text: str) -> tuple:
    """
    Main entry point. Parses a natural language query, classifies the intent,
    queries the database, and returns a structured response.

    Returns:
        tuple: (response_dict, http_status_int)
    """
    if not query_text or len(query_text.strip()) < 3:
        return {"error": "Query is too short."}, 400

    doc = nlp(query_text)
    intent = classify_intent(query_text)
    entities = extract_food_entities(doc)

    response = {
        "query": query_text,
        "intent": intent,
        "entities_detected": entities,
        "response": None,
        "data": None,
    }

    if intent == "EXPIRY_QUERY":
        threshold = date.today() + timedelta(days=5)
        items = InventoryItem.query.filter(
            InventoryItem.user_id == user_id,
            InventoryItem.consumed == False,
            InventoryItem.expiry_date != None,
            InventoryItem.expiry_date <= threshold,
        ).order_by(InventoryItem.expiry_date).all()

        if items:
            names = [f"{i.name} ({i.days_until_expiry}d)" for i in items]
            response["response"] = (
                f"You have {len(items)} item(s) expiring soon: {', '.join(names[:5])}."
            )
            response["data"] = [i.to_dict() for i in items]
        else:
            response["response"] = (
                "Nothing in your inventory is expiring in the next 5 days."
            )

    elif intent == "COOK_QUERY":
        all_items = InventoryItem.query.filter_by(
            user_id=user_id, consumed=False
        ).all()
        if entities:
            matches = [
                i.name for i in all_items
                if any(e in i.name.lower() for e in entities)
            ]
            if matches:
                response["response"] = (
                    f"You have {', '.join(matches)} in your pantry. "
                    f"Check the Recipes page for waste-first suggestions!"
                )
            else:
                response["response"] = (
                    f"I couldn't find {', '.join(entities)} in your pantry. "
                    f"Add them first, then visit Recipes."
                )
        else:
            response["response"] = (
                "Visit the Recipes page for personalised recommendations "
                "based on what is expiring soonest."
            )

    elif intent == "COUNT_QUERY":
        count = InventoryItem.query.filter_by(
            user_id=user_id, consumed=False
        ).count()
        response["response"] = f"You have {count} active item(s) in your pantry."
        response["data"] = {"count": count}

    elif intent == "STORAGE_QUERY":
        advice = STORAGE_ADVICE["default"]
        for entity in entities:
            if entity in STORAGE_ADVICE:
                advice = STORAGE_ADVICE[entity]
                break
        response["response"] = advice

    elif intent == "WASTE_QUERY":
        expired = InventoryItem.query.filter(
            InventoryItem.user_id == user_id,
            InventoryItem.expiry_date != None,
            InventoryItem.expiry_date < date.today(),
        ).all()
        response["response"] = (
            f"You have {len(expired)} expired item(s). "
            f"Removing them keeps your recommendations accurate."
        )
        response["data"] = [i.to_dict() for i in expired]

    else:
        response["response"] = (
            "I can help with: what is expiring, recipe ideas, how many items "
            "you have, storage tips, or waste tracking. Try one of those!"
        )

    return response, 200