# COMPLETE DATABASE DESIGN SPECIFICATION
**Last Updated:** November 13, 2025  
**Status:** Ready for Implementation (MVP Phase)

---

## TABLE OF CONTENTS
1. [Core Modules to Build](#core-modules-to-build)
2. [Complete Database Schema](#complete-database-schema)
3. [Data Flow & Relationships](#data-flow--relationships)
4. [API Endpoints](#api-endpoints)
5. [Implementation Priorities](#implementation-priorities)

---

## CORE MODULES TO BUILD

### **Already Exist**
- ✅ `scraper_service.py` - Scrapes recipe data from URLs
- ✅ `ingredient_normalizer.py` - Parses ingredients into structured format
- ✅ `nutrient_normalizer.py` - Splits nutrients (amount + unit)
- ✅ `bulk_formatter.py` - Formats URLs

### **To Build (Priority Order)**

#### **TIER 1: CORE FUNCTIONALITY**

1. **`unit_converter.py`** (Parser module)
   - Converts between metric/imperial
   - Handles density conversions (cups to grams)
   - Stores conversion factors for common ingredients
   - Toggle: user preference (metric vs imperial)
   - NOTE: Store metric in DB, convert at API response level

2. **`pantry_aggregator.py`** (Parser module)
   - Aggregates ingredients across recipes
   - Groups by normalized ingredient name
   - Sums quantities with unit matching
   - Creates ingredient synonym matching
   - Calculates grocery_list_items from recipe demand

3. **`allergen_checker.py`** (Parser module)
   - Flags recipes with user allergens
   - Suggests alternatives from user's substitution list
   - Validates ingredient safety
   - Returns allergen severity level

4. **`grocery_list_generator.py`** (Pipeline module)
   - Takes recipe_ids + user_id
   - Calls pantry_aggregator to combine ingredients
   - Calls allergen_checker to flag issues
   - Calculates pantry_shortage (needed - pantry_has)
   - Returns grocery_list with amounts after pantry deduction

#### **TIER 2: USER PREFERENCES & TRACKING**

5. **`user_preference_manager.py`** (Service module)
   - Manages allergen preferences
   - Manages ingredient blacklist
   - Manages ingredient substitutions
   - Manages unit preferences (metric/imperial)
   - Manages default grocery store for price comparison

6. **`pantry_manager.py`** (Service module)
   - Add/remove/update pantry items
   - Track expiration dates
   - Track storage location
   - Calculate total pantry value
   - Check if ingredient is in stock

#### **TIER 3: ADVANCED FEATURES (Post-MVP)**

7. **`price_comparator.py`** (Service module)
   - Query grocery store APIs
   - Compare prices across stores
   - Apply coupons/discounts
   - Calculate best deal
   - Track SNAP eligibility

8. **`recipe_meal_planner.py`** (Pipeline module)
   - Plan meals for week
   - Generate grocery lists from meal plan
   - Track what's being cooked
   - Update pantry after cooking

9. **`ingredient_database_manager.py`** (Service module)
   - Maintain ingredients_master
   - Track allergens per ingredient
   - Track SNAP eligibility
   - Manage ingredient aliases/synonyms
   - Update ingredient prices

---

## COMPLETE DATABASE SCHEMA

### **USER & AUTHENTICATION** (Users table already exists in your Prisma setup)
```sql
-- Existing, keep as-is
Table: users
- user_id (PK)
- email
- password_hash
- username
- created_at
- updated_at
```

---

### **CORE RECIPE TABLES** (Already exist, no changes)
```sql
Table: recipes
- recipe_id (PK)
- url (UNIQUE)
- canonical_url
- host
- title
- author
- description
- category
- cuisine
- image
- yields
- prep_time (INT - minutes)
- cook_time (INT - minutes)
- total_time (INT - minutes)
- ratings (FLOAT)
- ratings_count (INT)
- site_name
- language
- cooking_method
- dietary_restrictions
- created_at
- updated_at

Table: recipe_ingredients
- ingredient_id (PK)
- recipe_id (FK) → recipes
- raw_ingredient (original text)
- amount1_quantity (FLOAT)
- amount1_unit (VARCHAR: g, cup, oz, etc.)
- amount1_text (original: "2 tablespoons")
- amount1_confidence (FLOAT: 0-1)
- amount2_quantity (FLOAT, nullable)
- amount2_unit (VARCHAR, nullable)
- amount2_text (nullable - range amounts)
- name_text (normalized: "unsalted butter")
- name_confidence (FLOAT)
- size_text (medium, large, etc.)
- size_confidence (FLOAT)
- preparation_text (chopped, diced, softened)
- preparation_confidence (FLOAT)
- comment_text (see note, optional)
- comment_confidence (FLOAT)
- purpose_text (optional)
- purpose_confidence (FLOAT)
- foundation_foods (standardized: "Butter, stick, unsalted")
- created_at

Table: recipe_nutrients
- nutrient_id (PK)
- recipe_id (FK) → recipes
- nutrient_name (calories, protein, fat, carbohydrates, etc.)
- amount (FLOAT or NULL)
- unit (kcal, g, mg, etc.)
- raw_value (original text from scraper)
- created_at
-- NOTE: For relational DB with common nutrients as columns, see OPTION 3 below

Table: recipe_instructions
- instruction_id (PK)
- recipe_id (FK) → recipes
- step_number (INT)
- instruction_text
- created_at
```

---

### **NUTRIENT STORAGE OPTIONS** (Choose ONE for recipes table)

#### **OPTION 1: Separate Key-Value Table (Recommended for flexibility)**
```sql
-- Use recipe_nutrients table above
-- Query: SELECT * FROM recipe_nutrients WHERE recipe_id = 1
-- Pros: Easy to add new nutrients, queryable
-- Cons: Requires JOIN for full recipe
```

#### **OPTION 2: Hybrid (Common columns + JSON)**
```sql
ALTER TABLE recipes ADD COLUMNS (
  calories (FLOAT),
  protein_g (FLOAT),
  fat_g (FLOAT),
  carbohydrates_g (FLOAT),
  fiber_g (FLOAT),
  sugar_g (FLOAT),
  sodium_g (FLOAT),
  extra_nutrients (JSON)  -- for uncommon nutrients
);
-- Query: SELECT * FROM recipes WHERE calories > 500
-- Pros: Fast queries on common macros
-- Cons: Rigid for uncommon nutrients
-- DECISION: Use this approach
```

#### **OPTION 3: Full Normalization (Not recommended)**
```sql
-- Every nutrient gets a column
-- Not recommended - too many NULL columns
-- Skip this
```

---

### **PANTRY TABLES** (NEW - User inventory)
```sql
Table: pantry_items
- pantry_item_id (PK)
- user_id (FK) → users
- ingredient_name (VARCHAR, normalized lowercase: "all-purpose flour")
- amount (FLOAT)
- unit (VARCHAR: g, ml, cup, oz, count, etc.)
- expiration_date (DATE, nullable)
- purchased_date (DATE)
- storage_location (VARCHAR: fridge, freezer, pantry, etc.)
- notes (TEXT, optional)
- created_at
- updated_at
- INDEX: (user_id, ingredient_name) for fast lookups
- UNIQUE: (user_id, ingredient_name, storage_location) -- prevent duplicates
```

---

### **GROCERY LIST TABLES** (NEW - User shopping)
```sql
Table: grocery_lists
- list_id (PK)
- user_id (FK) → users
- week_start_date (DATE, optional)
- created_at
- completed_date (DATE, nullable)
- notes (TEXT, optional)

Table: grocery_list_items
- list_item_id (PK)
- list_id (FK) → grocery_lists
- ingredient_name (VARCHAR, normalized)
- needed_total_amount (FLOAT) -- sum of all recipes
- unit (VARCHAR)
- pantry_amount_available (FLOAT) -- what user already has
- amount_to_purchase (FLOAT) -- needed_total - pantry_available
- purchased (BOOLEAN DEFAULT FALSE)
- purchased_amount (FLOAT, nullable)
- purchased_unit (VARCHAR, nullable)
- purchased_date (DATE, nullable)
- purchased_price_total (DECIMAL(10,2), nullable)
- price_per_unit (DECIMAL(10,2), nullable)
- store_purchased_from (VARCHAR, nullable)
- recipe_breakdown (JSON) -- [{"recipe_id": 1, "recipe_title": "Apple Crisp", "amount": 350}]
- allergen_flag (BOOLEAN DEFAULT FALSE)
- allergen_note (VARCHAR, nullable)
- created_at
- updated_at
```

---

### **USER PREFERENCES TABLES** (NEW)

#### **Allergen Management**
```sql
Table: user_allergens
- allergen_id (PK)
- user_id (FK) → users
- allergen_name (VARCHAR: "shellfish", "peanuts", "gluten", etc.)
- severity (ENUM: mild, moderate, severe, life-threatening)
- created_at
- UNIQUE: (user_id, allergen_name)
```

#### **Ingredient Blacklist**
```sql
Table: user_ingredient_blacklist
- blacklist_id (PK)
- user_id (FK) → users
- ingredient_name (VARCHAR, normalized)
- reason (VARCHAR: "allergic", "dislikes", "dietary", etc.)
- suggested_alternative (VARCHAR, nullable)
- created_at
- UNIQUE: (user_id, ingredient_name)
```

#### **Ingredient Substitutions**
```sql
Table: user_ingredient_substitutions
- substitution_id (PK)
- user_id (FK) → users
- original_ingredient (VARCHAR, normalized)
- substitute_ingredient (VARCHAR, normalized)
- conversion_ratio (FLOAT DEFAULT 1.0)
  -- 1 cup flour = 0.8 cup almond flour, so ratio = 0.8
- preferred (BOOLEAN DEFAULT FALSE) -- use by default?
- created_at
- UNIQUE: (user_id, original_ingredient)
```

#### **User Preferences**
```sql
Table: user_preferences
- preference_id (PK)
- user_id (FK) → users UNIQUE
- preferred_unit_system (ENUM: metric, imperial)
- default_grocery_store (VARCHAR: "Walmart", "Whole Foods", etc., nullable)
- auto_update_pantry_after_cooking (BOOLEAN DEFAULT FALSE)
- grocery_list_price_threshold (DECIMAL(10,2), nullable) -- budget
- created_at
- updated_at
```

---

### **INGREDIENT INTELLIGENCE TABLES** (NEW - Reference data)

#### **Master Ingredient Database**
```sql
Table: ingredients_master
- ingredient_id (PK)
- canonical_name (VARCHAR, UNIQUE) -- "all-purpose flour"
- category (VARCHAR: baking, produce, meat, dairy, spices, etc.)
- aliases (JSON) -- ["AP flour", "flour", "wheat flour"]
- known_allergens (JSON) -- ["gluten", "wheat"]
- common_units (JSON) -- ["g", "cup", "oz", "tablespoon"]
- shelf_life_days (INT, nullable) -- how long typically good for
- snap_eligible (BOOLEAN, nullable)
- density_g_per_cup (FLOAT, nullable) -- for volume conversions
- created_at
- updated_at
```

#### **Ingredient Prices** (For future price comparator)
```sql
Table: ingredient_prices
- price_id (PK)
- ingredient_id (FK) → ingredients_master
- store_name (VARCHAR: "Walmart", "Target", "Whole Foods", etc.)
- unit_size (VARCHAR: "1 lb", "500g", "bunch", etc.)
- price (DECIMAL(10,2))
- currency (VARCHAR DEFAULT "USD")
- coupon_code (VARCHAR, nullable)
- coupon_discount_percent (FLOAT, nullable)
- snap_eligible (BOOLEAN, nullable)
- last_updated (TIMESTAMP)
- api_source (VARCHAR: "walmart_api", "kroger_api", etc., nullable)
```

---

### **RECIPE EDITING & ANALYTICS TABLES** (NEW - Future features)

#### **Soft Delete**
```sql
ALTER TABLE recipes ADD COLUMNS (
  is_deleted (BOOLEAN DEFAULT FALSE),
  deleted_at (TIMESTAMP, nullable),
  deleted_by_user_id (INT FK → users, nullable)
);

-- Query active recipes:
-- SELECT * FROM recipes WHERE is_deleted = FALSE
```

#### **Favorites**
```sql
Table: user_favorites
- favorite_id (PK)
- user_id (FK) → users
- recipe_id (FK) → recipes
- created_at
- notes (TEXT, nullable)
- UNIQUE: (user_id, recipe_id)
- INDEX: user_id for fast lookups
```

#### **Recipe Edits** (Audit trail)
```sql
Table: recipe_edits
- edit_id (PK)
- recipe_id (FK) → recipes
- user_id (FK) → users (who edited)
- field_changed (VARCHAR: title, ingredients, instructions, etc.)
- old_value (TEXT)
- new_value (TEXT)
- edited_at (TIMESTAMP DEFAULT NOW())
```

#### **Meal Plans** (Future)
```sql
Table: meal_plans
- plan_id (PK)
- user_id (FK) → users
- week_start_date (DATE)
- created_at

Table: meal_plan_recipes
- meal_plan_recipe_id (PK)
- plan_id (FK) → meal_plans
- recipe_id (FK) → recipes
- planned_date (DATE)
- servings (INT)
```

---

## DATA FLOW & RELATIONSHIPS

### **Flow 1: Recipe Scraping**
```
URL 
  ↓
scraper_service.py (scrapes raw data)
  ↓
Raw data inserted into:
  - recipes
  - recipe_ingredients (parsed)
  - recipe_nutrients
  - recipe_instructions
```

### **Flow 2: Grocery List Generation**
```
User selects recipes [R1, R2, R3]
  ↓
grocery_list_generator.py:
  1. Get recipe_ids
  2. Extract recipe_ingredients for each
  3. Call pantry_aggregator.py:
     - Group by ingredient_name (normalized)
     - Sum amounts
     - Match units
  4. Call allergen_checker.py:
     - Check user_allergens
     - Check user_ingredient_blacklist
     - Flag matches
  5. Calculate: needed_amount - pantry_available
  ↓
Create grocery_list + grocery_list_items
```

### **Flow 3: Pantry Management**
```
User adds to pantry:
  "750g flour"
  ↓
pantry_manager.py:
  1. Normalize ingredient_name
  2. Check if exists in user's pantry
  3. If exists: ADD to amount
  4. If new: CREATE pantry_item
  ↓
pantry_items table updated
  ↓
When user views grocery_list:
  grocery_list_items.pantry_amount_available 
    gets updated from pantry_items
```

### **Flow 4: Recipe Cooking (Future)**
```
User marks "Made Apple Crisp" recipe
  ↓
System looks up recipe_ingredients
  ↓
For each ingredient:
  pantry_item.amount -= recipe_ingredient.amount
  ↓
pantry_items updated automatically
```

---

## API ENDPOINTS

### **Recipe Management**
```
POST /api/scrape-recipe
  - Input: {"url": "..."}
  - Output: Recipe with all fields

POST /api/bulk-scrape
  - Input: {"urls": ["...", "..."]}
  - Output: Array of recipes

POST /api/process-recipes
  - Input: {"urls": [...]}
  - Output: Full pipeline (raw + normalized + db_ready)
```

### **Pantry Management**
```
POST /pantry
  - Input: {"ingredient_name": "flour", "amount": 750, "unit": "g", "expiration_date": "2025-12-31"}
  - Output: Created pantry_item

GET /pantry
  - Output: All user's pantry_items

PATCH /pantry/{pantry_item_id}
  - Input: {"amount": 500} or {"expiration_date": "..."}
  - Output: Updated pantry_item

DELETE /pantry/{pantry_item_id}
  - Output: Confirmation
```

### **Grocery List Management**
```
POST /grocery-lists
  - Input: {"recipe_ids": [1, 2, 3], "week_start_date": "2025-11-20"}
  - Output: grocery_list with items (amounts after pantry deduction)

GET /grocery-lists/{list_id}
  - Output: Full grocery list with all items + allergen flags

PATCH /grocery-lists/{list_id}/items/{item_id}
  - Input: {"purchased": true, "purchased_price_total": 2.50, "store": "Walmart"}
  - Output: Updated list_item

DELETE /grocery-lists/{list_id}
  - Output: Confirmation (or soft delete)
```

### **User Preferences**
```
POST /user/allergens
  - Input: {"allergen_name": "gluten", "severity": "mild"}
  - Output: Created allergen

DELETE /user/allergens/{allergen_id}
  - Output: Confirmation

POST /user/blacklist
  - Input: {"ingredient_name": "mushrooms", "suggested_alternative": "zucchini"}
  - Output: Created blacklist_item

POST /user/substitutions
  - Input: {"original": "butter", "substitute": "coconut oil", "ratio": 1.0, "preferred": true}
  - Output: Created substitution

PATCH /user/preferences
  - Input: {"preferred_unit_system": "metric", "default_grocery_store": "Walmart"}
  - Output: Updated preferences
```

### **Favorites** (Future)
```
POST /favorites
  - Input: {"recipe_id": 123, "notes": "great dessert"}
  - Output: Created favorite

DELETE /favorites/{favorite_id}
  - Output: Confirmation

GET /user/favorites
  - Output: Array of user's favorite recipes
```

---

## IMPLEMENTATION PRIORITIES

### **PHASE 1: MVP (Scraper + Pantry + Allergen Basics)**
**Timeline: Week 1-2**

Tables needed:
- ✅ recipes (already exists)
- ✅ recipe_ingredients (already exists)
- ✅ recipe_nutrients (add nutrients columns to recipes instead)
- pantry_items (CREATE)
- user_allergens (CREATE)
- user_ingredient_blacklist (CREATE)
- user_preferences (CREATE)

Modules needed:
- ✅ scraper_service
- ✅ ingredient_normalizer
- ✅ nutrient_normalizer
- allergen_checker (BUILD)
- pantry_manager (BUILD)

Features:
- ✅ Scrape recipes
- ✅ Parse ingredients
- Add/remove pantry items manually
- Flag recipes with allergens
- Suggest substitutions

---

### **PHASE 2: Grocery Lists**
**Timeline: Week 3-4**

Tables needed:
- grocery_lists (CREATE)
- grocery_list_items (CREATE)
- user_ingredient_substitutions (CREATE)
- ingredients_master (CREATE)

Modules needed:
- grocery_list_generator (BUILD)
- pantry_aggregator (BUILD)
- unit_converter (BUILD) -- metric/imperial toggle

Features:
- Generate grocery lists from recipes
- Show what user needs to buy (after pantry deduction)
- Unit conversions
- Auto-suggest substitutions

---

### **PHASE 3: Advanced Features (Post-MVP)**
**Timeline: Future**

Tables needed:
- ingredient_prices (CREATE)
- recipe_edits (CREATE)
- user_favorites (CREATE)
- meal_plans (CREATE)

Modules needed:
- price_comparator (BUILD)
- recipe_meal_planner (BUILD)
- ingredient_database_manager (BUILD)

Features:
- Price comparison across stores
- Meal planning for week
- Favorites/bookmarks
- Edit history

---

## FINAL CHECKLIST

### **Before Building Database:**
- [ ] Review all tables above
- [ ] Confirm nutrient storage approach (hybrid with common columns)
- [ ] Decide on soft delete vs archive table
- [ ] Plan ingredient alias strategy (synonyms table? JSON? normalized function?)
- [ ] Choose price comparison stores (Walmart, Kroger, Target)
- [ ] Confirm user authentication method (existing Prisma setup?)

### **Database Creation Order:**
1. Create user-related tables (if not exists)
2. Create recipe core tables (recipes, recipe_ingredients, recipe_nutrients/nutrients)
3. Create pantry tables
4. Create grocery list tables
5. Create user preference tables
6. Create ingredient master tables
7. Add indexes on frequently queried columns

### **Indexes to Add (Performance)**
```sql
CREATE INDEX idx_recipes_url ON recipes(url);
CREATE INDEX idx_recipe_ingredients_recipe_id ON recipe_ingredients(recipe_id);
CREATE INDEX idx_pantry_items_user_id ON pantry_items(user_id);
CREATE INDEX idx_pantry_items_user_ingredient ON pantry_items(user_id, ingredient_name);
CREATE INDEX idx_grocery_lists_user_id ON grocery_lists(user_id);
CREATE INDEX idx_grocery_list_items_list_id ON grocery_list_items(list_id);
CREATE INDEX idx_user_allergens_user_id ON user_allergens(user_id);
CREATE INDEX idx_user_favorites_user_id ON user_favorites(user_id);
```

---

## NOTES

- **All ingredient names stored normalized (lowercase)** for consistency
- **Soft delete pattern** used (is_deleted flag, not DROP)
- **Metrics stored in DB**, conversions happen at API level
- **Allergen severity levels** for user customization
- **Recipe data immutable** except via edit table
- **User can override allergen warnings** (app suggests, user decides)

