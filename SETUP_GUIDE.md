# Recipe Services - Setup Guide

**Status:** Complete Setup Instructions  
**Last Updated:** November 14, 2025

---

## Quick Setup (5 Steps)

```bash
# 1. Create virtual environment
python -m venv .venv

# 2. Activate it
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source .venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your DATABASE_URL

# 5. Start development server
python scripts/dev_server.py
```

Server will run at **http://localhost:5000**

---

## Detailed Setup Steps

### Prerequisites

Ensure you have:
- ✅ Python 3.10+ (`python --version`)
- ✅ PostgreSQL running locally
- ✅ Git installed
- ✅ VS Code or preferred editor

### Step 1: Create Virtual Environment

```bash
# Windows
python -m venv .venv

# Mac/Linux
python3 -m venv .venv
```

**Verify** `.venv` folder was created.

### Step 2: Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\.venv\Scripts\Activate.ps1
```

If you get an execution policy error:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
.venv\Scripts\activate.bat
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

**Verify** your prompt shows `(.venv)` prefix.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Verify** installation:
```bash
python -c "import flask; print(flask.__version__)"
python -c "import recipe_scrapers; print('OK')"
```

### Step 4: Configure Environment

```bash
# Copy example file
cp .env.example .env
```

**Edit** `.env` and set your PostgreSQL connection:
```bash
DATABASE_URL=postgresql://username:password@localhost:5432/recipe_db
FLASK_ENV=development
FLASK_DEBUG=true
```

### Step 5: Setup Database

```bash
# Generate Prisma client
prisma generate

# Run migrations
prisma migrate deploy
```

**Or** if no migrations exist:
```bash
prisma db push
```

### Step 6: Verify Installation

Test that all modules import correctly:

```bash
python -c "from src.scraper import scrape_single_recipe; print('✓ Scraper')"
python -c "from src.parser import allergen_checker; print('✓ Parser')"
python -c "from src.pipeline import RecipePipeline; print('✓ Pipeline')"
python -c "from config.settings import settings; print('✓ Config')"
```

All should print `✓` messages.

### Step 7: Start Development Server

```bash
python scripts/dev_server.py
```

You should see:
```
2025-11-14 10:30:00 - recipe_services - INFO - Starting Recipe Services Development Server...
2025-11-14 10:30:00 - recipe_services - INFO - Flask app created successfully
2025-11-14 10:30:00 - recipe_services - INFO - Server running on http://localhost:5000
Press CTRL+C to stop
```

### Step 8: Test the API

In a new terminal:

```bash
# Health check
curl http://localhost:5000/health

# View all endpoints
curl http://localhost:5000/
```

You should get JSON responses.

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"

**Solution:** Make sure `.venv` is activated:
```powershell
# Check prompt for (.venv) prefix
# If not there:
.\.venv\Scripts\Activate.ps1
```

### "PostgreSQL connection error"

**Solution:** Check your DATABASE_URL:
```bash
# Verify PostgreSQL is running
psql -U postgres -c "SELECT 1"

# Update DATABASE_URL in .env with correct credentials
DATABASE_URL=postgresql://user:password@localhost:5432/database_name

# Test connection
prisma db push --skip-generate
```

### "venv not activating" (Windows)

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### "Flask not found"

**Solution:**
```bash
# Make sure .venv is activated
.\.venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### "Import error: No module named 'recipe_scrapers'"

**Solution:**
```bash
# Activate .venv
.\.venv\Scripts\Activate.ps1

# Reinstall all dependencies
pip install --upgrade -r requirements.txt
```

### "prisma command not found"

**Solution:**
```bash
pip install prisma
prisma generate
```

---

## Development Commands

### Running the Server

```bash
python scripts/dev_server.py
```

The server auto-reloads on code changes.

### Running Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_api_phase1.py

# With coverage
pytest --cov=src tests/

# Specific test
pytest tests/test_api_phase1.py::test_allergen_check_recipe -v
```

### Code Quality

```bash
# Format with Black
black src/ tests/

# Check linting
flake8 src/ tests/

# Type checking
mypy src/

# Sort imports
isort src/ tests/
```

### Database Management

```bash
# Generate Prisma client
prisma generate

# Create new migration
prisma migrate dev --name add_feature_name

# Apply migrations
prisma migrate deploy

# Open database GUI
prisma studio
```

---

## Project Structure

```
recipe-services/
├── .venv/                      # Virtual environment (created by setup)
├── src/
│   ├── api/                    # Flask routes
│   ├── scraper/                # Web scraping
│   ├── parser/                 # Data parsing
│   ├── pipeline/               # Orchestration
│   ├── formatter/              # Data formatting
│   └── database/               # Database operations
├── tests/                      # Unit tests
├── config/                     # Configuration
├── scripts/                    # Utility scripts
├── prisma/                     # Database schema
├── .env                        # Environment variables (created from .env.example)
├── requirements.txt            # Production dependencies
├── requirements-dev.txt        # Development dependencies
├── pyproject.toml              # Python project config
└── pytest.ini                  # Test configuration
```

---

## Environment Variables

Key settings in `.env`:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/recipes_db

# Flask
FLASK_ENV=development
FLASK_DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production

# CORS
CORS_ORIGINS=*

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Scraper
SCRAPER_TIMEOUT=30
SCRAPER_RETRIES=3
```

For production, change:
- `FLASK_ENV=production`
- `FLASK_DEBUG=false`
- `SECRET_KEY=<secure-random-key>`
- `CORS_ORIGINS=https://yourdomain.com`

---

## First-Time Checklist

- [ ] Python 3.10+ installed
- [ ] PostgreSQL running
- [ ] Created `.venv`
- [ ] Activated `.venv`
- [ ] Installed requirements
- [ ] Created `.env`
- [ ] Set DATABASE_URL
- [ ] Ran `prisma migrate deploy`
- [ ] Verified imports with test commands
- [ ] Started dev server successfully
- [ ] Health check returns 200

---

## Next Steps After Setup

1. **Read Documentation**: Review `PROJECT_DOCUMENTATION.md`
2. **Test API**: Try calling endpoints with sample data
3. **Write Tests**: Add test cases in `tests/`
4. **Create Routes**: Add custom endpoints if needed
5. **Deploy**: Follow production deployment guide

---

## Getting Help

| Issue           | Location                   |
| --------------- | -------------------------- |
| API endpoints   | `PROJECT_DOCUMENTATION.md` |
| Module usage    | `MODULE_USAGE.md`          |
| Database schema | `DATABASE_DESIGN.md`       |
| Architecture    | `PROJECT_DOCUMENTATION.md` |
| Code examples   | `src/api/` files           |

---

## Deployment Preparation

Before deploying to production:

1. **Update `.env`** for production settings
2. **Create strong `SECRET_KEY`**: `python -c "import secrets; print(secrets.token_hex(32))"`
3. **Set `CORS_ORIGINS`** to your domain
4. **Use production WSGI server**: Install `gunicorn` or `uwsgi`
5. **Setup logging**: Configure `LOG_FILE` location
6. **Database backups**: Setup automated PostgreSQL backups
7. **Monitoring**: Configure error tracking (Sentry, etc.)

---

## Production Deployment

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 src.api.main:create_app()

# Or with environment file
gunicorn --env-file .env -w 4 -b 0.0.0.0:8000 src.api.main:create_app()
```

---

**You're all set! 🚀**

Start the development server and begin building!

