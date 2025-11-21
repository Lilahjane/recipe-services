"""
Unit Converter Module
Converts between metric and imperial units.
Handles volume and weight conversions for common ingredients.
"""

from typing import Dict, Optional, Tuple
from decimal import Decimal, ROUND_HALF_UP


class UnitConverter:
    """
    Converts between metric and imperial units.
    Stores metric in DB, converts at API response level.
    """
    
    # Metric to Imperial conversions
    METRIC_TO_IMPERIAL = {
        "g": {"oz": 0.035274, "lb": 0.00220462},
        "ml": {"tsp": 0.202884, "tbsp": 0.067628, "fl oz": 0.033814, "cup": 0.004227},
        "l": {"fl oz": 33.814, "cup": 4.227, "gallon": 0.264172},
        "kg": {"lb": 2.20462, "oz": 35.274},
    }
    
    # Imperial to Metric conversions
    IMPERIAL_TO_METRIC = {
        "oz": {"g": 28.3495},
        "lb": {"g": 453.592, "kg": 0.453592},
        "tsp": {"ml": 4.92892},
        "tbsp": {"ml": 14.7868},
        "fl oz": {"ml": 29.5735},
        "cup": {"ml": 236.588, "g": 236.588},  # volume, but may differ by ingredient
        "gallon": {"l": 3.78541},
    }
    
    # Common ingredient densities (g/cup) for volume to weight conversion
    INGREDIENT_DENSITIES = {
        # Flour
        "flour": 125,
        "all-purpose flour": 125,
        "whole wheat flour": 130,
        "almond flour": 92,
        
        # Sugar
        "sugar": 200,
        "granulated sugar": 200,
        "brown sugar": 220,
        "powdered sugar": 120,
        
        # Fats
        "butter": 227,
        "oil": 216,
        "coconut oil": 220,
        "olive oil": 214,
        
        # Liquids (approximate)
        "milk": 240,
        "water": 240,
        "cream": 240,
        
        # Baking
        "baking powder": 140,
        "baking soda": 290,
        "salt": 287,
        "cocoa powder": 86,
        
        # Grains
        "rice": 185,
        "oats": 150,
        
        # Other
        "honey": 340,
        "peanut butter": 258,
        "jam": 320,
    }
    
    # Common unit abbreviations
    UNIT_ALIASES = {
        "tsp": "teaspoon",
        "tbsp": "tablespoon",
        "c": "cup",
        "oz": "ounce",
        "lb": "pound",
        "g": "gram",
        "kg": "kilogram",
        "ml": "milliliter",
        "l": "liter",
        "fl oz": "fluid ounce",
        "count": "count",  # for items like eggs, cloves
    }
    
    @classmethod
    def convert(cls, value: float, from_unit: str, to_unit: str, 
               ingredient_name: Optional[str] = None) -> Optional[Tuple[float, str]]:
        """
        Convert value from one unit to another.
        
        Args:
            value: Amount to convert
            from_unit: Source unit (e.g., 'g', 'cup')
            to_unit: Target unit (e.g., 'oz', 'ml')
            ingredient_name: For volume->weight conversion, helps determine density
        
        Returns:
            (converted_value, target_unit) or None if conversion not possible
        """
        if not value or value <= 0:
            return None
        
        from_unit = from_unit.lower().strip()
        to_unit = to_unit.lower().strip()
        
        # Same unit, no conversion needed
        if from_unit == to_unit:
            return value, to_unit
        
        # Check metric to imperial
        if from_unit in cls.METRIC_TO_IMPERIAL:
            conversions = cls.METRIC_TO_IMPERIAL[from_unit]
            if to_unit in conversions:
                converted = value * conversions[to_unit]
                return cls._round_sensibly(converted), to_unit
        
        # Check imperial to metric
        if from_unit in cls.IMPERIAL_TO_METRIC:
            conversions = cls.IMPERIAL_TO_METRIC[from_unit]
            if to_unit in conversions:
                converted = value * conversions[to_unit]
                return cls._round_sensibly(converted), to_unit
        
        return None
    
    @classmethod
    def convert_volume_to_weight(cls, volume: float, volume_unit: str, 
                                ingredient_name: str) -> Optional[Tuple[float, str]]:
        """
        Convert volume measurement to weight using ingredient density.
        
        Args:
            volume: Amount in volume units
            volume_unit: Unit (cup, ml, tbsp, etc.)
            ingredient_name: To look up density
        
        Returns:
            (weight_grams, 'g') or None if conversion not possible
        """
        ingredient_name = ingredient_name.lower().strip()
        
        # First convert to cups if needed
        if volume_unit.lower() != "cup":
            result = cls.convert(volume, volume_unit, "cup")
            if not result:
                return None
            cups, _ = result
        else:
            cups = volume
        
        # Get density (g/cup) for ingredient
        density = cls._get_ingredient_density(ingredient_name)
        if not density:
            return None
        
        grams = cups * density
        return cls._round_sensibly(grams), "g"
    
    @classmethod
    def convert_weight_to_volume(cls, weight: float, weight_unit: str,
                                ingredient_name: str) -> Optional[Tuple[float, str]]:
        """
        Convert weight to volume using ingredient density.
        
        Args:
            weight: Amount in weight units
            weight_unit: Unit (g, oz, etc.)
            ingredient_name: To look up density
        
        Returns:
            (volume_cups, 'cup') or None
        """
        ingredient_name = ingredient_name.lower().strip()
        
        # First convert to grams if needed
        if weight_unit.lower() != "g":
            result = cls.convert(weight, weight_unit, "g")
            if not result:
                return None
            grams, _ = result
        else:
            grams = weight
        
        # Get density
        density = cls._get_ingredient_density(ingredient_name)
        if not density:
            return None
        
        cups = grams / density
        return cls._round_sensibly(cups), "cup"
    
    @classmethod
    def normalize_unit(cls, unit: str) -> Optional[str]:
        """
        Normalize unit abbreviations to full names.
        
        Args:
            unit: Unit abbreviation or name
        
        Returns:
            Normalized unit or None
        """
        unit = unit.lower().strip()
        if unit in cls.UNIT_ALIASES.values():
            return unit
        return cls.UNIT_ALIASES.get(unit)
    
    @classmethod
    def _get_ingredient_density(cls, ingredient_name: str) -> Optional[float]:
        """
        Get density for ingredient (g/cup).
        Tries exact match first, then partial matches.
        """
        ingredient_name = ingredient_name.lower().strip()
        
        # Exact match
        if ingredient_name in cls.INGREDIENT_DENSITIES:
            return cls.INGREDIENT_DENSITIES[ingredient_name]
        
        # Partial match (e.g., "unsalted butter" matches "butter")
        for key, density in cls.INGREDIENT_DENSITIES.items():
            if key in ingredient_name or ingredient_name in key:
                return density
        
        return None
    
    @classmethod
    def _round_sensibly(cls, value: float, decimals: int = 2) -> float:
        """
        Round value sensibly based on magnitude.
        Small values (< 10) get more decimal places.
        """
        if value < 1:
            decimals = 3
        elif value < 10:
            decimals = 2
        else:
            decimals = 1
        
        return float(Decimal(str(value)).quantize(
            Decimal(10) ** -decimals,
            rounding=ROUND_HALF_UP
        ))
    
    @classmethod
    def batch_convert(cls, conversions: list) -> list:
        """
        Convert multiple values at once.
        
        Args:
            conversions: [{"value": 100, "from": "g", "to": "oz", "ingredient": "flour"}]
        
        Returns:
            List of {"value": float, "unit": str, "original": {...}}
        """
        results = []
        for conv in conversions:
            value = conv.get("value")
            from_unit = conv.get("from")
            to_unit = conv.get("to")
            ingredient = conv.get("ingredient")
            
            result = cls.convert(value, from_unit, to_unit, ingredient)
            if result:
                converted_value, unit = result
                results.append({
                    "value": converted_value,
                    "unit": unit,
                    "original": conv
                })
            else:
                results.append({
                    "value": None,
                    "unit": None,
                    "error": f"Cannot convert {from_unit} to {to_unit}",
                    "original": conv
                })
        
        return results
