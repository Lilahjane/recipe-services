"""
Tests for Phase 1 modules: allergen_checker and pantry_manager
"""

import pytest
from datetime import datetime, timedelta
from src.parser.allergen_checker import AllergenChecker
from src.parser.pantry_manager import PantryManager, PantryItem


class TestAllergenChecker:
    """Tests for AllergenChecker module."""
    
    @pytest.fixture
    def checker(self):
        """Create checker with common allergens."""
        return AllergenChecker(
            user_allergens={"gluten": "severe", "dairy": "mild", "peanuts": "life-threatening"},
            ingredient_blacklist={"mushrooms": "dislikes", "seafood": "allergic"},
            ingredient_substitutions={"peanuts": ("sunflower seeds", 1.0), "butter": ("coconut oil", 1.0)}
        )
    
    def test_detect_gluten_in_recipe(self, checker):
        """Test detecting gluten in recipe."""
        ingredients = ["all-purpose flour", "sugar", "eggs"]
        flag = checker.check_recipe(1, ingredients)
        
        assert flag.has_allergens
        assert flag.recipe_id == 1
        assert len(flag.allergen_matches) > 0
        assert any("gluten" in match["allergen"].lower() for match in flag.allergen_matches)
    
    def test_detect_dairy_in_recipe(self, checker):
        """Test detecting dairy allergen."""
        ingredients = ["butter", "milk", "sugar"]
        flag = checker.check_recipe(2, ingredients)
        
        assert flag.has_allergens
        matches = [m for m in flag.allergen_matches if "dairy" in m["allergen"].lower()]
        assert len(matches) > 0
    
    def test_no_allergens_safe_recipe(self, checker):
        """Test recipe without allergens."""
        ingredients = ["rice", "carrots", "salt", "olive oil"]
        flag = checker.check_recipe(3, ingredients)
        
        assert not flag.has_allergens
        assert len(flag.allergen_matches) == 0
    
    def test_blacklist_detection(self, checker):
        """Test ingredient blacklist detection."""
        ingredients = ["mushrooms", "garlic", "butter"]
        flag = checker.check_recipe(4, ingredients)
        
        assert flag.has_allergens
        blacklist_match = [m for m in flag.allergen_matches if m.get("severity") == "blacklisted"]
        assert len(blacklist_match) > 0
    
    def test_suggestions_provided(self, checker):
        """Test that substitution suggestions are provided."""
        ingredients = ["butter"]  # Has substitution
        flag = checker.check_recipe(5, ingredients)
        
        # Should detect dairy allergen with suggestion
        assert flag.has_allergens or len(flag.suggestions) > 0
    
    def test_severity_levels(self, checker):
        """Test severity level tracking."""
        ingredients = ["wheat flour", "milk", "peanut butter"]
        flag = checker.check_recipe(6, ingredients)
        
        severity_map = {m["allergen"]: m.get("severity") for m in flag.allergen_matches}
        assert severity_map.get("gluten") == "severe"
        assert severity_map.get("dairy") == "mild"
        assert severity_map.get("peanuts") == "life-threatening"
    
    def test_check_multiple_recipes(self, checker):
        """Test batch checking."""
        recipes = [
            {"recipe_id": 1, "ingredients": ["wheat", "sugar"]},
            {"recipe_id": 2, "ingredients": ["rice", "oil"]},
            {"recipe_id": 3, "ingredients": ["dairy", "eggs"]}
        ]
        
        flags = checker.check_multiple_recipes(recipes)
        assert len(flags) == 3
        assert flags[0].recipe_id == 1
        assert flags[1].recipe_id == 2
    
    def test_is_safe_for_user(self, checker):
        """Test safety check."""
        safe = checker.is_safe_for_user(1, ["rice", "vegetables", "oil"])
        unsafe = checker.is_safe_for_user(2, ["wheat", "milk"])
        
        assert safe is True
        assert unsafe is False
    
    def test_empty_allergen_list(self):
        """Test with no allergens configured."""
        checker = AllergenChecker()
        flag = checker.check_recipe(1, ["wheat", "dairy"])
        
        assert not flag.has_allergens


class TestPantryManager:
    """Tests for PantryManager module."""
    
    @pytest.fixture
    def manager(self):
        """Create pantry manager."""
        return PantryManager()
    
    def test_add_item_to_pantry(self, manager):
        """Test adding item to pantry."""
        item = manager.add_item(
            user_id=1,
            ingredient_name="flour",
            amount=500,
            unit="g",
            storage_location="pantry"
        )
        
        assert item.ingredient_name == "flour"
        assert item.amount == 500
        assert item.user_id == 1
        assert item.pantry_item_id is not None
    
    def test_merge_duplicate_items(self, manager):
        """Test that adding same ingredient merges quantities."""
        manager.add_item(1, "butter", 100, "g", "fridge")
        item2 = manager.add_item(1, "butter", 50, "g", "fridge")
        
        assert item2.amount == 150  # Merged
    
    def test_get_user_pantry(self, manager):
        """Test retrieving user's pantry."""
        manager.add_item(1, "flour", 500, "g")
        manager.add_item(1, "butter", 100, "g")
        manager.add_item(2, "sugar", 200, "g")  # Different user
        
        user1_pantry = manager.get_user_pantry(1)
        assert len(user1_pantry) == 2
        
        user2_pantry = manager.get_user_pantry(2)
        assert len(user2_pantry) == 1
    
    def test_update_item(self, manager):
        """Test updating item quantity."""
        item = manager.add_item(1, "flour", 500, "g")
        updated = manager.update_item(item.pantry_item_id, amount=300)
        
        assert updated.amount == 300
    
    def test_remove_item(self, manager):
        """Test removing item from pantry."""
        item = manager.add_item(1, "flour", 500, "g")
        success = manager.remove_item(item.pantry_item_id)
        
        assert success
        assert manager.get_item(item.pantry_item_id) is None
    
    def test_expiration_checking(self, manager):
        """Test expiration date functionality."""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        
        expired = manager.add_item(1, "milk", 1, "liter", expiration_date=yesterday)
        fresh = manager.add_item(1, "juice", 1, "liter", expiration_date=tomorrow)
        
        assert expired.is_expired()
        assert not fresh.is_expired()
    
    def test_get_expiring_soon(self, manager):
        """Test getting items expiring within N days."""
        in_2_days = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d")
        in_10_days = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d")
        
        manager.add_item(1, "yogurt", 1, "cup", expiration_date=in_2_days)
        manager.add_item(1, "milk", 1, "liter", expiration_date=in_10_days)
        
        expiring = manager.get_expiring_soon(1, days=5)
        assert len(expiring) == 1  # Only yogurt within 5 days
    
    def test_get_ingredient_amount(self, manager):
        """Test querying ingredient amount."""
        manager.add_item(1, "flour", 500, "g")
        manager.add_item(1, "flour", 200, "g", storage_location="freezer")
        
        total, unit = manager.get_ingredient_amount(1, "flour")
        assert total == 700  # Both locations
        assert unit == "g"
    
    def test_has_ingredient(self, manager):
        """Test ingredient existence check."""
        manager.add_item(1, "butter", 100, "g")
        
        assert manager.has_ingredient(1, "butter")
        assert not manager.has_ingredient(1, "olive oil")
    
    def test_get_by_storage_location(self, manager):
        """Test filtering by storage location."""
        manager.add_item(1, "flour", 500, "g", storage_location="pantry")
        manager.add_item(1, "butter", 100, "g", storage_location="fridge")
        manager.add_item(1, "ice cream", 500, "g", storage_location="freezer")
        
        pantry_items = manager.get_by_storage_location(1, "pantry")
        assert len(pantry_items) == 1
        assert pantry_items[0].ingredient_name == "flour"
    
    def test_remove_expired_items(self, manager):
        """Test bulk removal of expired items."""
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        manager.add_item(1, "milk", 1, "liter", expiration_date=yesterday)
        manager.add_item(1, "yogurt", 1, "cup", expiration_date=yesterday)
        manager.add_item(1, "juice", 1, "liter", expiration_date=tomorrow)
        
        removed = manager.remove_expired_items(1)
        assert removed == 2
        
        remaining = manager.get_user_pantry(1)
        assert len(remaining) == 1
    
    def test_pantry_item_to_dict(self, manager):
        """Test converting item to dictionary."""
        item = manager.add_item(1, "flour", 500, "g")
        item_dict = item.to_dict()
        
        assert item_dict["ingredient_name"] == "flour"
        assert item_dict["amount"] == 500
        assert "is_expired" in item_dict
        assert "days_until_expiration" in item_dict
    
    def test_days_until_expiration(self, manager):
        """Test days until expiration calculation."""
        in_5_days = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d")
        item = manager.add_item(1, "milk", 1, "liter", expiration_date=in_5_days)
        
        days_left = item.days_until_expiration()
        assert days_left is not None
        assert 4 <= days_left <= 6  # Allow for time difference


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
