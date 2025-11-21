# ✅ SETUP CHECKLIST

Print this out or use it as a reference while setting up!

---

## Phase 1: Preparation (Before You Start)

- [ ] Have Python 3.10+ installed (`python --version`)
- [ ] Have PostgreSQL installed and running
- [ ] Have Git installed
- [ ] Have VS Code or your favorite editor
- [ ] Read `START_HERE.md` (5 minutes)
- [ ] Understand the structure from `VISUAL_GUIDE.md` (5 minutes)

---

## Phase 2: Initial Setup (10 minutes)

- [ ] Create new directory: `mkdir recipe-services`
- [ ] Navigate into it: `cd recipe-services`
- [ ] Initialize Git: `git init`
- [ ] Copy all files from the template project
- [ ] Create directory structure:
  ```bash
  mkdir -p src/{scraper,formatter,parser,pipeline,database,api}
  mkdir -p tests/fixtures
  mkdir -p prisma/migrations
  mkdir -p config scripts
  ```

---

## Phase 3: Virtual Environment (2 minutes)

- [ ] Create venv: `python -m venv .venv`
- [ ] Verify `.venv` folder exists
- [ ] Activate venv:
  - Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
  - Windows CMD: `.venv\Scripts\activate.bat`
  - Mac/Linux: `source .venv/bin/activate`
- [ ] Verify prompt shows `(.venv)` prefix
- [ ] If activation fails on PowerShell:
  ```bash
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  .\.venv\Scripts\Activate.ps1
  ```

---

## Phase 4: Dependencies (3-5 minutes)

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Verify Flask installed: `python -c "import flask; print(flask.__version__)"`
- [ ] Verify scraper installed: `python -c "import recipe_scrapers; print('OK')"`
- [ ] Optional: Install dev tools: `pip install -r requirements-dev.txt`

---

## Phase 5: Copy Your Code (5 minutes)

Copy these files from your old project to new locations:

- [ ] `scraperapi/scraper_service.py` → `src/scraper/scraper_service.py`
- [ ] `bulk_insert_recipe_handler/bulk_scrape_formatter.py` → `src/formatter/bulk_formatter.py`
- [ ] `parser/ingredient_normalizer.py` → `src/parser/ingredient_normalizer.py`
- [ ] `pipeline/recipe_pipeline.py` → `src/pipeline/recipe_pipeline.py`
- [ ] `database/recipe_db.py` → `src/database/recipe_db.py`
- [ ] `prisma/schema.prisma` → `prisma/schema.prisma`
- [ ] `prisma/migrations/` → `prisma/migrations/`

---

## Phase 6: Configuration (2 minutes)

- [ ] Create `.env` from `.env.example`: `copy .env.example .env`
- [ ] Open `.env` in your editor
- [ ] Add your PostgreSQL connection:
  ```
  DATABASE_URL=postgresql://user:password@localhost:5432/database_name
  ```
- [ ] Verify PostgreSQL is accessible:
  ```bash
  psql -U postgres -c "SELECT 1"
  ```
- [ ] Set `PYTHONPATH=src` in `.env`

---

## Phase 7: Database Setup (2 minutes)

- [ ] Generate Prisma client: `prisma generate`
- [ ] Run migrations: `prisma migrate deploy`
- [ ] Or push schema: `prisma db push`
- [ ] Verify migration success (no errors)

---

## Phase 8: Verify Everything (2 minutes)

Test that imports work:

- [ ] `python -c "from src.scraper import scrape_single_recipe; print('✓ Scraper')"`
- [ ] `python -c "from src.formatter import format_json; print('✓ Formatter')"`
- [ ] `python -c "from src.parser import normalize_ingredients; print('✓ Parser')"`
- [ ] `python -c "from src.pipeline import RecipePipeline; print('✓ Pipeline')"`
- [ ] `python -c "from config.settings import settings; print('✓ Settings')"`

All should print `✓`.

---

## Phase 9: First Run (1 minute)

- [ ] Start development server: `python scripts/dev_server.py`
- [ ] Wait for "Running on http://localhost:5000"
- [ ] In another terminal, test the API:
  ```bash
  curl http://localhost:5000/health
  ```
- [ ] Should return: `{"status":"OK","service":"recipe-services",...}`
- [ ] View all endpoints: `curl http://localhost:5000/`
- [ ] Press Ctrl+C to stop server

---

## Phase 10: Development Setup (Optional)

- [ ] Create test files in `tests/`:
  - [ ] `test_scraper.py`
  - [ ] `test_formatter.py`
  - [ ] `test_parser.py`
  - [ ] `test_pipeline.py`
- [ ] Run tests: `pytest tests/`
- [ ] Setup Git: `git add . && git commit -m "Initial setup"`
- [ ] Create `.env.local` for sensitive configs (git-ignored)

---

## Phase 11: Customization

- [ ] Add custom routes to `src/api/scraper_routes.py`
- [ ] Add custom routes to `src/api/pipeline_routes.py`
- [ ] Implement `/save-recipes-to-db` in `src/api/pipeline_routes.py`
- [ ] Create integration tests
- [ ] Add logging throughout your code
- [ ] Test with real recipe URLs

---

## 🆘 Troubleshooting Checklist

If something goes wrong, check these:

### "ModuleNotFoundError: No module named 'src'"
- [ ] `.venv` is activated? (See prompt)
- [ ] `PYTHONPATH=src` is in `.env`?
- [ ] Files exist in `src/` folder?

### "PostgreSQL connection error"
- [ ] PostgreSQL service running?
- [ ] `DATABASE_URL` correct in `.env`?
- [ ] Can you `psql` manually?

### "venv not activating" (Windows)
- [ ] Run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- [ ] Then: `.\.venv\Scripts\Activate.ps1`

### "Flask not found"
- [ ] Activate `.venv` first
- [ ] Run: `pip install -r requirements.txt` again

### "prisma command not found"
- [ ] Run: `pip install prisma`
- [ ] Run: `prisma generate`

### "Import error: No module named 'recipe_scrapers'"
- [ ] Activate `.venv`: `.\.venv\Scripts\Activate.ps1`
- [ ] Reinstall: `pip install -r requirements.txt`

---

## ✅ Final Verification

Run this script to verify everything:

```bash
python SUMMARY.py
```

Should see a summary of all created files.

---

## 🎉 You're Done When...

- [x] All phases complete
- [x] `python scripts/dev_server.py` runs without errors
- [x] `curl http://localhost:5000/health` returns success
- [x] All imports work (`python -c "from src.X import Y"`)
- [x] Database migrations completed successfully
- [x] You understand the project structure

---

## 📚 Quick Links

| File              | Purpose                     |
| ----------------- | --------------------------- |
| START_HERE.md     | Overview - read this first! |
| VISUAL_GUIDE.md   | Before/after comparison     |
| COMPLETE_SETUP.md | Detailed step-by-step       |
| QUICK_START.md    | Quick reference             |
| README.md         | Full documentation          |
| SETUP.md          | Setup instructions          |
| ARCHITECTURE.md   | How it all works            |

---

## ⏱️ Time Estimates

| Phase         | Time           | Notes                |
| ------------- | -------------- | -------------------- |
| Preparation   | 10 min         | Reading docs         |
| Initial Setup | 5 min          | Creating folders     |
| Venv          | 2 min          | Creating virtual env |
| Dependencies  | 3-5 min        | pip install          |
| Copy Code     | 5 min          | Manual copy          |
| Configuration | 2 min          | .env setup           |
| Database      | 2 min          | Prisma setup         |
| Verification  | 2 min          | Testing imports      |
| First Run     | 1 min          | Starting server      |
| **TOTAL**     | **~35-40 min** | One time only!       |

---

## 🚀 Next After Setup

1. Read through the APIs in `src/api/`
2. Test endpoints with real URLs
3. Write unit tests in `tests/`
4. Create your custom routes
5. Deploy to production!

---

## 💾 Save This Checklist

Print this out or bookmark it. You'll need it when you're setting up!

---

**Good luck! You've got this! 🎉**
