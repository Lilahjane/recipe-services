"""
Application settings and configuration.
Loads from environment variables.
"""
import os
from typing import Optional


class Settings:
    """Central configuration for the application"""
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/recipes_db"
    )
    
    # Flask
    FLASK_ENV: str = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG: bool = FLASK_ENV == "development"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # FastAPI
    UVICORN_HOST: str = os.getenv("UVICORN_HOST", "0.0.0.0")
    UVICORN_PORT: int = int(os.getenv("UVICORN_PORT", 8000))
    
    # CORS
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", None)
    
    # Scraper settings
    SCRAPER_TIMEOUT: int = int(os.getenv("SCRAPER_TIMEOUT", 30))
    SCRAPER_RETRIES: int = int(os.getenv("SCRAPER_RETRIES", 3))
    
    # API Keys (if needed)
    SCRAPER_API_KEY: Optional[str] = os.getenv("SCRAPER_API_KEY", None)
    
    @classmethod
    def get_database_url(cls) -> str:
        """Get database URL, ensuring it's set"""
        if not cls.DATABASE_URL or cls.DATABASE_URL == "postgresql://user:password@localhost:5432/recipes_db":
            raise ValueError(
                "DATABASE_URL not configured. Set it in .env file.\n"
                "Format: postgresql://username:password@localhost:5432/database_name"
            )
        return cls.DATABASE_URL


# Create singleton instance
settings = Settings()
