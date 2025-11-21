# MODULE USAGE GUIDE

Quick reference for using all 9 modules with examples.

---

## Phase 1: Core Functionality

### AllergenChecker

```python
from src.parser.allergen_checker import AllergenChecker

# Initialize with user preferences
checker = AllergenChecker(
    user_allergens={"gluten": "severe", "dairy": "mild"},
    ingredient_blacklist={"mushrooms": "dislikes"},
    ingredient_substitutions={"butter": ("coconut oil", 1.0)}
)

# Check single recipe
flag = checker.check_recipe(
    recipe_id=1,
    recipe_ingredients=["wheat flour", "butter", "sugar"]
)
print(f"Has allergens: {flag.has_allergens}")
print(f"Matches: {flag.allergen_matches}")
print(f"Suggestions: {flag.suggestions}")

# Check if safe
is_safe = checker.is_safe_for_user(1, ["rice", "oil"])
```

### PantryManager

```python
from src.parser.pantry_manager import PantryManager

manager = PantryManager()

# Add item to pantry
item = manager.add_item(
    user_id=1,
    ingredient_name="flour",
    amount=500,
    unit="g",
    storage_location="pantry"
)

# Get user's pantry
pantry = manager.get_user_pantry(user_id=1)
for item in pantry:
    print(f"{item.ingredient_name}: {item.amount}{item.unit}")

# Check expiration
expiring_soon = manager.get_expiring_soon(user_id=1, days=7)

# Query specific ingredient
amount, unit = manager.get_ingredient_amount(1, "flour")
```

---

## Phase 2: Grocery Lists

### UnitConverter

```python
from src.parser.unit_converter import UnitConverter

# Metric to Imperial
result = UnitConverter.convert(100, "g", "oz")
value, unit = result  # (3.53, 'oz')

# Volume to Weight (using density)
result = UnitConverter.convert_volume_to_weight(1, "cup", "flour")
grams, unit = result  # (125, 'g')

# Weight to Volume
result = UnitConverter.convert_weight_to_volume(125, "g", "flour")
cups, unit = result  # (1.0, 'cup')

# Normalize units
norm = UnitConverter.normalize_unit("tsp")  # "teaspoon"

# Batch conversions
conversions = [
    {"value": 100, "from": "g", "to": "oz"},
    {"value": 240, "from": "ml", "to": "cup"}
]
results = UnitConverter.batch_convert(conversions)
```

### PantryAggregator

```python
from src.parser.pantry_aggregator import PantryAggregator

aggregator = PantryAggregator()

# Aggregate recipes
recipes = [
    {
        "recipe_id": 1,
        "recipe_title": "Bread",
        "ingredients": [
            {"name": "flour", "amount": 500, "unit": "g"},
            {"name": "butter", "amount": 100, "unit": "g"}
        ]
    },
    {
        "recipe_id": 2,
        "recipe_title": "Cake",
        "ingredients": [
            {"name": "flour", "amount": 300, "unit": "g"},
            {"name": "sugar", "amount": 200, "unit": "g"}
        ]
    }
]

aggregated = aggregator.aggregate_recipes(recipes)
# flour: 800g (from 2 recipes)
# butter: 100g
# sugar: 200g

# Integrate pantry
pantry = {"flour": (500, "g"), "butter": (50, "g")}
result = aggregator.aggregate_with_pantry(aggregated, pantry)
# flour: need 300g (800 - 500 in pantry)
# butter: need 50g (100 - 50 in pantry)

# Create grocery list items
items = aggregator.create_grocery_list_items(result)
```

### GroceryListGenerator

```python
from src.pipeline.grocery_list_generator import GroceryListGenerator
from src.parser.pantry_aggregator import PantryAggregator
from src.parser.allergen_checker import AllergenChecker
from src.parser.pantry_manager import PantryManager

# Setup
aggregator = PantryAggregator()
checker = AllergenChecker()
pantry_mgr = PantryManager()

generator = GroceryListGenerator(
    pantry_aggregator=aggregator,
    allergen_checker=checker,
    pantry_manager=pantry_mgr
)

# Generate list from recipes
recipes = [...] # Same format as above
gl = generator.generate_list(
    user_id=1,
    recipes=recipes,
    week_start_date="2025-11-20",
    notes="Weekly groceries"
)

print(f"List ID: {gl.list_id}")
print(f"Items: {len(gl.items)}")
print(f"Total to purchase: {gl.summary['total_to_purchase']}")

# Mark item purchased
generator.update_item(gl.list_id, item_index=0, 
                     purchased=True, price=5.99)

# Get summary
summary = generator.get_list_summary(gl.list_id)
```

---

## Phase 3: Advanced Features

### PriceComparator

```python
from src.parser.price_comparator import PriceComparator

comparator = PriceComparator()

# Add prices
comparator.add_price("flour", "Walmart", "5lb", 3.50)
comparator.add_price("flour", "Target", "5lb", 3.99)
comparator.add_price("butter", "Kroger", "1lb", 4.25, 
                    coupon_code="SAVE20", coupon_discount_percent=20)

# Find best price
best = comparator.find_best_price("flour")
print(f"Best: {best.store_name} - ${best.price}")

# Compare stores
prices = comparator.compare_stores("flour")
# {"Walmart": 3.50, "Target": 3.99}

# Estimate grocery list cost
items = [
    {"ingredient_name": "flour", "amount_to_purchase": 5},
    {"ingredient_name": "butter", "amount_to_purchase": 1}
]
estimate = comparator.estimate_grocery_list_cost(items)
print(f"Estimated cost: ${estimate['total_cost']}")

# Find cheapest store
result = comparator.get_cheapest_store_for_list(items)
store, cost = result  # ("Walmart", 8.49)
```

### RecipeMealPlanner

```python
from src.pipeline.recipe_meal_planner import RecipeMealPlanner

planner = RecipeMealPlanner()

# Create meal plan
plan = planner.create_meal_plan(user_id=1, week_start_date="2025-11-20")

# Add recipes to plan
planner.add_recipe_to_plan(
    plan_id=plan.plan_id,
    recipe_id=1,
    recipe_title="Pasta",
    planned_date="2025-11-20",
    servings=2,
    meal_type="dinner"
)

planner.add_recipe_to_plan(
    plan_id=plan.plan_id,
    recipe_id=2,
    recipe_title="Salad",
    planned_date="2025-11-20",
    servings=1,
    meal_type="lunch"
)

# Get meals for day
day_meals = planner.get_day_meals(plan.plan_id, "2025-11-20")

# Mark as cooked
planner.mark_recipe_cooked(plan.plan_id, recipe_id=1)

# Get recipes for grocery list
recipes = planner.get_recipes_for_week(plan.plan_id)

# Get plan statistics
stats = planner.get_plan_statistics(plan.plan_id)
print(f"Progress: {stats['progress_percent']}%")
print(f"Total servings: {stats['total_servings']}")
```

### IngredientDatabaseManager

```python
from src.parser.ingredient_database_manager import IngredientDatabaseManager

manager = IngredientDatabaseManager()

# Create new ingredient
ing = manager.create_ingredient(
    canonical_name="coconut flour",
    category="baking",
    aliases=["coconut flour powder"],
    known_allergens=["tree nuts", "coconut"],
    snap_eligible=True,
    density_g_per_cup=112
)

# Find ingredient
result = manager.find_ingredient("all-purpose flour")
print(f"Found: {result.canonical_name}")
print(f"Allergens: {result.known_allergens}")

# Get by category
baking = manager.get_ingredients_by_category("baking")

# Get with allergen
gluten_items = manager.get_allergen_ingredients("gluten")

# Get SNAP eligible
snap_items = manager.get_snap_eligible_ingredients()

# Add alias
manager.add_alias("flour", "wheat flour")

# Search
results = manager.search_ingredients("flour")

# Get database stats
stats = manager.get_statistics()
print(f"Total ingredients: {stats['total_ingredients']}")
print(f"By category: {stats['by_category']}")
```

---

## Integration Example: Complete Workflow

```python
# 1. Setup user pantry
from src.parser.pantry_manager import PantryManager

pantry_mgr = PantryManager()
pantry_mgr.add_item(1, "flour", 500, "g")
pantry_mgr.add_item(1, "butter", 200, "g")

# 2. Setup user preferences
from src.parser.allergen_checker import AllergenChecker

checker = AllergenChecker(
    user_allergens={"gluten": "severe"},
    ingredient_substitutions={"wheat flour": ("rice flour", 0.8)}
)

# 3. Select recipes for week
recipes = [
    {
        "recipe_id": 1,
        "recipe_title": "Bread",
        "ingredients": [
            {"name": "wheat flour", "amount": 500, "unit": "g"}
        ]
    }
]

# 4. Generate meal plan
from src.pipeline.recipe_meal_planner import RecipeMealPlanner

meal_planner = RecipeMealPlanner()
plan = meal_planner.create_meal_plan(user_id=1)
meal_planner.add_recipe_to_plan(plan.plan_id, 1, "Bread", "2025-11-20")

# 5. Generate grocery list
from src.pipeline.grocery_list_generator import GroceryListGenerator
from src.parser.pantry_aggregator import PantryAggregator

agg = PantryAggregator()
gen = GroceryListGenerator(agg, checker, pantry_mgr)

grocery_list = gen.generate_list(user_id=1, recipes=recipes)

# 6. Check prices
from src.parser.price_comparator import PriceComparator

comp = PriceComparator()
comp.add_price("rice flour", "Whole Foods", "2lb", 8.99)
comp.add_price("rice flour", "Amazon", "2lb", 7.99)

best_price = comp.find_best_price("rice flour")
print(f"Buy from: {best_price.store_name}")

# 7. Mark purchased and complete
gen.update_item(grocery_list.list_id, 0, purchased=True, price=7.99)
gen.complete_list(grocery_list.list_id)
```

---

## Module Dependencies

```
┌─────────────────────────────────────────┐
│   GroceryListGenerator (Pipeline)       │
│  (Orchestrator - combines all modules)  │
└──────────────────┬──────────────────────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
        ▼          ▼          ▼
   AllergenChecker PantryAggregator PantryManager
        │                    │
        │                    ▼
        │            PantryManager (shared)
        │
        └──────────────────┬──────────────────┐
                           │                  │
                           ▼                  ▼
                       UnitConverter    PriceComparator
                                         (Phase 3)

   RecipeMealPlanner (Pipeline)
   └─ Can feed into GroceryListGenerator
   
   IngredientDatabaseManager
   └─ Reference data for all modules
```

---

## Error Handling

All modules include proper error handling:

```python
# AllergenChecker
flag = checker.check_recipe(1, [])  # Empty list OK
# Returns flag with has_allergens=False

# UnitConverter
result = converter.convert(100, "invalid", "oz")
# Returns None safely

# PantryManager
item = manager.get_item(999)  # Non-existent
# Returns None

# All modules gracefully handle:
# - Null/None values
# - Empty lists
# - Missing data
# - Invalid inputs
```

---

## Testing

Run tests for each module:

```bash
# Phase 1
pytest tests/test_phase1_modules.py -v

# Phase 2
pytest tests/test_phase2_modules.py -v

# Phase 3
pytest tests/test_phase3_modules.py -v

# All tests
pytest tests/ -v
```

---

## Performance Notes

- AllergenChecker: O(n) where n = allergens × ingredients
- PantryManager: O(1) for lookups, O(n) for iteration
- UnitConverter: O(1) static methods
- PantryAggregator: O(n*m) where n = recipes, m = ingredients
- GroceryListGenerator: O(n*m*p) - orchestrates all operations
- PriceComparator: O(1) lookups, O(n) for comparisons
- RecipeMealPlanner: O(1) operations mostly
- IngredientDatabaseManager: O(1) exact lookup, O(n) for search

All operations suitable for real-time API responses.

---

## Next Steps

1. ✅ All modules built and tested
2. ⏳ Create Prisma schema and database
3. ⏳ Build API endpoints to expose modules
4. ⏳ Integrate with existing Flask app
5. ⏳ Deploy and test full pipeline
