"""
Nutrient/Macro normalization module - handles dynamic nutrition data.

Since websites provide different nutrient attributes (calories, protein, fat, carbs, etc.),
this module flexibly parses and normalizes them into a structured format.

For databases with dynamic schemas (like MongoDB/DynamoDB), store as-is.
For relational databases, options:
1. JSON column: store raw parsed nutrients in JSON
2. Key-value table: separate table with nutrient_id, recipe_id, nutrient_name, amount, unit
3. Normalized table: predefined columns for common nutrients + JSON for extras
"""
from typing import Dict, Any, List, Union, Tuple
import re


def parse_nutrient_value(value: str) -> Tuple[Union[int, float, None], str]:
    """
    Parse a nutrient string to extract amount and unit.
    
    Examples:
        "1000 calories" -> (1000, "calories")
        "50g" -> (50, "g")
        "2.5 mg sodium" -> (2.5, "mg sodium")
        "trace" -> (None, "trace")
        
    Args:
        value: Raw nutrient value string
        
    Returns:
        Tuple of (amount, unit) where amount is int/float/None
    """
    if not value or not isinstance(value, str):
        return None, ""
    
    value = value.strip()
    
    # Handle special cases
    if value.lower() in ["trace", "negligible", "n/a", "unknown", ""]:
        return None, value.lower()
    
    # Pattern: number followed by unit
    # Matches: "1000 calories", "50g", "2.5 mg", "0.5%"
    match = re.match(r'^\s*([\d.]+)\s*(.*)$', value)
    
    if match:
        amount_str, unit = match.groups()
        try:
            # Try to convert to int first, then float
            if '.' in amount_str:
                amount = float(amount_str)
            else:
                amount = int(amount_str)
            return amount, unit.strip()
        except ValueError:
            return None, value
    
    return None, value


def normalize_nutrient(nutrient_name: str, nutrient_value: Any) -> Dict[str, Any]:
    """
    Normalize a single nutrient into structured format.
    
    Args:
        nutrient_name: Name of nutrient (e.g., "calories", "protein", "sodium")
        nutrient_value: Value which can be string, int, float, dict, or None
        
    Returns:
        Dictionary with normalized nutrient data
    """
    result = {
        "name": str(nutrient_name),
        "amount": None,
        "unit": "",
        "raw_value": nutrient_value
    }
    
    # Handle different value types
    if nutrient_value is None:
        result["unit"] = "null"
        return result
    
    if isinstance(nutrient_value, (int, float)):
        # Plain number - infer common units
        result["amount"] = nutrient_value
        result["unit"] = _infer_unit(nutrient_name)
        return result
    
    if isinstance(nutrient_value, str):
        amount, unit = parse_nutrient_value(nutrient_value)
        result["amount"] = amount
        result["unit"] = unit if unit else _infer_unit(nutrient_name)
        return result
    
    if isinstance(nutrient_value, dict):
        # Already structured (some sites provide this)
        result["amount"] = nutrient_value.get("amount") or nutrient_value.get("value")
        result["unit"] = str(nutrient_value.get("unit") or "")
        return result
    
    # Fallback for unknown types
    result["unit"] = "unknown"
    return result


def _infer_unit(nutrient_name: str) -> str:
    """
    Infer common units based on nutrient name.
    
    Args:
        nutrient_name: Name of nutrient
        
    Returns:
        Inferred unit string
    """
    name_lower = nutrient_name.lower()
    
    # Calories/Energy
    if any(x in name_lower for x in ["calorie", "kcal", "energy", "ener"]):
        return "kcal"
    
    # Weight-based (grams)
    if any(x in name_lower for x in ["protein", "fat", "carbohydrate", "sugar", "fiber", "sodium", "potassium"]):
        return "g"
    
    # Milligrams
    if any(x in name_lower for x in ["iron", "calcium", "zinc", "magnesium", "phosphorus", "chloride"]):
        return "mg"
    
    # Percentage daily value
    if "%" in name_lower or "daily" in name_lower:
        return "%"
    
    # Micrograms
    if any(x in name_lower for x in ["vitamin a", "vitamin d", "vitamin k", "folate"]):
        return "mcg"
    
    return ""


def normalize_nutrients(nutrients: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Normalize a complete nutrients dictionary from recipe scraper.
    
    Args:
        nutrients: Dictionary of nutrients from recipe_scrapers
                  e.g., {"calories": "1000", "protein": "50g", "fat": {"amount": 25, "unit": "g"}}
        
    Returns:
        List of normalized nutrient objects
    """
    if not nutrients or not isinstance(nutrients, dict):
        return []
    
    normalized = []
    for nutrient_name, nutrient_value in nutrients.items():
        normalized_nutrient = normalize_nutrient(nutrient_name, nutrient_value)
        normalized.append(normalized_nutrient)
    
    return normalized


def nutrients_to_database_format(nutrients: Dict[str, Any], format_type: str = "dynamic") -> Any:
    """
    Convert normalized nutrients to format suitable for specific database types.
    
    Args:
        nutrients: Raw nutrients dict from recipe scraper
        format_type: "dynamic" (JSON), "relational" (flat records), or "normalized" (hybrid)
        
    Returns:
        Data in requested format
    """
    normalized = normalize_nutrients(nutrients)
    
    if format_type == "dynamic":
        # For MongoDB, DynamoDB, Firestore - store as-is
        return {
            "nutrients": normalized,
            "count": len(normalized),
            "raw": nutrients
        }
    
    elif format_type == "relational":
        # For PostgreSQL/MySQL - return list of records for separate table
        # Each record has: recipe_id, nutrient_name, amount, unit, raw_value
        return normalized
    
    elif format_type == "normalized":
        # For relational with common columns + JSON
        common_nutrients = {
            "calories": None,
            "protein": None,
            "fat": None,
            "carbohydrates": None,
            "fiber": None,
            "sugar": None,
            "sodium": None
        }
        
        extra_nutrients = []
        
        for nutrient in normalized:
            name_lower = nutrient["name"].lower()
            
            # Check if it's a common nutrient
            found = False
            for common_key in common_nutrients.keys():
                if common_key.replace("_", " ") in name_lower or common_key in name_lower:
                    common_nutrients[common_key] = nutrient
                    found = True
                    break
            
            if not found:
                extra_nutrients.append(nutrient)
        
        return {
            "common_nutrients": common_nutrients,
            "extra_nutrients": extra_nutrients,
            "extra_nutrients_json": extra_nutrients  # Store as JSON column
        }
    
    return normalized


__all__ = [
    "parse_nutrient_value",
    "normalize_nutrient",
    "normalize_nutrients",
    "nutrients_to_database_format"
]
