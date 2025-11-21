"""
Recipe processing pipeline that orchestrates:
1. Scraping
2. Formatting
3. Parsing/Normalizing
4. Database insertion

This handles ID assignment by:
- Inserting raw data first to get recipe_id
- Using that ID for related tables
"""
from typing import List, Dict, Any
import json

# Use package-relative imports instead of manipulating sys.path. This assumes
# the package is imported as `src` (i.e., you're running the app with the
# repository's `src` package on the Python path, which `scripts/dev_server.py`
# already sets up).
from ..scraper.scraper_service import scrape_multiple_recipes
from ..parser.ingredient_normalizer import normalize_ingredients
from ..parser.nutrient_normalizer import normalize_nutrients, nutrients_to_database_format
from ..formatter.bulk_formatter import format_json


class RecipePipeline:
    """
    Complete pipeline from raw URLs to processed database records.
    """
    
    def __init__(self, db_client=None):
        """
        Initialize pipeline.
        
        Args:
            db_client: Prisma client or database connection (optional for now)
        """
        self.db_client = db_client
    
    def process_bulk_recipes(self, urls: List[str]) -> Dict[str, Any]:
        """
        Process multiple recipe URLs through the entire pipeline.
        
        Args:
            urls: List of recipe URLs
            
        Returns:
            Dict with raw_recipes, processed_recipes, and database_ready data
        """
        # Step 1: Scrape all recipes
        raw_recipes = scrape_multiple_recipes(urls)
        
        # Step 2: Process each recipe
        processed_recipes = []
        for raw_recipe in raw_recipes:
            if raw_recipe.get("error"):
                processed_recipes.append({
                    "raw": raw_recipe,
                    "error": raw_recipe["error"]
                })
                continue
            
            processed = self._process_single_recipe(raw_recipe)
            processed_recipes.append(processed)
        
        return {
            "raw_recipes": raw_recipes,
            "processed_recipes": processed_recipes,
            "db_ready": self._prepare_for_db_insert(processed_recipes)
        }
    
    def _process_single_recipe(self, raw_recipe: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single scraped recipe: extract and normalize ingredients + nutrients.
        """
        # Extract ingredients from raw scrape
        raw_ingredients = raw_recipe.get("ingredients", [])
        
        # Normalize ingredients
        normalized_ingredients = normalize_ingredients(raw_ingredients)
        
        # Extract and normalize nutrients
        raw_nutrients = raw_recipe.get("nutrients", {})
        normalized_nutrients = normalize_nutrients(raw_nutrients)
        nutrients_db_format = nutrients_to_database_format(raw_nutrients, format_type="normalized")
        
        # Prepare recipe_info (the structured data)
        recipe_info = {
            "url": raw_recipe.get("url"),
            "host": raw_recipe.get("host"),
            "image": raw_recipe.get("image"),
            "title": raw_recipe.get("title"),
            "author": raw_recipe.get("author"),
            "yields": raw_recipe.get("yields"),
            "cuisine": raw_recipe.get("cuisine"),
            "ratings": raw_recipe.get("ratings"),
            "instructions": " ".join(raw_recipe.get("instructions_list", [])) or None,
            "instructions_list": raw_recipe.get("instructions_list"),
            "category": raw_recipe.get("category"),
            "language": raw_recipe.get("language"),
            "cook_time": raw_recipe.get("cook_time"),
            "prep_time": raw_recipe.get("prep_time"),
            "total_time": raw_recipe.get("total_time"),
            "site_name": raw_recipe.get("site_name"),
            "description": raw_recipe.get("description"),
            "canonical_url": raw_recipe.get("canonical_url"),
            "ratings_count": raw_recipe.get("ratings_count"),
        }
        
        return {
            "raw_json": raw_recipe,
            "recipe_info": recipe_info,
            "normalized_ingredients": normalized_ingredients,
            "raw_ingredients": raw_ingredients,
            "normalized_nutrients": normalized_nutrients,
            "nutrients_db_format": nutrients_db_format,
            "raw_nutrients": raw_nutrients
        }
    
    def _prepare_for_db_insert(self, processed_recipes: List[Dict]) -> Dict[str, Any]:
        """
        Prepare data structure for database insertion.
        
        Returns a structure like:
        {
            "raw_records": [
                {"json": {...}, "id": "will_be_generated"}
            ],
            "recipe_info_records": [...],
            "dirty_ingredients_records": [...],
            "parsed_ingredients_records": [...]
        }
        
        Note: In your actual DB insert, you'll:
        1. Insert raw_records → get recipe_ids
        2. Insert recipe_info using those recipe_ids
        3. Insert dirty_ingredients using those recipe_ids
        4. Insert parsed_ingredients using those recipe_ids
        """
        raw_records = []
        recipe_info_records = []
        dirty_ingredients_records = []
        parsed_ingredients_records = []
        
        for processed in processed_recipes:
            if "error" in processed:
                continue
            
            # Raw record
            raw_json = processed["raw_json"]
            raw_records.append({
                "json": raw_json
            })
            
            # Will need to use the generated ID, so we'll do this in the actual DB insert
            # For now, we prepare the structure
            recipe_info = processed["recipe_info"]
            recipe_info_records.append(recipe_info)
            
            # Dirty ingredients (raw from scraper)
            for ing in processed["raw_ingredients"]:
                dirty_ingredients_records.append({
                    "ingredient": ing
                })
            
            # Parsed/normalized ingredients
            for parsed_ing in processed["normalized_ingredients"]:
                parsed_ingredients_records.append(parsed_ing)
        
        return {
            "raw_records": raw_records,
            "recipe_info_records": recipe_info_records,
            "dirty_ingredients_records": dirty_ingredients_records,
            "parsed_ingredients_records": parsed_ingredients_records,
            "count": len([r for r in processed_recipes if "error" not in r])
        }
    
    def process_from_text_file(self, text_content: str) -> Dict[str, Any]:
        """
        Process recipes from plain text (one URL per line).
        
        Args:
            text_content: Text with URLs (one per line)
            
        Returns:
            Processed recipes ready for database
        """
        urls = [line.strip() for line in text_content.split('\n') if line.strip()]
        return self.process_bulk_recipes(urls)


__all__ = ["RecipePipeline"]
