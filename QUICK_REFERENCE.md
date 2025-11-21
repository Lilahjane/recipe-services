# Recipe Services - Quick Reference

**Version:** 1.0.0  
**Last Updated:** November 14, 2025

One-page cheat sheet for developers.

---

## Quick Start

```bash
# Activate environment
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate     # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run development server
python scripts/dev_server.py

# Visit http://localhost:5000
```

---

## Key Commands

### Development
```bash
python scripts/dev_server.py         # Start dev server
python scripts/smoke_test.py         # Run smoke tests
```

### Testing
```bash
pytest                               # Run all tests
pytest tests/test_api_phase1.py -v   # Run specific tests
pytest --cov=src tests/              # Coverage report
```

### Code Quality
```bash
black src/ tests/                    # Format code
flake8 src/ tests/                   # Lint
mypy src/                            # Type check
isort src/ tests/                    # Sort imports
```

### Database
```bash
prisma generate                      # Generate client
prisma migrate dev --name <name>     # Create migration
prisma migrate deploy                # Apply migrations
prisma studio                        # Open GUI
```

---

## API Quick Reference

### Base URL
`http://localhost:5000`

### Health & Info
```bash
curl http://localhost:5000/health    # Status
curl http://localhost:5000/           # All endpoints
```

### Scraper Endpoints
```bash
# Single recipe
POST /api/scrape-recipe
{"url": "https://..."}

# Multiple recipes
POST /api/bulk-scrape
{"urls": ["https://...", "https://..."]}
```

### Allergen Endpoints
```bash
# Check recipe
POST /api/allergen/check-recipe
{"recipe_id": 1, "ingredients": [...]}

# Set preferences
POST /api/allergen/set-preferences
{"allergens": {"gluten": "severe"}, "blacklist": {...}}
```

### Pantry Endpoints
```bash
# Add item
POST /api/pantry/add-item
{"user_id": 1, "ingredient_name": "flour", "amount": 500, "unit": "g"}

# Get pantry
GET /api/pantry/get-pantry/1

# Check expiration
GET /api/pantry/expiring-soon/1?days=7
```

### Grocery List Endpoints
```bash
# Generate
POST /api/grocery/generate
{"user_id": 1, "recipes": [...]}

# Get
GET /api/grocery/list/42

# Mark purchased
PATCH /api/grocery/list/42/mark-purchased
{"item_name": "milk", "price": 3.99, "store": "Walmart"}
```

### Price Endpoints
```bash
# Add price
POST /api/price/add
{"ingredient": "milk", "store": "Walmart", "price": 3.99}

# Get cheapest
POST /api/price/cheapest
{"ingredient": "milk", "quantity": 1, "unit": "gallon"}
```

### Meal Plan Endpoints
```bash
# Create
POST /api/meal-plan/create
{"user_id": 1, "start_date": "2025-11-15"}

# Add recipe
POST /api/meal-plan/plan/10/add-recipe
{"recipe_id": 123, "date": "2025-11-15", "meal_type": "lunch"}

# Mark cooked
PATCH /api/meal-plan/plan/10/mark-cooked
{"recipe_id": 123, "date": "2025-11-15"}
```

### Ingredient Endpoints
```bash
# Search
GET /api/ingredients/search?query=flour&limit=10

# Get by category
GET /api/ingredients/by-category/grain

# Get allergens
GET /api/ingredients/allergens/flour
```

---

## File Structure

```
recipe-services/
├── src/
│   ├── api/              # Flask routes
│   ├── scraper/          # Web scraping
│   ├── parser/           # Data parsing (allergen, pantry, etc.)
│   ├── pipeline/         # Orchestration
│   ├── formatter/        # Data formatting
│   └── database/         # DB operations
├── tests/                # Unit & integration tests
├── config/               # Settings & logging
├── scripts/              # Utility scripts
├── prisma/               # Database schema
├── .env                  # Environment variables
├── requirements.txt      # Dependencies
└── pytest.ini            # Test config
```

---

## Environment Setup

```bash
# Create .env from template
cp .env.example .env

# Key variables
DATABASE_URL=postgresql://user:pass@localhost:5432/recipe_db
FLASK_ENV=development
FLASK_DEBUG=true
SECRET_KEY=dev-key-change-in-production
```

---

## Common Issues

| Problem                   | Solution                                       |
| ------------------------- | ---------------------------------------------- |
| ModuleNotFoundError: src  | Activate .venv: `.\.venv\Scripts\Activate.ps1` |
| PostgreSQL connection err | Check DATABASE_URL in .env                     |
| Port 5000 already in use  | Kill process: `lsof -i :5000` or change port   |
| Import errors             | Run: `pip install -r requirements.txt`         |
| Type checking fails       | Run: `mypy src/` to see specific errors        |
| Tests failing             | Run: `pytest -v` to see details                |

---

## Module Quick Guide

### Phase 1: Core
- **AllergenChecker**: Detect allergens, suggest substitutes
- **PantryManager**: Track inventory, expiration dates

### Phase 2: Shopping
- **UnitConverter**: Convert between measurement units
- **PantryAggregator**: Combine ingredients from recipes
- **GroceryListGenerator**: Create shopping lists

### Phase 3: Advanced
- **PriceComparator**: Track prices across stores
- **RecipeMealPlanner**: Plan meals, track cooking
- **IngredientDatabase**: Search & manage ingredients

---

## Testing Quick Guide

```python
# Run tests
pytest                               # All tests
pytest tests/test_api_phase1.py     # Specific file
pytest tests/ -k allergen           # Filter by name
pytest --cov=src tests/             # With coverage

# Write tests
def test_something():
    result = function_to_test()
    assert result == expected_value

# Use fixtures
@pytest.fixture
def sample_data():
    return {"key": "value"}

def test_with_fixture(sample_data):
    assert sample_data["key"] == "value"
```

---

## Git Workflow

```bash
# Check status
git status

# Commit changes
git add .
git commit -m "Description of changes"

# Push to remote
git push origin main

# Create pull request
# 1. Push branch to remote
# 2. Open GitHub and create PR
# 3. Wait for tests to pass
# 4. Merge to main
```

---

## Useful Patterns

### Using a Module
```python
from src.parser.allergen_checker import AllergenChecker

checker = AllergenChecker(user_allergens={"gluten": "severe"})
result = checker.check_recipe(recipe_id, ingredients)
```

### Calling an Endpoint
```python
import requests

response = requests.post(
    "http://localhost:5000/api/allergen/check-recipe",
    json={"recipe_id": 1, "ingredients": ["flour"]}
)
data = response.json()
```

### Logging
```python
from config.logging import logger

logger.info("Starting process")
logger.error("Error occurred", exc_info=True)
```

### Error Handling
```python
try:
    result = process_recipe(recipe)
except ValueError as e:
    logger.error(f"Invalid recipe: {e}")
    return {"error": str(e)}, 400
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    return {"error": "Internal server error"}, 500
```

---

## Environment Variables Reference

| Variable        | Purpose                       | Default        |
| --------------- | ----------------------------- | -------------- |
| DATABASE_URL    | PostgreSQL connection         | Required       |
| FLASK_ENV       | development or production     | development    |
| FLASK_DEBUG     | Enable debug mode             | true (dev)     |
| SECRET_KEY      | Flask secret key              | dev-secret-key |
| CORS_ORIGINS    | Allowed CORS origins          | *              |
| LOG_LEVEL       | Logging level                 | INFO           |
| SCRAPER_TIMEOUT | Scraper timeout in seconds    | 30             |
| SCRAPER_RETRIES | Number of retries for scraper | 3              |

---

## Performance Tips

- Cache aggregation results
- Batch database queries
- Use indexes on frequently queried columns
- Archive old shopping lists and meal plans
- Set scraper timeouts appropriately

---

## Common Workflows

### Add New Feature
1. Create feature branch: `git checkout -b feature/my-feature`
2. Write tests first
3. Implement feature
4. Run all tests: `pytest`
5. Commit: `git commit -m "Add feature"`
6. Push: `git push origin feature/my-feature`
7. Create pull request

### Debug Issue
1. Check logs: `LOG_LEVEL=DEBUG python scripts/dev_server.py`
2. Add breakpoints: `import pdb; pdb.set_trace()`
3. Write test to reproduce: `def test_issue():`
4. Fix code
5. Verify test passes

### Deploy to Production
1. Run all checks: `pytest && black src/ && flake8 src/ && mypy src/`
2. Update `.env` for production
3. Run migrations: `prisma migrate deploy`
4. Deploy code
5. Monitor logs and errors

---

## Documentation Files

| File                     | Purpose                           |
| ------------------------ | --------------------------------- |
| PROJECT_DOCUMENTATION.md | Complete API & module reference   |
| SETUP_GUIDE.md           | Installation & setup instructions |
| MODULE_USAGE.md          | How to use each module with code  |
| DATABASE_DESIGN.md       | Database schema & design          |
| TESTING_GUIDE.md         | Testing & QA guide                |
| QUICK_REFERENCE.md       | This file!                        |

---

## Useful Links

- **API Base**: http://localhost:5000
- **Health Check**: http://localhost:5000/health
- **All Endpoints**: http://localhost:5000/
- **Prisma Studio**: Run `prisma studio` for GUI
- **Flask Docs**: https://flask.palletsprojects.com/
- **Pytest Docs**: https://docs.pytest.org/
- **PostgreSQL Docs**: https://www.postgresql.org/docs/

---

## Getting Help

1. Check **PROJECT_DOCUMENTATION.md** for API details
2. Check **MODULE_USAGE.md** for code examples
3. Look at existing tests for examples
4. Check **TESTING_GUIDE.md** for debugging tips
5. Review logs with `LOG_LEVEL=DEBUG`

---

**Happy coding! 🚀**

Last updated: November 14, 2025

