# Recipe Services - Database Design & Schema

**Version:** 1.0.0  
**Last Updated:** November 14, 2025  
**ORM:** Prisma with PostgreSQL

---

## Table of Contents

1. [Schema Overview](#schema-overview)
2. [User & Authentication](#user--authentication)
3. [Recipe Tables](#recipe-tables)
4. [Pantry & Inventory](#pantry--inventory)
5. [Shopping & Groceries](#shopping--groceries)
6. [Meal Planning](#meal-planning)
7. [Pricing & Products](#pricing--products)
8. [Ingredients Master](#ingredients-master)
9. [Relationships](#relationships)
10. [Nutrient Storage](#nutrient-storage)

---

## Schema Overview

The database is organized into 5 main categories:

1. **Core Recipe Data** - Raw recipes and ingredients
2. **User Preferences** - Allergens, blacklists, substitutions
3. **Inventory Management** - Pantry items and storage
4. **Shopping & Planning** - Grocery lists and meal plans
5. **Reference Data** - Prices, ingredients master, nutrients

---

## User & Authentication

### Table: `users`

Stores user account information.

```sql
CREATE TABLE users (
  user_id          SERIAL PRIMARY KEY,
  email            VARCHAR(255) UNIQUE NOT NULL,
  username         VARCHAR(100) UNIQUE NOT NULL,
  password_hash    VARCHAR(255) NOT NULL,
  full_name        VARCHAR(255),
  preferences_json JSONB,
  created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_email (email),
  INDEX idx_username (username)
);
```

**Prisma Schema:**
```prisma
model User {
  user_id            Int @id @default(autoincrement())
  email              String @unique
  username           String @unique
  passwordHash       String
  fullName           String?
  preferencesJson    Json?
  createdAt          DateTime @default(now())
  updatedAt          DateTime @updatedAt
  
  // Relations
  pantryItems        PantryItem[]
  groceryLists       GroceryList[]
  mealPlans          MealPlan[]
  allergenPrefs      UserAllergenPreference[]
  
  @@map("users")
}
```

---

## Recipe Tables

### Table: `recipes`

Core recipe metadata (from web scraping).

```prisma
model Recipe {
  recipe_id          String @id @default(cuid())
  url                String @unique
  canonicalUrl       String?
  host               String           // Source website (AllRecipes, Food.com, etc.)
  title              String
  author             String?
  description        String?
  image              String?
  
  // Timing
  prepTime           Int?             // Minutes
  cookTime           Int?             // Minutes
  totalTime          Int?             // Minutes
  
  // Recipe info
  yields             String?          // "24 cookies", "4 servings"
  cuisine            String?
  category           String?          // Dessert, Main, Breakfast, etc.
  
  // Ratings
  ratings            Float?           // 4.5
  ratingsCount       Int?             // 150
  
  // Metadata
  language           String @default("en")
  siteNa             String?
  dietaryRestrictions String?
  
  createdAt          DateTime @default(now())
  updatedAt          DateTime @updatedAt
  
  // Relations
  ingredients        RecipeIngredient[]
  groceryItems       GroceryListItem[]
  mealPlanEntries    MealPlanEntry[]
  
  @@map("recipes")
  @@index([host])
  @@index([title])
}
```

### Table: `recipe_ingredients`

Individual ingredients in recipes (parsed and normalized).

```prisma
model RecipeIngredient {
  ingredient_id       String @id @default(cuid())
  recipe_id           String
  
  // Raw data (as scraped)
  rawIngredient       String
  
  // Parsed amounts
  amount1Quantity     Float?
  amount1Unit         String?          // "g", "cup", "tbsp", etc.
  amount1Text         String?          // "2 tablespoons"
  amount1Confidence   Float?           // 0-1 confidence score
  
  amount2Quantity     Float?           // For ranges: "2-3 cups"
  amount2Unit         String?
  amount2Text         String?
  
  // Parsed name
  nameText            String           // "all-purpose flour"
  nameConfidence      Float?
  
  // Size modifiers
  sizeText            String?          // "medium", "large"
  sizeConfidence      Float?
  
  // Preparation
  prepText            String?          // "chopped", "minced"
  
  createdAt           DateTime @default(now())
  
  // Relations
  recipe              Recipe @relation(fields: [recipe_id], references: [recipe_id], onDelete: Cascade)
  
  @@map("recipe_ingredients")
  @@index([recipe_id])
  @@index([nameText])
}
```

### Table: `recipe_nutrients`

Nutritional information (per serving).

```prisma
model RecipeNutrient {
  nutrient_id         String @id @default(cuid())
  recipe_id           String
  
  // Common macros (separate columns for performance)
  calories            Float?
  protein             Float?           // in grams
  fat                 Float?
  carbohydrates       Float?
  fiber               Float?
  sugar               Float?
  sodium              Float?           // in mg
  
  // Additional nutrients (JSON for flexibility)
  extraNutrients      Json?            // {"calcium": 200, "iron": 2.5, ...}
  
  rawJson             Json?            // Original nutrient data from scraper
  
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Relations
  recipe              Recipe @relation(fields: [recipe_id], references: [recipe_id], onDelete: Cascade)
  
  @@map("recipe_nutrients")
  @@unique([recipe_id])
}
```

---

## Pantry & Inventory

### Table: `pantry_items`

User's ingredient inventory.

```prisma
model PantryItem {
  pantry_item_id      String @id @default(cuid())
  user_id             Int
  
  // Ingredient info
  ingredientName      String           // Normalized: "all-purpose flour"
  ingredientId        String?          // FK to ingredients_master (optional)
  
  // Quantity
  amount              Float
  unit                String           // "g", "ml", "cup", "oz", "count"
  
  // Expiration & location
  expirationDate      DateTime?
  purchasedDate       DateTime
  storageLocation     String @default("pantry")  // "fridge", "freezer", "pantry", "cabinet"
  
  // Additional info
  notes               String?
  
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Relations
  user                User @relation(fields: [user_id], references: [user_id], onDelete: Cascade)
  
  @@map("pantry_items")
  @@index([user_id])
  @@index([ingredientName])
  @@index([expirationDate])
}
```

### Table: `user_allergen_preferences`

User's allergen settings.

```prisma
model UserAllergenPreference {
  pref_id             String @id @default(cuid())
  user_id             Int
  
  allergen            String           // "gluten", "dairy", "peanuts", etc.
  severity            String           // "mild", "moderate", "severe"
  
  // Substitutions for this allergen
  substitutions       Json?            // {"butter": "coconut oil", "milk": "oat milk"}
  
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Relations
  user                User @relation(fields: [user_id], references: [user_id], onDelete: Cascade)
  
  @@map("user_allergen_preferences")
  @@unique([user_id, allergen])
}
```

### Table: `ingredient_blacklist`

Ingredients user dislikes or avoids.

```prisma
model IngredientBlacklist {
  blacklist_id        String @id @default(cuid())
  user_id             Int
  
  ingredientName      String
  reason              String?          // "dislikes", "intolerant", "allergic"
  
  // Alternative preference
  preferredSubstitute String?
  
  createdAt           DateTime @default(now())
  
  // Relations
  user                User @relation(fields: [user_id], references: [user_id], onDelete: Cascade)
  
  @@map("ingredient_blacklist")
  @@unique([user_id, ingredientName])
}
```

---

## Shopping & Groceries

### Table: `grocery_lists`

Shopping lists created by users.

```prisma
model GroceryList {
  list_id             String @id @default(cuid())
  user_id             Int
  
  // Metadata
  name                String?          // Optional custom name
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Summary
  totalCostEstimate   Float @default(0)
  allergenWarnings    Json?            // ["Contains gluten: flour, bread"]
  
  // Relations
  user                User @relation(fields: [user_id], references: [user_id], onDelete: Cascade)
  items               GroceryListItem[]
  
  @@map("grocery_lists")
  @@index([user_id])
}
```

### Table: `grocery_list_items`

Individual items in a shopping list.

```prisma
model GroceryListItem {
  item_id             String @id @default(cuid())
  list_id             String
  recipe_id           String           // Which recipe requires this
  
  // Item info
  ingredientName      String
  amount              Float
  unit                String
  
  // Purchase tracking
  purchased           Boolean @default(false)
  purchasePrice       Float?           // Actual price paid
  purchaseStore       String?          // Which store
  purchasedAt         DateTime?
  
  // Notes
  notes               String?
  
  createdAt           DateTime @default(now())
  
  // Relations
  groceryList         GroceryList @relation(fields: [list_id], references: [list_id], onDelete: Cascade)
  recipe              Recipe @relation(fields: [recipe_id], references: [recipe_id])
  
  @@map("grocery_list_items")
  @@index([list_id])
}
```

---

## Meal Planning

### Table: `meal_plans`

User's weekly/monthly meal plans.

```prisma
model MealPlan {
  plan_id             String @id @default(cuid())
  user_id             Int
  
  // Planning window
  startDate           DateTime
  durationDays        Int @default(7)
  
  // Metadata
  name                String?
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Relations
  user                User @relation(fields: [user_id], references: [user_id], onDelete: Cascade)
  entries             MealPlanEntry[]
  
  @@map("meal_plans")
  @@index([user_id])
}
```

### Table: `meal_plan_entries`

Recipes scheduled in a meal plan.

```prisma
model MealPlanEntry {
  entry_id            String @id @default(cuid())
  plan_id             String
  recipe_id           String
  
  // Scheduling
  date                DateTime         // Which day
  mealType            String           // "breakfast", "lunch", "dinner", "snack"
  servings            Int @default(1)
  
  // Completion
  cooked              Boolean @default(false)
  cookedAt            DateTime?
  
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  // Relations
  mealPlan            MealPlan @relation(fields: [plan_id], references: [plan_id], onDelete: Cascade)
  recipe              Recipe @relation(fields: [recipe_id], references: [recipe_id])
  
  @@map("meal_plan_entries")
  @@index([plan_id])
  @@index([date])
}
```

---

## Pricing & Products

### Table: `ingredient_prices`

Track ingredient prices across stores over time.

```prisma
model IngredientPrice {
  price_id            String @id @default(cuid())
  
  ingredientName      String
  store               String           // "Walmart", "Costco", "Kroger", etc.
  
  // Price info
  price               Float
  unit                String           // What this price is for
  quantity            Float @default(1)
  
  // Tracking
  recordedDate        DateTime
  expiresDate         DateTime?        // When this price is no longer valid
  
  // Sale/coupon
  isOnSale            Boolean @default(false)
  couponCode          String?
  finalPrice          Float?           // After coupon
  
  createdAt           DateTime @default(now())
  
  @@map("ingredient_prices")
  @@index([ingredientName])
  @@index([store])
  @@index([recordedDate])
}
```

---

## Ingredients Master

### Table: `ingredients_master`

Reference database of all known ingredients.

```prisma
model Ingredient {
  ingredient_id       String @id @default(cuid())
  
  // Core data
  name                String @unique  // Primary name
  category            String          // "grain", "protein", "vegetable", etc.
  
  // Unit & cost
  standardUnit        String @default("g")  // Default storage unit
  costEstimate        Float?
  
  // Allergens & dietary
  allergens           String[]        // ["gluten", "dairy"]
  dietaryFlags        String[]        // ["vegan", "kosher", "halal"]
  snapEligible        Boolean?        // SNAP/food stamps eligible
  
  // Alternative names
  aliases             String[]        // ["flour", "white flour", "AP flour"]
  
  // Density conversions
  densityGPerCup      Float?          // For volume to weight conversion
  
  // Metadata
  createdAt           DateTime @default(now())
  updatedAt           DateTime @updatedAt
  
  @@map("ingredients_master")
  @@index([name])
  @@index([category])
}
```

---

## Relationships

### User Flow
```
User
├── has many PantryItems (inventory)
├── has many UserAllergenPreferences (allergen settings)
├── has many IngredientBlacklist (dislikes)
├── has many GroceryLists (shopping)
└── has many MealPlans (meal scheduling)
```

### Recipe Flow
```
Recipe
├── has many RecipeIngredients (the ingredients it needs)
├── has one RecipeNutrient (nutritional info)
├── appears in many GroceryListItems (shopping lists)
└── appears in many MealPlanEntries (meal plans)
```

### Shopping Flow
```
GroceryList
└── has many GroceryListItems
    └── references Recipe (which recipe needs this)
        └── references RecipeIngredient (which ingredient in recipe)
```

---

## Nutrient Storage Strategy

### Hybrid Approach (Recommended)

Store common nutrients as columns, uncommon as JSON:

```prisma
model RecipeNutrient {
  // Common macros (columns) - fast queries
  calories        Float?
  protein         Float?
  fat             Float?
  carbohydrates   Float?
  fiber           Float?
  sugar           Float?
  sodium          Float?
  
  // Uncommon nutrients (JSON) - flexible
  extraNutrients  Json?  // {"calcium": 200, "iron": 2.5}
  
  // Raw data preserved
  rawJson         Json?
}
```

**Advantages:**
- Fast queries for common macros (indices available)
- Flexible for site-specific nutrients
- Reasonable storage footprint
- Easy to extend

**Query Examples:**
```sql
-- Fast query for recipes with < 500 calories
SELECT * FROM recipe_nutrients WHERE calories < 500;

-- Query with JSON for specific nutrients
SELECT * FROM recipe_nutrients 
WHERE extraNutrients->>'calcium' > '500';
```

---

## Indexing Strategy

Critical indices for performance:

```sql
-- User queries
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_user_username ON users(username);

-- Pantry queries
CREATE INDEX idx_pantry_user_id ON pantry_items(user_id);
CREATE INDEX idx_pantry_expiration ON pantry_items(expirationDate);
CREATE INDEX idx_pantry_ingredient ON pantry_items(ingredientName);

-- Recipe queries
CREATE INDEX idx_recipe_host ON recipes(host);
CREATE INDEX idx_recipe_title ON recipes(title);

-- Ingredient queries
CREATE INDEX idx_ingredient_name ON recipe_ingredients(nameText);
CREATE INDEX idx_ingredient_recipe ON recipe_ingredients(recipe_id);

-- Shopping queries
CREATE INDEX idx_grocery_user ON grocery_lists(user_id);
CREATE INDEX idx_grocery_item_list ON grocery_list_items(list_id);

-- Pricing queries
CREATE INDEX idx_price_ingredient ON ingredient_prices(ingredientName);
CREATE INDEX idx_price_store ON ingredient_prices(store);
CREATE INDEX idx_price_date ON ingredient_prices(recordedDate);

-- Meal planning queries
CREATE INDEX idx_meal_plan_user ON meal_plans(user_id);
CREATE INDEX idx_meal_entry_plan ON meal_plan_entries(plan_id);
CREATE INDEX idx_meal_entry_date ON meal_plan_entries(date);
```

---

## Data Migration Notes

When migrating from old database:

1. **Recipes**: Import directly with new schema
2. **Ingredients**: Normalize and deduplicate names
3. **Prices**: Set `recordedDate` to current date if missing
4. **Allergens**: Map old preference format to new schema
5. **Pantry**: Link to users, validate expiration dates

---

## Constraints & Validation

- **Unique constraints**: Email, username, recipes by URL, ingredients by name
- **Foreign keys**: All with CASCADE delete for data consistency
- **NOT NULL**: Core fields (names, amounts, user IDs)
- **Ranges**: Ratings 0-5, confidence 0-1, percentages 0-100

---

## Backup & Recovery

Regular backups recommended:
```bash
# Daily automated backups
pg_dump -Fc recipe_db > backups/recipe_db_$(date +%Y%m%d).dump

# Restore from backup
pg_restore -d recipe_db backups/recipe_db_20251114.dump
```

---

## Performance Optimization

1. **Denormalization**: Cache aggregated ingredients in grocery lists
2. **Partitioning**: Partition old price records by date
3. **Archival**: Move old meal plans and shopping lists to archive table
4. **Cleanup**: Purge expired prices older than 1 year

---

## Future Enhancements

1. **Recipe ratings/reviews** - User reviews of recipes
2. **Shopping history** - Archive completed shopping lists
3. **Dietary profiles** - More granular user dietary info
4. **Store loyalty** - Track preferred stores by user
5. **Nutritionist notes** - Professional dietary guidance

