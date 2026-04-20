"""
Recipe and RecipeIngredient models
------------------------------------
Recipes are stored with their required ingredients in a normalised table.
The recommender service joins these against the user's inventory using FEFO scoring.
"""

from app.core.database import db


class Recipe(db.Model):
    __tablename__ = "recipes"

    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(200), nullable=False)
    description     = db.Column(db.Text, nullable=True)
    instructions    = db.Column(db.Text, nullable=True)
    prep_time_mins  = db.Column(db.Integer, default=15)
    cook_time_mins  = db.Column(db.Integer, default=30)
    servings        = db.Column(db.Integer, default=2)
    cuisine         = db.Column(db.String(100), default="International")
    dietary_tags    = db.Column(db.String(255), default="")

    ingredients = db.relationship(
        "RecipeIngredient", backref="recipe", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "instructions": self.instructions,
            "prep_time_mins": self.prep_time_mins,
            "cook_time_mins": self.cook_time_mins,
            "servings": self.servings,
            "cuisine": self.cuisine,
            "dietary_tags": self.dietary_tags.split(",") if self.dietary_tags else [],
            "ingredients": [i.to_dict() for i in self.ingredients],
        }


class RecipeIngredient(db.Model):
    __tablename__ = "recipe_ingredients"

    id              = db.Column(db.Integer, primary_key=True)
    recipe_id       = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    ingredient_name = db.Column(db.String(200), nullable=False)
    quantity        = db.Column(db.Float, default=1.0)
    unit            = db.Column(db.String(50), default="item")
    is_optional     = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "ingredient_name": self.ingredient_name,
            "quantity": self.quantity,
            "unit": self.unit,
            "is_optional": self.is_optional,
        }