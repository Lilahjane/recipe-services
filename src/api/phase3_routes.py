"""
Phase 3 API Routes: Price Comparator, Recipe Meal Planner, Ingredient Database Manager
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from src.parser.price_comparator import PriceComparator
from src.pipeline.recipe_meal_planner import RecipeMealPlanner
from src.parser.ingredient_database_manager import IngredientDatabaseManager

# Initialize managers
_price_comparator = None
_meal_planner = None
_ingredient_db = None

def get_price_comparator():
    """Get or create price comparator."""
    global _price_comparator
    if _price_comparator is None:
        _price_comparator = PriceComparator()
    return _price_comparator

def get_meal_planner():
    """Get or create meal planner."""
    global _meal_planner
    if _meal_planner is None:
        _meal_planner = RecipeMealPlanner()
    return _meal_planner

def get_ingredient_db():
    """Get or create ingredient database."""
    global _ingredient_db
    if _ingredient_db is None:
        _ingredient_db = IngredientDatabaseManager()
    return _ingredient_db

# Create blueprints
price_bp = Blueprint('price', __name__, url_prefix='/api/price')
planner_bp = Blueprint('planner', __name__, url_prefix='/api/meal-plan')
ingredients_bp = Blueprint('ingredients', __name__, url_prefix='/api/ingredients')


# ============================================================================
# PRICE COMPARATOR ENDPOINTS
# ============================================================================

@price_bp.route('/add', methods=['POST'])
def add_price():
    """
    Add price data for ingredient.
    
    Request:
    {
        "ingredient": "milk",
        "store": "Walmart",
        "price": 3.99,
        "unit": "gallon",
        "quantity": 1,
        "date": "2024-01-15"
    }
    """
    try:
        data = request.get_json()
        ingredient = data.get('ingredient')
        store = data.get('store')
        price = data.get('price')
        unit = data.get('unit', '')
        quantity = data.get('quantity', 1)
        date = data.get('date', datetime.now().isoformat())
        
        if not all([ingredient, store, price is not None]):
            return jsonify({"error": "ingredient, store, price required"}), 400
        
        comparator = get_price_comparator()
        comparator.add_price(
            ingredient=ingredient,
            store=store,
            price=float(price),
            unit=unit,
            quantity=float(quantity),
            date=date
        )
        
        return jsonify({
            "status": "price_added",
            "ingredient": ingredient,
            "store": store,
            "price": price
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@price_bp.route('/get/<ingredient>', methods=['GET'])
def get_prices(ingredient):
    """Get all price data for ingredient."""
    try:
        comparator = get_price_comparator()
        prices = comparator.get_prices(ingredient)
        
        return jsonify({
            "ingredient": ingredient,
            "price_points": [p.to_dict() for p in prices],
            "count": len(prices)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@price_bp.route('/cheapest', methods=['POST'])
def get_cheapest_option():
    """
    Find cheapest option for ingredient.
    
    Request:
    {
        "ingredient": "milk",
        "quantity": 1,
        "unit": "gallon"
    }
    """
    try:
        data = request.get_json()
        ingredient = data.get('ingredient')
        quantity = data.get('quantity', 1)
        unit = data.get('unit', '')
        
        if not ingredient:
            return jsonify({"error": "ingredient required"}), 400
        
        comparator = get_price_comparator()
        best = comparator.find_cheapest(ingredient, float(quantity), unit)
        
        if not best:
            return jsonify({"error": f"No price data for {ingredient}"}), 404
        
        return jsonify({
            "ingredient": ingredient,
            "cheapest": best.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@price_bp.route('/compare-stores', methods=['POST'])
def compare_stores():
    """
    Compare price across stores for ingredients.
    
    Request:
    {
        "ingredients": ["milk", "bread", "eggs"],
        "quantity": {"milk": 1, "bread": 1, "eggs": 12}
    }
    """
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        quantity_map = data.get('quantity', {})
        
        if not ingredients:
            return jsonify({"error": "ingredients required"}), 400
        
        comparator = get_price_comparator()
        comparison = comparator.compare_stores_for_list(ingredients, quantity_map)
        
        return jsonify({
            "store_comparison": comparison,
            "ingredients_count": len(ingredients)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@price_bp.route('/apply-coupon', methods=['POST'])
def apply_coupon():
    """
    Calculate price with coupon.
    
    Request:
    {
        "ingredient": "milk",
        "original_price": 3.99,
        "coupon_discount": 0.50,
        "coupon_type": "fixed"
    }
    """
    try:
        data = request.get_json()
        ingredient = data.get('ingredient')
        original_price = data.get('original_price')
        coupon_discount = data.get('coupon_discount')
        coupon_type = data.get('coupon_type', 'fixed')
        
        if not all([ingredient, original_price is not None, coupon_discount is not None]):
            return jsonify({"error": "ingredient, original_price, coupon_discount required"}), 400
        
        comparator = get_price_comparator()
        final_price = comparator.apply_coupon(
            float(original_price),
            float(coupon_discount),
            coupon_type
        )
        
        return jsonify({
            "ingredient": ingredient,
            "original_price": original_price,
            "coupon_discount": coupon_discount,
            "coupon_type": coupon_type,
            "final_price": round(final_price, 2),
            "savings": round(original_price - final_price, 2)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@price_bp.route('/snap-eligible', methods=['GET'])
def get_snap_eligible():
    """Get SNAP-eligible items."""
    try:
        comparator = get_price_comparator()
        items = comparator.get_snap_eligible_items()
        
        return jsonify({
            "snap_eligible_items": items,
            "count": len(items)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# MEAL PLANNER ENDPOINTS
# ============================================================================

@planner_bp.route('/create', methods=['POST'])
def create_meal_plan():
    """
    Create new meal plan.
    
    Request:
    {
        "user_id": 1,
        "start_date": "2024-01-15"
    }
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        start_date = data.get('start_date')
        
        if not user_id:
            return jsonify({"error": "user_id required"}), 400
        
        planner = get_meal_planner()
        meal_plan = planner.create_meal_plan(user_id, start_date)
        
        return jsonify({
            "plan_id": meal_plan.plan_id,
            "user_id": meal_plan.user_id,
            "start_date": meal_plan.start_date,
            "duration_days": meal_plan.duration_days,
            "entries": [e.to_dict() for e in meal_plan.entries],
            "created_at": meal_plan.created_at
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@planner_bp.route('/plan/<int:plan_id>', methods=['GET'])
def get_meal_plan(plan_id):
    """Get meal plan details."""
    try:
        planner = get_meal_planner()
        meal_plan = planner.get_meal_plan(plan_id)
        
        if not meal_plan:
            return jsonify({"error": f"Plan {plan_id} not found"}), 404
        
        return jsonify({
            "plan_id": meal_plan.plan_id,
            "user_id": meal_plan.user_id,
            "start_date": meal_plan.start_date,
            "duration_days": meal_plan.duration_days,
            "entries": [e.to_dict() for e in meal_plan.entries],
            "created_at": meal_plan.created_at
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@planner_bp.route('/plan/<int:plan_id>/add-recipe', methods=['POST'])
def add_recipe_to_plan(plan_id):
    """
    Add recipe to meal plan.
    
    Request:
    {
        "recipe_id": 123,
        "date": "2024-01-15",
        "meal_type": "lunch",
        "servings": 4
    }
    """
    try:
        data = request.get_json()
        recipe_id = data.get('recipe_id')
        date = data.get('date')
        meal_type = data.get('meal_type', 'dinner')
        servings = data.get('servings', 1)
        
        if not all([recipe_id, date]):
            return jsonify({"error": "recipe_id and date required"}), 400
        
        planner = get_meal_planner()
        success = planner.add_recipe_to_plan(plan_id, recipe_id, date, meal_type, servings)
        
        if not success:
            return jsonify({"error": f"Could not add recipe to plan {plan_id}"}), 404
        
        return jsonify({
            "status": "recipe_added",
            "plan_id": plan_id,
            "recipe_id": recipe_id,
            "date": date,
            "meal_type": meal_type
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@planner_bp.route('/plan/<int:plan_id>/mark-cooked', methods=['PATCH'])
def mark_recipe_cooked(plan_id):
    """Mark recipe as cooked in meal plan."""
    try:
        data = request.get_json()
        recipe_id = data.get('recipe_id')
        date = data.get('date')
        
        if not all([recipe_id, date]):
            return jsonify({"error": "recipe_id and date required"}), 400
        
        planner = get_meal_planner()
        success = planner.mark_recipe_cooked(plan_id, recipe_id, date)
        
        if not success:
            return jsonify({"error": f"Could not update recipe in plan {plan_id}"}), 404
        
        return jsonify({
            "status": "recipe_marked_cooked",
            "plan_id": plan_id,
            "recipe_id": recipe_id,
            "date": date
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@planner_bp.route('/plan/<int:plan_id>/summary', methods=['GET'])
def get_plan_summary(plan_id):
    """Get meal plan summary."""
    try:
        planner = get_meal_planner()
        meal_plan = planner.get_meal_plan(plan_id)
        
        if not meal_plan:
            return jsonify({"error": f"Plan {plan_id} not found"}), 404
        
        summary = planner.get_plan_summary(plan_id)
        
        return jsonify({
            "plan_id": plan_id,
            "start_date": meal_plan.start_date,
            "duration_days": meal_plan.duration_days,
            "total_recipes": summary.get('total_recipes', 0),
            "cooked_count": summary.get('cooked_count', 0),
            "uncooked_count": summary.get('uncooked_count', 0),
            "completion_percent": summary.get('completion_percent', 0)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@planner_bp.route('/user/<int:user_id>/plans', methods=['GET'])
def get_user_plans(user_id):
    """Get all meal plans for user."""
    try:
        planner = get_meal_planner()
        plans = planner.get_user_plans(user_id)
        
        return jsonify({
            "user_id": user_id,
            "plans": [
                {
                    "plan_id": p.plan_id,
                    "start_date": p.start_date,
                    "duration_days": p.duration_days,
                    "entries_count": len(p.entries),
                    "created_at": p.created_at
                }
                for p in plans
            ],
            "count": len(plans)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# INGREDIENT DATABASE ENDPOINTS
# ============================================================================

@ingredients_bp.route('/all', methods=['GET'])
def get_all_ingredients():
    """Get all ingredients in database."""
    try:
        db = get_ingredient_db()
        ingredients = db.get_all_ingredients()
        
        return jsonify({
            "ingredients": [ing.to_dict() for ing in ingredients],
            "count": len(ingredients)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/add', methods=['POST'])
def add_ingredient():
    """
    Add new ingredient to database.
    
    Request:
    {
        "name": "chicken breast",
        "category": "protein",
        "unit": "g",
        "cost_estimate": 8.99,
        "allergens": ["none"],
        "aliases": ["chicken", "breast"]
    }
    """
    try:
        data = request.get_json()
        name = data.get('name')
        category = data.get('category', 'other')
        unit = data.get('unit', 'unit')
        cost_estimate = data.get('cost_estimate', 0)
        allergens = data.get('allergens', [])
        aliases = data.get('aliases', [])
        
        if not name:
            return jsonify({"error": "name required"}), 400
        
        db = get_ingredient_db()
        success = db.add_ingredient(
            name=name,
            category=category,
            unit=unit,
            cost_estimate=float(cost_estimate),
            allergens=allergens,
            aliases=aliases
        )
        
        if not success:
            return jsonify({"error": f"Ingredient {name} already exists"}), 400
        
        return jsonify({
            "status": "ingredient_added",
            "name": name,
            "category": category
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/search', methods=['GET'])
def search_ingredients():
    """
    Search for ingredients by name.
    
    Query params:
    - query: search term
    - limit: max results (default 10)
    """
    try:
        query = request.args.get('query', '')
        limit = request.args.get('limit', 10, type=int)
        
        if not query:
            return jsonify({"error": "query parameter required"}), 400
        
        db = get_ingredient_db()
        results = db.search_ingredients(query, limit)
        
        return jsonify({
            "query": query,
            "results": [ing.to_dict() for ing in results],
            "count": len(results)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/get/<ingredient_name>', methods=['GET'])
def get_ingredient(ingredient_name):
    """Get ingredient details."""
    try:
        db = get_ingredient_db()
        ingredient = db.get_ingredient(ingredient_name)
        
        if not ingredient:
            return jsonify({"error": f"Ingredient {ingredient_name} not found"}), 404
        
        return jsonify(ingredient.to_dict()), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/by-category/<category>', methods=['GET'])
def get_by_category(category):
    """Get ingredients by category."""
    try:
        db = get_ingredient_db()
        ingredients = db.get_by_category(category)
        
        return jsonify({
            "category": category,
            "ingredients": [ing.to_dict() for ing in ingredients],
            "count": len(ingredients)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/snap-eligible', methods=['GET'])
def get_snap_ingredients():
    """Get SNAP-eligible ingredients."""
    try:
        db = get_ingredient_db()
        ingredients = db.get_snap_eligible_items()
        
        return jsonify({
            "snap_eligible": ingredients,
            "count": len(ingredients)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/allergens/<ingredient_name>', methods=['GET'])
def get_allergens(ingredient_name):
    """Get allergens for ingredient."""
    try:
        db = get_ingredient_db()
        allergens = db.get_allergens(ingredient_name)
        
        return jsonify({
            "ingredient": ingredient_name,
            "allergens": allergens if allergens else []
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ingredients_bp.route('/update-allergens', methods=['PATCH'])
def update_allergens():
    """Update allergens for ingredient."""
    try:
        data = request.get_json()
        ingredient_name = data.get('ingredient_name')
        allergens = data.get('allergens', [])
        
        if not ingredient_name:
            return jsonify({"error": "ingredient_name required"}), 400
        
        db = get_ingredient_db()
        success = db.update_allergens(ingredient_name, allergens)
        
        if not success:
            return jsonify({"error": f"Ingredient {ingredient_name} not found"}), 404
        
        return jsonify({
            "status": "allergens_updated",
            "ingredient_name": ingredient_name,
            "allergens": allergens
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def register_phase3_routes(app):
    """Register Phase 3 routes with Flask app."""
    app.register_blueprint(price_bp)
    app.register_blueprint(planner_bp)
    app.register_blueprint(ingredients_bp)
