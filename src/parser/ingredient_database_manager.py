"""
Ingredient Database Manager Module
Maintains master ingredient database.
Tracks aliases, allergens, SNAP eligibility, and nutritional info.
"""

from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict
import json


@dataclass
class IngredientMaster:
    """Master ingredient record."""
    ingredient_id: Optional[int]
    canonical_name: str  # normalized, lowercase
    category: str  # baking, produce, meat, dairy, spices, etc.
    aliases: List[str]  # other names for this ingredient
    known_allergens: List[str]  # allergens present
    common_units: List[str]  # usual units (g, cup, oz, etc.)
    shelf_life_days: Optional[int]  # typical storage time
    snap_eligible: Optional[bool]  # eligible for SNAP/food stamps
    density_g_per_cup: Optional[float]  # for volume conversions
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return asdict(self)


class IngredientDatabaseManager:
    """
    Maintains master ingredient database.
    Handles aliases, allergens, SNAP, and nutritional data.
    """
    
    def __init__(self):
        """Initialize ingredient database."""
        self._ingredients: Dict[int, IngredientMaster] = {}
        self._next_id = 1
        self._canonical_name_index: Dict[str, int] = {}  # for quick lookup
        self._alias_index: Dict[str, int] = {}  # alias -> ingredient_id
        
        # Pre-populate with common ingredients
        self._init_common_ingredients()
    
    def _init_common_ingredients(self):
        """Initialize with common ingredients."""
        common = [
            {
                "canonical_name": "all-purpose flour",
                "category": "baking",
                "aliases": ["AP flour", "flour", "wheat flour"],
                "known_allergens": ["gluten", "wheat"],
                "common_units": ["g", "cup", "oz"],
                "shelf_life_days": 365,
                "snap_eligible": True,
                "density_g_per_cup": 125
            },
            {
                "canonical_name": "butter",
                "category": "dairy",
                "aliases": ["unsalted butter", "salted butter"],
                "known_allergens": ["dairy", "milk"],
                "common_units": ["g", "oz", "tbsp"],
                "shelf_life_days": 120,
                "snap_eligible": True,
                "density_g_per_cup": 227
            },
            {
                "canonical_name": "milk",
                "category": "dairy",
                "aliases": ["whole milk", "skim milk", "2% milk"],
                "known_allergens": ["dairy", "milk"],
                "common_units": ["ml", "cup", "fl oz"],
                "shelf_life_days": 7,
                "snap_eligible": True,
                "density_g_per_cup": 240
            },
            {
                "canonical_name": "eggs",
                "category": "proteins",
                "aliases": ["egg"],
                "known_allergens": ["eggs"],
                "common_units": ["count", "g"],
                "shelf_life_days": 30,
                "snap_eligible": True,
                "density_g_per_cup": 243
            },
            {
                "canonical_name": "sugar",
                "category": "baking",
                "aliases": ["granulated sugar", "white sugar"],
                "known_allergens": [],
                "common_units": ["g", "cup", "tbsp"],
                "shelf_life_days": None,
                "snap_eligible": True,
                "density_g_per_cup": 200
            },
            {
                "canonical_name": "olive oil",
                "category": "oils",
                "aliases": ["extra virgin olive oil", "cooking oil"],
                "known_allergens": [],
                "common_units": ["ml", "cup", "tbsp"],
                "shelf_life_days": 730,
                "snap_eligible": True,
                "density_g_per_cup": 214
            },
            {
                "canonical_name": "peanuts",
                "category": "nuts",
                "aliases": ["peanut", "groundnuts"],
                "known_allergens": ["peanuts", "tree nuts"],
                "common_units": ["g", "cup", "oz"],
                "shelf_life_days": 180,
                "snap_eligible": False,  # Often not covered
                "density_g_per_cup": 150
            },
            {
                "canonical_name": "tomato",
                "category": "produce",
                "aliases": ["tomatoes", "cherry tomato"],
                "known_allergens": [],
                "common_units": ["count", "g"],
                "shelf_life_days": 7,
                "snap_eligible": True,
                "density_g_per_cup": 180
            },
            {
                "canonical_name": "garlic",
                "category": "produce",
                "aliases": ["garlic clove", "garlic bulb"],
                "known_allergens": [],
                "common_units": ["count", "g", "tbsp"],
                "shelf_life_days": 180,
                "snap_eligible": True,
                "density_g_per_cup": 150
            },
        ]
        
        for ing_data in common:
            self.create_ingredient(**ing_data)
    
    def create_ingredient(self, canonical_name: str, category: str,
                         aliases: List[str] = None, known_allergens: List[str] = None,
                         common_units: List[str] = None, shelf_life_days: Optional[int] = None,
                         snap_eligible: Optional[bool] = None,
                         density_g_per_cup: Optional[float] = None) -> IngredientMaster:
        """
        Create new master ingredient record.
        
        Args:
            canonical_name: Normalized name (lowercase)
            category: Category (baking, produce, dairy, etc.)
            aliases: List of alternative names
            known_allergens: List of allergens present
            common_units: Typical units for measurement
            shelf_life_days: Days the ingredient typically lasts
            snap_eligible: Whether SNAP covers this item
            density_g_per_cup: Density for volume conversion
        
        Returns:
            Created IngredientMaster
        """
        canonical_name = canonical_name.lower().strip()
        
        # Check if already exists
        if canonical_name in self._canonical_name_index:
            return self._ingredients[self._canonical_name_index[canonical_name]]
        
        ingredient = IngredientMaster(
            ingredient_id=self._next_id,
            canonical_name=canonical_name,
            category=category.lower(),
            aliases=aliases or [],
            known_allergens=known_allergens or [],
            common_units=common_units or ["g", "cup"],
            shelf_life_days=shelf_life_days,
            snap_eligible=snap_eligible,
            density_g_per_cup=density_g_per_cup
        )
        
        self._ingredients[self._next_id] = ingredient
        self._canonical_name_index[canonical_name] = self._next_id
        
        # Add to alias index
        for alias in (aliases or []):
            self._alias_index[alias.lower()] = self._next_id
        
        self._next_id += 1
        return ingredient
    
    def get_by_canonical_name(self, name: str) -> Optional[IngredientMaster]:
        """Get ingredient by canonical name."""
        name = name.lower().strip()
        ing_id = self._canonical_name_index.get(name)
        return self._ingredients.get(ing_id) if ing_id else None
    
    def get_by_alias(self, alias: str) -> Optional[IngredientMaster]:
        """Get ingredient by alias."""
        alias = alias.lower().strip()
        ing_id = self._alias_index.get(alias)
        return self._ingredients.get(ing_id) if ing_id else None
    
    def find_ingredient(self, name: str) -> Optional[IngredientMaster]:
        """
        Find ingredient by name (tries exact then aliases).
        
        Args:
            name: Name to search for
        
        Returns:
            IngredientMaster or None
        """
        # Try exact match
        result = self.get_by_canonical_name(name)
        if result:
            return result
        
        # Try alias
        result = self.get_by_alias(name)
        if result:
            return result
        
        # Try fuzzy match (contains)
        name_lower = name.lower().strip()
        for ing in self._ingredients.values():
            if name_lower in ing.canonical_name or ing.canonical_name in name_lower:
                return ing
            for alias in ing.aliases:
                if name_lower in alias.lower() or alias.lower() in name_lower:
                    return ing
        
        return None
    
    def add_alias(self, canonical_name: str, alias: str) -> Optional[IngredientMaster]:
        """Add alias to existing ingredient."""
        ingredient = self.get_by_canonical_name(canonical_name)
        if not ingredient:
            return None
        
        alias = alias.lower().strip()
        if alias not in ingredient.aliases:
            ingredient.aliases.append(alias)
        
        self._alias_index[alias] = ingredient.ingredient_id
        return ingredient
    
    def remove_alias(self, canonical_name: str, alias: str) -> Optional[IngredientMaster]:
        """Remove alias from ingredient."""
        ingredient = self.get_by_canonical_name(canonical_name)
        if not ingredient:
            return None
        
        alias = alias.lower().strip()
        if alias in ingredient.aliases:
            ingredient.aliases.remove(alias)
            if alias in self._alias_index:
                del self._alias_index[alias]
        
        return ingredient
    
    def add_allergen(self, canonical_name: str, allergen: str) -> Optional[IngredientMaster]:
        """Add allergen to ingredient."""
        ingredient = self.get_by_canonical_name(canonical_name)
        if not ingredient:
            return None
        
        allergen = allergen.lower().strip()
        if allergen not in ingredient.known_allergens:
            ingredient.known_allergens.append(allergen)
        
        return ingredient
    
    def get_ingredients_by_category(self, category: str) -> List[IngredientMaster]:
        """Get all ingredients in category."""
        category = category.lower()
        return [ing for ing in self._ingredients.values() if ing.category == category]
    
    def get_allergen_ingredients(self, allergen: str) -> List[IngredientMaster]:
        """Get all ingredients containing specific allergen."""
        allergen = allergen.lower()
        return [ing for ing in self._ingredients.values() 
               if allergen in ing.known_allergens]
    
    def get_snap_eligible_ingredients(self) -> List[IngredientMaster]:
        """Get all SNAP-eligible ingredients."""
        return [ing for ing in self._ingredients.values() if ing.snap_eligible]
    
    def search_ingredients(self, query: str) -> List[IngredientMaster]:
        """Search ingredients by name."""
        query = query.lower().strip()
        results = []
        
        for ing in self._ingredients.values():
            if query in ing.canonical_name:
                results.append(ing)
            elif any(query in alias for alias in ing.aliases):
                results.append(ing)
        
        return results
    
    def batch_create(self, ingredients: List[Dict]) -> List[IngredientMaster]:
        """
        Create multiple ingredients at once.
        
        Args:
            ingredients: List of ingredient dicts
        
        Returns:
            List of created IngredientMaster objects
        """
        result = []
        for ing_data in ingredients:
            ing = self.create_ingredient(**ing_data)
            result.append(ing)
        return result
    
    def get_all_ingredients(self) -> List[IngredientMaster]:
        """Get all ingredients in database."""
        return list(self._ingredients.values())
    
    def get_statistics(self) -> Dict:
        """Get database statistics."""
        by_category = {}
        for ing in self._ingredients.values():
            by_category[ing.category] = by_category.get(ing.category, 0) + 1
        
        snap_count = sum(1 for ing in self._ingredients.values() if ing.snap_eligible)
        with_allergens = sum(1 for ing in self._ingredients.values() 
                           if ing.known_allergens)
        
        return {
            "total_ingredients": len(self._ingredients),
            "by_category": by_category,
            "snap_eligible": snap_count,
            "with_known_allergens": with_allergens,
            "total_aliases": sum(len(ing.aliases) for ing in self._ingredients.values())
        }
