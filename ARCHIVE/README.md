# Recipe Services

A modular, production-ready Python project for scraping, formatting, parsing, and managing recipe data. All services are importable modules sharing a single virtual environment.

## 🎯 Key Features

- **Modular Architecture**: Each service (scraper, formatter, parser) is independently importable
- **Single Virtual Environment**: All dependencies in one `.venv` - no isolation headaches
- **Pipeline Orchestration**: Connect services together for end-to-end recipe processing
- **Database Integration**: Proper ID assignment and data tracking across tables
- **Dual API**: Flask (REST) and FastAPI (async) endpoints in the same project
- **Production Ready**: Logging, error handling, configuration management

## 🏗️ Project Structure

```
recipe-services/
├── src/                      # Core modules
│   ├── scraper/             # URL scraping service
│   ├── formatter/           # URL/input formatting
│   ├── parser/              # Ingredient normalization
│   ├── pipeline/            # Service orchestration
│   ├── database/            # Database operations
│   └── api/                 # API endpoints (Flask/FastAPI)
├── tests/                   # Unit & integration tests
├── prisma/                  # Database schema
├── config/                  # Settings & logging
├── scripts/                 # Utility scripts
├── .venv/                   # Single virtual environment ✨
├── requirements.txt         # All dependencies
└── SETUP.md                 # Detailed setup guide
```

## 🚀 Quick Start

### 1. Setup (Copy-Paste Ready)

```bash
# Clone/create project
git clone <repo> recipe-services
cd recipe-services

# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure

```bash
# Create .env from example
cp .env.example .env

# Edit .env with your database URL
# Open .env and set:
# DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db
```

### 3. Initialize Database

```bash
# Setup Prisma
prisma migrate deploy
```

### 4. Run

```bash
# Option A: Development server (Flask)
python scripts/dev_server.py
# → http://localhost:5000

# Option B: FastAPI async server
uvicorn src.api.main:app --reload --port 8000
# → http://localhost:8000/docs
```

## 📚 Usage Examples

### Simple: Scrape Recipes

```python
from src.scraper import scrape_multiple_recipes

urls = [
    "https://www.allrecipes.com/recipe/12345/chocolate-cake/",
    "https://www.food.com/recipe/67890/pasta-carbonara/"
]

recipes = scrape_multiple_recipes(urls)
print(recipes)  # List of scraped recipe data
```

### Intermediate: Format and Scrape

```python
from src.formatter import format_json
from src.scraper import scrape_multiple_recipes

# Raw text URLs
text = """
https://url1.com
https://url2.com
https://url3.com
"""

# Format to JSON
urls = [line.strip() for line in text.strip().split('\n')]
formatted = format_json(urls)  # → {"urls": [...]}

# Scrape
recipes = scrape_multiple_recipes(urls)
```

### Advanced: Full Pipeline

```python
from src.pipeline import RecipePipeline

pipeline = RecipePipeline()

# Process from plain text
result = pipeline.process_from_text_file("""
https://www.allrecipes.com/recipe/12345/chocolate-cake/
https://www.food.com/recipe/67890/pasta-carbonara/
""")

# Result has:
# - raw_recipes: Original scraper output
# - processed_recipes: With normalized ingredients
# - db_ready: Structured for database insert
```

### Expert: Save to Database

```python
from src.pipeline import RecipePipeline
from src.database import RecipeDatabase
from prisma import Prisma

# Process recipes
pipeline = RecipePipeline()
result = pipeline.process_bulk_recipes(urls)

# Connect to database
db_client = Prisma()
await db_client.connect()

# Save with ID tracking
db = RecipeDatabase(db_client)
insert_result = await db.insert_bulk_recipes(result)

print(insert_result["recipe_ids"])  # All generated IDs!

await db_client.disconnect()
```

## 🔌 API Endpoints

### Scraper API (Port 5000)

```bash
# Single recipe
curl -X POST http://localhost:5000/scrape-recipe \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.allrecipes.com/recipe/12345/"}'

# Multiple recipes
curl -X POST http://localhost:5000/bulk-scrape \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://url1.com", "https://url2.com"]}'

# Plain text URLs
curl -X POST http://localhost:5000/format-and-scrape \
  -H "Content-Type: application/json" \
  -d '{"text": "https://url1.com\nhttps://url2.com"}'
```

### Pipeline API (Port 5000)

```bash
# Process through entire pipeline
curl -X POST http://localhost:5000/process-recipes \
  -H "Content-Type: application/json" \
  -d '{"text": "https://url1.com\nhttps://url2.com"}'

# Save to database
curl -X POST http://localhost:5000/save-recipes-to-db \
  -H "Content-Type: application/json" \
  -d '{"pipeline_output": {...}}'
```

### Parser API (Port 8000)

```bash
# Parse ingredients
curl -X POST http://localhost:8000/parse_ingredients \
  -H "Content-Type: application/json" \
  -d '[{"id": "1", "recipe_id": "abc", "ingredient": "2 cups flour"}]'

# Health check
curl http://localhost:8000/health
```

## 📦 Dependencies

All included in `requirements.txt`:

| Package           | Purpose                |
| ----------------- | ---------------------- |
| Flask             | REST API framework     |
| FastAPI           | Async API framework    |
| recipe-scrapers   | Recipe data extraction |
| ingredient-parser | Ingredient parsing     |
| Prisma            | Database ORM           |
| Pydantic          | Data validation        |
| python-dotenv     | Environment management |

See `requirements.txt` for versions.

## 🧪 Testing

```bash
# Run all tests
pytest

# Specific test file
pytest tests/test_scraper.py -v

# With coverage
pytest --cov=src tests/

# Only unit tests
pytest -m unit
```

## 🎨 Code Quality

```bash
# Format code
black src/ tests/

# Check linting
flake8 src/

# Type checking
mypy src/

# Organize imports
isort src/
```

## 📋 Database Schema (Prisma)

```prisma
model raw {
  id         String   @id @default(cuid())
  json       Json     # Full scraper output
  
  recipe_info        recipe_info?
  dirty_ingredients  dirty_ingredients[]
  parsed_ingredients parsed_ingredients[]
}

model recipe_info {
  recipe_id  String   @id
  title      String?
  author     String?
  # ... more fields
  raw        raw      @relation(fields: [recipe_id], references: [id], onDelete: Cascade)
}

model dirty_ingredients {
  id         String   @id @default(cuid())
  recipe_id  String
  ingredient String   # Raw ingredient string
  raw        raw      @relation(fields: [recipe_id], references: [id], onDelete: Cascade)
}

model parsed_ingredients {
  id         String   @id @default(cuid())
  recipe_id  String
  name_text  String?
  amount1_quantity Float?
  # ... more fields
  raw        raw      @relation(fields: [recipe_id], references: [id], onDelete: Cascade)
}
```

## 🛠️ Development

### Add New Service

```bash
# 1. Create folder
mkdir src/myservice

# 2. Create module
touch src/myservice/__init__.py
touch src/myservice/myservice_impl.py

# 3. Add to main __init__.py
# Edit src/__init__.py to import your service

# 4. Use anywhere
from src.myservice import my_function
```

### Environment Variables

See `.env.example` for all available settings. Common ones:

```bash
DATABASE_URL=postgresql://...
FLASK_ENV=development
PYTHONPATH=src
LOG_LEVEL=INFO
```

## 🚢 Deployment

See `DEPLOYMENT.md` (TODO) for:
- Docker containerization
- Kubernetes deployment
- Environment-specific configs
- Production checklist

## 📝 License

MIT

## 👤 Contributing

1. Create a feature branch
2. Make changes
3. Run tests & code quality checks
4. Submit PR

## ❓ FAQ

**Q: Can I run both Flask and FastAPI simultaneously?**
A: Yes! Open two terminals:
```bash
# Terminal 1
python scripts/dev_server.py    # Flask on :5000

# Terminal 2
uvicorn src.api.main:app --reload --port 8000  # FastAPI on :8000
```

**Q: How do I add a new scraper format?**
A: Create a new module in `src/scraper/`, export the function in `src/scraper/__init__.py`, and use it in `src/pipeline/recipe_pipeline.py`.

**Q: Where should I put external API keys?**
A: In `.env` file (which is git-ignored for security).

**Q: Can I use this without PostgreSQL?**
A: Yes, Prisma supports SQLite, MySQL, and more. Update `prisma/schema.prisma` datasource.

## 📞 Support

For issues, questions, or contributions, please open an issue or submit a PR!

---

**Ready to get started?** → See `SETUP.md` for detailed instructions!
