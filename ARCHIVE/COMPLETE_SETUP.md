# 🎯 Recipe Services - Complete Setup Guide

## What You're Getting

A **brand new, clean project structure** that includes:
- ✓ Single `.venv` for all services
- ✓ All dependencies in one `requirements.txt`
- ✓ Organized folder structure (`src/`, `tests/`, `config/`, `scripts/`)
- ✓ Flask API template with routes
- ✓ Modular services (scraper, formatter, parser, pipeline, database)
- ✓ Configuration management
- ✓ Logging setup
- ✓ Documentation and guides

---

## Step 1: Create Project Directory

Choose one location for your entire project:

```bash
# Option A: Create new project
mkdir recipe-services
cd recipe-services

# Option B: Use existing services folder
cd d:\code
# Reorganize into recipe-services structure

# Initialize git
git init
```

---

## Step 2: Create Directory Structure

Copy this entire structure:

```bash
# Create all directories at once
mkdir -p src\{scraper,formatter,parser,pipeline,database,api}
mkdir -p tests\fixtures
mkdir -p prisma\migrations
mkdir -p config scripts docker

# Or one by one:
New-Item -ItemType Directory -Path "src\scraper"
New-Item -ItemType Directory -Path "src\formatter"
# ... etc
```

---

## Step 3: Create Virtual Environment

```bash
# Create venv
python -m venv .venv

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Try again:
.\.venv\Scripts\Activate.ps1

# On Windows CMD:
.venv\Scripts\activate.bat

# On Mac/Linux:
source .venv/bin/activate
```

✓ You should see `(.venv)` in your terminal prompt.

---

## Step 4: Copy All Files From This Setup

All files from `recipe-services/` in this structure are ready to use:

```
✓ Already created and ready to copy:
  - requirements.txt
  - requirements-dev.txt
  - .env.example
  - .gitignore
  - pyproject.toml
  - pytest.ini
  - README.md
  - SETUP.md
  - ARCHITECTURE.md
  - QUICK_START.md
  - config/__init__.py
  - config/settings.py
  - config/logging.py
  - src/__init__.py
  - src/scraper/__init__.py
  - src/formatter/__init__.py
  - src/parser/__init__.py
  - src/pipeline/__init__.py
  - src/database/__init__.py
  - src/api/__init__.py
  - src/api/main.py
  - src/api/scraper_routes.py
  - src/api/pipeline_routes.py
  - scripts/__init__.py
  - scripts/dev_server.py
  - tests/__init__.py
```

---

## Step 5: Copy Your Existing Code

Copy these files from your old project into new locations:

```
OLD LOCATION                                NEW LOCATION
────────────────────────────────────────────────────────
scraperapi/scraper_service.py        →    src/scraper/scraper_service.py
bulk_insert_recipe_handler/
  bulk_scrape_formatter.py           →    src/formatter/bulk_formatter.py
parser/ingredient_normalizer.py      →    src/parser/ingredient_normalizer.py
pipeline/recipe_pipeline.py          →    src/pipeline/recipe_pipeline.py
database/recipe_db.py                →    src/database/recipe_db.py
prisma/schema.prisma                 →    prisma/schema.prisma
prisma/migrations/                   →    prisma/migrations/
```

**Important:** These files have the same core logic, just moved to cleaner locations!

---

## Step 6: Install Dependencies

```bash
# Make sure .venv is activated (see step 3)
# You should see (.venv) in your terminal

# Install production dependencies
pip install -r requirements.txt

# This installs:
# - Flask & FastAPI
# - recipe-scrapers
# - ingredient-parser
# - Prisma
# - And 15+ other packages

# Optional: Install development tools
pip install -r requirements-dev.txt
```

This takes 2-3 minutes. Grab a coffee! ☕

---

## Step 7: Configure Environment

```bash
# Create .env from template
copy .env.example .env

# Or on Linux/Mac:
cp .env.example .env

# Edit .env with your values:
# 1. Open .env in your editor
# 2. Add your PostgreSQL connection string:
#    DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db
# 3. Save
```

**Important:** Don't commit `.env` to git (it's in `.gitignore`)

---

## Step 8: Setup Database

```bash
# Make sure PostgreSQL is running

# Generate Prisma client
prisma generate

# Run migrations
prisma migrate deploy

# Or if first time:
prisma db push
```

---

## Step 9: Test Everything Works

```bash
# Test imports work
python -c "from src.scraper import scrape_single_recipe; print('✓ Scraper imported')"
python -c "from src.formatter import format_json; print('✓ Formatter imported')"
python -c "from src.parser import normalize_ingredients; print('✓ Parser imported')"
python -c "from src.pipeline import RecipePipeline; print('✓ Pipeline imported')"

# Test config loads
python -c "from config.settings import settings; print('✓ Config loaded')"

# Test Flask app starts
python scripts/dev_server.py
# Press Ctrl+C to stop
```

---

## Step 10: Run the Development Server

```bash
# Terminal 1: Start Flask API
python scripts/dev_server.py

# You should see:
# [11:22:33] Starting Recipe Services Development Server...
# [11:22:34] Server running on http://localhost:5000
```

Open another terminal:

```bash
# Terminal 2: Test the API
curl http://localhost:5000/health

# You should see:
# {"status":"OK","service":"recipe-services",...}
```

Success! 🎉

---

## Next Steps

### 1. Test Your Services

```bash
# Create a test script
python -c "
from src.scraper import scrape_single_recipe
result = scrape_single_recipe('https://www.allrecipes.com/recipe/20128/banana-bread/')
print('Title:', result.get('title'))
print('Author:', result.get('author'))
"
```

### 2. Create More Routes

Add custom endpoints to `src/api/scraper_routes.py` or create new blueprint files.

### 3. Connect Database

Update `src/api/pipeline_routes.py` to use `RecipeDatabase` for saving to PostgreSQL.

### 4. Write Tests

Create test files in `tests/`:
- `test_scraper.py`
- `test_formatter.py`
- `test_parser.py`
- `test_pipeline.py`

Run: `pytest tests/`

### 5. Deploy

When ready, use Docker:
```bash
docker build -t recipe-services .
docker run -p 5000:5000 recipe-services
```

---

## Useful Commands

```bash
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Deactivate virtual environment
deactivate

# View installed packages
pip list

# Update a package
pip install --upgrade package-name

# Add new dependency
pip install new-package
pip freeze > requirements.txt

# Run tests
pytest tests/

# Format code
black src/ tests/

# Check code quality
flake8 src/

# Check types
mypy src/

# See all available routes
curl http://localhost:5000/

# View Flask debug info
# Go to http://localhost:5000/ in browser
```

---

## File Organization Explanation

| Folder           | Purpose                                  |
| ---------------- | ---------------------------------------- |
| `src/`           | All your code modules                    |
| `src/scraper/`   | URL scraping logic                       |
| `src/formatter/` | URL/input formatting                     |
| `src/parser/`    | Ingredient parsing & normalization       |
| `src/pipeline/`  | Combines all services                    |
| `src/database/`  | Database operations                      |
| `src/api/`       | Flask/FastAPI routes                     |
| `tests/`         | Unit & integration tests                 |
| `prisma/`        | Database schema & migrations             |
| `config/`        | Settings, logging, constants             |
| `scripts/`       | Utility scripts (dev server, setup, etc) |
| `.venv/`         | Virtual environment (auto-created)       |

---

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'src'"

**Solution:** Make sure:
1. `.venv` is activated (you see `(.venv)` in terminal)
2. You're running from project root directory
3. `PYTHONPATH=src` is set in `.env`

```bash
# Test PYTHONPATH
python -c "import sys; print(sys.path)"
```

### Issue: "venv not activating"

**Solution:** On Windows PowerShell:
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### Issue: "PostgreSQL connection failed"

**Solution:** Check your `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/database_name
```

Make sure PostgreSQL is running:
```bash
# Windows (if using PostgreSQL service)
Get-Service | grep -i postgres

# Or try connecting
psql -U postgres
```

### Issue: "prisma command not found"

**Solution:**
```bash
pip install prisma
prisma generate
```

### Issue: "Flask not found"

**Solution:**
```bash
# Venv not activated? Activate it:
.\.venv\Scripts\Activate.ps1

# Then reinstall:
pip install -r requirements.txt
```

---

## Summary

You now have:

✓ Clean, organized project structure
✓ Single virtual environment with all dependencies
✓ Modular services you can import and reuse
✓ Flask API template ready to go
✓ Database setup with Prisma
✓ Configuration & logging
✓ Development scripts
✓ Tests framework
✓ Complete documentation

**You're ready to build! 🚀**

---

## Quick Links

- **Main docs:** README.md
- **Setup help:** SETUP.md
- **Architecture:** ARCHITECTURE.md
- **Quick reference:** QUICK_START.md
- **API docs:** See `/` endpoint in running app

---

## Need Help?

1. Check the README.md
2. Review SETUP.md for detailed explanations
3. Look at code comments in `src/api/main.py`
4. Run `pytest tests/` to validate setup
5. Check logs in `config/logging.py`

---

**Happy coding! Questions? Check the docs or GitHub issues!** 🎉
