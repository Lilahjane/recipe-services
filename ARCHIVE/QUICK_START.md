# 🎯 QUICK REFERENCE - Recipe Services Project

## File Structure (Copy-Paste Setup)

```
recipe-services/
├── src/
│   ├── __init__.py                    ✓ Created
│   ├── scraper/
│   │   ├── __init__.py               ✓ Created
│   │   ├── scraper_service.py        (Copy from old project)
│   │   └── exceptions.py             (Optional)
│   ├── formatter/
│   │   ├── __init__.py               ✓ Created
│   │   └── bulk_formatter.py         (Copy from old project)
│   ├── parser/
│   │   ├── __init__.py               ✓ Created
│   │   └── ingredient_normalizer.py  (Copy from old project)
│   ├── pipeline/
│   │   ├── __init__.py               ✓ Created
│   │   └── recipe_pipeline.py        (Copy from old project)
│   ├── database/
│   │   ├── __init__.py               ✓ Created
│   │   └── recipe_db.py              (Copy from old project)
│   └── api/
│       ├── __init__.py               ✓ Created
│       ├── main.py                   (Create: Flask app factory)
│       ├── scraper_routes.py         (Create: /scrape endpoints)
│       ├── pipeline_routes.py        (Create: /process endpoints)
│       ├── parser_routes.py          (Optional: /parse endpoints)
│       └── middleware.py             (Optional: CORS, error handling)
├── tests/
│   ├── __init__.py                   ✓ Created
│   ├── test_scraper.py               (Create: tests)
│   ├── test_formatter.py             (Create: tests)
│   ├── test_parser.py                (Create: tests)
│   ├── test_pipeline.py              (Create: tests)
│   └── fixtures/
│       └── sample_recipes.json       (Test data)
├── prisma/
│   ├── schema.prisma                 (Copy from old project)
│   └── migrations/                   (Database migrations)
├── config/
│   ├── __init__.py                   ✓ Created
│   ├── settings.py                   ✓ Created
│   └── logging.py                    ✓ Created
├── scripts/
│   ├── __init__.py                   ✓ Created
│   ├── dev_server.py                 ✓ Created
│   ├── setup_db.py                   (Optional: DB initialization)
│   └── seed_data.py                  (Optional: Test data)
├── docker/                           (Optional)
│   ├── Dockerfile
│   └── docker-compose.yml
├── .venv/                            ← Create with: python -m venv .venv
├── .env                              (Create from .env.example)
├── .env.example                      ✓ Created
├── .gitignore                        ✓ Created
├── requirements.txt                  ✓ Created
├── requirements-dev.txt              ✓ Created
├── pyproject.toml                    ✓ Created
├── pytest.ini                        ✓ Created
├── README.md                         ✓ Created
├── SETUP.md                          ✓ Created
├── ARCHITECTURE.md                   ✓ Created
└── PROJECT_STRUCTURE.txt             ✓ Created
```

## ✓ Already Created Files

These files are ready to go:
- `PROJECT_STRUCTURE.txt` - This structure diagram
- `requirements.txt` - All Python dependencies
- `requirements-dev.txt` - Development tools
- `config/settings.py` - Configuration management
- `config/logging.py` - Logging setup
- `config/__init__.py` - Package init
- `.env.example` - Example environment variables
- `.gitignore` - Git ignore rules
- `pyproject.toml` - Python project metadata
- `pytest.ini` - Test configuration
- `README.md` - Main documentation
- `SETUP.md` - Setup instructions
- All `__init__.py` files for packages

## 🚀 Files You Need to Create/Copy

### Files to Copy from Your Old Project
- `src/scraper/scraper_service.py` - Your scraper logic
- `src/formatter/bulk_formatter.py` - Your formatter logic
- `src/parser/ingredient_normalizer.py` - Your normalizer logic
- `src/pipeline/recipe_pipeline.py` - Your pipeline class
- `src/database/recipe_db.py` - Your DB operations
- `prisma/schema.prisma` - Your Prisma schema

### Files to Create (Templates Below)
- `src/api/main.py` - Flask app factory
- `src/api/scraper_routes.py` - Scraper endpoints
- `src/api/pipeline_routes.py` - Pipeline endpoints
- `tests/test_*.py` - Unit tests
- `scripts/setup_db.py` - Database setup

---

## 📋 Setup Steps (Copy-Paste)

```bash
# 1. Create project directory
mkdir recipe-services
cd recipe-services

# 2. Initialize git
git init

# 3. Create all directories
mkdir -p src/{scraper,formatter,parser,pipeline,database,api}
mkdir -p tests/fixtures
mkdir -p prisma/migrations
mkdir -p config scripts docker

# 4. Create virtual environment
python -m venv .venv

# 5. Activate (.venv needs to be created in step 4)
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# If you get execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1

# On Windows CMD:
.venv\Scripts\activate.bat

# On Mac/Linux:
source .venv/bin/activate

# 6. Install dependencies
pip install -r requirements.txt

# Optional: Install dev tools
pip install -r requirements-dev.txt

# 7. Setup environment
cp .env.example .env
# Edit .env with your PostgreSQL connection string

# 8. Setup database
prisma migrate deploy

# 9. Run development server
python scripts/dev_server.py
# → http://localhost:5000
```

---

## 🔧 To Create Flask App (src/api/main.py)

```python
"""Main Flask application factory"""
from flask import Flask
from flask_cors import CORS
from config.settings import settings
from config.logging import logger

def create_app():
    """Create and configure Flask application"""
    
    app = Flask(__name__)
    app.config['JSON_SORT_KEYS'] = False
    
    # Enable CORS
    CORS(app, origins=settings.CORS_ORIGINS)
    
    # Register blueprints
    from src.api.scraper_routes import scraper_bp
    from src.api.pipeline_routes import pipeline_bp
    
    app.register_blueprint(scraper_bp, url_prefix="/api")
    app.register_blueprint(pipeline_bp, url_prefix="/api")
    
    @app.route("/health")
    def health():
        return {"status": "OK", "service": "recipe-services"}, 200
    
    logger.info("Flask app created successfully")
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
```

---

## 🐍 Import Examples (After Setup)

Once everything is set up, you can import like this:

```python
# In any file in the project:

# Import services
from src.scraper import scrape_multiple_recipes, scrape_single_recipe
from src.formatter import format_json, format_plain
from src.parser import normalize_ingredients, normalize_ingredient
from src.pipeline import RecipePipeline
from src.database import RecipeDatabase

# Import config
from config.settings import settings
from config.logging import logger

# Use them
pipeline = RecipePipeline()
result = pipeline.process_bulk_recipes(["https://...", "https://..."])

logger.info(f"Processed {len(result['processed_recipes'])} recipes")
```

---

## 🎯 Key Advantages of This Structure

| Before                          | After                           |
| ------------------------------- | ------------------------------- |
| ❌ Services in scattered folders | ✓ All in `src/` folder          |
| ❌ Multiple `.venv`s             | ✓ Single `.venv`                |
| ❌ Import path nightmares        | ✓ Clean: `from src.X import Y`  |
| ❌ Hard to test                  | ✓ `tests/` folder with `pytest` |
| ❌ Config scattered              | ✓ Centralized in `config/`      |
| ❌ No logging setup              | ✓ Configured logging            |
| ❌ Hard to deploy                | ✓ Ready for Docker/production   |

---

## 📊 Dependency Tree

```
recipe-services/
└── .venv/ (ONE virtual environment)
    ├── Flask 3.0.0 (for REST API)
    ├── FastAPI 0.104.1 (for async API)
    ├── recipe-scrapers 14.46.0 (scraping)
    ├── ingredient-parser 1.5.1 (parsing)
    ├── prisma 0.13.0 (database ORM)
    ├── pydantic 2.5.0 (data validation)
    ├── python-dotenv 1.0.0 (environment vars)
    └── [other dependencies...]

Development (.venv):
├── pytest 7.4.3 (testing)
├── black 23.12.0 (formatting)
├── flake8 6.1.0 (linting)
└── mypy 1.7.0 (type checking)
```

---

## ✅ Checklist Before First Run

- [ ] Created `recipe-services/` directory
- [ ] Created `.venv/` with `python -m venv .venv`
- [ ] Activated `.venv`
- [ ] Ran `pip install -r requirements.txt`
- [ ] Created `.env` from `.env.example`
- [ ] Set `DATABASE_URL` in `.env`
- [ ] Have PostgreSQL running and accessible
- [ ] Created all directories from PROJECT_STRUCTURE.txt
- [ ] Copied old code files to new `src/` locations
- [ ] Created Flask app and routes in `src/api/`
- [ ] Ran `prisma migrate deploy`
- [ ] Started dev server: `python scripts/dev_server.py`
- [ ] Tested: `curl http://localhost:5000/health`

---

## 🆘 If Something Goes Wrong

**"ModuleNotFoundError: No module named 'src'"**
→ Make sure `.venv` is activated and `PYTHONPATH=src` is in `.env`

**"PostgreSQL connection failed"**
→ Check DATABASE_URL in `.env` and make sure Postgres is running

**"venv not activating"**
→ On PowerShell, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**"prisma command not found"**
→ Run: `pip install prisma`

---

## 🎓 Next Steps

1. Copy all your existing code to the new structure
2. Verify imports work with: `python -c "from src.scraper import scrape_single_recipe; print('OK')"`
3. Run tests: `pytest tests/`
4. Start development: `python scripts/dev_server.py`
5. Create the missing Flask routes in `src/api/`

---

**Happy coding! 🚀**
