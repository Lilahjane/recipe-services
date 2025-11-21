"""
Phase 1 API Routes: Allergen Checker and Pantry Manager
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from src.parser.allergen_checker import AllergenChecker
from src.parser.pantry_manager import PantryManager

# Initialize managers (singleton pattern for session)
_allergen_checker = None
_pantry_manager = None

def get_allergen_checker():
    """Get or create allergen checker instance."""
    global _allergen_checker
    if _allergen_checker is None:
        _allergen_checker = AllergenChecker()
    return _allergen_checker

def get_pantry_manager():
    """Get or create pantry manager instance."""
    global _pantry_manager
    if _pantry_manager is None:
        _pantry_manager = PantryManager()
    return _pantry_manager

# Create blueprints
allergen_bp = Blueprint('allergen', __name__, url_prefix='/api/allergen')
pantry_bp = Blueprint('pantry', __name__, url_prefix='/api/pantry')


# ============================================================================
# ALLERGEN CHECKER ENDPOINTS
# ============================================================================

@allergen_bp.route('/check-recipe', methods=['POST'])
def check_recipe():
    """
    Check recipe for user allergens.
    
    Request:
    {
        "recipe_id": 1,
        "ingredients": ["wheat flour", "milk", "sugar"]
    }
    
    Response:
    {
        "recipe_id": 1,
        "has_allergens": true,
        "allergen_matches": [...],
        "suggestions": [...]
    }
    """
    try:
        data = request.get_json()
        recipe_id = data.get('recipe_id')
        ingredients = data.get('ingredients', [])
        
        if not recipe_id or not isinstance(ingredients, list):
            return jsonify({"error": "Invalid input: recipe_id and ingredients required"}), 400
        
        checker = get_allergen_checker()
        flag = checker.check_recipe(recipe_id, ingredients)
        
        return jsonify({
            "recipe_id": flag.recipe_id,
            "has_allergens": flag.has_allergens,
            "allergen_matches": flag.allergen_matches,
            "suggestions": flag.suggestions
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@allergen_bp.route('/check-multiple', methods=['POST'])
def check_multiple():
    """
    Check multiple recipes at once.
    
    Request:
    {
        "recipes": [
            {"recipe_id": 1, "ingredients": [...]},
            {"recipe_id": 2, "ingredients": [...]}
        ]
    }
    """
    try:
        data = request.get_json()
        recipes = data.get('recipes', [])
        
        if not recipes:
            return jsonify({"error": "recipes array required"}), 400
        
        checker = get_allergen_checker()
        results = []
        
        for recipe in recipes:
            recipe_id = recipe.get('recipe_id')
            ingredients = recipe.get('ingredients', [])
            
            if not recipe_id:
                continue
            
            flag = checker.check_recipe(recipe_id, ingredients)
            results.append({
                "recipe_id": flag.recipe_id,
                "has_allergens": flag.has_allergens,
                "allergen_matches": flag.allergen_matches,
                "suggestions": flag.suggestions
            })
        
        return jsonify({"results": results, "count": len(results)}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@allergen_bp.route('/set-preferences', methods=['POST'])
def set_preferences():
    """
    Set user's allergen preferences.
    
    Request:
    {
        "allergens": {"gluten": "severe", "dairy": "mild"},
        "blacklist": {"mushrooms": "dislikes"},
        "substitutions": {"butter": ["coconut oil", 1.0]}
    }
    """
    try:
        data = request.get_json()
        allergens = data.get('allergens', {})
        blacklist = data.get('blacklist', {})
        substitutions = {}
        
        # Convert substitutions to tuple format
        subs = data.get('substitutions', {})
        for ingredient, sub_data in subs.items():
            if isinstance(sub_data, list) and len(sub_data) == 2:
                substitutions[ingredient] = tuple(sub_data)
        
        # Create new checker with preferences
        global _allergen_checker
        _allergen_checker = AllergenChecker(
            user_allergens=allergens,
            ingredient_blacklist=blacklist,
            ingredient_substitutions=substitutions
        )
        
        return jsonify({
            "status": "preferences_updated",
            "allergens": allergens,
            "blacklist": blacklist,
            "substitutions": substitutions
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@allergen_bp.route('/is-safe', methods=['POST'])
def is_safe():
    """
    Check if recipe is completely safe for user.
    
    Request:
    {
        "recipe_id": 1,
        "ingredients": [...]
    }
    """
    try:
        data = request.get_json()
        recipe_id = data.get('recipe_id')
        ingredients = data.get('ingredients', [])
        
        checker = get_allergen_checker()
        safe = checker.is_safe_for_user(recipe_id, ingredients)
        
        return jsonify({
            "recipe_id": recipe_id,
            "is_safe": safe
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# PANTRY MANAGER ENDPOINTS
# ============================================================================

@pantry_bp.route('/add-item', methods=['POST'])
def add_item():
    """
    Add item to pantry.
    
    Request:
    {
        "user_id": 1,
        "ingredient_name": "flour",
        "amount": 500,
        "unit": "g",
        "storage_location": "pantry",
        "expiration_date": "2025-12-31",
        "notes": "all-purpose flour"
    }
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        ingredient_name = data.get('ingredient_name')
        amount = data.get('amount')
        unit = data.get('unit')
        storage_location = data.get('storage_location', 'pantry')
        expiration_date = data.get('expiration_date')
        notes = data.get('notes')
        
        if not all([user_id, ingredient_name, amount, unit]):
            return jsonify({"error": "user_id, ingredient_name, amount, unit required"}), 400
        
        manager = get_pantry_manager()
        item = manager.add_item(
            user_id=user_id,
            ingredient_name=ingredient_name,
            amount=float(amount),
            unit=unit,
            storage_location=storage_location,
            expiration_date=expiration_date,
            notes=notes
        )
        
        return jsonify({
            "status": "item_added",
            "item": item.to_dict()
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/get-pantry/<int:user_id>', methods=['GET'])
def get_pantry(user_id):
    """Get all pantry items for user."""
    try:
        manager = get_pantry_manager()
        items = manager.get_user_pantry(user_id)
        
        return jsonify({
            "user_id": user_id,
            "items": [item.to_dict() for item in items],
            "count": len(items)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/update-item/<int:item_id>', methods=['PATCH'])
def update_item(item_id):
    """Update pantry item."""
    try:
        data = request.get_json()
        amount = data.get('amount')
        expiration_date = data.get('expiration_date')
        notes = data.get('notes')
        
        manager = get_pantry_manager()
        item = manager.update_item(item_id, amount, expiration_date, notes)
        
        if not item:
            return jsonify({"error": f"Item {item_id} not found"}), 404
        
        return jsonify({
            "status": "item_updated",
            "item": item.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/remove-item/<int:item_id>', methods=['DELETE'])
def remove_item(item_id):
    """Remove item from pantry."""
    try:
        manager = get_pantry_manager()
        success = manager.remove_item(item_id)
        
        if not success:
            return jsonify({"error": f"Item {item_id} not found"}), 404
        
        return jsonify({
            "status": "item_removed",
            "item_id": item_id
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/has-ingredient/<int:user_id>/<ingredient_name>', methods=['GET'])
def has_ingredient(user_id, ingredient_name):
    """Check if user has ingredient in pantry."""
    try:
        manager = get_pantry_manager()
        has_it = manager.has_ingredient(user_id, ingredient_name)
        amount, unit = manager.get_ingredient_amount(user_id, ingredient_name)
        
        return jsonify({
            "user_id": user_id,
            "ingredient_name": ingredient_name,
            "has_ingredient": has_it,
            "amount": amount,
            "unit": unit
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/expiring-soon/<int:user_id>', methods=['GET'])
def expiring_soon(user_id):
    """Get items expiring within N days."""
    try:
        days = request.args.get('days', 7, type=int)
        manager = get_pantry_manager()
        items = manager.get_expiring_soon(user_id, days)
        
        return jsonify({
            "user_id": user_id,
            "days": days,
            "items": [item.to_dict() for item in items],
            "count": len(items)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/expired/<int:user_id>', methods=['GET'])
def get_expired(user_id):
    """Get expired items."""
    try:
        manager = get_pantry_manager()
        items = manager.get_expired_items(user_id)
        
        return jsonify({
            "user_id": user_id,
            "expired_items": [item.to_dict() for item in items],
            "count": len(items)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/by-location/<int:user_id>/<location>', methods=['GET'])
def by_location(user_id, location):
    """Get items in specific storage location."""
    try:
        manager = get_pantry_manager()
        items = manager.get_by_storage_location(user_id, location)
        
        return jsonify({
            "user_id": user_id,
            "location": location,
            "items": [item.to_dict() for item in items],
            "count": len(items)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@pantry_bp.route('/remove-expired/<int:user_id>', methods=['POST'])
def remove_expired(user_id):
    """Remove all expired items for user."""
    try:
        manager = get_pantry_manager()
        count = manager.remove_expired_items(user_id)
        
        return jsonify({
            "status": "expired_items_removed",
            "user_id": user_id,
            "count": count
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def register_phase1_routes(app):
    """Register Phase 1 routes with Flask app."""
    app.register_blueprint(allergen_bp)
    app.register_blueprint(pantry_bp)
