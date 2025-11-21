"""
Pipeline API routes - Blueprint definition.

Routes:
  POST /api/process-recipes - Process recipes through entire pipeline
  POST /api/save-recipes-to-db - Save processed recipes to database
"""
from flask import Blueprint, request, jsonify
from src.pipeline import RecipePipeline
from config.logging import logger

pipeline_bp = Blueprint("pipeline", __name__, url_prefix="/pipeline")
pipeline = RecipePipeline()


@pipeline_bp.route("/process-recipes", methods=["POST"])
def process_recipes():
    """
    Process recipes through the entire pipeline.
    
    Accepts either text (URLs one per line) or JSON array of URLs.
    Scrapes, formats, and normalizes ingredients.
    
    Request JSON (Option A - Text):
        {
            "text": "https://url1.com\\nhttps://url2.com"
        }
    
    Request JSON (Option B - URLs):
        {
            "urls": ["https://url1.com", "https://url2.com"]
        }
    
    Response:
        {
            "processed_recipes": [
                {
                    "raw_json": {...},
                    "recipe_info": {...},
                    "normalized_ingredients": [...],
                    "raw_ingredients": [...]
                }
            ],
            "db_ready": {
                "raw_records": [...],
                "recipe_info_records": [...],
                "dirty_ingredients_records": [...],
                "parsed_ingredients_records": [...],
                "count": 2
            }
        }
    """
    try:
        data = request.get_json()
        
        # Accept either text or urls
        urls = []
        if "text" in data:
            text = data.get("text", "")
            urls = [line.strip() for line in text.split("\n") if line.strip()]
        elif "urls" in data:
            urls = data.get("urls", [])
        
        if not urls:
            return jsonify({"error": "No URLs provided"}), 400
        
        logger.info(f"Processing {len(urls)} recipes through pipeline")
        result = pipeline.process_bulk_recipes(urls)
        
        return jsonify({
            "success": True,
            "processed_recipes": result["processed_recipes"],
            "count": len([r for r in result["processed_recipes"] if "error" not in r]),
            "db_ready": result["db_ready"]
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing recipes: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "type": type(e).__name__
        }), 500


@pipeline_bp.route("/save-recipes-to-db", methods=["POST"])
def save_recipes_to_db():
    """
    Save processed recipes to database.
    
    This endpoint requires the pipeline_output from /process-recipes.
    It will insert all recipes with proper ID tracking.
    
    Request JSON:
        {
            "pipeline_output": {
                "processed_recipes": [...],
                "db_ready": {...}
            }
        }
    
    Response:
        {
            "success": true,
            "recipe_ids": ["id1", "id2", "id3"],
            "total_recipes": 3,
            "total_ingredients": 47
        }
    
    Note: This endpoint requires Prisma client to be configured.
    For now, it returns the data ready to save.
    """
    try:
        data = request.get_json()
        pipeline_output = data.get("pipeline_output")
        
        if not pipeline_output:
            return jsonify({"error": "No pipeline output provided"}), 400
        
        logger.info("Preparing recipes for database insert")
        
        # TODO: Initialize Prisma client and use RecipeDatabase
        # from src.database import RecipeDatabase
        # from prisma import Prisma
        # 
        # db_client = Prisma()
        # await db_client.connect()
        # db = RecipeDatabase(db_client)
        # result = await db.insert_bulk_recipes(pipeline_output)
        # await db_client.disconnect()
        
        # For now, return the data that's ready to insert
        return jsonify({
            "success": True,
            "message": "Data ready for database insert. Connect Prisma client to finalize.",
            "data": pipeline_output["db_ready"]
        }), 200
        
    except Exception as e:
        logger.error(f"Error saving recipes: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "type": type(e).__name__
        }), 500
