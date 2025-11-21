"""
Ingredient normalization module - converts recipe_scrapers output to parsed format.
This is importable by any API or pipeline.
"""
from typing import List, Dict, Any
from ingredient_parser import parse_ingredient


def to_str(value: Any) -> str:
    """Convert ANY value to string safely."""
    if value is None:
        return ""
    return str(value)


def safe_float(value):
    """Safely convert to float or return original string."""
    if value is None or value == '':
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return value


def normalize_ingredient(ingredient_text: str) -> Dict[str, Any]:
    """
    Parse and normalize a single ingredient string.
    
    Args:
        ingredient_text: Raw ingredient string (e.g., "2 cups flour")
        
    Returns:
        Flattened dictionary with parsed ingredient data
    """
    parsed = parse_ingredient(
        ingredient_text,
        string_units=True,
        foundation_foods=True
    )

    result = {
        "raw_ingredient": to_str(ingredient_text),
        "sentence": to_str(parsed.sentence)
    }

    # Name
    if parsed.name:
        result["name_text"] = to_str(parsed.name[0].text)
        result["name_confidence"] = to_str(parsed.name[0].confidence)
        result["name_index"] = to_str(parsed.name[0].starting_index)
    else:
        result["name_text"] = ""
        result["name_confidence"] = ""
        result["name_index"] = ""

    # Size
    if parsed.size:
        result["size_text"] = to_str(parsed.size.text)
        result["size_confidence"] = to_str(parsed.size.confidence)
    else:
        result["size_text"] = ""
        result["size_confidence"] = ""

    # Amount 1
    if parsed.amount and len(parsed.amount) > 0:
        amt1 = parsed.amount[0]
        result["amount1_text"] = to_str(amt1.text)
        result["amount1_quantity"] = to_str(safe_float(getattr(amt1, 'quantity', None)))
        result["amount1_quantity_max"] = to_str(safe_float(getattr(amt1, 'quantity_max', None)))
        result["amount1_unit"] = to_str(getattr(amt1, 'unit', ''))
        result["amount1_confidence"] = to_str(getattr(amt1, 'confidence', ''))
        
        flags1 = getattr(amt1, 'flags', {})
        result["amount1_flag_approximate"] = to_str(flags1.get('APPROXIMATE', False))
        result["amount1_flag_singular"] = to_str(flags1.get('SINGULAR', False))
        result["amount1_flag_range"] = to_str(flags1.get('RANGE', False))
        result["amount1_flag_multiplier"] = to_str(flags1.get('MULTIPLIER', False))
        result["amount1_flag_prepared_ingredient"] = to_str(flags1.get('PREPARED_INGREDIENT', False))
    else:
        result.update({
            "amount1_text": "", "amount1_quantity": "", "amount1_quantity_max": "",
            "amount1_unit": "", "amount1_confidence": "",
            "amount1_flag_approximate": "", "amount1_flag_singular": "", "amount1_flag_range": "",
            "amount1_flag_multiplier": "", "amount1_flag_prepared_ingredient": ""
        })

    # Amount 2 (if exists)
    if parsed.amount and len(parsed.amount) > 1:
        amt2 = parsed.amount[1]
        result["amount2_text"] = to_str(amt2.text)
        result["amount2_quantity"] = to_str(safe_float(getattr(amt2, 'quantity', None)))
        result["amount2_quantity_max"] = to_str(safe_float(getattr(amt2, 'quantity_max', None)))
        result["amount2_unit"] = to_str(getattr(amt2, 'unit', ''))
        result["amount2_confidence"] = to_str(getattr(amt2, 'confidence', ''))
        
        flags2 = getattr(amt2, 'flags', {})
        result["amount2_flag_approximate"] = to_str(flags2.get('APPROXIMATE', False))
        result["amount2_flag_singular"] = to_str(flags2.get('SINGULAR', False))
        result["amount2_flag_range"] = to_str(flags2.get('RANGE', False))
        result["amount2_flag_multiplier"] = to_str(flags2.get('MULTIPLIER', False))
        result["amount2_flag_prepared_ingredient"] = to_str(flags2.get('PREPARED_INGREDIENT', False))
    else:
        result.update({
            "amount2_text": "", "amount2_quantity": "", "amount2_quantity_max": "",
            "amount2_unit": "", "amount2_confidence": "",
            "amount2_flag_approximate": "", "amount2_flag_singular": "", "amount2_flag_range": "",
            "amount2_flag_multiplier": "", "amount2_flag_prepared_ingredient": ""
        })

    # Preparation
    if parsed.preparation:
        result["preparation_text"] = to_str(parsed.preparation.text)
        result["preparation_confidence"] = to_str(parsed.preparation.confidence)
    else:
        result["preparation_text"] = ""
        result["preparation_confidence"] = ""

    # Comment
    if parsed.comment:
        result["comment_text"] = to_str(parsed.comment.text)
        result["comment_confidence"] = to_str(parsed.comment.confidence)
    else:
        result["comment_text"] = ""
        result["comment_confidence"] = ""

    # Purpose
    if parsed.purpose:
        result["purpose_text"] = to_str(parsed.purpose.text)
        result["purpose_confidence"] = to_str(parsed.purpose.confidence)
    else:
        result["purpose_text"] = ""
        result["purpose_confidence"] = ""

    # Foundation foods
    if parsed.foundation_foods:
        result["foundation_foods"] = ", ".join([to_str(f.text) for f in parsed.foundation_foods])
    else:
        result["foundation_foods"] = ""

    return result


def normalize_ingredients(ingredient_list: List[str]) -> List[Dict[str, Any]]:
    """
    Normalize multiple ingredients.
    
    Args:
        ingredient_list: List of raw ingredient strings
        
    Returns:
        List of normalized ingredient dictionaries
    """
    return [normalize_ingredient(ing) for ing in ingredient_list]


__all__ = ["normalize_ingredient", "normalize_ingredients"]
