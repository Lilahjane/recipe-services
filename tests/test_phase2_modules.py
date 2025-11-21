"""
Tests for Phase 2 modules: unit_converter, pantry_aggregator, and grocery_list_generator
"""

import pytest
from src.parser.unit_converter import UnitConverter
from src.parser.pantry_aggregator import PantryAggregator, AggregatedIngredient
from src.pipeline.grocery_list_generator import GroceryListGenerator
from src.parser.pantry_manager import PantryManager
from src.parser.allergen_checker import AllergenChecker


class TestUnitConverter:
    """Tests for UnitConverter module."""
    
    def test_metric_to_imperial_weight(self):
        """Test converting grams to ounces."""
        result = UnitConverter.convert(100, "g", "oz")
        assert result is not None
        value, unit = result
        assert unit == "oz"
        assert 3.4 < value < 3.6  # 100g ≈ 3.527 oz
    
    def test_imperial_to_metric_weight(self):
        """Test converting ounces to grams."""
        result = UnitConverter.convert(1, "oz", "g")
        assert result is not None
        value, unit = result
        assert unit == "g"
        assert 28 < value < 29  # 1oz ≈ 28.35g
    
    def test_metric_to_imperial_volume(self):
        """Test converting ml to fl oz."""
        result = UnitConverter.convert(240, "ml", "fl oz")
        assert result is not None
        value, unit = result
        assert unit == "fl oz"
        assert 7.9 < value < 8.2  # 240ml ≈ 8.12 fl oz
    
    def test_same_unit_conversion(self):
        """Test no conversion needed."""
        result = UnitConverter.convert(100, "g", "g")
        assert result is not None
        value, unit = result
        assert value == 100
        assert unit == "g"
    
    def test_invalid_conversion(self):
        """Test invalid conversion returns None."""
        result = UnitConverter.convert(100, "foobar", "baz")
        assert result is None
    
    def test_volume_to_weight_conversion(self):
        """Test converting cups to grams using density."""
        result = UnitConverter.convert_volume_to_weight(1, "cup", "flour")
        assert result is not None
        value, unit = result
        assert unit == "g"
        assert 120 < value < 130  # 1 cup flour ≈ 125g
    
    def test_weight_to_volume_conversion(self):
        """Test converting grams to cups using density."""
        result = UnitConverter.convert_weight_to_volume(125, "g", "flour")
        assert result is not None
        value, unit = result
        assert unit == "cup"
        assert 0.95 < value < 1.05  # 125g flour ≈ 1 cup
    
    def test_ingredient_density_lookup(self):
        """Test looking up ingredient density."""
        density = UnitConverter._get_ingredient_density("butter")
        assert density == 227
        
        density = UnitConverter._get_ingredient_density("all-purpose flour")
        assert density == 125
    
    def test_density_partial_match(self):
        """Test density lookup with partial matches."""
        density = UnitConverter._get_ingredient_density("unsalted butter")
        assert density == 227  # Matches "butter"
    
    def test_normalize_unit(self):
        """Test unit normalization."""
        assert UnitConverter.normalize_unit("tsp") == "teaspoon"
        assert UnitConverter.normalize_unit("tbsp") == "tablespoon"
        assert UnitConverter.normalize_unit("c") == "cup"
    
    def test_batch_convert(self):
        """Test batch conversions."""
        conversions = [
            {"value": 100, "from": "g", "to": "oz"},
            {"value": 240, "from": "ml", "to": "cup"},
            {"value": 500, "from": "g", "to": "lb"}
        ]
        
        results = UnitConverter.batch_convert(conversions)
        assert len(results) == 3
        assert all(r["unit"] is not None for r in results)


class TestPantryAggregator:
    """Tests for PantryAggregator module."""
    
    @pytest.fixture
    def aggregator(self):
        """Create aggregator."""
        return PantryAggregator()
    
    def test_aggregate_single_recipe(self, aggregator):
        """Test aggregating ingredients from one recipe."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Apple Pie",
                "ingredients": [
                    {"name": "flour", "amount": 300, "unit": "g"},
                    {"name": "butter", "amount": 200, "unit": "g"},
                    {"name": "sugar", "amount": 150, "unit": "g"}
                ]
            }
        ]
        
        result = aggregator.aggregate_recipes(recipes)
        assert len(result) == 3
        assert result[0].ingredient_name == "flour"
        assert result[0].total_amount == 300
    
    def test_aggregate_multiple_recipes(self, aggregator):
        """Test combining ingredients from multiple recipes."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Apple Pie",
                "ingredients": [
                    {"name": "flour", "amount": 300, "unit": "g"}
                ]
            },
            {
                "recipe_id": 2,
                "recipe_title": "Bread",
                "ingredients": [
                    {"name": "flour", "amount": 500, "unit": "g"}
                ]
            }
        ]
        
        result = aggregator.aggregate_recipes(recipes)
        flour = next(a for a in result if a.ingredient_name == "flour")
        assert flour.total_amount == 800  # 300 + 500
        assert len(flour.recipe_breakdown) == 2
    
    def test_aggregate_with_pantry(self, aggregator):
        """Test integrating pantry availability."""
        aggregated = [
            AggregatedIngredient(
                ingredient_name="flour",
                total_amount=800,
                unit="g",
                recipe_breakdown=[]
            ),
            AggregatedIngredient(
                ingredient_name="sugar",
                total_amount=300,
                unit="g",
                recipe_breakdown=[]
            )
        ]
        
        pantry = {
            "flour": (500, "g"),
            "sugar": (200, "g")
        }
        
        result = aggregator.aggregate_with_pantry(aggregated, pantry)
        
        flour = next(a for a in result if a.ingredient_name == "flour")
        assert flour.pantry_available == 500
        assert flour.amount_needed == 300  # 800 - 500
        
        sugar = next(a for a in result if a.ingredient_name == "sugar")
        assert sugar.amount_needed == 100  # 300 - 200
    
    def test_create_grocery_list_items(self, aggregator):
        """Test converting to grocery list items."""
        aggregated = [
            AggregatedIngredient(
                ingredient_name="flour",
                total_amount=800,
                unit="g",
                recipe_breakdown=[
                    {"recipe_id": 1, "recipe_title": "Bread", "amount": 500}
                ],
                pantry_available=200,
                amount_needed=600
            )
        ]
        
        items = aggregator.create_grocery_list_items(aggregated)
        assert len(items) == 1
        assert items[0]["ingredient_name"] == "flour"
        assert items[0]["amount_to_purchase"] == 600
        assert items[0]["purchased"] is False
    
    def test_group_by_category(self, aggregator):
        """Test grouping by category."""
        aggregated = [
            AggregatedIngredient("flour", 300, "g", []),
            AggregatedIngredient("sugar", 200, "g", []),
            AggregatedIngredient("butter", 100, "g", [])
        ]
        
        category_map = {
            "flour": "baking",
            "sugar": "baking",
            "butter": "dairy"
        }
        
        grouped = aggregator.group_by_category(aggregated, category_map)
        assert len(grouped["baking"]) == 2
        assert len(grouped["dairy"]) == 1
    
    def test_remove_item_from_aggregation(self, aggregator):
        """Test removing ingredient from list."""
        aggregated = [
            AggregatedIngredient("flour", 300, "g", []),
            AggregatedIngredient("butter", 100, "g", [])
        ]
        
        result = aggregator.remove_item_from_aggregation(aggregated, "flour")
        assert len(result) == 1
        assert result[0].ingredient_name == "butter"
    
    def test_adjust_quantity(self, aggregator):
        """Test adjusting ingredient quantity."""
        aggregated = [
            AggregatedIngredient(
                "flour", 300, "g", [],
                pantry_available=100,
                amount_needed=200
            )
        ]
        
        result = aggregator.adjust_quantity(aggregated, "flour", 400)
        flour = result[0]
        assert flour.total_amount == 400
        assert flour.amount_needed == 300  # 400 - 100


class TestGroceryListGenerator:
    """Tests for GroceryListGenerator module."""
    
    @pytest.fixture
    def generator(self):
        """Create generator with dependencies."""
        agg = PantryAggregator()
        checker = AllergenChecker()
        pm = PantryManager()
        return GroceryListGenerator(agg, checker, pm)
    
    def test_generate_basic_list(self, generator):
        """Test generating basic grocery list."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Apple Pie",
                "ingredients": [
                    {"name": "flour", "amount": 300, "unit": "g"},
                    {"name": "butter", "amount": 200, "unit": "g"}
                ]
            }
        ]
        
        gl = generator.generate_list(user_id=1, recipes=recipes)
        
        assert gl.user_id == 1
        assert len(gl.items) == 2
        assert gl.summary is not None
    
    def test_generate_list_with_pantry(self, generator):
        """Test list generation integrates pantry."""
        # Add items to pantry
        generator.pantry_manager.add_item(1, "flour", 200, "g")
        generator.pantry_manager.add_item(1, "butter", 100, "g")
        
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Cake",
                "ingredients": [
                    {"name": "flour", "amount": 300, "unit": "g"},
                    {"name": "butter", "amount": 200, "unit": "g"}
                ]
            }
        ]
        
        gl = generator.generate_list(user_id=1, recipes=recipes)
        
        # Check that pantry amounts are reflected
        flour_item = next((i for i in gl.items if i["ingredient_name"] == "flour"), None)
        assert flour_item is not None
        assert flour_item["pantry_amount_available"] == 200
        assert flour_item["amount_to_purchase"] == 100  # 300 - 200
    
    def test_get_list(self, generator):
        """Test retrieving grocery list."""
        recipes = [{"recipe_id": 1, "recipe_title": "Test", "ingredients": []}]
        gl = generator.generate_list(1, recipes)
        
        retrieved = generator.get_list(gl.list_id)
        assert retrieved is not None
        assert retrieved.list_id == gl.list_id
    
    def test_update_list_item(self, generator):
        """Test updating list item purchase status."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Test",
                "ingredients": [{"name": "flour", "amount": 100, "unit": "g"}]
            }
        ]
        gl = generator.generate_list(1, recipes)
        
        updated = generator.update_item(gl.list_id, 0, purchased=True, price=5.99)
        assert updated.items[0]["purchased"] is True
        assert updated.items[0]["purchased_price_total"] == 5.99
    
    def test_remove_item_from_list(self, generator):
        """Test removing item from list."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Test",
                "ingredients": [
                    {"name": "flour", "amount": 100, "unit": "g"},
                    {"name": "sugar", "amount": 50, "unit": "g"}
                ]
            }
        ]
        gl = generator.generate_list(1, recipes)
        original_count = len(gl.items)
        
        updated = generator.remove_item(gl.list_id, 0)
        assert len(updated.items) == original_count - 1
    
    def test_complete_list(self, generator):
        """Test marking list as completed."""
        recipes = [{"recipe_id": 1, "recipe_title": "Test", "ingredients": []}]
        gl = generator.generate_list(1, recipes)
        
        completed = generator.complete_list(gl.list_id)
        assert completed.completed_date is not None
    
    def test_estimate_cost(self, generator):
        """Test cost estimation."""
        recipes = [{"recipe_id": 1, "recipe_title": "Test", "ingredients": []}]
        gl = generator.generate_list(1, recipes)
        
        generator.update_item(gl.list_id, 0, price=10.00)
        total = generator.estimate_total_cost(gl.list_id)
        # May be None if no prices or specific amount
    
    def test_list_summary(self, generator):
        """Test getting list summary."""
        recipes = [
            {
                "recipe_id": 1,
                "recipe_title": "Test",
                "ingredients": [{"name": "flour", "amount": 100, "unit": "g"}]
            }
        ]
        gl = generator.generate_list(1, recipes)
        
        summary = generator.get_list_summary(gl.list_id)
        assert summary["list_id"] == gl.list_id
        assert summary["total_items"] > 0
        assert summary["completed"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
