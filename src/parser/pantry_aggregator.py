"""
Pantry Aggregator Module
Aggregates ingredients from multiple recipes and pantry items.
Handles unit matching and ingredient grouping for grocery list generation.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict


@dataclass
class AggregatedIngredient:
    """Represents aggregated ingredient from multiple recipes."""
    ingredient_name: str  # normalized lowercase
    total_amount: float
    unit: str
    recipe_breakdown: List[Dict]  # [{"recipe_id": 1, "recipe_title": "...", "amount": 100, "unit": "g"}]
    pantry_available: Optional[float] = None
    pantry_unit: Optional[str] = None
    amount_needed: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class PantryAggregator:
    """
    Aggregates ingredients across multiple recipes.
    Groups by normalized ingredient name, sums quantities.
    Integrates with pantry to calculate shortage.
    """
    
    def __init__(self):
        """Initialize aggregator."""
        pass
    
    def aggregate_recipes(self, recipes: List[Dict]) -> List[AggregatedIngredient]:
        """
        Aggregate ingredients from multiple recipes.
        
        Args:
            recipes: [
                {
                    "recipe_id": 1,
                    "recipe_title": "Apple Pie",
                    "ingredients": [
                        {"name": "flour", "amount": 300, "unit": "g"},
                        {"name": "butter", "amount": 200, "unit": "g"}
                    ]
                },
                ...
            ]
        
        Returns:
            List of AggregatedIngredient objects grouped by name
        """
        aggregation = defaultdict(lambda: {
            "total_amount": 0,
            "unit": None,
            "breakdown": []
        })
        
        for recipe in recipes:
            recipe_id = recipe.get("recipe_id")
            recipe_title = recipe.get("recipe_title", "Unknown Recipe")
            ingredients = recipe.get("ingredients", [])
            
            for ingredient in ingredients:
                name = ingredient.get("name", "").lower().strip()
                if not name:
                    continue
                
                amount = ingredient.get("amount", 0)
                unit = ingredient.get("unit", "").lower().strip()
                
                if not amount or amount <= 0:
                    continue
                
                # First time seeing this ingredient
                if aggregation[name]["unit"] is None:
                    aggregation[name]["unit"] = unit
                # Try to handle unit mismatches (simplified - would use unit_converter in real implementation)
                elif aggregation[name]["unit"] != unit:
                    # For now, just skip or use first unit encountered
                    # In production, use UnitConverter to standardize
                    pass
                
                aggregation[name]["total_amount"] += amount
                aggregation[name]["breakdown"].append({
                    "recipe_id": recipe_id,
                    "recipe_title": recipe_title,
                    "amount": amount,
                    "unit": unit
                })
        
        # Convert to AggregatedIngredient objects
        result = []
        for ingredient_name, data in aggregation.items():
            agg = AggregatedIngredient(
                ingredient_name=ingredient_name,
                total_amount=data["total_amount"],
                unit=data["unit"],
                recipe_breakdown=data["breakdown"]
            )
            result.append(agg)
        
        return result
    
    def aggregate_with_pantry(self, aggregated: List[AggregatedIngredient],
                            pantry_items: Dict[str, Tuple[float, str]]) -> List[AggregatedIngredient]:
        """
        Integrate pantry availability with aggregated ingredients.
        
        Args:
            aggregated: List of AggregatedIngredient from aggregate_recipes
            pantry_items: {ingredient_name: (amount, unit)} from PantryManager
        
        Returns:
            Updated AggregatedIngredient list with pantry info and shortage
        """
        for agg in aggregated:
            if agg.ingredient_name in pantry_items:
                pantry_amount, pantry_unit = pantry_items[agg.ingredient_name]
                agg.pantry_available = pantry_amount
                agg.pantry_unit = pantry_unit
                
                # Calculate shortage (simplified - would convert units if needed)
                if agg.unit == pantry_unit:
                    shortage = max(0, agg.total_amount - pantry_amount)
                    agg.amount_needed = shortage
                else:
                    # In real implementation, use UnitConverter
                    agg.amount_needed = agg.total_amount  # Assume need full amount
            else:
                agg.pantry_available = 0
                agg.amount_needed = agg.total_amount
        
        return aggregated
    
    def create_grocery_list_items(self, aggregated: List[AggregatedIngredient],
                                 allergen_flags: Optional[List[Dict]] = None) -> List[Dict]:
        """
        Convert aggregated ingredients to grocery list items.
        
        Args:
            aggregated: Aggregated ingredients with pantry info
            allergen_flags: Optional allergen flags for items
        
        Returns:
            List of grocery_list_item dictionaries ready for DB
        """
        items = []
        allergen_map = self._build_allergen_map(allergen_flags) if allergen_flags else {}
        
        for agg in aggregated:
            item = {
                "ingredient_name": agg.ingredient_name,
                "needed_total_amount": agg.total_amount,
                "unit": agg.unit,
                "pantry_amount_available": agg.pantry_available or 0,
                "amount_to_purchase": agg.amount_needed or agg.total_amount,
                "recipe_breakdown": agg.recipe_breakdown,
                "allergen_flag": agg.ingredient_name in allergen_map,
                "allergen_note": allergen_map.get(agg.ingredient_name),
                "purchased": False,
                "purchased_amount": None,
                "purchased_unit": None,
                "purchased_price_total": None,
                "price_per_unit": None,
                "store_purchased_from": None,
            }
            items.append(item)
        
        return items
    
    def _build_allergen_map(self, allergen_flags: List[Dict]) -> Dict[str, str]:
        """
        Build map of ingredient -> allergen note from allergen flags.
        
        Args:
            allergen_flags: List of allergen check results
        
        Returns:
            {ingredient_name: allergen_note}
        """
        allergen_map = {}
        
        for flag in allergen_flags:
            allergens = flag.get("allergen_matches", [])
            for allergen in allergens:
                matched_ingredients = allergen.get("matched_ingredients", [])
                severity = allergen.get("severity", "unknown")
                
                for ing in matched_ingredients:
                    allergen_name = allergen.get("allergen", "unknown")
                    allergen_map[ing.lower()] = f"{severity}: {allergen_name}"
        
        return allergen_map
    
    def group_by_category(self, aggregated: List[AggregatedIngredient],
                         category_map: Dict[str, str]) -> Dict[str, List[AggregatedIngredient]]:
        """
        Group aggregated ingredients by category.
        
        Args:
            aggregated: Aggregated ingredients
            category_map: {ingredient_name: category} e.g., {"flour": "baking"}
        
        Returns:
            {category: [AggregatedIngredient]}
        """
        grouped = defaultdict(list)
        
        for agg in aggregated:
            category = category_map.get(agg.ingredient_name, "Other")
            grouped[category].append(agg)
        
        return dict(grouped)
    
    def remove_item_from_aggregation(self, aggregated: List[AggregatedIngredient],
                                    ingredient_name: str) -> List[AggregatedIngredient]:
        """
        Remove an ingredient from aggregated list (user changed mind).
        
        Args:
            aggregated: Aggregated ingredients
            ingredient_name: Name to remove
        
        Returns:
            Updated list without the ingredient
        """
        return [a for a in aggregated if a.ingredient_name != ingredient_name.lower()]
    
    def adjust_quantity(self, aggregated: List[AggregatedIngredient],
                       ingredient_name: str, new_amount: float) -> List[AggregatedIngredient]:
        """
        Adjust quantity for specific ingredient.
        
        Args:
            aggregated: Aggregated ingredients
            ingredient_name: Name to adjust
            new_amount: New total amount
        
        Returns:
            Updated list with adjusted quantity
        """
        for agg in aggregated:
            if agg.ingredient_name == ingredient_name.lower():
                agg.total_amount = new_amount
                agg.amount_needed = max(0, new_amount - (agg.pantry_available or 0))
                break
        
        return aggregated
    
    def get_summary(self, aggregated: List[AggregatedIngredient]) -> Dict:
        """
        Get summary statistics of aggregation.
        
        Args:
            aggregated: Aggregated ingredients
        
        Returns:
            Summary dict with totals and stats
        """
        total_items = len(aggregated)
        total_needed = sum(a.amount_needed or a.total_amount for a in aggregated)
        total_in_pantry = sum(a.pantry_available or 0 for a in aggregated)
        
        with_allergens = sum(1 for a in aggregated if a.ingredient_name in 
                           [ing for ing in [a.ingredient_name] if "_allergen" in ing])
        
        return {
            "total_ingredients": total_items,
            "total_to_purchase": total_needed,
            "total_in_pantry": total_in_pantry,
            "items_with_allergens": with_allergens,
            "ingredient_list": [a.to_dict() for a in aggregated]
        }
