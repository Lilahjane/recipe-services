# ARCHIVE: Suggested Outdated / Merge Candidates

This file lists documents I recommend archiving (or replacing with short pointer stubs). I will NOT delete any file without your approval — this is a proposal to reduce noise.

Files suggested for archive or consolidation (reason):

- `VISUAL_GUIDE.md` — Great historical before/after visuals; merge key points into `DOCS_OVERVIEW.md` and archive the rest.
- `START_HERE.md` — Largely duplicated by `INDEX.md` + `COMPLETE_SETUP.md` and `README.md`; keep a short pointer in place.
- `STARTUP_GUIDE.md` — Very command-heavy and overlaps `COMPLETE_SETUP.md` and `QUICK_START.md`.
- `00_START_HERE_FIRST.md` — Introductory summary that duplicates START_HERE/INDEX.
- `MODULE_USAGE_GUIDE.md` — Useful as reference; consider moving to `docs/modules/` or keep in `ARCHIVE/` and link from `DOCS_OVERVIEW.md`.
- `MODULES_BUILD_COMPLETE.md` — Historical test result and module summary — keep in archive for record.
- `lilahs-log.md` — Log output from local runs (not necessary in primary docs) — archive.
- `NUTRIENT_DATABASE_SCHEMA.md` — Implementation notes for nutrients; move to `docs/database/` or archive.
- `DATABASE_DESIGN_COMPLETE.md` — Keep if you're about to implement DB — otherwise archive when DB created.

Suggested action plan (I can perform these with your approval):
1. Create `DOCS_OVERVIEW.md` (done) and point primary docs to it (done).
2. Replace the top of each file we archive with a 1-line pointer to `DOCS_OVERVIEW.md` and move the original file into `ARCHIVE/` (so it's still in the repo under `ARCHIVE/`).
3. Keep `README.md`, `COMPLETE_SETUP.md`, `SETUP.md`, `CHECKLIST.md`, `QUICK_START.md`, `INDEX.md`, and `API_IMPLEMENTATION.md` as canonical docs.

If you approve, tell me whether to:
- A) Move all suggested files into `ARCHIVE/` and add pointer stubs in their original locations (safer), or
- B) Leave files where they are but add a header pointing to `DOCS_OVERVIEW.md` (less intrusive).

Which approach would you like? Or would you prefer a different selection of files to archive?