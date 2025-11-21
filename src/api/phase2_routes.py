"""
Phase 2 API Routes: Unit Converter, Pantry Aggregator, Grocery List Generator
"""

from flask import Blueprint, request, jsonify
from src.parser.unit_converter import UnitConverter
from src.parser.pantry_aggregator import PantryAggregator
from src.pipeline.grocery_list_generator import GroceryListGenerator
from src.parser.pantry_manager import PantryManager

# Initialize managers
_unit_converter = None
_pantry_aggregator = None
_grocery_list_generator = None
_pantry_manager = None

def get_unit_converter():
    """Get unit converter instance (static methods)."""
    return UnitConverter()

def get_pantry_aggregator():
    """Get or create pantry aggregator."""
    global _pantry_aggregator
    if _pantry_aggregator is None:
        _pantry_aggregator = PantryAggregator()
    return _pantry_aggregator

def get_grocery_list_generator():
    """Get or create grocery list generator."""
    global _grocery_list_generator
    if _grocery_list_generator is None:
        _grocery_list_generator = GroceryListGenerator()
    return _grocery_list_generator

def get_pantry_manager():
    """Get or create pantry manager."""
    global _pantry_manager
    if _pantry_manager is None:
        _pantry_manager = PantryManager()
    return _pantry_manager

# Create blueprints
converter_bp = Blueprint('converter', __name__, url_prefix='/api/converter')
aggregator_bp = Blueprint('aggregator', __name__, url_prefix='/api/aggregator')
grocery_bp = Blueprint('grocery', __name__, url_prefix='/api/grocery')


# ============================================================================
# UNIT CONVERTER ENDPOINTS
# ============================================================================

@converter_bp.route('/convert', methods=['POST'])
def convert():
    """
    Convert between units.
    
    Request:
    {
        "amount": 100,
        "from_unit": "g",
        "to_unit": "oz"
    }
    """
    try:
        data = request.get_json()
        amount = data.get('amount')
        from_unit = data.get('from_unit')
        to_unit = data.get('to_unit')
        
        if not all([amount is not None, from_unit, to_unit]):
            return jsonify({"error": "amount, from_unit, to_unit required"}), 400
        
        converter = get_unit_converter()
        result_amount, result_unit = converter.convert(
            float(amount),
            from_unit,
            to_unit
        )
        
        return jsonify({
            "original": {"amount": amount, "unit": from_unit},
            "converted": {"amount": round(result_amount, 2), "unit": result_unit}
        }), 200
    
    except ValueError as e:
        return jsonify({"error": f"Conversion error: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@converter_bp.route('/batch-convert', methods=['POST'])
def batch_convert():
    """
    Convert multiple measurements.
    
    Request:
    {
        "conversions": [
            {"amount": 100, "from_unit": "g", "to_unit": "oz"},
            {"amount": 2, "from_unit": "cups", "to_unit": "ml"}
        ]
    }
    """
    try:
        data = request.get_json()
        conversions = data.get('conversions', [])
        
        if not conversions:
            return jsonify({"error": "conversions array required"}), 400
        
        converter = get_unit_converter()
        results = []
        
        for conv in conversions:
            try:
                amount = conv.get('amount')
                from_unit = conv.get('from_unit')
                to_unit = conv.get('to_unit')
                
                if not all([amount is not None, from_unit, to_unit]):
                    results.append({"error": "Missing required fields", "input": conv})
                    continue
                
                result_amount, result_unit = converter.convert(float(amount), from_unit, to_unit)
                results.append({
                    "original": {"amount": amount, "unit": from_unit},
                    "converted": {"amount": round(result_amount, 2), "unit": result_unit}
                })
            except Exception as e:
                results.append({"error": str(e), "input": conv})
        
        return jsonify({"results": results, "count": len(results)}), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@converter_bp.route('/ingredient-convert', methods=['POST'])
def ingredient_convert():
    """
    Convert based on ingredient density.
    
    Request:
    {
        "ingredient": "flour",
        "amount": 100,
        "from_unit": "g",
        "to_unit": "cups"
    }
    """
    try:
        data = request.get_json()
        ingredient = data.get('ingredient')
        amount = data.get('amount')
        from_unit = data.get('from_unit')
        to_unit = data.get('to_unit')
        
        if not all([ingredient, amount is not None, from_unit, to_unit]):
            return jsonify({"error": "ingredient, amount, from_unit, to_unit required"}), 400
        
        converter = get_unit_converter()
        result_amount, result_unit = converter.convert_by_ingredient(
            ingredient,
            float(amount),
            from_unit,
            to_unit
        )
        
        return jsonify({
            "ingredient": ingredient,
            "original": {"amount": amount, "unit": from_unit},
            "converted": {"amount": round(result_amount, 2), "unit": result_unit}
        }), 200
    
    except ValueError as e:
        return jsonify({"error": f"Conversion error: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@converter_bp.route('/available-units', methods=['GET'])
def available_units():
    """Get available unit conversions."""
    try:
        converter = get_unit_converter()
        return jsonify({
            "metric": list(converter.METRIC_TO_IMPERIAL.keys()),
            "imperial": list(converter.IMPERIAL_TO_METRIC.keys()),
            "base": ["count"]
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# PANTRY AGGREGATOR ENDPOINTS
# ============================================================================

@aggregator_bp.route('/aggregate', methods=['POST'])
def aggregate():
    """
    Aggregate ingredients from recipes.
    
    Request:
    {
        "recipes": [
            {
                "recipe_id": 1,
                "servings": 4,
                "ingredients": [
                    {"name": "flour", "amount": 200, "unit": "g"},
                    {"name": "milk", "amount": 1, "unit": "cup"}
                ]
            }
        ]
    }
    """
    try:
        data = request.get_json()
        recipes = data.get('recipes', [])
        
        if not recipes:
            return jsonify({"error": "recipes array required"}), 400
        
        aggregator = get_pantry_aggregator()
        aggregated = aggregator.aggregate_ingredients(recipes)
        
        return jsonify({
            "total_items": len(aggregated),
            "ingredients": [item.to_dict() for item in aggregated]
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@aggregator_bp.route('/with-pantry', methods=['POST'])
def aggregate_with_pantry():
    """
    Aggregate ingredients and calculate what needs to be purchased.
    
    Request:
    {
        "user_id": 1,
        "recipes": [...]
    }
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        recipes = data.get('recipes', [])
        
        if not user_id or not recipes:
            return jsonify({"error": "user_id and recipes required"}), 400
        
        aggregator = get_pantry_aggregator()
        pantry_manager = get_pantry_manager()
        
        # Aggregate ingredients
        aggregated = aggregator.aggregate_ingredients(recipes)
        
        # Calculate what to buy
        to_buy = []
        for agg_item in aggregated:
            pantry_amount, pantry_unit = pantry_manager.get_ingredient_amount(
                user_id,
                agg_item.ingredient_name
            )
            
            if pantry_amount < agg_item.total_amount:
                shortage = agg_item.total_amount - pantry_amount
                to_buy.append({
                    "ingredient": agg_item.ingredient_name,
                    "needed": agg_item.total_amount,
                    "have": pantry_amount,
                    "to_buy": shortage,
                    "unit": agg_item.unit,
                    "recipes": agg_item.recipe_sources
                })
        
        return jsonify({
            "user_id": user_id,
            "total_aggregated": len(aggregated),
            "items_to_buy": len(to_buy),
            "shopping_list": to_buy
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@aggregator_bp.route('/by-category', methods=['POST'])
def aggregate_by_category():
    """Aggregate and group by category."""
    try:
        data = request.get_json()
        recipes = data.get('recipes', [])
        
        if not recipes:
            return jsonify({"error": "recipes array required"}), 400
        
        aggregator = get_pantry_aggregator()
        aggregated = aggregator.aggregate_ingredients(recipes)
        
        # Group by category (default to "other" if not available)
        categories = {}
        for item in aggregated:
            category = item.category if hasattr(item, 'category') else "other"
            if category not in categories:
                categories[category] = []
            categories[category].append(item.to_dict())
        
        return jsonify({
            "categories": categories,
            "total_items": len(aggregated)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# GROCERY LIST GENERATOR ENDPOINTS
# ============================================================================

@grocery_bp.route('/generate', methods=['POST'])
def generate_grocery_list():
    """
    Generate complete grocery list from recipes.
    
    Request:
    {
        "user_id": 1,
        "recipes": [...],
        "user_allergens": ["gluten", "dairy"]
    }
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        recipes = data.get('recipes', [])
        user_allergens = data.get('user_allergens', [])
        
        if not user_id or not recipes:
            return jsonify({"error": "user_id and recipes required"}), 400
        
        generator = get_grocery_list_generator()
        grocery_list = generator.generate_list(
            user_id=user_id,
            recipes=recipes,
            user_allergens=user_allergens if user_allergens else None
        )
        
        return jsonify({
            "list_id": grocery_list.list_id,
            "user_id": grocery_list.user_id,
            "items": [item.to_dict() for item in grocery_list.items],
            "allergen_warnings": grocery_list.allergen_warnings,
            "created_at": grocery_list.created_at,
            "total_items": len(grocery_list.items),
            "total_cost_estimate": round(grocery_list.total_cost_estimate, 2)
        }), 201
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@grocery_bp.route('/list/<int:list_id>', methods=['GET'])
def get_grocery_list(list_id):
    """Get a specific grocery list."""
    try:
        generator = get_grocery_list_generator()
        grocery_list = generator.get_list(list_id)
        
        if not grocery_list:
            return jsonify({"error": f"List {list_id} not found"}), 404
        
        return jsonify({
            "list_id": grocery_list.list_id,
            "user_id": grocery_list.user_id,
            "items": [item.to_dict() for item in grocery_list.items],
            "allergen_warnings": grocery_list.allergen_warnings,
            "created_at": grocery_list.created_at,
            "total_items": len(grocery_list.items),
            "purchased_count": sum(1 for item in grocery_list.items if item.purchased),
            "total_cost_estimate": round(grocery_list.total_cost_estimate, 2)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@grocery_bp.route('/list/<int:list_id>/mark-purchased', methods=['PATCH'])
def mark_item_purchased(list_id):
    """Mark item as purchased and set price."""
    try:
        data = request.get_json()
        item_name = data.get('item_name')
        price = data.get('price')
        store = data.get('store')
        
        if not item_name:
            return jsonify({"error": "item_name required"}), 400
        
        generator = get_grocery_list_generator()
        success = generator.mark_item_purchased(list_id, item_name, price, store)
        
        if not success:
            return jsonify({"error": f"Could not update list {list_id}"}), 404
        
        return jsonify({
            "status": "item_marked_purchased",
            "list_id": list_id,
            "item_name": item_name,
            "price": price,
            "store": store
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@grocery_bp.route('/list/<int:list_id>/delete', methods=['DELETE'])
def delete_grocery_list(list_id):
    """Delete a grocery list."""
    try:
        generator = get_grocery_list_generator()
        success = generator.delete_list(list_id)
        
        if not success:
            return jsonify({"error": f"List {list_id} not found"}), 404
        
        return jsonify({
            "status": "list_deleted",
            "list_id": list_id
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@grocery_bp.route('/user/<int:user_id>/lists', methods=['GET'])
def get_user_lists(user_id):
    """Get all grocery lists for user."""
    try:
        generator = get_grocery_list_generator()
        lists = generator.get_user_lists(user_id)
        
        return jsonify({
            "user_id": user_id,
            "lists": [
                {
                    "list_id": gl.list_id,
                    "created_at": gl.created_at,
                    "total_items": len(gl.items),
                    "purchased_count": sum(1 for item in gl.items if item.purchased),
                    "total_cost_estimate": round(gl.total_cost_estimate, 2)
                }
                for gl in lists
            ],
            "count": len(lists)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@grocery_bp.route('/list/<int:list_id>/summary', methods=['GET'])
def get_list_summary(list_id):
    """Get summary statistics for a grocery list."""
    try:
        generator = get_grocery_list_generator()
        grocery_list = generator.get_list(list_id)
        
        if not grocery_list:
            return jsonify({"error": f"List {list_id} not found"}), 404
        
        total_items = len(grocery_list.items)
        purchased = sum(1 for item in grocery_list.items if item.purchased)
        total_cost = sum(item.price for item in grocery_list.items if item.price) or 0
        
        return jsonify({
            "list_id": list_id,
            "total_items": total_items,
            "purchased": purchased,
            "remaining": total_items - purchased,
            "completion_percent": round((purchased / total_items * 100) if total_items > 0 else 0, 1),
            "estimated_cost": round(grocery_list.total_cost_estimate, 2),
            "actual_cost": round(total_cost, 2),
            "allergen_warnings": len(grocery_list.allergen_warnings)
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def register_phase2_routes(app):
    """Register Phase 2 routes with Flask app."""
    app.register_blueprint(converter_bp)
    app.register_blueprint(aggregator_bp)
    app.register_blueprint(grocery_bp)
