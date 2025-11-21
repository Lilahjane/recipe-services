"""
Database operations using Prisma.
Handles the ID assignment chain: raw → recipe_info → ingredients
"""
from typing import List, Dict, Any
import json


class RecipeDatabase:
    """
    Database operations for recipe insertion.
    This class manages the ID assignment flow.
    """
    
    def __init__(self, prisma_client):
        """
        Initialize with Prisma client.
        
        Args:
            prisma_client: Instance of PrismaClient (from @prisma/client)
        """
        self.db = prisma_client
    
    async def insert_bulk_recipes(self, pipeline_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insert all processed recipes into database.
        
        Flow:
        1. Insert raw records → get recipe_ids
        2. Insert recipe_info with recipe_ids
        3. Insert dirty_ingredients with recipe_ids
        4. Insert parsed_ingredients with recipe_ids
        
        Args:
            pipeline_output: Output from RecipePipeline.process_bulk_recipes()
            
        Returns:
            Dict with inserted IDs and counts
        """
        raw_records = pipeline_output["db_ready"]["raw_records"]
        recipe_info_records = pipeline_output["db_ready"]["recipe_info_records"]
        dirty_ing_records = pipeline_output["db_ready"]["dirty_ingredients_records"]
        parsed_ing_records = pipeline_output["db_ready"]["parsed_ingredients_records"]
        
        inserted_ids = []
        
        # Step 1: Insert raw records (these get auto-generated IDs)
        for i, raw in enumerate(raw_records):
            raw_record = await self.db.raw.create(data={
                "json": raw["json"]
            })
            inserted_ids.append(raw_record.id)
            recipe_id = raw_record.id
            
            # Step 2: Insert recipe_info for this recipe
            info = recipe_info_records[i]
            info["recipe_id"] = recipe_id
            await self.db.recipe_info.create(data=info)
            
            # Step 3: Insert dirty_ingredients for this recipe
            if i < len(dirty_ing_records):
                ing_start = sum(len(r) for r in dirty_ing_records[:i])
                ing_end = ing_start + len(dirty_ing_records[i])
                
                for dirty_ing in dirty_ing_records[ing_start:ing_end]:
                    dirty_ing["recipe_id"] = recipe_id
                    await self.db.dirty_ingredients.create(data=dirty_ing)
                
                # Step 4: Insert parsed_ingredients for this recipe
                for parsed_ing in parsed_ing_records[ing_start:ing_end]:
                    parsed_ing["recipe_id"] = recipe_id
                    await self.db.parsed_ingredients.create(data=parsed_ing)
        
        return {
            "success": True,
            "recipe_ids": inserted_ids,
            "total_recipes": len(inserted_ids),
            "total_ingredients": len(dirty_ing_records)
        }
    
    async def get_recipe_with_ingredients(self, recipe_id: str) -> Dict[str, Any]:
        """
        Retrieve a complete recipe with all its ingredients.
        """
        recipe_info = await self.db.recipe_info.find_unique(
            where={"recipe_id": recipe_id},
            include={
                "raw": True,
                "dirty_ingredients": True,
                "parsed_ingredients": True
            }
        )
        return recipe_info


__all__ = ["RecipeDatabase"]
