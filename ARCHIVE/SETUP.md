# Setup Guide - Recipe Services

## Prerequisites
- Python 3.10+ installed
- PostgreSQL database running
- Git installed

## Quick Start (5 minutes)

### 1. Clone/Create Project
```bash
# If creating new:
mkdir recipe-services
cd recipe-services
git init

# Or if cloning existing repo
cd recipe-services
```

### 2. Create Virtual Environment
```bash
# Create venv
python -m venv .venv

# Activate it
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# On Windows CMD:
.venv\Scripts\activate.bat

# On Mac/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (optional, for testing)
pip install -r requirements-dev.txt
```

### 4. Setup Environment Variables
```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your values
# Open .env and add:
# - DATABASE_URL (your PostgreSQL connection string)
# - FLASK_ENV=development
# - PYTHONPATH=src
```

### 5. Initialize Database
```bash
# Setup Prisma
prisma migrate deploy

# Or generate Prisma client
prisma generate
```

### 6. Run the Application
```bash
# Option A: Flask development server
python scripts/dev_server.py

# Option B: Uvicorn for FastAPI endpoints
uvicorn src.api.main:app --reload --port 8000

# Option C: Both simultaneously (in separate terminals)
# Terminal 1: Flask
python scripts/dev_server.py

# Terminal 2: FastAPI
uvicorn src.api.main:app --reload --port 8000
```

The API will be available at:
- Flask: `http://localhost:5000`
- FastAPI: `http://localhost:8000/docs` (interactive docs)

---

## Project Structure Explanation

```
recipe-services/
├── src/                    # All your code
│   ├── scraper/           # URL scraping logic
│   ├── formatter/         # URL formatting
│   ├── parser/            # Ingredient normalization
│   ├── pipeline/          # Orchestration (combines all services)
│   ├── database/          # Database operations
│   └── api/               # Flask/FastAPI routes
│
├── prisma/                # Database schema
│   └── schema.prisma
│
├── tests/                 # Unit tests
├── config/                # Settings & logging
├── scripts/               # Utility scripts
│
├── .venv/                 # Virtual environment (ONE FOR ALL!)
├── requirements.txt       # All dependencies in one file
└── .env                   # Your secrets (add to .gitignore!)
```

**Key Difference from Before:**
- ❌ Before: `src/`, `tests/`, `.venv` scattered in different folders
- ✓ Now: **Single `.venv`**, all modules accessible from one location

---

## Using Services as Modules

Once setup, you can use any service independently:

```python
# In any file, import what you need:
from src.scraper import scrape_multiple_recipes
from src.formatter import format_json
from src.parser import normalize_ingredients
from src.pipeline import RecipePipeline

# Or use together:
pipeline = RecipePipeline()
result = pipeline.process_bulk_recipes(["https://url1.com", "https://url2.com"])
```

---

## Typical Workflow

### 1. Process Recipes (No Database)
```python
from src.pipeline import RecipePipeline

pipeline = RecipePipeline()
result = pipeline.process_bulk_recipes([
    "https://www.allrecipes.com/recipe/12345/chocolate-cake/",
    "https://www.food.com/recipe/67890/pasta-carbonara/"
])

# result["processed_recipes"] has everything ready to save
```

### 2. Save to Database
```python
from src.database import RecipeDatabase
from prisma import Prisma

db_client = Prisma()
await db_client.connect()

db = RecipeDatabase(db_client)
insert_result = await db.insert_bulk_recipes(result)

await db_client.disconnect()

# insert_result["recipe_ids"] has all the generated IDs!
```

### 3. Query Back
```python
recipes = await db_client.raw.find_many(
    include={
        "recipe_info": True,
        "dirty_ingredients": True,
        "parsed_ingredients": True
    }
)
```

---

## API Endpoints

### Scraper API (Port 5000)
```bash
# Single recipe
POST http://localhost:5000/scrape-recipe
{ "url": "https://..." }

# Multiple recipes (JSON array)
POST http://localhost:5000/bulk-scrape
{ "urls": ["https://...", "https://..."] }

# Multiple recipes (plain text)
POST http://localhost:5000/format-and-scrape
{ "text": "https://url1.com\nhttps://url2.com" }
```

### Pipeline API (Port 5000 or 8000)
```bash
# Process recipes through entire pipeline
POST http://localhost:5000/process-recipes
{ "text": "https://url1.com\nhttps://url2.com" }
OR
{ "urls": ["https://url1.com", "https://url2.com"] }

# Save to database
POST http://localhost:5000/save-recipes-to-db
{ "pipeline_output": {...} }
```

### Parser API (Port 8000)
```bash
# Parse single ingredients list
POST http://localhost:8000/parse_ingredients
[
  {"id": "1", "recipe_id": "abc", "ingredient": "2 cups flour"},
  {"id": "2", "recipe_id": "abc", "ingredient": "1 tsp salt"}
]

# Health check
GET http://localhost:8000/health
```

---

## Development

### Running Tests
```bash
# All tests
pytest

# Specific test file
pytest tests/test_scraper.py

# With coverage
pytest --cov=src tests/
```

### Code Quality
```bash
# Format code
black src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/

# Organize imports
isort src/ tests/
```

### Adding New Dependencies
```bash
# Add to requirements.txt manually or use:
pip install <package-name>
pip freeze > requirements.txt

# Reinstall in .venv
pip install -r requirements.txt
```

---

## Environment Variables (.env)

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db

# Flask
FLASK_ENV=development
FLASK_APP=src.api.main:create_app

# FastAPI
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000

# Python
PYTHONPATH=src

# Logging
LOG_LEVEL=INFO

# API Keys (if needed for recipe scrapers)
SCRAPER_API_KEY=your_key_here
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"
```bash
# Make sure PYTHONPATH is set:
# In Windows PowerShell:
$env:PYTHONPATH = "src"

# Or add to .env:
PYTHONPATH=src
```

### "venv not activated"
```bash
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again:
.\.venv\Scripts\Activate.ps1
```

### "PostgreSQL connection failed"
```bash
# Make sure Postgres is running and DATABASE_URL is correct:
# Format: postgresql://username:password@localhost:5432/database_name
```

### "Prisma client not found"
```bash
# Generate Prisma client:
prisma generate

# Or run migrations:
prisma migrate deploy
```

---

## Project Initialization from Scratch

If you're starting completely fresh:

```bash
# 1. Create directory
mkdir recipe-services
cd recipe-services

# 2. Initialize git
git init

# 3. Create project structure (use PROJECT_STRUCTURE.txt as guide)
mkdir -p src/{scraper,formatter,parser,pipeline,database,api}
mkdir -p tests/fixtures
mkdir -p prisma/migrations
mkdir -p config scripts

# 4. Copy all files from this template
# (Copy contents of all modules into their respective folders)

# 5. Create venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 6. Install dependencies
pip install -r requirements.txt

# 7. Setup environment
cp .env.example .env
# Edit .env with your values

# 8. Database setup
prisma migrate deploy

# 9. Run!
python scripts/dev_server.py
```

---

## Moving Forward

Once you have this structure, you can easily:

✓ Add new services (create new folder in `src/`)
✓ Share services between APIs (import from `src/`)
✓ Run multiple services (different ports, same `venv`)
✓ Test everything (all in `tests/`)
✓ Deploy (everything contained in one project)

Next on your TODO:
- Unit converter for metric/imperial
- Nutrient splitter
- User authentication
- Recipe caching/indexing

All will fit seamlessly into this structure!

