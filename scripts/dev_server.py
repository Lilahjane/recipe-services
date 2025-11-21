#!/usr/bin/env python
"""
Development server startup script.
Runs the Flask API with hot reload enabled.

Usage:
    python scripts/dev_server.py
"""
import os
import sys
from pathlib import Path

# Ensure the repository root is on sys.path so the `src` package can be imported
# as a top-level package (e.g. `import src.api.main`).
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

# Set environment
os.environ.setdefault("FLASK_ENV", "development")
os.environ.setdefault("FLASK_DEBUG", "True")

# Import after path is set
from src.api.main import create_app
from config.logging import logger

if __name__ == "__main__":
    logger.info("Starting Recipe Services Development Server...")
    logger.info(f"PYTHONPATH: {sys.path}")
    
    app = create_app()
    
    logger.info("Server running on http://localhost:5000")
    logger.info("Press CTRL+C to stop")
    
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
        use_reloader=True
    )
