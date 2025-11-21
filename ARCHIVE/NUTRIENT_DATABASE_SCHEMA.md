"""
DATABASE SCHEMA PATTERNS FOR DYNAMIC NUTRIENTS/MACROS

Since nutrient data varies by website, here are recommended approaches:

=== OPTION 1: DYNAMIC DOCUMENT DATABASE (MongoDB, Firestore, DynamoDB) ===
Most flexible - stores complete nutrient object as-is.

Collection: recipes
{
  _id: ObjectId,
  title: "Apple Crisp",
  nutrients: {
    nutrients: [
      { name: "calories", amount: 1000, unit: "kcal", raw_value: "1000" },
      { name: "protein", amount: 50, unit: "g", raw_value: "50g" },
      { name: "fat", amount: 25, unit: "g", raw_value: "25g" },
      ...
    ],
    raw: { ... original data ... }
  }
}

Pros: Flexible, no schema changes needed
Cons: Harder to query specific nutrients


=== OPTION 2: RELATIONAL DATABASE - KEY-VALUE TABLE ===
Normalize nutrients into separate table.

Table: recipes
- recipe_id (PK)
- title
- url
- ...

Table: recipe_nutrients
- nutrient_id (PK)
- recipe_id (FK)
- nutrient_name (VARCHAR, indexed)
- amount (DECIMAL/FLOAT)
- unit (VARCHAR)
- raw_value (VARCHAR)

Query example:
SELECT recipe_id, amount FROM recipe_nutrients
WHERE nutrient_name = 'calories' AND amount > 500;

Pros: Easy to query, normalized
Cons: Requires JOIN for complete recipe data


=== OPTION 3: RELATIONAL - HYBRID (Best for most cases) ===
Common nutrients as columns + JSON for extras.

Table: recipes
- recipe_id (PK)
- title
- url
- calories (FLOAT)          -- most common
- protein (FLOAT)
- fat (FLOAT)
- carbohydrates (FLOAT)
- fiber (FLOAT)
- sugar (FLOAT)
- sodium (FLOAT)
- extra_nutrients (JSON)    -- other nutrients stored as JSON

Example data:
{
  recipe_id: 1,
  title: "Apple Crisp",
  calories: 1000,
  protein: 50,
  fat: 25,
  carbohydrates: 120,
  fiber: null,
  sugar: 85,
  sodium: 300,
  extra_nutrients: [
    { name: "vitamin_a", amount: 1500, unit: "IU" },
    { name: "calcium", amount: 200, unit: "mg" },
    { name: "iron", amount: 2.5, unit: "mg" }
  ]
}

Pros: Fast queries for common nutrients, flexible for uncommon ones
Cons: Requires defining which nutrients are "common"


=== OPTION 4: RELATIONAL - FULLY NORMALIZED ===
Every nutrient gets its own column (not recommended for 30+ nutrients).

Table: recipes
- recipe_id (PK)
- calories (FLOAT)
- protein (FLOAT)
- fat (FLOAT)
- carbohydrates (FLOAT)
- fiber (FLOAT)
- sugar (FLOAT)
- sodium (FLOAT)
- potassium (FLOAT)
- calcium (FLOAT)
- iron (FLOAT)
- ... 20+ more columns ...

Pros: Direct column access, indexes, best performance for defined nutrients
Cons: Rigid schema, NULL columns for unused nutrients, hard to add new nutrients


=== RECOMMENDATION ===
For most use cases: OPTION 3 (Hybrid)
- Fast queries for common macros (calories, protein, fat, carbs)
- Flexible for site-specific nutrients
- Reasonable database footprint
- Easy to extend

Implementation with the nutrient_normalizer module:

from src.parser.nutrient_normalizer import nutrients_to_database_format

# When saving to database:
nutrients_data = nutrients_to_database_format(raw_nutrients, format_type="normalized")

recipe_record = {
    "title": recipe["title"],
    "url": recipe["url"],
    **nutrients_data["common_nutrients"],  # Unpack common nutrients as columns
    "extra_nutrients": nutrients_data["extra_nutrients_json"]  # Store as JSON
}

# Then insert:
db.recipes.insert_one(recipe_record)
"""
