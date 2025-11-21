"""
Allergen Checker Module
Flags recipes containing user allergens and suggests alternatives.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class AllergenFlag:
    """Result of allergen checking for a recipe."""
    recipe_id: int
    has_allergens: bool
    allergen_matches: List[Dict]  # [{"allergen": "peanuts", "ingredients": ["peanut oil"], "severity": "severe"}]
    suggestions: List[Dict]  # [{"ingredient": "peanut oil", "alternative": "coconut oil"}]
    

class AllergenChecker:
    """
    Checks recipes against user allergen list and ingredient blacklist.
    Suggests alternatives based on user's substitution preferences.
    """
    
    def __init__(self, user_allergens: Dict[str, str] = None, 
                 ingredient_blacklist: Dict[str, str] = None,
                 ingredient_substitutions: Dict[str, Tuple[str, float]] = None):
        """
        Initialize allergen checker with user preferences.
        
        Args:
            user_allergens: {allergen_name: severity} e.g., {"gluten": "severe", "dairy": "mild"}
            ingredient_blacklist: {ingredient_name: reason} e.g., {"mushrooms": "dislikes"}
            ingredient_substitutions: {original: (substitute, ratio)} e.g., {"butter": ("coconut oil", 1.0)}
        """
        self.user_allergens = user_allergens or {}
        self.ingredient_blacklist = ingredient_blacklist or {}
        self.ingredient_substitutions = ingredient_substitutions or {}
        
        # Map common allergens to ingredient keywords
        self.allergen_patterns = {
            "gluten": ["wheat", "flour", "bread", "pasta", "gluten"],
            "dairy": ["milk", "cheese", "butter", "cream", "yogurt", "lactose"],
            "peanuts": ["peanut", "arachis"],
            "tree nuts": ["almond", "walnut", "cashew", "pecan", "hazelnut", "macadamia", "pistachio", "pine nut"],
            "sesame": ["sesame", "tahini"],
            "soy": ["soy", "tofu", "edamame", "soybean"],
            "fish": ["salmon", "tuna", "cod", "trout", "anchovy", "herring"],
            "shellfish": ["shrimp", "crab", "lobster", "oyster", "clam", "mussel", "scallop"],
            "eggs": ["egg", "eggs"],
            "mustard": ["mustard"],
        }
    
    def check_recipe(self, recipe_id: int, recipe_ingredients: List[str]) -> AllergenFlag:
        """
        Check if recipe contains any user allergens.
        
        Args:
            recipe_id: ID of recipe to check
            recipe_ingredients: List of ingredient names (normalized, lowercase)
        
        Returns:
            AllergenFlag with matches and suggestions
        """
        allergen_matches = []
        suggestions = []
        
        # Normalize ingredients for comparison
        normalized_ingredients = [ing.lower() for ing in recipe_ingredients]
        
        # Check user allergens
        for allergen, severity in self.user_allergens.items():
            allergen_lower = allergen.lower()
            patterns = self.allergen_patterns.get(allergen_lower, [allergen_lower])
            
            matched_ingredients = []
            for ingredient in normalized_ingredients:
                for pattern in patterns:
                    if pattern.lower() in ingredient:
                        matched_ingredients.append(ingredient)
                        break
            
            if matched_ingredients:
                allergen_matches.append({
                    "allergen": allergen,
                    "severity": severity,
                    "matched_ingredients": matched_ingredients
                })
        
        # Check ingredient blacklist
        blacklisted_found = []
        for ingredient in normalized_ingredients:
            for blacklisted, reason in self.ingredient_blacklist.items():
                if blacklisted.lower() in ingredient:
                    blacklisted_found.append({
                        "ingredient": ingredient,
                        "reason": reason,
                        "suggested_alternative": self.ingredient_substitutions.get(
                            blacklisted, (None, None)
                        )[0]
                    })
                    break
        
        if blacklisted_found:
            allergen_matches.extend([
                {
                    "allergen": item["ingredient"],
                    "severity": "blacklisted",
                    "reason": item["reason"],
                    "matched_ingredients": [item["ingredient"]]
                }
                for item in blacklisted_found
            ])
            
            suggestions.extend([
                {
                    "ingredient": item["ingredient"],
                    "reason": item["reason"],
                    "alternative": item["suggested_alternative"]
                }
                for item in blacklisted_found
                if item["suggested_alternative"]
            ])
        
        # Generate substitution suggestions
        for match in allergen_matches:
            for matched_ing in match.get("matched_ingredients", []):
                matched_ing_lower = matched_ing.lower()
                # Check exact match first
                if matched_ing_lower in self.ingredient_substitutions:
                    alternative, ratio = self.ingredient_substitutions[matched_ing_lower]
                    suggestions.append({
                        "ingredient": matched_ing,
                        "alternative": alternative,
                        "conversion_ratio": ratio
                    })
                else:
                    # Check for partial matches (e.g., "peanut" in "peanut oil")
                    for sub_ing, (alternative, ratio) in self.ingredient_substitutions.items():
                        if sub_ing.lower() in matched_ing_lower or matched_ing_lower in sub_ing.lower():
                            suggestions.append({
                                "ingredient": matched_ing,
                                "alternative": alternative,
                                "conversion_ratio": ratio
                            })
                            break
        
        return AllergenFlag(
            recipe_id=recipe_id,
            has_allergens=len(allergen_matches) > 0,
            allergen_matches=allergen_matches,
            suggestions=suggestions
        )
    
    def check_multiple_recipes(self, recipes: List[Dict]) -> List[AllergenFlag]:
        """
        Check multiple recipes at once.
        
        Args:
            recipes: List of {"recipe_id": int, "ingredients": [str]}
        
        Returns:
            List of AllergenFlag objects
        """
        return [
            self.check_recipe(recipe["recipe_id"], recipe["ingredients"])
            for recipe in recipes
        ]
    
    def get_severity_level(self, allergen: str) -> Optional[str]:
        """Get severity level for an allergen."""
        return self.user_allergens.get(allergen.lower())
    
    def is_safe_for_user(self, recipe_id: int, recipe_ingredients: List[str]) -> bool:
        """
        Check if recipe is completely safe (no allergens or blacklist items).
        """
        flag = self.check_recipe(recipe_id, recipe_ingredients)
        return not flag.has_allergens
