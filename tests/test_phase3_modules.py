"""
Tests for Phase 3 modules: price_comparator, recipe_meal_planner, and ingredient_database_manager
"""

import pytest
from datetime import datetime, timedelta
from src.parser.price_comparator import PriceComparator, PricePoint
from src.pipeline.recipe_meal_planner import RecipeMealPlanner
from src.parser.ingredient_database_manager import IngredientDatabaseManager


class TestPriceComparator:
    """Tests for PriceComparator module."""
    
    @pytest.fixture
    def comparator(self):
        """Create price comparator with sample data."""
        comp = PriceComparator()
        
        # Add sample prices
        comp.add_price("flour", "Walmart", "5 lb", 3.50)
        comp.add_price("flour", "Target", "5 lb", 3.99)
        comp.add_price("flour", "Whole Foods", "5 lb", 5.99)
        comp.add_price("butter", "Walmart", "1 lb", 4.50)
        comp.add_price("butter", "Kroger", "1 lb", 4.25, coupon_code="SAVE20", coupon_discount_percent=20)
        
        return comp
    
    def test_add_price(self, comparator):
        """Test adding price."""
        pp = comparator.add_price("sugar", "Walmart", "2 lb", 2.50)
        
        assert pp.ingredient_name == "sugar"
        assert pp.store_name == "Walmart"
        assert pp.price == 2.50
    
    def test_get_prices_for_ingredient(self, comparator):
        """Test retrieving all prices for ingredient."""
        prices = comparator.get_prices_for_ingredient("flour")
        
        assert len(prices) >= 3
        assert all(p.ingredient_name == "flour" for p in prices)
    
    def test_find_best_price(self, comparator):
        """Test finding cheapest price."""
        best = comparator.find_best_price("flour")
        
        assert best is not None
        assert best.store_name == "Walmart"  # Cheapest
        assert best.price == 3.50
    
    def test_compare_stores(self, comparator):
        """Test comparing prices across stores."""
        comparison = comparator.compare_stores("flour")
        
        assert "Walmart" in comparison
        assert "Target" in comparison
        assert comparison["Walmart"] < comparison["Target"]
    
    def test_coupon_application(self, comparator):
        """Test coupon discount calculation."""
        pp = comparator.find_best_price("butter")  # Should find Kroger with coupon
        
        effective = pp.effective_price
        expected = 4.25 * 0.8  # 20% off
        assert abs(effective - expected) < 0.01
    
    def test_estimate_grocery_list_cost(self, comparator):
        """Test estimating total grocery list cost."""
        items = [
            {
                "ingredient_name": "flour",
                "amount_to_purchase": 5,
                "unit": "lb"
            },
            {
                "ingredient_name": "butter",
                "amount_to_purchase": 1,
                "unit": "lb"
            }
        ]
        
        estimate = comparator.estimate_grocery_list_cost(items, preferred_store="Walmart")
        
        assert estimate["total_cost"] > 0
        assert len(estimate["by_item"]) > 0
    
    def test_get_cheapest_store_for_list(self, comparator):
        """Test finding cheapest store for entire list."""
        items = [
            {"ingredient_name": "flour", "amount_to_purchase": 5, "unit": "lb"},
            {"ingredient_name": "butter", "amount_to_purchase": 1, "unit": "lb"}
        ]
        
        result = comparator.get_cheapest_store_for_list(items)
        
        assert result is not None
        store, cost = result
        # Kroger has butter with 20% coupon which makes it cheapest overall
        assert store in ["Walmart", "Kroger"]  # One of these should be cheapest
    
    def test_snap_eligible_filtering(self, comparator):
        """Test filtering by SNAP eligibility."""
        comparator.add_price("rice", "Walmart", "2 lb", 1.99, snap_eligible=True)
        comparator.add_price("steak", "Walmart", "1 lb", 9.99, snap_eligible=False)
        
        snap_items = comparator.get_snap_eligible_items()
        snap_ingredient_names = [p["ingredient_name"] for p in snap_items]
        
        assert any(name == "rice" for name in snap_ingredient_names)
        assert not any(name == "steak" for name in snap_ingredient_names)
    
    def test_batch_add_prices(self, comparator):
        """Test adding multiple prices at once."""
        prices = [
            {"ingredient_name": "onion", "store_name": "Walmart", "unit_size": "3 lb", "price": 1.50},
            {"ingredient_name": "garlic", "store_name": "Walmart", "unit_size": "1 bulb", "price": 0.50}
        ]
        
        results = comparator.batch_add_prices(prices)
        assert len(results) == 2


class TestRecipeMealPlanner:
    """Tests for RecipeMealPlanner module."""
    
    @pytest.fixture
    def planner(self):
        """Create meal planner."""
        return RecipeMealPlanner()
    
    def test_create_meal_plan(self, planner):
        """Test creating new meal plan."""
        plan = planner.create_meal_plan(user_id=1)
        
        assert plan.user_id == 1
        assert plan.plan_id is not None
        assert len(plan.entries) == 0
    
    def test_add_recipe_to_plan(self, planner):
        """Test adding recipe to plan."""
        plan = planner.create_meal_plan(1)
        
        updated = planner.add_recipe_to_plan(
            plan_id=plan.plan_id,
            recipe_id=1,
            recipe_title="Pasta",
            planned_date="2025-11-20",
            servings=2,
            meal_type="dinner"
        )
        
        assert len(updated.entries) == 1
        assert updated.entries[0].recipe_title == "Pasta"
    
    def test_get_day_meals(self, planner):
        """Test getting meals for specific day."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Breakfast", "2025-11-20", meal_type="breakfast")
        planner.add_recipe_to_plan(plan.plan_id, 2, "Lunch", "2025-11-20", meal_type="lunch")
        planner.add_recipe_to_plan(plan.plan_id, 3, "Dinner", "2025-11-21", meal_type="dinner")
        
        day_meals = planner.get_day_meals(plan.plan_id, "2025-11-20")
        assert len(day_meals) == 2
    
    def test_mark_recipe_cooked(self, planner):
        """Test marking recipe as cooked."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20")
        
        updated = planner.mark_recipe_cooked(plan.plan_id, 1)
        assert updated.entries[0].cooked is True
        assert updated.entries[0].cooked_at is not None
    
    def test_get_uncooked_meals(self, planner):
        """Test getting uncooked meals."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20")
        planner.add_recipe_to_plan(plan.plan_id, 2, "Rice", "2025-11-21")
        
        planner.mark_recipe_cooked(plan.plan_id, 1)
        
        uncooked = planner.get_uncooked_meals(plan.plan_id)
        assert len(uncooked) == 1
        assert uncooked[0].recipe_id == 2
    
    def test_remove_recipe_from_plan(self, planner):
        """Test removing recipe from plan."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20")
        planner.add_recipe_to_plan(plan.plan_id, 2, "Rice", "2025-11-20")
        
        updated = planner.remove_recipe_from_plan(plan.plan_id, 1)
        assert len(updated.entries) == 1
        assert updated.entries[0].recipe_id == 2
    
    def test_get_recipes_for_week(self, planner):
        """Test getting all recipes for grocery list."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20", servings=2)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-21", servings=2)  # Repeat
        planner.add_recipe_to_plan(plan.plan_id, 2, "Rice", "2025-11-22", servings=1)
        
        recipes = planner.get_recipes_for_week(plan.plan_id)
        assert len(recipes) == 2
        
        pasta = next(r for r in recipes if r["recipe_id"] == 1)
        assert pasta["servings"] == 4  # 2 + 2
    
    def test_get_cooking_schedule(self, planner):
        """Test getting schedule by date."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20")
        planner.add_recipe_to_plan(plan.plan_id, 2, "Rice", "2025-11-21")
        
        schedule = planner.get_cooking_schedule(plan.plan_id)
        assert "2025-11-20" in schedule
        assert "2025-11-21" in schedule
        assert len(schedule["2025-11-20"]) == 1
    
    def test_plan_statistics(self, planner):
        """Test getting plan statistics."""
        plan = planner.create_meal_plan(1)
        planner.add_recipe_to_plan(plan.plan_id, 1, "Pasta", "2025-11-20", meal_type="dinner")
        planner.add_recipe_to_plan(plan.plan_id, 2, "Rice", "2025-11-21", meal_type="dinner")
        planner.add_recipe_to_plan(plan.plan_id, 3, "Eggs", "2025-11-22", meal_type="breakfast")
        
        planner.mark_recipe_cooked(plan.plan_id, 1)
        
        stats = planner.get_plan_statistics(plan.plan_id)
        assert stats["total_meals"] == 3
        assert stats["meals_cooked"] == 1
        assert stats["meals_remaining"] == 2


class TestIngredientDatabaseManager:
    """Tests for IngredientDatabaseManager module."""
    
    @pytest.fixture
    def manager(self):
        """Create ingredient database manager."""
        return IngredientDatabaseManager()
    
    def test_get_common_ingredient(self, manager):
        """Test retrieving pre-loaded ingredient."""
        flour = manager.get_by_canonical_name("all-purpose flour")
        
        assert flour is not None
        assert flour.category == "baking"
        assert "gluten" in flour.known_allergens
    
    def test_create_ingredient(self, manager):
        """Test creating new ingredient."""
        ing = manager.create_ingredient(
            canonical_name="coconut milk",
            category="dairy",
            aliases=["canned coconut milk"],
            known_allergens=["tree nuts"],
            snap_eligible=True
        )
        
        assert ing.canonical_name == "coconut milk"
        assert ing.category == "dairy"
    
    def test_get_by_alias(self, manager):
        """Test finding by alias."""
        butter = manager.get_by_alias("unsalted butter")
        
        assert butter is not None
        assert butter.canonical_name == "butter"
    
    def test_find_ingredient_fuzzy(self, manager):
        """Test fuzzy matching."""
        result = manager.find_ingredient("wheat flour")
        
        assert result is not None
        # Should match "all-purpose flour"
    
    def test_add_allergen(self, manager):
        """Test adding allergen to ingredient."""
        milk = manager.get_by_canonical_name("milk")
        manager.add_allergen("milk", "lactose")
        
        assert "lactose" in milk.known_allergens
    
    def test_get_ingredients_by_category(self, manager):
        """Test filtering by category."""
        baking = manager.get_ingredients_by_category("baking")
        
        assert len(baking) > 0
        assert all(ing.category == "baking" for ing in baking)
    
    def test_get_allergen_ingredients(self, manager):
        """Test finding ingredients with allergen."""
        gluten_items = manager.get_allergen_ingredients("gluten")
        
        assert len(gluten_items) > 0
        assert any(ing.canonical_name == "all-purpose flour" for ing in gluten_items)
    
    def test_get_snap_eligible_ingredients(self, manager):
        """Test getting SNAP-eligible items."""
        snap_items = manager.get_snap_eligible_ingredients()
        
        assert len(snap_items) > 0
        assert all(ing.snap_eligible for ing in snap_items)
    
    def test_search_ingredients(self, manager):
        """Test searching ingredients."""
        results = manager.search_ingredients("butter")
        
        assert len(results) > 0
        assert any(ing.canonical_name == "butter" for ing in results)
    
    def test_batch_create(self, manager):
        """Test creating multiple ingredients."""
        ingredients = [
            {"canonical_name": "lemon", "category": "produce"},
            {"canonical_name": "lime", "category": "produce"}
        ]
        
        results = manager.batch_create(ingredients)
        assert len(results) == 2
    
    def test_get_statistics(self, manager):
        """Test database statistics."""
        stats = manager.get_statistics()
        
        assert stats["total_ingredients"] > 0
        assert "by_category" in stats
        assert stats["snap_eligible"] >= 0
    
    def test_add_alias(self, manager):
        """Test adding alias to ingredient."""
        manager.add_alias("butter", "margarine alternative")
        
        result = manager.get_by_alias("margarine alternative")
        assert result is not None
        assert result.canonical_name == "butter"
    
    def test_remove_alias(self, manager):
        """Test removing alias."""
        manager.add_alias("milk", "fresh milk")
        manager.remove_alias("milk", "fresh milk")
        
        result = manager.get_by_alias("fresh milk")
        assert result is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
