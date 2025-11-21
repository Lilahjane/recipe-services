"""
Scraper service that can be imported and used as a module.
Separates scraping logic from Flask routes for reusability.
"""
from recipe_scrapers import scrape_html
from recipe_scrapers._exceptions import (
    ElementNotFoundInHtml,
    FieldNotProvidedByWebsiteException,
    FillPluginException,
    NoSchemaFoundInWildMode,
    OpenGraphException,
    RecipeSchemaNotFound,
    SchemaOrgException,
    StaticValueException,
    WebsiteNotImplementedError
)
from typing import List, Dict, Any


def safe_scrape(scraper, func, default=""):
    """Safely call a scraper method with exception handling."""
    try:
        result = func()
        return result if result is not None else default
    except (
        ElementNotFoundInHtml,
        FieldNotProvidedByWebsiteException,
        FillPluginException,
        NoSchemaFoundInWildMode,
        OpenGraphException,
        RecipeSchemaNotFound,
        SchemaOrgException,
        StaticValueException,
        WebsiteNotImplementedError,
        AttributeError,
        NotImplementedError
    ):
        return default


def scrape_single_recipe(url: str) -> Dict[str, Any]:
    """
    Scrape a single recipe from a URL.
    
    Args:
        url: The URL of the recipe to scrape
        
    Returns:
        Dictionary with recipe data or error info
    """
    try:
        scraper = scrape_html(html=None, org_url=url, online=True, supported_only=True)

        return {
            "author": str(safe_scrape(scraper, scraper.author)),
            "canonical_url": str(safe_scrape(scraper, scraper.canonical_url)),
            "category": str(safe_scrape(scraper, scraper.category)),
            "cook_time": str(safe_scrape(scraper, scraper.cook_time)),
            "cooking_method": str(safe_scrape(scraper, scraper.cooking_method)),
            "cuisine": str(safe_scrape(scraper, scraper.cuisine)),
            "description": str(safe_scrape(scraper, scraper.description)),
            "dietary_restrictions": str(safe_scrape(scraper, scraper.dietary_restrictions)),
            "equipment": safe_scrape(scraper, scraper.equipment, default=[]),
            "host": str(safe_scrape(scraper, scraper.host)),
            "image": str(safe_scrape(scraper, scraper.image)),
            "ingredients": safe_scrape(scraper, scraper.ingredients, default=[]),
            "instructions_list": safe_scrape(scraper, scraper.instructions_list, default=[]),
            "keywords": safe_scrape(scraper, scraper.keywords, default=[]),
            "language": safe_scrape(scraper, scraper.language),
            "nutrients": safe_scrape(scraper, scraper.nutrients, default={}),
            "prep_time": str(safe_scrape(scraper, scraper.prep_time)),
            "ratings": str(safe_scrape(scraper, scraper.ratings)),
            "ratings_count": str(safe_scrape(scraper, scraper.ratings_count)),
            "site_name": str(safe_scrape(scraper, scraper.site_name)),
            "title": str(safe_scrape(scraper, scraper.title)),
            "total_time": str(safe_scrape(scraper, scraper.total_time)),
            "yields": str(safe_scrape(scraper, scraper.yields)),
            "url": url,
            "error": None
        }
    except Exception as e:
        return {
            "error": str(e),
            "author": "",
            "canonical_url": "",
            "category": "",
            "cook_time": "",
            "cooking_method": "",
            "cuisine": "",
            "description": "",
            "dietary_restrictions": "",
            "equipment": [],
            "host": "",
            "image": "",
            "ingredients": [],
            "instructions_list": [],
            "keywords": [],
            "language": "",
            "nutrients": {},
            "prep_time": "",
            "ratings": "",
            "ratings_count": "",
            "site_name": "",
            "title": "",
            "total_time": "",
            "yields": "",
            "url": url
        }


def scrape_multiple_recipes(urls: List[str]) -> List[Dict[str, Any]]:
    """
    Scrape multiple recipes from a list of URLs.
    
    Args:
        urls: List of recipe URLs to scrape
        
    Returns:
        List of dictionaries with recipe data
    """
    results = []
    for url in urls:
        if url and url.strip():  # Only process non-empty URLs
            results.append(scrape_single_recipe(url))
    return results
