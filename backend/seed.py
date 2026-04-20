"""
Recipe Database Seeder
-----------------------
40 recipes spanning diverse cuisines and dietary preferences.

"""

from main import create_app
from app.core.database import db
from app.models.recipe import Recipe, RecipeIngredient

RECIPES = [
    {
        "name": "Chicken Stir Fry",
        "description": "Quick stir fry that uses up vegetables before they wilt.",
        "instructions": "1. Slice chicken. 2. Fry in hot wok until golden. 3. Add vegetables and soy sauce. 4. Serve with rice.",
        "prep": 10, "cook": 15, "servings": 2, "cuisine": "Asian", "tags": [],
        "ingredients": [
            {"name": "chicken", "quantity": 300, "unit": "g"},
            {"name": "broccoli", "quantity": 1, "unit": "head"},
            {"name": "carrot", "quantity": 2, "unit": "item"},
            {"name": "soy sauce", "quantity": 3, "unit": "tbsp"},
            {"name": "garlic", "quantity": 2, "unit": "clove"},
        ],
    },
    {
        "name": "Tomato Pasta",
        "description": "Classic pasta with fresh tomato sauce.",
        "instructions": "1. Cook pasta. 2. Fry garlic in olive oil. 3. Add tomatoes and simmer 15 mins. 4. Combine and serve.",
        "prep": 5, "cook": 20, "servings": 2, "cuisine": "Italian", "tags": ["vegetarian"],
        "ingredients": [
            {"name": "pasta", "quantity": 200, "unit": "g"},
            {"name": "tomato", "quantity": 4, "unit": "item"},
            {"name": "garlic", "quantity": 3, "unit": "clove"},
            {"name": "olive oil", "quantity": 2, "unit": "tbsp"},
            {"name": "basil", "quantity": 1, "unit": "handful", "optional": True},
        ],
    },
    {
        "name": "Vegetable Omelette",
        "description": "Protein-rich omelette perfect for leftover vegetables.",
        "instructions": "1. Whisk eggs. 2. Fry vegetables. 3. Pour eggs over. 4. Fold and serve.",
        "prep": 5, "cook": 10, "servings": 1, "cuisine": "International", "tags": ["vegetarian", "gluten-free"],
        "ingredients": [
            {"name": "egg", "quantity": 3, "unit": "item"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "pepper", "quantity": 1, "unit": "item"},
            {"name": "cheese", "quantity": 30, "unit": "g", "optional": True},
        ],
    },
    {
        "name": "Lentil Soup",
        "description": "Hearty Middle Eastern lentil soup.",
        "instructions": "1. Saute onion and garlic. 2. Add lentils and stock. 3. Simmer 30 mins. 4. Blend partially. 5. Season.",
        "prep": 10, "cook": 35, "servings": 4, "cuisine": "Middle Eastern", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "lentil", "quantity": 250, "unit": "g"},
            {"name": "onion", "quantity": 2, "unit": "item"},
            {"name": "garlic", "quantity": 3, "unit": "clove"},
            {"name": "cumin", "quantity": 1, "unit": "tsp"},
            {"name": "tomato", "quantity": 2, "unit": "item"},
        ],
    },
    {
        "name": "Banana Pancakes",
        "description": "Two-ingredient pancakes ideal for overripe bananas.",
        "instructions": "1. Mash bananas. 2. Mix with eggs. 3. Fry small portions. 4. Serve with honey.",
        "prep": 5, "cook": 10, "servings": 2, "cuisine": "International", "tags": ["vegetarian", "gluten-free"],
        "ingredients": [
            {"name": "banana", "quantity": 2, "unit": "item"},
            {"name": "egg", "quantity": 2, "unit": "item"},
            {"name": "honey", "quantity": 1, "unit": "tbsp", "optional": True},
        ],
    },
    {
        "name": "Avocado Toast",
        "description": "Simple and nutritious — great for near-expiry avocados.",
        "instructions": "1. Toast bread. 2. Mash avocado with lemon and salt. 3. Spread and serve.",
        "prep": 5, "cook": 3, "servings": 1, "cuisine": "International", "tags": ["vegan"],
        "ingredients": [
            {"name": "avocado", "quantity": 1, "unit": "item"},
            {"name": "bread", "quantity": 2, "unit": "slice"},
            {"name": "lemon", "quantity": 0.5, "unit": "item", "optional": True},
        ],
    },
    {
        "name": "Dal Tadka",
        "description": "Indian spiced yellow lentils — a South Asian staple.",
        "instructions": "1. Cook lentils until soft. 2. Fry mustard seeds, cumin, garlic, chilli for tadka. 3. Pour over lentils. 4. Serve.",
        "prep": 10, "cook": 30, "servings": 3, "cuisine": "Indian", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "lentil", "quantity": 200, "unit": "g"},
            {"name": "tomato", "quantity": 2, "unit": "item"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "garlic", "quantity": 3, "unit": "clove"},
            {"name": "turmeric", "quantity": 0.5, "unit": "tsp"},
            {"name": "cumin", "quantity": 1, "unit": "tsp"},
        ],
    },
    {
        "name": "Fried Rice",
        "description": "Classic fried rice — ideal for leftover rice and vegetables.",
        "instructions": "1. Fry garlic. 2. Add vegetables. 3. Add rice. 4. Add soy sauce and egg. 5. Stir fry.",
        "prep": 5, "cook": 12, "servings": 2, "cuisine": "Asian", "tags": [],
        "ingredients": [
            {"name": "rice", "quantity": 200, "unit": "g"},
            {"name": "egg", "quantity": 2, "unit": "item"},
            {"name": "carrot", "quantity": 1, "unit": "item"},
            {"name": "soy sauce", "quantity": 2, "unit": "tbsp"},
            {"name": "onion", "quantity": 1, "unit": "item"},
        ],
    },
    {
        "name": "Chicken Soup",
        "description": "Simple and warming chicken soup.",
        "instructions": "1. Simmer chicken with vegetables and stock for 40 mins. 2. Shred chicken. 3. Season and serve.",
        "prep": 10, "cook": 40, "servings": 4, "cuisine": "International", "tags": ["gluten-free"],
        "ingredients": [
            {"name": "chicken", "quantity": 400, "unit": "g"},
            {"name": "carrot", "quantity": 2, "unit": "item"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "garlic", "quantity": 2, "unit": "clove"},
            {"name": "potato", "quantity": 2, "unit": "item"},
        ],
    },
    {
        "name": "Scrambled Eggs on Toast",
        "description": "Quick and protein-rich breakfast or light meal.",
        "instructions": "1. Whisk eggs with milk. 2. Cook slowly over low heat stirring constantly. 3. Serve on toast.",
        "prep": 3, "cook": 7, "servings": 1, "cuisine": "British", "tags": ["vegetarian"],
        "ingredients": [
            {"name": "egg", "quantity": 3, "unit": "item"},
            {"name": "bread", "quantity": 2, "unit": "slice"},
            {"name": "butter", "quantity": 1, "unit": "tbsp"},
            {"name": "milk", "quantity": 2, "unit": "tbsp"},
        ],
    },
    {
        "name": "Vegetable Curry",
        "description": "Rich and fragrant vegetable curry.",
        "instructions": "1. Fry onion and spices. 2. Add vegetables and tinned tomatoes. 3. Simmer 20 mins. 4. Serve with rice.",
        "prep": 10, "cook": 25, "servings": 3, "cuisine": "Indian", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "potato", "quantity": 3, "unit": "item"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "tomato", "quantity": 3, "unit": "item"},
            {"name": "garlic", "quantity": 3, "unit": "clove"},
            {"name": "cumin", "quantity": 1, "unit": "tsp"},
            {"name": "turmeric", "quantity": 0.5, "unit": "tsp"},
            {"name": "carrot", "quantity": 2, "unit": "item"},
        ],
    },
    {
        "name": "Beef Bolognese",
        "description": "Italian classic with rich meat sauce.",
        "instructions": "1. Brown beef. 2. Add onion and garlic. 3. Add tomatoes and simmer 30 mins. 4. Serve with pasta.",
        "prep": 10, "cook": 35, "servings": 4, "cuisine": "Italian", "tags": [],
        "ingredients": [
            {"name": "beef", "quantity": 400, "unit": "g"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "garlic", "quantity": 3, "unit": "clove"},
            {"name": "tomato", "quantity": 4, "unit": "item"},
            {"name": "pasta", "quantity": 300, "unit": "g"},
        ],
    },
    {
        "name": "Mushroom Risotto",
        "description": "Creamy Italian rice dish with mushrooms.",
        "instructions": "1. Fry onion and garlic. 2. Add rice and toast 2 mins. 3. Add stock ladle by ladle stirring continuously. 4. Stir in mushrooms and cheese.",
        "prep": 10, "cook": 30, "servings": 2, "cuisine": "Italian", "tags": ["vegetarian"],
        "ingredients": [
            {"name": "mushroom", "quantity": 300, "unit": "g"},
            {"name": "rice", "quantity": 200, "unit": "g"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "garlic", "quantity": 2, "unit": "clove"},
            {"name": "cheese", "quantity": 50, "unit": "g"},
            {"name": "butter", "quantity": 2, "unit": "tbsp"},
        ],
    },
    {
        "name": "Tomato Soup",
        "description": "Simple blended tomato soup.",
        "instructions": "1. Roast tomatoes and garlic at 200C for 25 mins. 2. Blend with stock. 3. Season and serve.",
        "prep": 5, "cook": 30, "servings": 3, "cuisine": "British", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "tomato", "quantity": 6, "unit": "item"},
            {"name": "garlic", "quantity": 4, "unit": "clove"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "olive oil", "quantity": 2, "unit": "tbsp"},
        ],
    },
    {
        "name": "Cheese Omelette",
        "description": "Quick and filling omelette with melted cheese.",
        "instructions": "1. Whisk eggs. 2. Pour into hot buttered pan. 3. Add cheese when nearly set. 4. Fold and serve.",
        "prep": 3, "cook": 5, "servings": 1, "cuisine": "French", "tags": ["vegetarian", "gluten-free"],
        "ingredients": [
            {"name": "egg", "quantity": 3, "unit": "item"},
            {"name": "cheese", "quantity": 40, "unit": "g"},
            {"name": "butter", "quantity": 1, "unit": "tbsp"},
        ],
    },
    {
        "name": "Salmon with Vegetables",
        "description": "Simple baked salmon with roasted vegetables.",
        "instructions": "1. Season salmon. 2. Roast vegetables at 200C for 20 mins. 3. Add salmon and bake 12 mins more.",
        "prep": 10, "cook": 32, "servings": 2, "cuisine": "International", "tags": ["gluten-free"],
        "ingredients": [
            {"name": "fish", "quantity": 2, "unit": "fillet"},
            {"name": "broccoli", "quantity": 1, "unit": "head"},
            {"name": "carrot", "quantity": 2, "unit": "item"},
            {"name": "lemon", "quantity": 1, "unit": "item"},
            {"name": "olive oil", "quantity": 2, "unit": "tbsp"},
        ],
    },
    {
        "name": "Potato Wedges",
        "description": "Crispy baked potato wedges.",
        "instructions": "1. Cut potatoes into wedges. 2. Toss in oil and seasoning. 3. Bake at 200C for 35 mins turning halfway.",
        "prep": 5, "cook": 35, "servings": 2, "cuisine": "British", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "potato", "quantity": 4, "unit": "item"},
            {"name": "olive oil", "quantity": 3, "unit": "tbsp"},
            {"name": "garlic", "quantity": 2, "unit": "clove", "optional": True},
        ],
    },
    {
        "name": "Carrot and Ginger Soup",
        "description": "Warming and vibrant soup great for using up carrots.",
        "instructions": "1. Fry onion and ginger. 2. Add carrots and stock. 3. Simmer 20 mins. 4. Blend until smooth.",
        "prep": 10, "cook": 25, "servings": 3, "cuisine": "International", "tags": ["vegan", "gluten-free"],
        "ingredients": [
            {"name": "carrot", "quantity": 5, "unit": "item"},
            {"name": "onion", "quantity": 1, "unit": "item"},
            {"name": "garlic", "quantity": 2, "unit": "clove"},
            {"name": "ginger", "quantity": 1, "unit": "tsp"},
        ],
    },
    {
        "name": "French Toast",
        "description": "Classic breakfast using up bread that is going stale.",
        "instructions": "1. Whisk eggs with milk. 2. Dip bread slices. 3. Fry in butter until golden both sides. 4. Serve with honey.",
        "prep": 5, "cook": 8, "servings": 2, "cuisine": "French", "tags": ["vegetarian"],
        "ingredients": [
            {"name": "bread", "quantity": 4, "unit": "slice"},
            {"name": "egg", "quantity": 2, "unit": "item"},
            {"name": "milk", "quantity": 4, "unit": "tbsp"},
            {"name": "butter", "quantity": 1, "unit": "tbsp"},
            {"name": "honey", "quantity": 1, "unit": "tbsp", "optional": True},
        ],
    },
    {
        "name": "Greek Salad",
        "description": "