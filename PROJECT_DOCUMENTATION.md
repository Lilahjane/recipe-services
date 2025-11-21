# Recipe Services - Complete Project Documentation

**Version:** 1.0.0  
**Last Updated:** November 14, 2025

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Core Modules](#core-modules)
5. [API Endpoints](#api-endpoints)
6. [Data Flow](#data-flow)
7. [Configuration & Setup](#configuration--setup)
8. [Dependencies](#dependencies)
9. [Development Guide](#development-guide)

---

## Project Overview

**Recipe Services** is a modular Python-based backend system for scraping, processing, analyzing, and managing recipes. It provides a comprehensive REST API built with Flask that enables:

- **Recipe Scraping**: Extract recipe data from various websites
- **Ingredient Normalization**: Parse and standardize ingredient information
- **Allergen Management**: Track and flag allergens in recipes
- **Pantry Management**: Maintain user inventory with expiration tracking
- **Unit Conversion**: Convert between different measurement units
- **Grocery List Generation**: Create shopping lists from recipes
- **Price Comparison**: Track ingredient prices across stores
- **Meal Planning**: Plan meals over time
- **Ingredient Database**: Maintain a searchable ingredient database

The system is designed with a **phase-based architecture**:
- **Phase 1**: Allergen Checking & Pantry Management
- **Phase 2**: Unit Conversion, Aggregation, & Grocery Lists
- **Phase 3**: Price Comparison, Meal Planning, & Ingredient Database

---

## Architecture

### Technology Stack

| Component              | Technology                  |
| ---------------------- | --------------------------- |
| **Framework**          | Flask 3.0.0                 |
| **Database**           | PostgreSQL (via Prisma ORM) |
| **Runtime**            | Python 3.10+                |
| **API Server**         | Flask/Uvicorn               |
| **Recipe Scraping**    | recipe-scrapers 14.46.0     |
| **Ingredient Parsing** | ingredient-parser 1.5.1     |
| **API Documentation**  | JSON endpoints              |

### Design Patterns

1. **Modular Service Architecture**: Each service is independently importable and reusable
2. **Blueprint Pattern**: Flask blueprints organize routes by feature area
3. **Singleton Pattern**: Service managers (AllergenChecker, PantryManager, etc.) are lazily instantiated
4. **Data Transfer Objects**: Dataclasses (@dataclass) for type safety and serialization
5. **Error Handling**: Comprehensive try-catch blocks with informative error responses

### Request/Response Flow

```
Client Request
    ↓
Flask Route (blueprint)
    ↓
Service Module (business logic)
    ↓
Data Processing (normalize, parse, aggregate)
    ↓
Database (Prisma ORM)
    ↓
JSON Response
```

---

## Project Structure

```
recipe-services/
│
├── src/                          # Main source code
│   ├── api/                      # API routes & endpoints
│   │   ├── main.py              # Flask app factory & configuration
│   │   ├── phase1_routes.py     # Allergen & Pantry endpoints
│   │   ├── phase2_routes.py     # Unit Converter, Aggregator, Grocery List endpoints
│   │   ├── phase3_routes.py     # Price Comparator, Meal Planner, Ingredient DB endpoints
│   │   ├── scraper_routes.py    # Recipe scraping endpoints
│   │   └── pipeline_routes.py   # Recipe processing pipeline endpoints
│   │
│   ├── scraper/                 # Recipe web scraping
│   │   └── scraper_service.py   # Core scraping logic (recipe_scrapers wrapper)
│   │
│   ├── parser/                  # Data parsing & normalization
│   │   ├── allergen_checker.py           # Allergen detection & flagging
│   │   ├── pantry_manager.py             # User inventory management
│   │   ├── ingredient_normalizer.py      # Parse & normalize ingredient strings
│   │   ├── nutrient_normalizer.py        # Normalize nutrient data
│   │   ├── unit_converter.py             # Convert between measurement units
│   │   ├── pantry_aggregator.py          # Aggregate ingredients from recipes
│   │   ├── price_comparator.py           # Track & compare ingredient prices
│   │   └── ingredient_database_manager.py # Search & manage ingredient database
│   │
│   ├── pipeline/                # Orchestration & coordination
│   │   ├── recipe_pipeline.py           # Main processing pipeline (scrape → normalize → DB)
│   │   ├── recipe_meal_planner.py       # Meal planning logic
│   │   └── grocery_list_generator.py    # Generate shopping lists
│   │
│   ├── formatter/               # URL & data formatting
│   │   └── bulk_formatter.py    # Format bulk URL input
│   │
│   └── database/                # Database operations
│       └── recipe_db.py         # Prisma client wrapper & insert operations
│
├── config/                       # Configuration files
│   ├── settings.py              # Environment variables & settings
│   └── logging.py               # Logging configuration
│
├── scripts/                      # Utility scripts
│   ├── dev_server.py            # Development server launcher
│   └── smoke_test.py            # Basic tests
│
├── tests/                        # Unit & integration tests
│   ├── test_api_endpoints.py
│   ├── test_api_phase1.py
│   ├── test_api_phase2.py
│   ├── test_api_phase3.py
│   ├── test_phase1_modules.py
│   ├── test_phase2_modules.py
│   └── test_phase3_modules.py
│
├── prisma/                       # Database schema (ORM)
│   └── schema.prisma            # Prisma schema (PostgreSQL)
│
├── config files
│   ├── pyproject.toml           # Python project metadata
│   ├── requirements.txt         # Production dependencies
│   ├── requirements-dev.txt     # Development dependencies
│   └── pytest.ini               # Test configuration
│
└── documentation
    ├── PROJECT_STRUCTURE.txt    # Directory structure overview
    ├── PROJECT_DOCUMENTATION.md # This file
    └── README.md                # Getting started guide
```

---

## Core Modules

### 1. Scraper Module (`src/scraper/scraper_service.py`)

**Purpose**: Extract recipe data from recipe websites

**Key Features**:
- Uses `recipe_scrapers` library for website parsing
- Supports 50+ recipe websites (AllRecipes, Food.com, etc.)
- Safe extraction with fallback defaults
- Error handling for missing/unavailable fields

**Main Function**:
```python
scrape_single_recipe(url: str) -> Dict[str, Any]
scrape_multiple_recipes(urls: List[str]) -> List[Dict[str, Any]]
```

**Output Fields**:
- `title`, `author`, `host`, `image`, `url`
- `ingredients` (list of raw strings)
- `instructions_list` (ordered steps)
- `yields`, `prep_time`, `cook_time`, `total_time`
- `cuisine`, `category`, `dietary_restrictions`
- `ratings`, `ratings_count`
- `nutrients` (macro/micronutrients)
- `equipment` (required kitchen tools)

---

### 2. Parser Modules (`src/parser/`)

#### 2.1 Ingredient Normalizer (`ingredient_normalizer.py`)

**Purpose**: Parse raw ingredient strings into structured data

**Example Input**: `"2 1/2 cups all-purpose flour"`

**Example Output**:
```python
{
    "raw_ingredient": "2 1/2 cups all-purpose flour",
    "name_text": "all-purpose flour",
    "name_confidence": 0.95,
    "amount1_quantity": 2.5,
    "amount1_unit": "cups",
    "amount1_confidence": 0.98,
    "amount1_flags": {
        "range": False,
        "approximate": False,
        "multiplier": False
    }
}
```

**Key Features**:
- Separates quantity, unit, name, preparation method
- Handles ranges ("2-3 cups")
- Detects approximate amounts ("about 2 cups")
- Confidence scores for each parsed element
- Flattened dictionary format for database storage

---

#### 2.2 Allergen Checker (`allergen_checker.py`)

**Purpose**: Detect allergens in recipes and suggest alternatives

**Features**:
- Pattern matching for 10+ common allergens (gluten, dairy, nuts, sesame, soy, etc.)
- User allergen preferences (severity levels)
- Ingredient blacklist (items user dislikes)
- Ingredient substitution suggestions

**Main Methods**:
```python
check_recipe(recipe_id, ingredients) -> AllergenFlag
is_safe_for_user(recipe_id, ingredients) -> bool
check_multiple(recipes) -> List[AllergenFlag]
```

**AllergenFlag Output**:
```python
{
    "recipe_id": 123,
    "has_allergens": True,
    "allergen_matches": [
        {
            "allergen": "gluten",
            "severity": "severe",
            "ingredients": ["wheat flour"]
        }
    ],
    "suggestions": [
        {
            "ingredient": "wheat flour",
            "alternative": "almond flour"
        }
    ]
}
```

---

#### 2.3 Pantry Manager (`pantry_manager.py`)

**Purpose**: Track user inventory with expiration management

**Features**:
- Add/update/remove items
- Track quantity and unit
- Storage location (fridge, freezer, pantry)
- Expiration date tracking
- Query by location, expiration status
- Bulk operations (remove expired)

**PantryItem Fields**:
- `pantry_item_id`: Unique identifier
- `user_id`: Owner of item
- `ingredient_name`: Normalized name
- `amount`: Quantity
- `unit`: Measurement unit (g, ml, cup, oz, count)
- `expiration_date`: ISO date string
- `storage_location`: Where item is stored
- `purchased_date`: When item was added
- `notes`: Optional description

**Main Methods**:
```python
add_item(user_id, ingredient_name, amount, unit, storage_location, expiration_date)
get_user_pantry(user_id) -> List[PantryItem]
update_item(item_id, amount, expiration_date, notes)
remove_item(item_id) -> bool
has_ingredient(user_id, ingredient_name) -> bool
get_ingredient_amount(user_id, ingredient_name) -> Tuple[amount, unit]
get_expiring_soon(user_id, days=7) -> List[PantryItem]
get_expired_items(user_id) -> List[PantryItem]
get_by_storage_location(user_id, location) -> List[PantryItem]
remove_expired_items(user_id) -> int (count removed)
```

---

#### 2.4 Unit Converter (`unit_converter.py`)

**Purpose**: Convert between measurement units

**Supported Conversions**:
- Metric: g, kg, ml, l
- Imperial: oz, lb, cup, tsp, tbsp
- Volume to weight (ingredient-specific)
- Approximate density tables for common ingredients

**Main Methods**:
```python
convert(amount, from_unit, to_unit) -> Tuple[converted_amount, result_unit]
convert_by_ingredient(ingredient, amount, from_unit, to_unit) -> Tuple[amount, unit]
```

---

#### 2.5 Pantry Aggregator (`pantry_aggregator.py`)

**Purpose**: Aggregate ingredients from multiple recipes

**Input**: List of recipes with ingredients
```python
{
    "recipes": [
        {
            "recipe_id": 1,
            "servings": 4,
            "ingredients": [
                {"name": "flour", "amount": 200, "unit": "g"},
                {"name": "milk", "amount": 1, "unit": "cup"}
            ]
        }
    ]
}
```

**Output**: Aggregated unique ingredients with totals
```python
{
    "ingredient_name": "flour",
    "total_amount": 500,  # from multiple recipes
    "unit": "g",
    "recipe_sources": [1, 3, 5]  # which recipes use it
}
```

---

#### 2.6 Price Comparator (`price_comparator.py`)

**Purpose**: Track and compare ingredient prices across stores

**Features**:
- Add price data for ingredients at specific stores
- Find cheapest option
- Compare stores for shopping list
- Apply coupon calculations
- SNAP (food stamps) eligibility tracking

**Main Methods**:
```python
add_price(ingredient, store, price, unit, quantity, date)
get_prices(ingredient) -> List[PricePoint]
find_cheapest(ingredient, quantity, unit) -> PricePoint
compare_stores_for_list(ingredients, quantity_map) -> Dict[store, total_price]
apply_coupon(original_price, discount, coupon_type) -> final_price
get_snap_eligible_items() -> List[str]
```

---

#### 2.7 Ingredient Database Manager (`ingredient_database_manager.py`)

**Purpose**: Maintain searchable database of ingredients

**Features**:
- Add ingredients with metadata
- Search by name with fuzzy matching
- Categorize ingredients
- Track allergens per ingredient
- Manage ingredient aliases
- Cost estimation

**Ingredient Fields**:
- `name`: Primary ingredient name
- `category`: Food category (protein, vegetable, grain, etc.)
- `unit`: Standard unit
- `cost_estimate`: Average price
- `allergens`: List of allergens (if any)
- `aliases`: Alternative names for searching

**Main Methods**:
```python
add_ingredient(name, category, unit, cost_estimate, allergens, aliases)
get_all_ingredients() -> List[Ingredient]
search_ingredients(query, limit=10) -> List[Ingredient]
get_ingredient(name) -> Ingredient
get_by_category(category) -> List[Ingredient]
get_allergens(ingredient_name) -> List[str]
update_allergens(ingredient_name, allergens) -> bool
get_snap_eligible_items() -> List[str]
```

---

### 3. Pipeline Modules (`src/pipeline/`)

#### 3.1 Recipe Pipeline (`recipe_pipeline.py`)

**Purpose**: Orchestrate complete recipe processing workflow

**Processing Flow**:
1. **Scrape**: Extract raw recipe data from URLs
2. **Parse**: Normalize ingredients and nutrients
3. **Structure**: Organize data for database insertion
4. **Output**: Generate database-ready records

**Main Methods**:
```python
process_bulk_recipes(urls: List[str]) -> Dict {
    "raw_recipes": [...],           # Original scraped data
    "processed_recipes": [...],     # Normalized data
    "db_ready": {                   # Database insert format
        "raw_records": [...],
        "recipe_info_records": [...],
        "dirty_ingredients_records": [...],
        "parsed_ingredients_records": [...]
    }
}
```

**Database Insert Flow**:
1. Insert raw JSON record → get `recipe_id`
2. Insert recipe_info with `recipe_id` reference
3. Insert ingredient records with `recipe_id` reference

This ensures proper ID tracking and referential integrity.

---

#### 3.2 Grocery List Generator (`grocery_list_generator.py`)

**Purpose**: Generate shopping lists from recipes

**Features**:
- Aggregate ingredients from multiple recipes
- Remove items already in pantry
- Flag allergen warnings
- Estimate costs
- Track purchase status
- Group by category

**GroceryList Fields**:
- `list_id`: Unique identifier
- `user_id`: Owner
- `items`: List of items to purchase
- `allergen_warnings`: Warnings for user allergens
- `created_at`: Creation timestamp
- `total_cost_estimate`: Estimated total cost

**Main Methods**:
```python
generate_list(user_id, recipes, user_allergens=None) -> GroceryList
get_list(list_id) -> GroceryList
get_user_lists(user_id) -> List[GroceryList]
mark_item_purchased(list_id, item_name, price, store) -> bool
delete_list(list_id) -> bool
```

---

#### 3.3 Recipe Meal Planner (`recipe_meal_planner.py`)

**Purpose**: Plan meals across multiple days

**Features**:
- Create meal plans with start date and duration
- Add recipes to specific dates and meal types
- Track cooking status
- Generate plan summaries
- Support breakfast, lunch, dinner, snacks

**MealPlanEntry Fields**:
- `recipe_id`: The recipe
- `date`: When to cook
- `meal_type`: breakfast, lunch, dinner, snack
- `servings`: Number of servings
- `cooked`: Whether it's been prepared

**Main Methods**:
```python
create_meal_plan(user_id, start_date) -> MealPlan
get_meal_plan(plan_id) -> MealPlan
get_user_plans(user_id) -> List[MealPlan]
add_recipe_to_plan(plan_id, recipe_id, date, meal_type, servings) -> bool
mark_recipe_cooked(plan_id, recipe_id, date) -> bool
get_plan_summary(plan_id) -> Dict {
    "total_recipes": int,
    "cooked_count": int,
    "uncooked_count": int,
    "completion_percent": float
}
```

---

### 4. Database Module (`src/database/recipe_db.py`)

**Purpose**: Handle database operations with Prisma ORM

**Key Features**:
- Manages ID assignment from raw → related tables
- Bulk insert operations
- Relationship management
- Error handling

**Main Methods**:
```python
insert_bulk_recipes(pipeline_output: Dict) -> Dict {
    "success": bool,
    "recipe_ids": List[str],
    "total_recipes": int,
    "total_ingredients": int
}

get_recipe_with_ingredients(recipe_id: str) -> Dict
```

---

## API Endpoints

### Base URL
```
http://localhost:5000
```

### Response Format
All endpoints return JSON. Success responses include data; error responses include error message and details.

```json
// Success
{
  "status": "...",
  "data": {...}
}

// Error
{
  "error": "description",
  "details": "..."
}
```

---

### Health & Info Endpoints

#### `GET /health`
Check API health status.

**Response**:
```json
{
  "status": "OK",
  "service": "recipe-services",
  "version": "1.0.0",
  "environment": "development"
}
```

---

#### `GET /`
Get list of all available endpoints.

**Response**: JSON object with all endpoint documentation

---

### Scraper Endpoints

#### `POST /api/scrape-recipe`
Scrape a single recipe from URL.

**Request**:
```json
{
  "url": "https://www.allrecipes.com/recipe/12345/"
}
```

**Response**:
```json
{
  "title": "Chocolate Chip Cookies",
  "author": "Betty Crocker",
  "host": "allrecipes.com",
  "ingredients": ["2 cups flour", "1 cup sugar", ...],
  "instructions_list": ["Preheat oven...", "Mix ingredients...", ...],
  "yields": "24 cookies",
  "prep_time": "15 minutes",
  "cook_time": "12 minutes",
  "image": "https://...",
  "nutrients": {...},
  "error": null
}
```

---

#### `POST /api/bulk-scrape`
Scrape multiple recipes.

**Request**:
```json
{
  "urls": [
    "https://url1.com",
    "https://url2.com"
  ]
}
```

**Response**:
```json
{
  "results": [
    {recipe1_data},
    {recipe2_data}
  ],
  "count": 2,
  "errors": 0
}
```

---

#### `POST /api/format-and-scrape`
Accept plain text URLs (one per line) and scrape.

**Request**:
```json
{
  "text": "https://url1.com\nhttps://url2.com"
}
```

**Response**: Same as `/bulk-scrape`

---

### Pipeline Endpoints

#### `POST /api/process-recipes`
Process recipes through complete pipeline (scrape → normalize → prepare for DB).

**Request** (Option A - Text):
```json
{
  "text": "https://url1.com\nhttps://url2.com"
}
```

**Request** (Option B - URLs):
```json
{
  "urls": ["https://url1.com", "https://url2.com"]
}
```

**Response**:
```json
{
  "success": true,
  "processed_recipes": [
    {
      "raw_json": {...},
      "recipe_info": {...},
      "normalized_ingredients": [...],
      "raw_ingredients": [...]
    }
  ],
  "count": 2,
  "db_ready": {
    "raw_records": [...],
    "recipe_info_records": [...],
    "dirty_ingredients_records": [...],
    "parsed_ingredients_records": [...]
  }
}
```

---

#### `POST /api/save-recipes-to-db`
Save processed recipes to database (requires Prisma connection).

**Request**:
```json
{
  "pipeline_output": {
    "processed_recipes": [...],
    "db_ready": {...}
  }
}
```

**Response**:
```json
{
  "success": true,
  "recipe_ids": ["id1", "id2", "id3"],
  "total_recipes": 3,
  "total_ingredients": 47
}
```

---

### Phase 1: Allergen & Pantry Endpoints

#### Allergen Checker

##### `POST /api/allergen/check-recipe`
Check single recipe for allergens.

**Request**:
```json
{
  "recipe_id": 1,
  "ingredients": ["wheat flour", "milk", "sugar"]
}
```

**Response**:
```json
{
  "recipe_id": 1,
  "has_allergens": true,
  "allergen_matches": [
    {
      "allergen": "gluten",
      "severity": "severe",
      "ingredients": ["wheat flour"]
    }
  ],
  "suggestions": [
    {
      "ingredient": "wheat flour",
      "alternative": "almond flour"
    }
  ]
}
```

---

##### `POST /api/allergen/check-multiple`
Check multiple recipes.

**Request**:
```json
{
  "recipes": [
    {"recipe_id": 1, "ingredients": [...]},
    {"recipe_id": 2, "ingredients": [...]}
  ]
}
```

**Response**:
```json
{
  "results": [...],
  "count": 2
}
```

---

##### `POST /api/allergen/set-preferences`
Configure user allergen preferences.

**Request**:
```json
{
  "allergens": {
    "gluten": "severe",
    "dairy": "mild"
  },
  "blacklist": {
    "mushrooms": "dislikes"
  },
  "substitutions": {
    "butter": ["coconut oil", 1.0]
  }
}
```

**Response**:
```json
{
  "status": "preferences_updated",
  "allergens": {...},
  "blacklist": {...},
  "substitutions": {...}
}
```

---

##### `POST /api/allergen/is-safe`
Check if recipe is safe.

**Request**:
```json
{
  "recipe_id": 1,
  "ingredients": [...]
}
```

**Response**:
```json
{
  "recipe_id": 1,
  "is_safe": false
}
```

---

#### Pantry Manager

##### `POST /api/pantry/add-item`
Add item to user's pantry.

**Request**:
```json
{
  "user_id": 1,
  "ingredient_name": "flour",
  "amount": 500,
  "unit": "g",
  "storage_location": "pantry",
  "expiration_date": "2025-12-31",
  "notes": "all-purpose flour"
}
```

**Response**:
```json
{
  "status": "item_added",
  "item": {
    "pantry_item_id": 5,
    "user_id": 1,
    "ingredient_name": "flour",
    "amount": 500,
    "unit": "g",
    "storage_location": "pantry",
    "expiration_date": "2025-12-31",
    "is_expired": false,
    "days_until_expiration": 47
  }
}
```

---

##### `GET /api/pantry/get-pantry/<user_id>`
Get all items in user's pantry.

**Response**:
```json
{
  "user_id": 1,
  "items": [...],
  "count": 15
}
```

---

##### `PATCH /api/pantry/update-item/<item_id>`
Update pantry item.

**Request**:
```json
{
  "amount": 250,
  "expiration_date": "2026-01-15",
  "notes": "opened"
}
```

**Response**:
```json
{
  "status": "item_updated",
  "item": {...}
}
```

---

##### `DELETE /api/pantry/remove-item/<item_id>`
Remove item from pantry.

**Response**:
```json
{
  "status": "item_removed",
  "item_id": 5
}
```

---

##### `GET /api/pantry/has-ingredient/<user_id>/<ingredient_name>`
Check if ingredient exists in pantry.

**Response**:
```json
{
  "user_id": 1,
  "ingredient_name": "flour",
  "has_ingredient": true,
  "amount": 500,
  "unit": "g"
}
```

---

##### `GET /api/pantry/expiring-soon/<user_id>?days=7`
Get items expiring within N days.

**Response**:
```json
{
  "user_id": 1,
  "days": 7,
  "items": [...],
  "count": 3
}
```

---

##### `GET /api/pantry/expired/<user_id>`
Get expired items.

**Response**:
```json
{
  "user_id": 1,
  "expired_items": [...],
  "count": 2
}
```

---

##### `GET /api/pantry/by-location/<user_id>/<location>`
Get items in specific storage location.

**Response**:
```json
{
  "user_id": 1,
  "location": "fridge",
  "items": [...],
  "count": 8
}
```

---

##### `POST /api/pantry/remove-expired/<user_id>`
Remove all expired items.

**Response**:
```json
{
  "status": "expired_items_removed",
  "user_id": 1,
  "count": 2
}
```

---

### Phase 2: Unit Converter, Aggregator, Grocery List

#### Unit Converter

##### `POST /api/converter/convert`
Convert between units.

**Request**:
```json
{
  "amount": 100,
  "from_unit": "g",
  "to_unit": "oz"
}
```

**Response**:
```json
{
  "original": {"amount": 100, "unit": "g"},
  "converted": {"amount": 3.53, "unit": "oz"}
}
```

---

##### `POST /api/converter/batch-convert`
Convert multiple measurements.

**Request**:
```json
{
  "conversions": [
    {"amount": 100, "from_unit": "g", "to_unit": "oz"},
    {"amount": 2, "from_unit": "cups", "to_unit": "ml"}
  ]
}
```

**Response**:
```json
{
  "results": [...],
  "count": 2
}
```

---

##### `POST /api/converter/ingredient-convert`
Convert using ingredient-specific density.

**Request**:
```json
{
  "ingredient": "flour",
  "amount": 100,
  "from_unit": "g",
  "to_unit": "cups"
}
```

**Response**:
```json
{
  "ingredient": "flour",
  "original": {"amount": 100, "unit": "g"},
  "converted": {"amount": 0.79, "unit": "cups"}
}
```

---

##### `GET /api/converter/available-units`
Get list of available units.

**Response**:
```json
{
  "metric": ["g", "kg", "ml", "l"],
  "imperial": ["oz", "lb", "cup", "tsp", "tbsp"],
  "base": ["count"]
}
```

---

#### Pantry Aggregator

##### `POST /api/aggregator/aggregate`
Aggregate ingredients from recipes.

**Request**:
```json
{
  "recipes": [
    {
      "recipe_id": 1,
      "servings": 4,
      "ingredients": [
        {"name": "flour", "amount": 200, "unit": "g"}
      ]
    }
  ]
}
```

**Response**:
```json
{
  "total_items": 1,
  "ingredients": [
    {
      "ingredient_name": "flour",
      "total_amount": 200,
      "unit": "g",
      "recipe_sources": [1]
    }
  ]
}
```

---

##### `POST /api/aggregator/with-pantry`
Aggregate and calculate shopping needs.

**Request**:
```json
{
  "user_id": 1,
  "recipes": [...]
}
```

**Response**:
```json
{
  "user_id": 1,
  "total_aggregated": 5,
  "items_to_buy": 3,
  "shopping_list": [
    {
      "ingredient": "flour",
      "needed": 500,
      "have": 200,
      "to_buy": 300,
      "unit": "g",
      "recipes": [1, 3]
    }
  ]
}
```

---

##### `POST /api/aggregator/by-category`
Aggregate and group by category.

**Request**:
```json
{
  "recipes": [...]
}
```

**Response**:
```json
{
  "categories": {
    "grains": [...],
    "proteins": [...],
    "vegetables": [...]
  },
  "total_items": 12
}
```

---

#### Grocery List Generator

##### `POST /api/grocery/generate`
Generate grocery list from recipes.

**Request**:
```json
{
  "user_id": 1,
  "recipes": [...],
  "user_allergens": ["gluten", "dairy"]
}
```

**Response**:
```json
{
  "list_id": 42,
  "user_id": 1,
  "items": [...],
  "allergen_warnings": ["Contains dairy: milk, butter"],
  "created_at": "2025-11-14T10:30:00Z",
  "total_items": 18,
  "total_cost_estimate": 45.99
}
```

---

##### `GET /api/grocery/list/<list_id>`
Get specific grocery list.

**Response**: Same as generate with purchase status.

---

##### `PATCH /api/grocery/list/<list_id>/mark-purchased`
Mark item as purchased.

**Request**:
```json
{
  "item_name": "milk",
  "price": 3.99,
  "store": "Walmart"
}
```

**Response**:
```json
{
  "status": "item_marked_purchased",
  "list_id": 42,
  "item_name": "milk",
  "price": 3.99,
  "store": "Walmart"
}
```

---

##### `DELETE /api/grocery/list/<list_id>/delete`
Delete grocery list.

**Response**:
```json
{
  "status": "list_deleted",
  "list_id": 42
}
```

---

##### `GET /api/grocery/user/<user_id>/lists`
Get all lists for user.

**Response**:
```json
{
  "user_id": 1,
  "lists": [
    {
      "list_id": 42,
      "created_at": "2025-11-14T10:30:00Z",
      "total_items": 18,
      "purchased_count": 5,
      "total_cost_estimate": 45.99
    }
  ],
  "count": 3
}
```

---

##### `GET /api/grocery/list/<list_id>/summary`
Get list summary statistics.

**Response**:
```json
{
  "list_id": 42,
  "total_items": 18,
  "purchased": 5,
  "remaining": 13,
  "completion_percent": 27.8,
  "estimated_cost": 45.99,
  "actual_cost": 12.50,
  "allergen_warnings": 1
}
```

---

### Phase 3: Price Comparator, Meal Planner, Ingredients

#### Price Comparator

##### `POST /api/price/add`
Add price data for ingredient.

**Request**:
```json
{
  "ingredient": "milk",
  "store": "Walmart",
  "price": 3.99,
  "unit": "gallon",
  "quantity": 1,
  "date": "2025-11-14"
}
```

**Response**:
```json
{
  "status": "price_added",
  "ingredient": "milk",
  "store": "Walmart",
  "price": 3.99
}
```

---

##### `GET /api/price/get/<ingredient>`
Get all prices for ingredient.

**Response**:
```json
{
  "ingredient": "milk",
  "price_points": [
    {
      "store": "Walmart",
      "price": 3.99,
      "unit": "gallon",
      "date": "2025-11-14"
    }
  ],
  "count": 3
}
```

---

##### `POST /api/price/cheapest`
Find cheapest option.

**Request**:
```json
{
  "ingredient": "milk",
  "quantity": 1,
  "unit": "gallon"
}
```

**Response**:
```json
{
  "ingredient": "milk",
  "cheapest": {
    "store": "Costco",
    "price": 2.99,
    "unit": "gallon"
  }
}
```

---

##### `POST /api/price/compare-stores`
Compare prices across stores.

**Request**:
```json
{
  "ingredients": ["milk", "bread", "eggs"],
  "quantity": {
    "milk": 1,
    "bread": 1,
    "eggs": 12
  }
}
```

**Response**:
```json
{
  "store_comparison": {
    "Walmart": 25.99,
    "Costco": 23.50,
    "Kroger": 26.75
  },
  "ingredients_count": 3
}
```

---

##### `POST /api/price/apply-coupon`
Calculate price with coupon.

**Request**:
```json
{
  "ingredient": "milk",
  "original_price": 3.99,
  "coupon_discount": 0.50,
  "coupon_type": "fixed"
}
```

**Response**:
```json
{
  "ingredient": "milk",
  "original_price": 3.99,
  "coupon_discount": 0.50,
  "coupon_type": "fixed",
  "final_price": 3.49,
  "savings": 0.50
}
```

---

##### `GET /api/price/snap-eligible`
Get SNAP-eligible items.

**Response**:
```json
{
  "snap_eligible_items": [
    "milk",
    "eggs",
    "bread",
    "rice"
  ],
  "count": 4
}
```

---

#### Meal Planner

##### `POST /api/meal-plan/create`
Create new meal plan.

**Request**:
```json
{
  "user_id": 1,
  "start_date": "2025-11-15"
}
```

**Response**:
```json
{
  "plan_id": 10,
  "user_id": 1,
  "start_date": "2025-11-15",
  "duration_days": 7,
  "entries": [],
  "created_at": "2025-11-14T10:30:00Z"
}
```

---

##### `GET /api/meal-plan/plan/<plan_id>`
Get meal plan details.

**Response**:
```json
{
  "plan_id": 10,
  "user_id": 1,
  "start_date": "2025-11-15",
  "duration_days": 7,
  "entries": [
    {
      "recipe_id": 123,
      "date": "2025-11-15",
      "meal_type": "lunch",
      "servings": 4,
      "cooked": false
    }
  ],
  "created_at": "2025-11-14T10:30:00Z"
}
```

---

##### `POST /api/meal-plan/plan/<plan_id>/add-recipe`
Add recipe to meal plan.

**Request**:
```json
{
  "recipe_id": 123,
  "date": "2025-11-15",
  "meal_type": "lunch",
  "servings": 4
}
```

**Response**:
```json
{
  "status": "recipe_added",
  "plan_id": 10,
  "recipe_id": 123,
  "date": "2025-11-15",
  "meal_type": "lunch"
}
```

---

##### `PATCH /api/meal-plan/plan/<plan_id>/mark-cooked`
Mark recipe as cooked.

**Request**:
```json
{
  "recipe_id": 123,
  "date": "2025-11-15"
}
```

**Response**:
```json
{
  "status": "recipe_marked_cooked",
  "plan_id": 10,
  "recipe_id": 123,
  "date": "2025-11-15"
}
```

---

##### `GET /api/meal-plan/plan/<plan_id>/summary`
Get meal plan summary.

**Response**:
```json
{
  "plan_id": 10,
  "start_date": "2025-11-15",
  "duration_days": 7,
  "total_recipes": 14,
  "cooked_count": 5,
  "uncooked_count": 9,
  "completion_percent": 35.7
}
```

---

##### `GET /api/meal-plan/user/<user_id>/plans`
Get all meal plans for user.

**Response**:
```json
{
  "user_id": 1,
  "plans": [
    {
      "plan_id": 10,
      "start_date": "2025-11-15",
      "duration_days": 7,
      "entries_count": 14,
      "created_at": "2025-11-14T10:30:00Z"
    }
  ],
  "count": 3
}
```

---

#### Ingredient Database

##### `GET /api/ingredients/all`
Get all ingredients in database.

**Response**:
```json
{
  "ingredients": [...],
  "count": 450
}
```

---

##### `POST /api/ingredients/add`
Add new ingredient.

**Request**:
```json
{
  "name": "chicken breast",
  "category": "protein",
  "unit": "g",
  "cost_estimate": 8.99,
  "allergens": ["none"],
  "aliases": ["chicken", "breast"]
}
```

**Response**:
```json
{
  "status": "ingredient_added",
  "name": "chicken breast",
  "category": "protein"
}
```

---

##### `GET /api/ingredients/search?query=flour&limit=10`
Search for ingredients.

**Response**:
```json
{
  "query": "flour",
  "results": [
    {
      "name": "all-purpose flour",
      "category": "grain",
      "aliases": ["flour", "white flour"]
    }
  ],
  "count": 5
}
```

---

##### `GET /api/ingredients/get/<ingredient_name>`
Get ingredient details.

**Response**:
```json
{
  "name": "all-purpose flour",
  "category": "grain",
  "unit": "g",
  "cost_estimate": 2.99,
  "allergens": ["gluten"],
  "aliases": ["flour", "white flour"]
}
```

---

##### `GET /api/ingredients/by-category/<category>`
Get ingredients by category.

**Response**:
```json
{
  "category": "grain",
  "ingredients": [...],
  "count": 25
}
```

---

##### `GET /api/ingredients/snap-eligible`
Get SNAP-eligible ingredients.

**Response**:
```json
{
  "snap_eligible": ["milk", "eggs", "bread", "rice"],
  "count": 4
}
```

---

##### `GET /api/ingredients/allergens/<ingredient_name>`
Get allergens for ingredient.

**Response**:
```json
{
  "ingredient": "all-purpose flour",
  "allergens": ["gluten"]
}
```

---

##### `PATCH /api/ingredients/update-allergens`
Update ingredient allergens.

**Request**:
```json
{
  "ingredient_name": "all-purpose flour",
  "allergens": ["gluten"]
}
```

**Response**:
```json
{
  "status": "allergens_updated",
  "ingredient_name": "all-purpose flour",
  "allergens": ["gluten"]
}
```

---

## Data Flow

### Recipe Scraping & Processing Flow

```
User Request (URLs)
    ↓
Scraper Service
    ├─ recipe_scrapers library
    ├─ Extract HTML data
    └─ Return raw recipe JSON
    ↓
Ingredient Normalizer
    ├─ Parse each ingredient string
    ├─ Extract quantity, unit, name
    └─ Return structured data
    ↓
Nutrient Normalizer
    ├─ Parse nutrient data
    └─ Structure for storage
    ↓
Recipe Pipeline
    ├─ Combine all above
    └─ Prepare database records
    ↓
Database (Prisma)
    ├─ Insert raw_recipes table
    ├─ Insert recipe_info table
    ├─ Insert ingredients tables
    └─ Track IDs through chain
    ↓
JSON Response
```

### Pantry & Shopping Flow

```
User Adds Recipes
    ↓
Pantry Aggregator
    ├─ Combine all ingredients
    └─ Deduplicate & sum amounts
    ↓
Pantry Manager
    ├─ Check user's inventory
    └─ Calculate shortages
    ↓
Grocery List Generator
    ├─ Create shopping list
    ├─ Flag allergens
    ├─ Estimate costs
    └─ Save to database
    ↓
User Marks Items Purchased
    ↓
Update Prices & Grocery List
```

### Allergen Checking Flow

```
User Sets Preferences
    ├─ Allergens (severity levels)
    ├─ Ingredient blacklist
    └─ Substitution preferences
    ↓
Allergen Checker Initialized
    ↓
User Requests Recipe Check
    ↓
Allergen Checker
    ├─ Pattern match ingredients
    ├─ Check against allergens
    ├─ Look up blacklist items
    └─ Generate alternatives
    ↓
AllergenFlag Response
    ├─ has_allergens (bool)
    ├─ allergen_matches (list)
    └─ suggestions (list)
```

---

## Configuration & Setup

### Environment Variables (`.env`)

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# FastAPI
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000

# CORS
CORS_ORIGINS=*

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Scraper
SCRAPER_TIMEOUT=30
SCRAPER_RETRIES=3
```

### Settings Module (`config/settings.py`)

Centralized configuration management:
- Database connection
- Flask/FastAPI configuration
- CORS settings
- Logging configuration
- Scraper timeouts
- API keys

### Logging (`config/logging.py`)

Configures Python logging with:
- Console output
- Optional file logging
- Configurable log levels
- Formatted log messages

---

## Dependencies

### Production Dependencies

```
beautifulsoup4==4.14.2          # HTML parsing
recipe_scrapers==14.46.0        # Recipe website scraping
ingredient_parser==1.5.1        # Ingredient parsing
requests==2.32.5                # HTTP requests
flask==3.0.0                    # Web framework
flask-cors==4.0.0               # CORS support
prisma==0.13.0                  # ORM
python-dotenv==1.0.0            # Environment variables
pydantic==2.5.0                 # Data validation
```

### Development Dependencies

```
pytest==9.0.1                   # Testing framework
pytest-asyncio==0.21.1          # Async test support
black==23.12.0                  # Code formatting
flake8==6.1.0                   # Linting
mypy==1.7.0                     # Type checking
isort==5.13.2                   # Import sorting
```

---

## Development Guide

### Running the Development Server

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Set up environment
cp .env.example .env
# Edit .env with your settings

# Start development server
python scripts/dev_server.py

# Server will be available at http://localhost:5000
```

### Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_api_endpoints.py

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_api_phase1.py::test_allergen_check_recipe
```

### Code Quality

```bash
# Format code with Black
black src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/

# Sort imports
isort src/ tests/
```

### Project Structure Best Practices

1. **Modular Design**: Each module is independently importable
2. **Separation of Concerns**: Business logic separate from routes
3. **Error Handling**: Comprehensive exception handling with informative messages
4. **Type Hints**: Full type annotations for better code clarity
5. **Documentation**: Docstrings for all public functions
6. **Testing**: Unit tests for core functionality

### Adding New Endpoints

1. Create new route in appropriate phase file (`phase1_routes.py`, etc.)
2. Import service module at top
3. Create route function with error handling
4. Add to Flask blueprint
5. Document in this file
6. Add tests in `tests/` directory

### Database Integration (Prisma)

```bash
# Generate Prisma client
prisma generate

# Create new migration
prisma migrate dev --name migration_name

# Apply migrations
prisma migrate deploy

# Open Prisma Studio
prisma studio
```

---

## Key Features Summary

| Feature                | Module                           | Endpoint                                 |
| ---------------------- | -------------------------------- | ---------------------------------------- |
| Recipe Scraping        | `scraper_service.py`             | `/api/scrape-recipe`, `/api/bulk-scrape` |
| Ingredient Parsing     | `ingredient_normalizer.py`       | `/api/process-recipes`                   |
| Allergen Detection     | `allergen_checker.py`            | `/api/allergen/*`                        |
| Pantry Management      | `pantry_manager.py`              | `/api/pantry/*`                          |
| Unit Conversion        | `unit_converter.py`              | `/api/converter/*`                       |
| Ingredient Aggregation | `pantry_aggregator.py`           | `/api/aggregator/*`                      |
| Grocery Lists          | `grocery_list_generator.py`      | `/api/grocery/*`                         |
| Price Comparison       | `price_comparator.py`            | `/api/price/*`                           |
| Meal Planning          | `recipe_meal_planner.py`         | `/api/meal-plan/*`                       |
| Ingredient Database    | `ingredient_database_manager.py` | `/api/ingredients/*`                     |

---

## Future Enhancements

1. **Real-time Updates**: WebSocket support for live grocery list updates
2. **ML Integration**: Recommendation engine for recipes
3. **Multi-language Support**: Support for international recipes
4. **Mobile App**: React Native or Flutter app
5. **Advanced Search**: Elasticsearch integration for ingredient search
6. **Nutritional Analysis**: Detailed macro/micronutrient tracking
7. **Community Features**: Recipe sharing and reviews
8. **Integration**: Connect with grocery delivery services

---

## Support & Troubleshooting

### Common Issues

**Database Connection Error**
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Run migrations: `prisma migrate deploy`

**Scraper Timeout**
- Increase SCRAPER_TIMEOUT in .env
- Check website accessibility
- Some websites may not be supported

**Import Errors**
- Ensure PYTHONPATH includes project root
- Run: `export PYTHONPATH="${PYTHONPATH}:/path/to/recipe-services"`
- Or use: `python scripts/dev_server.py` which sets path

**CORS Errors**
- Update CORS_ORIGINS in .env
- Development: `CORS_ORIGINS=*`
- Production: Specify allowed domains

---

## Summary

Recipe Services is a comprehensive, modular backend system for recipe management with advanced features for allergen tracking, inventory management, meal planning, and price comparison. The architecture emphasizes reusability, maintainability, and extensibility through careful separation of concerns and comprehensive API documentation.

