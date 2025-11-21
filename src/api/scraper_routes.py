"""
Scraper API routes - Blueprint definition.

Routes:
  POST /api/scrape-recipe - Scrape a single recipe
  POST /api/bulk-scrape - Scrape multiple recipes
  POST /api/format-and-scrape - Format text URLs and scrape
"""
from flask import Blueprint, request, jsonify
from src.scraper import scrape_single_recipe, scrape_multiple_recipes
from config.logging import logger

scraper_bp = Blueprint("scraper", __name__)


@scraper_bp.route("/scrape-recipe", methods=["POST"])
def scrape_recipe():
    """
    Scrape a single recipe from a URL.
    
    Request JSON:
        {
            "url": "https://www.allrecipes.com/recipe/12345/"
        }
    
    Response:
        {
            "title": "...",
            "author": "...",
            "ingredients": [...],
            "instructions_list": [...],
            ...
        }
    """
    try:
        data = request.get_json()
        url = data.get("url")
        
        if not url:
            return jsonify({"error": "No URL provided"}), 400
        
        logger.info(f"Scraping single recipe: {url}")
        result = scrape_single_recipe(url)
        
        status_code = 200 if not result.get("error") else 500
        return jsonify(result), status_code
        
    except Exception as e:
        logger.error(f"Error scraping recipe: {e}")
        return jsonify({
            "error": str(e),
            "type": type(e).__name__
        }), 500


@scraper_bp.route("/bulk-scrape", methods=["POST"])
def bulk_scrape():
    """
    Scrape multiple recipes from a list of URLs.
    
    Request JSON:
        {
            "urls": [
                "https://www.allrecipes.com/recipe/12345/",
                "https://www.food.com/recipe/67890/",
                ...
            ]
        }
    
    Response:
        {
            "results": [
                {recipe1_data},
                {recipe2_data},
                ...
            ]
        }
    """
    try:
        data = request.get_json()
        urls = data.get("urls", [])
        
        if not urls or not isinstance(urls, list):
            return jsonify({"error": "No URLs array provided"}), 400
        
        logger.info(f"Scraping {len(urls)} recipes")
        results = scrape_multiple_recipes(urls)
        
        return jsonify({
            "results": results,
            "count": len(results),
            "errors": sum(1 for r in results if r.get("error"))
        }), 200
        
    except Exception as e:
        logger.error(f"Error bulk scraping: {e}")
        return jsonify({
            "error": str(e),
            "type": type(e).__name__,
            "results": []
        }), 500


@scraper_bp.route("/format-and-scrape", methods=["POST"])
def format_and_scrape():
    """
    Accept plain text URLs (one per line) and scrape them.
    Combines formatter + scraper in one endpoint.
    
    Request JSON:
        {
            "text": "https://url1.com\\nhttps://url2.com\\n..."
        }
    
    Response:
        {
            "results": [...],
            "count": 2
        }
    """
    try:
        data = request.get_json()
        text_input = data.get("text", "")
        
        if not text_input:
            return jsonify({"error": "No text input provided"}), 400
        
        # Parse URLs from text (one per line, filter empty lines)
        urls = [line.strip() for line in text_input.split("\n") if line.strip()]
        
        if not urls:
            return jsonify({"error": "No valid URLs found in text"}), 400
        
        logger.info(f"Format and scrape: {len(urls)} URLs from text")
        results = scrape_multiple_recipes(urls)
        
        return jsonify({
            "results": results,
            "count": len(results),
            "errors": sum(1 for r in results if r.get("error"))
        }), 200
        
    except Exception as e:
        logger.error(f"Error in format-and-scrape: {e}")
        return jsonify({
            "error": str(e),
            "type": type(e).__name__,
            "results": []
        }), 500
