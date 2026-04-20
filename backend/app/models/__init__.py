# Expose all models so Flask-Migrate detects them at migration time
from .user import User
from .inventory import InventoryItem
from .recipe import Recipe, RecipeIngredient
from .barcode_cache import BarcodeCache
from .logs import UsageLog