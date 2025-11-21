# Recipe Services - Testing & Quality Assurance

**Version:** 1.0.0  
**Last Updated:** November 14, 2025

Complete guide to testing, debugging, and maintaining code quality.

---

## Table of Contents

1. [Testing Overview](#testing-overview)
2. [Unit Tests](#unit-tests)
3. [Integration Tests](#integration-tests)
4. [API Tests](#api-tests)
5. [Code Quality](#code-quality)
6. [Debugging](#debugging)
7. [Performance](#performance)
8. [Deployment Checklist](#deployment-checklist)

---

## Testing Overview

### Test Structure

```
tests/
├── __init__.py
├── conftest.py                 # pytest configuration & fixtures
├── test_api_endpoints.py       # API route tests
├── test_api_phase1.py          # Phase 1 endpoints
├── test_api_phase2.py          # Phase 2 endpoints
├── test_api_phase3.py          # Phase 3 endpoints
├── test_phase1_modules.py      # Unit tests for Phase 1 modules
├── test_phase2_modules.py      # Unit tests for Phase 2 modules
├── test_phase3_modules.py      # Unit tests for Phase 3 modules
└── fixtures/
    ├── sample_recipes.json     # Test data
    └── test_users.json         # Test user data
```

### Test Categories

| Type        | Purpose                  | Files               |
| ----------- | ------------------------ | ------------------- |
| Unit        | Test individual modules  | `test_*_modules.py` |
| Integration | Test module interactions | `test_api_*.py`     |
| API         | Test HTTP endpoints      | `test_api_*.py`     |
| E2E         | Full workflow tests      | Manual or Postman   |

---

## Unit Tests

Unit tests verify individual modules in isolation.

### Structure

```python
import pytest
from src.parser.allergen_checker import AllergenChecker

class TestAllergenChecker:
    """Tests for AllergenChecker module"""
    
    @pytest.fixture
    def checker(self):
        """Create a checker instance for testing"""
        return AllergenChecker(
            user_allergens={"gluten": "severe"},
            ingredient_blacklist={"mushrooms": "dislikes"}
        )
    
    def test_check_recipe_with_allergen(self, checker):
        """Test that allergen is detected"""
        result = checker.check_recipe(1, ["wheat flour", "eggs"])
        assert result.has_allergens is True
        assert "gluten" in [m["allergen"] for m in result.allergen_matches]
    
    def test_check_recipe_without_allergen(self, checker):
        """Test that safe recipe passes"""
        result = checker.check_recipe(2, ["rice", "oil", "eggs"])
        assert result.has_allergens is False
    
    def test_safe_for_user(self, checker):
        """Test is_safe_for_user method"""
        is_safe = checker.is_safe_for_user(1, ["rice", "oil"])
        assert is_safe is True
```

### Running Unit Tests

```bash
# Run all unit tests
pytest tests/test_*_modules.py -v

# Run specific test file
pytest tests/test_phase1_modules.py -v

# Run specific test
pytest tests/test_phase1_modules.py::TestAllergenChecker::test_check_recipe_with_allergen -v

# Run with coverage
pytest tests/test_*_modules.py --cov=src/parser --cov-report=html
```

### Common Assertions

```python
# Basic assertions
assert result is not None
assert len(items) == 5
assert value == expected

# Collections
assert item in collection
assert all(x > 0 for x in values)
assert any(x is None for x in values)

# Exceptions
with pytest.raises(ValueError):
    function_that_raises()

# Mocking
from unittest.mock import Mock, patch

@patch('src.scraper.scrape_html')
def test_with_mock(mock_scrape):
    mock_scrape.return_value = {"title": "Test"}
    result = scrape_single_recipe("http://example.com")
    assert result["title"] == "Test"
```

---

## Integration Tests

Integration tests verify modules work together correctly.

### Example: Allergen Checker + Pantry

```python
def test_allergen_check_with_pantry():
    """Test allergen checking uses pantry data"""
    checker = AllergenChecker(user_allergens={"gluten": "severe"})
    pantry_mgr = PantryManager()
    
    # Add items to pantry
    pantry_mgr.add_item(1, "flour", 500, "g")
    
    # Check if item in pantry has allergen
    has_allergen = checker.check_recipe(1, ["flour"])
    assert has_allergen.has_allergens is True
    
    # Verify substitution from pantry
    is_safe = checker.is_safe_for_user(1, ["rice"])
    assert is_safe is True
```

---

## API Tests

API tests verify HTTP endpoints work correctly.

### Setup

```python
import pytest
from src.api.main import create_app

@pytest.fixture
def client():
    """Create Flask test client"""
    app = create_app()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    """Test GET /health"""
    response = client.get('/health')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'OK'
    assert data['service'] == 'recipe-services'
```

### Testing POST Endpoints

```python
def test_check_recipe_endpoint(client):
    """Test POST /api/allergen/check-recipe"""
    response = client.post(
        '/api/allergen/check-recipe',
        json={
            'recipe_id': 1,
            'ingredients': ['wheat flour', 'milk']
        }
    )
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'has_allergens' in data
    assert 'allergen_matches' in data
```

### Testing Error Cases

```python
def test_check_recipe_missing_input(client):
    """Test error handling for missing input"""
    response = client.post(
        '/api/allergen/check-recipe',
        json={'recipe_id': 1}  # Missing ingredients
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
```

---

## Code Quality

### Code Formatting

```bash
# Format with Black
black src/ tests/

# Check formatting
black src/ tests/ --check

# Sort imports
isort src/ tests/
```

### Linting

```bash
# Check for style issues
flake8 src/ tests/

# Show all violations
flake8 src/ tests/ --show-source

# Ignore specific violations
flake8 src/ --ignore=E501,W503
```

### Type Checking

```bash
# Type check with mypy
mypy src/

# Strict mode
mypy src/ --strict

# Show error codes
mypy src/ --show-error-codes
```

### Coverage

```bash
# Generate coverage report
pytest --cov=src tests/

# HTML report
pytest --cov=src --cov-report=html tests/

# Show missing lines
pytest --cov=src --cov-report=term-missing tests/
```

---

## Debugging

### Print Debugging

```python
from config.logging import logger

def process_recipe(recipe):
    logger.info(f"Processing recipe: {recipe['title']}")
    
    try:
        result = parse_ingredients(recipe['ingredients'])
        logger.debug(f"Parsed {len(result)} ingredients")
        return result
    except Exception as e:
        logger.error(f"Error parsing recipe: {e}", exc_info=True)
        raise
```

### Interactive Debugging

```python
# Use pdb for interactive debugging
import pdb

def process_recipe(recipe):
    pdb.set_trace()  # Breakpoint
    result = parse_ingredients(recipe)
    return result
```

### Browser Debugging (Flask)

```python
# Enable Flask debugger
from flask import Flask

app = Flask(__name__)
app.config['DEBUG'] = True
app.config['PROPAGATE_EXCEPTIONS'] = True

# Errors will show interactive debugger
```

### Testing with Real Data

```python
# Use fixture with actual data
@pytest.fixture
def real_recipe():
    import json
    with open('tests/fixtures/sample_recipes.json') as f:
        return json.load(f)[0]

def test_with_real_data(real_recipe):
    result = parse_ingredients(real_recipe['ingredients'])
    assert len(result) > 0
```

---

## Performance Testing

### Load Testing

```python
import time

def test_bulk_scrape_performance():
    """Test scraping 10 recipes"""
    urls = [f"https://example.com/recipe{i}" for i in range(10)]
    
    start = time.time()
    results = scrape_multiple_recipes(urls)
    elapsed = time.time() - start
    
    assert len(results) == 10
    assert elapsed < 30  # Should complete in 30 seconds
```

### Memory Profiling

```bash
# Install memory profiler
pip install memory-profiler

# Profile a script
python -m memory_profiler scripts/dev_server.py
```

### Database Query Performance

```python
import time

def test_pantry_query_performance():
    """Test querying large pantry"""
    # Create 1000 items
    manager = PantryManager()
    for i in range(1000):
        manager.add_item(1, f"ingredient_{i}", 100, "g")
    
    # Query should be fast
    start = time.time()
    items = manager.get_user_pantry(1)
    elapsed = time.time() - start
    
    assert len(items) == 1000
    assert elapsed < 1  # Should complete in 1 second
```

---

## Smoke Testing

Quick sanity checks that system is working:

```bash
# Run smoke tests
python scripts/smoke_test.py

# Expected output:
# ✓ Health check passed
# ✓ Scraper endpoint passed
# ✓ Pipeline endpoint passed
# ✓ All tests passed
```

---

## Deployment Checklist

Before deploying to production:

### Code Quality
- [ ] All tests passing: `pytest`
- [ ] Code formatted: `black src/ tests/`
- [ ] No lint errors: `flake8 src/`
- [ ] Type checking passed: `mypy src/`
- [ ] Coverage > 80%: `pytest --cov=src`

### Configuration
- [ ] `.env` configured for production
- [ ] `SECRET_KEY` changed to secure value
- [ ] `FLASK_ENV=production`
- [ ] `FLASK_DEBUG=false`
- [ ] `DATABASE_URL` points to production DB

### Database
- [ ] All migrations applied: `prisma migrate deploy`
- [ ] Database backups configured
- [ ] Connection limits set
- [ ] Indexes created

### Security
- [ ] CORS origins configured correctly
- [ ] SQL injection prevention verified
- [ ] Password hashing enabled
- [ ] Rate limiting considered
- [ ] HTTPS configured

### Performance
- [ ] Load testing completed
- [ ] Database query optimization verified
- [ ] Caching strategy implemented
- [ ] Memory usage acceptable

### Monitoring
- [ ] Logging configured
- [ ] Error tracking setup (Sentry, etc.)
- [ ] Uptime monitoring enabled
- [ ] Database monitoring enabled

### Documentation
- [ ] API documentation up to date
- [ ] Deployment guide documented
- [ ] Runbooks created for common issues
- [ ] Database schema documented

---

## CI/CD Pipeline Example

Example GitHub Actions workflow:

```yaml
name: Tests & Quality

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Format check
        run: black src/ tests/ --check
      
      - name: Lint
        run: flake8 src/ tests/
      
      - name: Type check
        run: mypy src/
      
      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
        run: pytest --cov=src tests/
      
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

---

## Test Data Fixtures

Example test data setup:

```python
@pytest.fixture
def sample_recipe():
    return {
        "id": 1,
        "title": "Chocolate Chip Cookies",
        "ingredients": [
            "2 cups all-purpose flour",
            "1 cup butter",
            "1 cup sugar",
            "2 eggs",
            "2 cups chocolate chips"
        ],
        "instructions": [
            "Preheat oven to 350F",
            "Mix butter and sugar",
            "Add eggs and flour",
            "Add chocolate chips",
            "Bake 12 minutes"
        ]
    }

@pytest.fixture
def sample_user():
    return {
        "user_id": 1,
        "email": "test@example.com",
        "username": "testuser",
        "allergens": {"gluten": "severe", "dairy": "mild"}
    }
```

---

## Continuous Improvement

### Monitoring Test Results

Track these metrics:

- Test pass rate (should be 100%)
- Code coverage (target: >80%)
- Build time (should be < 5 minutes)
- Lint violations (should be 0)

### Common Issues & Fixes

| Issue                 | Solution                                      |
| --------------------- | --------------------------------------------- |
| Flaky tests           | Use proper async handling with pytest-asyncio |
| Database state issues | Use transactions that rollback after tests    |
| Import errors         | Check PYTHONPATH and venv activation          |
| Timeout issues        | Increase pytest timeout or optimize code      |
| Coverage gaps         | Write tests for uncovered branches            |

---

## Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Flask Testing](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [Black Code Formatter](https://github.com/psf/black)
- [mypy Type Checker](https://www.mypy-lang.org/)

