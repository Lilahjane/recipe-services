"""
Main Flask application factory and configuration.

This file is a TEMPLATE. You can use it as-is or customize it.
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from config.settings import settings
from config.logging import logger
import traceback


def create_app():
    """
    Create and configure Flask application.
    
    This is the application factory pattern.
    Call this function to get a configured Flask app.
    """
    
    app = Flask(__name__)
    
    # Configuration
    app.config.update(
        JSON_SORT_KEYS=False,
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.FLASK_DEBUG,
        ENV=settings.FLASK_ENV,
        JSONIFY_PRETTYPRINT_REGULAR=settings.FLASK_DEBUG
    )
    
    # Enable CORS
    CORS(app, origins=settings.CORS_ORIGINS)
    
    logger.info(f"Creating Flask app (ENV: {settings.FLASK_ENV})")
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register blueprints (routes)
    try:
        from src.api.scraper_routes import scraper_bp
        app.register_blueprint(scraper_bp, url_prefix="/api")
        logger.info("Registered scraper routes (/api/scrape-recipe, /api/bulk-scrape)")
    except ImportError as e:
        logger.warning(f"Could not register scraper routes: {e}")
    
    try:
        from src.api.pipeline_routes import pipeline_bp
        app.register_blueprint(pipeline_bp, url_prefix="/api")
        logger.info("Registered pipeline routes (/api/process-recipes)")
    except ImportError as e:
        logger.warning(f"Could not register pipeline routes: {e}")
    
    # Register Phase 1 routes (Allergen Checker, Pantry Manager)
    try:
        from src.api.phase1_routes import register_phase1_routes
        register_phase1_routes(app)
        logger.info("Registered Phase 1 routes (allergen, pantry)")
    except ImportError as e:
        logger.warning(f"Could not register Phase 1 routes: {e}")
    
    # Register Phase 2 routes (Unit Converter, Pantry Aggregator, Grocery List Generator)
    try:
        from src.api.phase2_routes import register_phase2_routes
        register_phase2_routes(app)
        logger.info("Registered Phase 2 routes (converter, aggregator, grocery)")
    except ImportError as e:
        logger.warning(f"Could not register Phase 2 routes: {e}")
    
    # Register Phase 3 routes (Price Comparator, Meal Planner, Ingredient Database)
    try:
        from src.api.phase3_routes import register_phase3_routes
        register_phase3_routes(app)
        logger.info("Registered Phase 3 routes (price, meal-plan, ingredients)")
    except ImportError as e:
        logger.warning(f"Could not register Phase 3 routes: {e}")
    
    # Health check endpoint
    @app.route("/health", methods=["GET"])
    def health():
        """Health check endpoint"""
        return jsonify({
            "status": "OK",
            "service": "recipe-services",
            "version": "1.0.0",
            "environment": settings.FLASK_ENV
        }), 200
    
    @app.route("/", methods=["GET"])
    def index():
        """Index endpoint with available endpoints"""
        return jsonify({
            "service": "Recipe Services API",
            "version": "1.0.0",
            "endpoints": {
                "health": "/health",
                "scraper": {
                    "single": "POST /api/scrape-recipe",
                    "bulk": "POST /api/bulk-scrape",
                    "format_and_scrape": "POST /api/format-and-scrape"
                },
                "pipeline": {
                    "process": "POST /api/process-recipes",
                    "save": "POST /api/save-recipes-to-db"
                },
                "phase1_allergen": {
                    "check_recipe": "POST /api/allergen/check-recipe",
                    "check_multiple": "POST /api/allergen/check-multiple",
                    "set_preferences": "POST /api/allergen/set-preferences",
                    "is_safe": "POST /api/allergen/is-safe"
                },
                "phase1_pantry": {
                    "add_item": "POST /api/pantry/add-item",
                    "get_pantry": "GET /api/pantry/get-pantry/<user_id>",
                    "update_item": "PATCH /api/pantry/update-item/<item_id>",
                    "remove_item": "DELETE /api/pantry/remove-item/<item_id>",
                    "has_ingredient": "GET /api/pantry/has-ingredient/<user_id>/<ingredient_name>",
                    "expiring_soon": "GET /api/pantry/expiring-soon/<user_id>",
                    "expired": "GET /api/pantry/expired/<user_id>",
                    "by_location": "GET /api/pantry/by-location/<user_id>/<location>",
                    "remove_expired": "POST /api/pantry/remove-expired/<user_id>"
                },
                "phase2_converter": {
                    "convert": "POST /api/converter/convert",
                    "batch_convert": "POST /api/converter/batch-convert",
                    "ingredient_convert": "POST /api/converter/ingredient-convert",
                    "available_units": "GET /api/converter/available-units"
                },
                "phase2_aggregator": {
                    "aggregate": "POST /api/aggregator/aggregate",
                    "with_pantry": "POST /api/aggregator/with-pantry",
                    "by_category": "POST /api/aggregator/by-category"
                },
                "phase2_grocery": {
                    "generate": "POST /api/grocery/generate",
                    "get_list": "GET /api/grocery/list/<list_id>",
                    "mark_purchased": "PATCH /api/grocery/list/<list_id>/mark-purchased",
                    "delete_list": "DELETE /api/grocery/list/<list_id>/delete",
                    "user_lists": "GET /api/grocery/user/<user_id>/lists",
                    "summary": "GET /api/grocery/list/<list_id>/summary"
                },
                "phase3_price": {
                    "add": "POST /api/price/add",
                    "get": "GET /api/price/get/<ingredient>",
                    "cheapest": "POST /api/price/cheapest",
                    "compare_stores": "POST /api/price/compare-stores",
                    "apply_coupon": "POST /api/price/apply-coupon",
                    "snap_eligible": "GET /api/price/snap-eligible"
                },
                "phase3_planner": {
                    "create": "POST /api/meal-plan/create",
                    "get": "GET /api/meal-plan/plan/<plan_id>",
                    "add_recipe": "POST /api/meal-plan/plan/<plan_id>/add-recipe",
                    "mark_cooked": "PATCH /api/meal-plan/plan/<plan_id>/mark-cooked",
                    "summary": "GET /api/meal-plan/plan/<plan_id>/summary",
                    "user_plans": "GET /api/meal-plan/user/<user_id>/plans"
                },
                "phase3_ingredients": {
                    "all": "GET /api/ingredients/all",
                    "add": "POST /api/ingredients/add",
                    "search": "GET /api/ingredients/search",
                    "get": "GET /api/ingredients/get/<ingredient_name>",
                    "by_category": "GET /api/ingredients/by-category/<category>",
                    "snap_eligible": "GET /api/ingredients/snap-eligible",
                    "allergens": "GET /api/ingredients/allergens/<ingredient_name>",
                    "update_allergens": "PATCH /api/ingredients/update-allergens"
                }
            },
            "docs": "See README.md for detailed API documentation"
        }), 200
    
    logger.info("Flask app created successfully")
    return app


def register_error_handlers(app):
    """Register error handlers for Flask app"""
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 Bad Request"""
        logger.warning(f"Bad request: {error}")
        return jsonify({"error": "Bad request", "details": str(error)}), 400
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 Not Found"""
        return jsonify({"error": "Endpoint not found", "path": request.path}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server Error"""
        logger.error(f"Internal server error: {error}\n{traceback.format_exc()}")
        return jsonify({"error": "Internal server error", "message": str(error)}), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Catch-all error handler"""
        logger.error(f"Unhandled exception: {error}\n{traceback.format_exc()}")
        return jsonify({
            "error": "Internal server error",
            "type": type(error).__name__,
            "message": str(error)
        }), 500


if __name__ == "__main__":
    # Development server
    app = create_app()
    logger.info("Starting development server on http://localhost:5000")
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=True
    )
