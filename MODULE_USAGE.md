# Recipe Services - Module Usage Guide

**Version:** 1.0.0  
**Last Updated:** November 14, 2025

This guide provides practical examples for using each module in the Recipe Services project.

---

## Table of Contents

1. [Phase 1: Allergen & Pantry](#phase-1-allergen--pantry)
2. [Phase 2: Converters & Aggregators](#phase-2-converters--aggregators)
3. [Phase 3: Price & Planning](#phase-3-price--planning)
4. [Common Patterns](#common-patterns)

---

## Phase 1: Allergen & Pantry

### Allergen Checker

**Purpose:** Detect allergens in recipes and suggest alternatives

#### Basic Usage

```python
from src.parser.allergen_checker import AllergenChecker

# Create checker with user preferences
checker = AllergenChecker(
    user_allergens={
        "gluten": "severe",
        "dairy": "mild",
        "peanuts": "severe"
    },
    ingredient_blacklist={
        "mushrooms": "dislikes",
        "olives": "dislikes"
    },
    ingredient_substitutions={
        "butter": ("coconut oil", 1.0),
        "wheat flour": ("almond flour", 0.8),
        "milk": ("oat milk", 1.0)
    }
)

# Check a single recipe
result = checker.check_recipe(
    recipe_id=123,
    recipe_ingredients=["wheat flour", "butter", "eggs", "sugar"]
)

print(f"Has allergens: {result.has_allergens}")
print(f"Matches: {result.allergen_matches}")
print(f"Suggestions: {result.suggestions}")
```

#### Check Multiple Recipes

```python
recipes = [
    {"recipe_id": 1, "ingredients": ["wheat flour", "butter"]},
    {"recipe_id": 2, "ingredients": ["rice", "oil"]},
    {"recipe_id": 3, "ingredients": ["milk", "sugar"]}
]

for recipe in recipes:
    result = checker.check_recipe(recipe["recipe_id"], recipe["ingredients"])
    if result.has_allergens:
        print(f"Recipe {result.recipe_id} has allergens: {result.allergen_matches}")
```

#### Quick Safety Check

```python
# Check if recipe is completely safe
is_safe = checker.is_safe_for_user(123, ["rice", "oil", "garlic"])
if is_safe:
    print("This recipe is safe to eat!")
```

---

### Pantry Manager

**Purpose:** Track user inventory with expiration dates and storage locations

#### Add Items to Pantry

```python
from src.parser.pantry_manager import PantryManager

manager = PantryManager()

# Add single item
flour = manager.add_item(
    user_id=1,
    ingredient_name="all-purpose flour",
    amount=500,
    unit="g",
    storage_location="pantry",
    expiration_date="2026-01-15",
    notes="King Arthur brand"
)

print(f"Added: {flour.ingredient_name} ({flour.amount}{flour.unit})")
```

#### Get User's Pantry

```python
# Get all items
all_items = manager.get_user_pantry(user_id=1)

for item in all_items:
    print(f"{item.ingredient_name}: {item.amount}{item.unit} ({item.storage_location})")
```

#### Check for Ingredients

```python
# Check if ingredient exists
has_flour = manager.has_ingredient(user_id=1, ingredient_name="flour")

# Get amount
amount, unit = manager.get_ingredient_amount(user_id=1, ingredient_name="flour")
print(f"Have {amount}{unit} of flour")
```

#### Manage Expiration

```python
# Get items expiring soon (within 7 days)
expiring = manager.get_expiring_soon(user_id=1, days=7)
print(f"{len(expiring)} items expiring soon")

# Get expired items
expired = manager.get_expired_items(user_id=1)
for item in expired:
    print(f"EXPIRED: {item.ingredient_name} (expired on {item.expiration_date})")

# Remove all expired items
removed_count = manager.remove_expired_items(user_id=1)
print(f"Removed {removed_count} expired items")
```

#### Query by Storage Location

```python
# Get items in specific location
fridge_items = manager.get_by_storage_location(user_id=1, location="fridge")

for item in fridge_items:
    print(f"Fridge: {item.ingredient_name} ({item.days_until_expiration} days left)")
```

#### Update Items

```python
# Update item amount or expiration
updated = manager.update_item(
    item_id=5,
    amount=250,  # reduced after use
    expiration_date="2026-02-01",
    notes="opened, stored in airtight container"
)

if updated:
    print("Item updated successfully")
```

---

## Phase 2: Converters & Aggregators

### Unit Converter

**Purpose:** Convert between different measurement units

#### Simple Unit Conversion

```python
from src.parser.unit_converter import UnitConverter

converter = UnitConverter()

# Metric to imperial
grams = 100
ounces, unit = converter.convert(grams, "g", "oz")
print(f"{grams}g = {ounces}{unit}")

# Imperial to metric
cups = 2
ml, unit = converter.convert(cups, "cup", "ml")
print(f"{cups} cups = {ml}{unit}")
```

#### Ingredient-Specific Conversion

```python
# Convert using ingredient density (flour vs. sugar = different)
ingredient = "flour"
amount_grams = 100

# Convert grams to cups
amount_cups, unit = converter.convert_by_ingredient(
    ingredient, amount_grams, "g", "cups"
)
print(f"{amount_grams}g of {ingredient} = {amount_cups} cups")
```

#### Batch Conversions

```python
conversions = [
    {"amount": 100, "from_unit": "g", "to_unit": "oz"},
    {"amount": 2, "from_unit": "cups", "to_unit": "ml"},
    {"amount": 1, "from_unit": "tbsp", "to_unit": "tsp"}
]

results = []
for conv in conversions:
    result_amount, result_unit = converter.convert(
        conv["amount"], conv["from_unit"], conv["to_unit"]
    )
    results.append({
        "original": f"{conv['amount']}{conv['from_unit']}",
        "converted": f"{result_amount}{result_unit}"
    })
    print(f"{conv['amount']}{conv['from_unit']} = {result_amount}{result_unit}")
```

---

### Pantry Aggregator

**Purpose:** Combine ingredients from multiple recipes into a single shopping list

#### Aggregate Recipes

```python
from src.parser.pantry_aggregator import PantryAggregator

aggregator = PantryAggregator()

recipes = [
    {
        "recipe_id": 1,
        "servings": 4,
        "ingredients": [
            {"name": "flour", "amount": 200, "unit": "g"},
            {"name": "butter", "amount": 100, "unit": "g"},
            {"name": "sugar", "amount": 150, "unit": "g"}
        ]
    },
    {
        "recipe_id": 2,
        "servings": 1,
        "ingredients": [
            {"name": "flour", "amount": 50, "unit": "g"},
            {"name": "sugar", "amount": 30, "unit": "g"}
        ]
    }
]

aggregated = aggregator.aggregate_ingredients(recipes)

print("Aggregated ingredients:")
for item in aggregated:
    print(f"  {item.ingredient_name}: {item.total_amount}{item.unit} (from {len(item.recipe_sources)} recipes)")
```

#### With Pantry Deduction

```python
# Check what user already has
user_pantry = {
    "flour": (150, "g"),
    "butter": (50, "g")
}

# Calculate shopping needs
to_buy = []
for agg_item in aggregated:
    pantry_amount = user_pantry.get(agg_item.ingredient_name, (0, ""))[0]
    
    if pantry_amount < agg_item.total_amount:
        shortage = agg_item.total_amount - pantry_amount
        to_buy.append({
            "ingredient": agg_item.ingredient_name,
            "needed": agg_item.total_amount,
            "have": pantry_amount,
            "to_buy": shortage,
            "unit": agg_item.unit
        })

print("Shopping list:")
for item in to_buy:
    print(f"  {item['ingredient']}: buy {item['to_buy']}{item['unit']} (have {item['have']}{item['unit']})")
```

---

### Grocery List Generator

**Purpose:** Create complete shopping lists with allergen warnings and cost estimates

#### Generate Grocery List

```python
from src.pipeline.grocery_list_generator import GroceryListGenerator

generator = GroceryListGenerator()

# Create list from recipes
grocery_list = generator.generate_list(
    user_id=1,
    recipes=recipes,
    user_allergens=["gluten", "dairy"]
)

print(f"Generated list {grocery_list.list_id} with {len(grocery_list.items)} items")
print(f"Estimated cost: ${grocery_list.total_cost_estimate:.2f}")

if grocery_list.allergen_warnings:
    print("⚠️  Allergen warnings:")
    for warning in grocery_list.allergen_warnings:
        print(f"  - {warning}")
```

#### Retrieve and Manage Lists

```python
# Get specific list
list_data = generator.get_list(list_id=42)

# Mark items as purchased
generator.mark_item_purchased(
    list_id=42,
    item_name="milk",
    price=3.99,
    store="Walmart"
)

# Get all user's lists
user_lists = generator.get_user_lists(user_id=1)
print(f"User has {len(user_lists)} shopping lists")
```

---

## Phase 3: Price & Planning

### Price Comparator

**Purpose:** Track and compare ingredient prices across stores

#### Add Price Data

```python
from src.parser.price_comparator import PriceComparator

comparator = PriceComparator()

# Add prices from different stores
comparator.add_price(
    ingredient="milk",
    store="Walmart",
    price=3.99,
    unit="gallon",
    quantity=1,
    date="2025-11-14"
)

comparator.add_price(
    ingredient="milk",
    store="Costco",
    price=2.99,
    unit="gallon",
    quantity=2,
    date="2025-11-14"
)
```

#### Find Best Price

```python
# Find cheapest option
best = comparator.find_cheapest(
    ingredient="milk",
    quantity=1,
    unit="gallon"
)

print(f"Cheapest: {best.store} - ${best.price}/{best.unit}")
```

#### Compare Stores

```python
# Compare shopping baskets
ingredients = ["milk", "bread", "eggs", "butter"]
quantities = {
    "milk": 1,
    "bread": 1,
    "eggs": 12,
    "butter": 1
}

comparison = comparator.compare_stores_for_list(ingredients, quantities)

print("Store comparison for shopping list:")
for store, total_price in sorted(comparison.items(), key=lambda x: x[1]):
    print(f"  {store}: ${total_price:.2f}")
```

#### Apply Coupons

```python
# Calculate discount
original = 3.99
discount = 0.50
final = comparator.apply_coupon(original, discount, "fixed")

print(f"Original: ${original:.2f}")
print(f"Coupon: -${discount:.2f}")
print(f"Final: ${final:.2f}")
```

---

### Meal Planner

**Purpose:** Plan meals across multiple days

#### Create Meal Plan

```python
from src.pipeline.recipe_meal_planner import RecipeMealPlanner

planner = RecipeMealPlanner()

# Create a new meal plan
meal_plan = planner.create_meal_plan(
    user_id=1,
    start_date="2025-11-15"
)

print(f"Created meal plan {meal_plan.plan_id}")
print(f"Planning from {meal_plan.start_date} for {meal_plan.duration_days} days")
```

#### Add Recipes to Plan

```python
# Add recipes to specific dates
planner.add_recipe_to_plan(
    plan_id=meal_plan.plan_id,
    recipe_id=123,
    date="2025-11-15",
    meal_type="lunch",
    servings=4
)

planner.add_recipe_to_plan(
    plan_id=meal_plan.plan_id,
    recipe_id=456,
    date="2025-11-15",
    meal_type="dinner",
    servings=2
)
```

#### Track Cooking Progress

```python
# Mark as cooked
planner.mark_recipe_cooked(
    plan_id=meal_plan.plan_id,
    recipe_id=123,
    date="2025-11-15"
)

# Get summary
summary = planner.get_plan_summary(meal_plan.plan_id)

print(f"Meal plan progress:")
print(f"  Total recipes: {summary['total_recipes']}")
print(f"  Cooked: {summary['cooked_count']}")
print(f"  Remaining: {summary['uncooked_count']}")
print(f"  Completion: {summary['completion_percent']}%")
```

---

### Ingredient Database

**Purpose:** Maintain searchable ingredient database with allergen tracking

#### Add Ingredients

```python
from src.parser.ingredient_database_manager import IngredientDatabaseManager

db = IngredientDatabaseManager()

# Add new ingredient
db.add_ingredient(
    name="all-purpose flour",
    category="grain",
    unit="g",
    cost_estimate=2.99,
    allergens=["gluten"],
    aliases=["flour", "white flour", "AP flour"]
)
```

#### Search Ingredients

```python
# Search for ingredients
results = db.search_ingredients(query="flour", limit=10)

for ingredient in results:
    print(f"  {ingredient.name} ({ingredient.category})")
    if ingredient.allergens:
        print(f"    Allergens: {', '.join(ingredient.allergens)}")
```

#### Get Allergen Information

```python
# Get allergens for ingredient
allergens = db.get_allergens("all-purpose flour")
print(f"Allergens in flour: {allergens}")

# Update allergens
db.update_allergens("peanut butter", ["peanuts", "tree nuts"])
```

#### Get by Category

```python
# Get all ingredients in category
proteins = db.get_by_category("protein")

print(f"Proteins ({len(proteins)} items):")
for ing in proteins:
    print(f"  - {ing.name} (${ing.cost_estimate})")
```

---

## Common Patterns

### Complete Workflow: Recipe → Grocery List

```python
from src.scraper import scrape_multiple_recipes
from src.parser.allergen_checker import AllergenChecker
from src.parser.pantry_manager import PantryManager
from src.parser.pantry_aggregator import PantryAggregator
from src.pipeline.grocery_list_generator import GroceryListGenerator

# 1. Scrape recipes
urls = ["https://example.com/recipe1", "https://example.com/recipe2"]
recipes = scrape_multiple_recipes(urls)

# 2. Setup user preferences
user_id = 1
checker = AllergenChecker(user_allergens={"gluten": "severe"})
pantry_mgr = PantryManager()

# 3. Aggregate ingredients
aggregator = PantryAggregator()
recipe_list = [{"recipe_id": r["id"], "ingredients": r["ingredients"]} for r in recipes]
aggregated = aggregator.aggregate_ingredients(recipe_list)

# 4. Generate grocery list
generator = GroceryListGenerator()
grocery_list = generator.generate_list(
    user_id=user_id,
    recipes=recipe_list,
    user_allergens=["gluten"]
)

print(f"Created grocery list with {len(grocery_list.items)} items")
```

---

## API vs Direct Usage

All modules can be used directly in Python code **or** through REST API endpoints:

### Direct Python (In Backend)
```python
checker = AllergenChecker(user_allergens={"gluten": "severe"})
result = checker.check_recipe(1, ["flour", "butter"])
```

### Via REST API (From Frontend)
```bash
curl -X POST http://localhost:5000/api/allergen/check-recipe \
  -H "Content-Type: application/json" \
  -d '{
    "recipe_id": 1,
    "ingredients": ["flour", "butter"]
  }'
```

---

## Error Handling

All modules return informative errors:

```python
try:
    result = checker.check_recipe(recipe_id, ingredients)
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Error: {e}")
```

API endpoints return JSON errors:
```json
{
  "error": "description",
  "details": "more information"
}
```

---

## Performance Tips

1. **Batch Operations**: Use batch endpoints when checking multiple recipes
2. **Caching**: Store aggregated results to avoid recalculating
3. **Pantry Sync**: Keep pantry manager in sync with database
4. **Unit Conversions**: Cache conversion results for common units

---

## Next Steps

- Review `PROJECT_DOCUMENTATION.md` for complete API reference
- Check `src/api/` files for endpoint implementations
- Write integration tests in `tests/`
- Build frontend consuming these endpoints

