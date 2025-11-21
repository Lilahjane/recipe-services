# 🚀 Startup Guide - Complete Terminal Commands

This guide shows you exactly what to type in your terminal to get everything running.

---

## 📋 Table of Contents

1. [Initial Setup (One-Time)](#initial-setup-one-time)
2. [Start Development Environment](#start-development-environment)
3. [Run Tests](#run-tests)
4. [View API Endpoint Definitions](#view-api-endpoint-definitions)
5. [Test API with Web Interface](#test-api-with-web-interface)
6. [Stop & Cleanup](#stop--cleanup)
7. [Troubleshooting](#troubleshooting)

---

## Initial Setup (One-Time)

Run these commands **only the first time** you set up the project:

### Step 1: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 2: Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

After running, you should see `(.venv)` at the start of your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages (Flask, requests, beautifulsoup4, etc.)

### Step 4: Install Development Dependencies (Optional)

If you want to run tests and development tools:

```bash
pip install -r requirements-dev.txt
```

---

## Start Development Environment

Use these commands to run your application.

### Activate Virtual Environment (Every Session)

First, activate the virtual environment (if not already active):

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

### Option A: Start Flask API Server Only

```bash
python scripts/dev_server.py
```

This starts your Flask API on `http://localhost:5000`

Expected output:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

### Option B: Start with Auto-Reload (Watch Mode)

The `dev_server.py` script already has auto-reload enabled. When you modify code, the server restarts automatically.

### Option C: Quick Manual Start

If you want to start Flask directly:

```bash
python -m flask --app src.api.main:create_app run --debug
```

---

## Run Tests

### Activate Virtual Environment First

```powershell
.\.venv\Scripts\Activate.ps1
```

### Run All Tests

```bash
pytest
```

This runs all tests in the `tests/` folder.

### Run Specific Test File

```bash
pytest tests/test_scraper.py
```

### Run Tests with Verbose Output

```bash
pytest -v
```

Shows each test with pass/fail status.

### Run Tests with Coverage Report

```bash
pytest --cov=src tests/
```

Shows what percentage of your code is tested.

### Run Tests and Stop on First Failure

```bash
pytest -x
```

Useful for debugging failing tests.

### Run a Specific Test

```bash
pytest tests/test_scraper.py::test_scrape_single_recipe
```

---

## View API Endpoint Definitions

### Option 1: View All Endpoints via Terminal

```bash
python -c "import json; from src.api.main import create_app; app = create_app(); print(json.dumps(app.config.get('JSONIFY_PRETTYPRINT_REGULAR', False), indent=2))"
```

### Option 2: Start Server and Check Health Endpoint

**Terminal 1:** Start the server
```bash
python scripts/dev_server.py
```

**Terminal 2 (while server runs):** Check endpoints
```powershell
# Check health
curl http://localhost:5000/health

# View all available endpoints
curl http://localhost:5000/
```

You'll see JSON with all available endpoints and their paths.

### Option 3: View Endpoint Code Directly

View the endpoint definitions in your code:

**Scraper Endpoints:**
```bash
# View in code editor/terminal
type src\api\scraper_routes.py
```

**Pipeline Endpoints:**
```bash
type src\api\pipeline_routes.py
```

### Option 4: Use the Interactive Web Tester (RECOMMENDED)

This is the easiest way to see and test all endpoints!

1. Start your Flask API:
   ```bash
   python scripts/dev_server.py
   ```

2. Open the API tester in your browser:
   ```
   file:///d:/code/recipe-services/api_tester.html
   ```

3. The app will:
   - Show all available endpoints
   - Display endpoint descriptions
   - Let you test each endpoint
   - Show real-time request/response data
   - Visualize data flow

---

## Test API with Web Interface

### Step 1: Start the API Server

```bash
python scripts/dev_server.py
```

Wait for message: `Running on http://0.0.0.0:5000`

### Step 2: Open the API Tester

In your web browser, open:
```
file:///d:/code/recipe-services/api_tester.html
```

### Step 3: Check API Status

- Click **"Check Status"** button
- You should see "Online" with a green indicator
- Status shows version and environment

### Step 4: Test Endpoints

Choose from the tabs:
- **Scraper**: Single Recipe, Bulk Scrape, Format & Scrape
- **Pipeline**: Process Recipes, Save to DB

For each:
1. Enter test data (URLs)
2. Click the execute button
3. See request, response, logs, and data flow in real-time

---

## Quick Reference: All Endpoints

### Scraper Endpoints

```
POST /api/scraper/scrape-recipe
Input:  { "url": "https://..." }
Output: { "title": "...", "ingredients": [...], "instructions": [...] }

POST /api/scraper/bulk-scrape
Input:  { "urls": ["https://...", "https://..."] }
Output: { "results": [...], "count": 2, "errors": 0 }

POST /api/scraper/format-and-scrape
Input:  { "text": "https://url1.com\nhttps://url2.com" }
Output: { "results": [...], "count": 2 }
```

### Pipeline Endpoints

```
POST /api/pipeline/process-recipes
Input:  { "urls": ["https://...", "https://..."] }
Output: { "processed_recipes": [...], "db_ready": {...} }

POST /api/pipeline/save-recipes-to-db
Input:  { "pipeline_output": { ... } }
Output: { "success": true, "message": "..." }
```

### Health & Info

```
GET /health
Output: { "status": "OK", "service": "recipe-services", "version": "1.0.0" }

GET /
Output: { "service": "Recipe Services API", "endpoints": {...} }
```

---

## Test Endpoints with cURL

### Check API is Running

```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "OK",
  "service": "recipe-services",
  "version": "1.0.0",
  "environment": "development"
}
```

### Test Single Recipe Scraper

```bash
curl -X POST http://localhost:5000/api/scraper/scrape-recipe ^
  -H "Content-Type: application/json" ^
  -d "{\"url\": \"https://www.allrecipes.com/recipe/12345/\"}"
```

### Test Bulk Scraper

```bash
curl -X POST http://localhost:5000/api/scraper/bulk-scrape ^
  -H "Content-Type: application/json" ^
  -d "{\"urls\": [\"https://www.allrecipes.com/recipe/1/\", \"https://www.food.com/recipe/2/\"]}"
```

### Test Format & Scrape

```bash
curl -X POST http://localhost:5000/api/scraper/format-and-scrape ^
  -H "Content-Type: application/json" ^
  -d "{\"text\": \"https://www.allrecipes.com/recipe/1/\\nhttps://www.food.com/recipe/2/\"}"
```

### Test Process Recipes

```bash
curl -X POST http://localhost:5000/api/pipeline/process-recipes ^
  -H "Content-Type: application/json" ^
  -d "{\"urls\": [\"https://www.allrecipes.com/recipe/1/\"]}"
```

---

## Stop & Cleanup

### Stop the Server

While the server is running:
- **Windows**: Press `Ctrl + C` in the terminal
- **Mac/Linux**: Press `Ctrl + C` in the terminal

The server will shut down gracefully.

### Deactivate Virtual Environment

When you're done working:

```bash
deactivate
```

The `(.venv)` indicator will disappear from your terminal.

---

## Common Workflow Examples

### Complete Development Session

```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Start development server (Terminal 1)
python scripts/dev_server.py

# 3. In another terminal (Terminal 2), run tests
.\.venv\Scripts\Activate.ps1
pytest

# 4. Open web browser to test API
# file:///d:/code/recipe-services/api_tester.html

# 5. When done, stop server (Ctrl+C in Terminal 1)
# 6. Deactivate environment
deactivate
```

### Quick Test & Check

```powershell
# Activate
.\.venv\Scripts\Activate.ps1

# Run tests
pytest -v

# Start server
python scripts/dev_server.py

# Check health (in another terminal)
curl http://localhost:5000/health
```

### View Endpoint Details

```powershell
# Activate
.\.venv\Scripts\Activate.ps1

# Start server
python scripts/dev_server.py

# Check all endpoints
curl http://localhost:5000/

# Or use the web interface
# file:///d:/code/recipe-services/api_tester.html
```

---

## Troubleshooting

### "Python not found"

Make sure Python is installed and in your PATH:
```bash
python --version
```

Should show Python 3.8 or higher.

### "Module not found" or "No module named 'src'"

Make sure you:
1. Activated the virtual environment: `.\.venv\Scripts\Activate.ps1`
2. Installed dependencies: `pip install -r requirements.txt`

### Virtual environment not activating

Try the Command Prompt version instead:
```cmd
.venv\Scripts\activate.bat
```

### Port 5000 already in use

Either:
1. Stop the other application using port 5000
2. Or, modify `scripts/dev_server.py` to use a different port (e.g., 5001)

### Tests failing

```bash
# Run with verbose output to see what's wrong
pytest -v

# Run a specific test
pytest tests/test_scraper.py::test_name -v

# Show print statements
pytest -s
```

### API not responding

1. Check that server is running: `python scripts/dev_server.py`
2. Check health endpoint: `curl http://localhost:5000/health`
3. Look for error messages in the server terminal
4. Make sure port 5000 is accessible

### "pytest: command not found"

Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

---

## Environment Variables

If you need to set environment variables, create a `.env` file in the project root:

```
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_URL=postgresql://user:password@localhost/recipe_db
```

Then load them before running:
```bash
# On Windows, you'll need to set them manually or use python-dotenv
python -m dotenv run python scripts/dev_server.py
```

---

## Next Steps

1. **Activate your environment**: `.\.venv\Scripts\Activate.ps1`
2. **Start the server**: `python scripts/dev_server.py`
3. **Open the web tester**: `file:///d:/code/recipe-services/api_tester.html`
4. **Check API status**: Click the "Check Status" button
5. **Test endpoints**: Select an endpoint and try it out

That's it! You're ready to develop! 🚀

---

## Quick Command Reference

| Task              | Command                                           |
| ----------------- | ------------------------------------------------- |
| Activate venv     | `.\.venv\Scripts\Activate.ps1`                    |
| Install deps      | `pip install -r requirements.txt`                 |
| Start server      | `python scripts/dev_server.py`                    |
| Run all tests     | `pytest`                                          |
| Run tests verbose | `pytest -v`                                       |
| Check health      | `curl http://localhost:5000/health`               |
| View endpoints    | `curl http://localhost:5000/`                     |
| Open web tester   | `file:///d:/code/recipe-services/api_tester.html` |
| Stop server       | `Ctrl + C`                                        |
| Deactivate venv   | `deactivate`                                      |

---

**Ready to start?** → Run `.\.venv\Scripts\Activate.ps1` and then `python scripts/dev_server.py` 🚀
