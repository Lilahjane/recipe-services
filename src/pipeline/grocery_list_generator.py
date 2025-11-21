"""
Grocery List Generator Module
Orchestrates grocery list generation from recipes.
Combines scraping, parsing, aggregation, and allergen checking.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class GroceryList:
    """Represents a generated grocery list."""
    list_id: Optional[int]
    user_id: int
    week_start_date: Optional[str]
    items: List[Dict]
    created_at: str
    completed_date: Optional[str] = None
    notes: Optional[str] = None
    summary: Optional[Dict] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "list_id": self.list_id,
            "user_id": self.user_id,
            "week_start_date": self.week_start_date,
            "items": self.items,
            "created_at": self.created_at,
            "completed_date": self.completed_date,
            "notes": self.notes,
            "summary": self.summary
        }


class GroceryListGenerator:
    """
    Generates grocery lists from recipes.
    Orchestrates:
    1. Recipe selection
    2. Ingredient aggregation
    3. Allergen checking
    4. Pantry deduction
    5. Grocery list creation
    """
    
    def __init__(self, pantry_aggregator=None, allergen_checker=None, 
                 pantry_manager=None, unit_converter=None):
        """
        Initialize grocery list generator with dependencies.
        
        Args:
            pantry_aggregator: PantryAggregator instance
            allergen_checker: AllergenChecker instance
            pantry_manager: PantryManager instance
            unit_converter: UnitConverter class
        """
        self.aggregator = pantry_aggregator
        self.allergen_checker = allergen_checker
        self.pantry_manager = pantry_manager
        self.unit_converter = unit_converter
        
        self._grocery_lists: Dict[int, GroceryList] = {}
        self._next_id = 1
    
    def generate_list(self, user_id: int, recipes: List[Dict],
                     week_start_date: Optional[str] = None,
                     notes: Optional[str] = None) -> GroceryList:
        """
        Generate complete grocery list from recipes.
        
        Args:
            user_id: User creating list
            recipes: [{"recipe_id": int, "recipe_title": str, "ingredients": [...]}]
            week_start_date: ISO format date for week starting
            notes: Optional notes for the list
        
        Returns:
            Generated GroceryList
        """
        if not self.aggregator:
            raise ValueError("PantryAggregator not configured")
        
        # Step 1: Aggregate ingredients from all recipes
        aggregated = self.aggregator.aggregate_recipes(recipes)
        
        # Step 2: Get user's pantry and integrate
        if self.pantry_manager:
            user_pantry = self.pantry_manager.get_user_pantry(user_id)
            pantry_dict = {}
            for item in user_pantry:
                # Skip expired items
                if item.is_expired():
                    continue
                key = item.ingredient_name.lower()
                if key not in pantry_dict:
                    pantry_dict[key] = (item.amount, item.unit)
                else:
                    # Merge amounts (simplified - would convert units properly)
                    existing_amount, _ = pantry_dict[key]
                    pantry_dict[key] = (existing_amount + item.amount, item.unit)
            
            aggregated = self.aggregator.aggregate_with_pantry(aggregated, pantry_dict)
        
        # Step 3: Check for allergens
        allergen_flags = None
        if self.allergen_checker:
            ingredient_names = [a.ingredient_name for a in aggregated]
            allergen_flags = [self.allergen_checker.check_recipe(
                recipe.get("recipe_id"), 
                [ing["name"].lower() for ing in recipe.get("ingredients", [])]
            ) for recipe in recipes]
            # Convert to dict format
            allergen_flags = [
                {
                    "recipe_id": flag.recipe_id,
                    "allergen_matches": flag.allergen_matches,
                    "suggestions": flag.suggestions
                }
                for flag in allergen_flags
            ]
        
        # Step 4: Create grocery list items
        items = self.aggregator.create_grocery_list_items(aggregated, allergen_flags)
        
        # Step 5: Generate summary
        summary = self.aggregator.get_summary(aggregated)
        
        # Step 6: Create and store grocery list
        grocery_list = GroceryList(
            list_id=self._next_id,
            user_id=user_id,
            week_start_date=week_start_date or datetime.now().strftime("%Y-%m-%d"),
            items=items,
            created_at=datetime.now().isoformat(),
            notes=notes,
            summary=summary
        )
        
        self._grocery_lists[self._next_id] = grocery_list
        self._next_id += 1
        
        return grocery_list
    
    def get_list(self, list_id: int) -> Optional[GroceryList]:
        """Get specific grocery list."""
        return self._grocery_lists.get(list_id)
    
    def get_user_lists(self, user_id: int) -> List[GroceryList]:
        """Get all grocery lists for user."""
        return [gl for gl in self._grocery_lists.values() if gl.user_id == user_id]
    
    def update_item(self, list_id: int, item_index: int,
                   purchased: bool = None, purchased_amount: float = None,
                   purchased_unit: str = None, price: float = None,
                   store: str = None) -> Optional[GroceryList]:
        """
        Update grocery list item (mark purchased, add price, etc).
        
        Args:
            list_id: ID of grocery list
            item_index: Index of item in list
            purchased: Mark as purchased
            purchased_amount: Amount actually purchased
            purchased_unit: Unit of purchased amount
            price: Price paid
            store: Store purchased from
        
        Returns:
            Updated GroceryList or None if not found
        """
        if list_id not in self._grocery_lists:
            return None
        
        gl = self._grocery_lists[list_id]
        if item_index < 0 or item_index >= len(gl.items):
            return None
        
        item = gl.items[item_index]
        
        if purchased is not None:
            item["purchased"] = purchased
        if purchased_amount is not None:
            item["purchased_amount"] = purchased_amount
        if purchased_unit is not None:
            item["purchased_unit"] = purchased_unit
        if price is not None:
            item["purchased_price_total"] = price
        if store is not None:
            item["store_purchased_from"] = store
        
        return gl
    
    def remove_item(self, list_id: int, item_index: int) -> Optional[GroceryList]:
        """
        Remove item from grocery list (user changed mind).
        
        Args:
            list_id: ID of grocery list
            item_index: Index of item to remove
        
        Returns:
            Updated GroceryList or None
        """
        if list_id not in self._grocery_lists:
            return None
        
        gl = self._grocery_lists[list_id]
        if item_index < 0 or item_index >= len(gl.items):
            return None
        
        gl.items.pop(item_index)
        return gl
    
    def complete_list(self, list_id: int) -> Optional[GroceryList]:
        """
        Mark grocery list as completed.
        
        Args:
            list_id: ID of grocery list
        
        Returns:
            Updated GroceryList or None
        """
        if list_id not in self._grocery_lists:
            return None
        
        gl = self._grocery_lists[list_id]
        gl.completed_date = datetime.now().isoformat()
        return gl
    
    def get_items_needing_purchase(self, list_id: int) -> List[Dict]:
        """Get items where amount_to_purchase > 0."""
        gl = self.get_list(list_id)
        if not gl:
            return []
        
        return [item for item in gl.items if item.get("amount_to_purchase", 0) > 0]
    
    def get_items_by_store(self, list_id: int) -> Dict[str, List[Dict]]:
        """Group items by recommended store (for future price comparison)."""
        gl = self.get_list(list_id)
        if not gl:
            return {}
        
        by_store = {}
        for item in gl.items:
            store = item.get("store_purchased_from", "Not Specified")
            if store not in by_store:
                by_store[store] = []
            by_store[store].append(item)
        
        return by_store
    
    def estimate_total_cost(self, list_id: int) -> Optional[float]:
        """
        Estimate total cost (future feature - requires price data).
        
        Args:
            list_id: ID of grocery list
        
        Returns:
            Estimated total cost or None if no prices
        """
        gl = self.get_list(list_id)
        if not gl:
            return None
        
        total = 0
        has_price = False
        
        for item in gl.items:
            price = item.get("purchased_price_total")
            if price:
                total += price
                has_price = True
        
        return total if has_price else None
    
    def get_list_summary(self, list_id: int) -> Optional[Dict]:
        """Get summary statistics for grocery list."""
        gl = self.get_list(list_id)
        if not gl:
            return None
        
        total_items = len(gl.items)
        purchased_items = sum(1 for item in gl.items if item.get("purchased"))
        items_with_allergens = sum(1 for item in gl.items if item.get("allergen_flag"))
        total_cost = self.estimate_total_cost(list_id)
        
        return {
            "list_id": list_id,
            "user_id": gl.user_id,
            "created_at": gl.created_at,
            "week_start_date": gl.week_start_date,
            "total_items": total_items,
            "purchased_items": purchased_items,
            "items_remaining": total_items - purchased_items,
            "items_with_allergens": items_with_allergens,
            "estimated_cost": total_cost,
            "completed": gl.completed_date is not None
        }
