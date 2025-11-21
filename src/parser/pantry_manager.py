"""
Pantry Manager Module
Manages user's pantry inventory - add, update, remove items.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class PantryItem:
    """Represents a pantry item."""
    pantry_item_id: Optional[int]
    user_id: int
    ingredient_name: str  # normalized lowercase
    amount: float
    unit: str  # g, ml, cup, oz, count, etc.
    expiration_date: Optional[str]
    purchased_date: str
    storage_location: str  # fridge, freezer, pantry
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def is_expired(self) -> bool:
        """Check if item is expired."""
        if not self.expiration_date:
            return False
        exp_date = datetime.strptime(self.expiration_date, "%Y-%m-%d")
        return datetime.now() > exp_date
    
    def days_until_expiration(self) -> Optional[int]:
        """Get days until expiration."""
        if not self.expiration_date or self.is_expired():
            return None
        exp_date = datetime.strptime(self.expiration_date, "%Y-%m-%d")
        delta = (exp_date - datetime.now()).days
        return max(0, delta)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "pantry_item_id": self.pantry_item_id,
            "user_id": self.user_id,
            "ingredient_name": self.ingredient_name,
            "amount": self.amount,
            "unit": self.unit,
            "expiration_date": self.expiration_date,
            "purchased_date": self.purchased_date,
            "storage_location": self.storage_location,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "is_expired": self.is_expired(),
            "days_until_expiration": self.days_until_expiration()
        }


class PantryManager:
    """
    Manages user pantry inventory.
    Handles add, update, remove, and query operations.
    """
    
    def __init__(self):
        """Initialize with empty pantry storage."""
        # In memory storage for testing (would use database in production)
        self._pantry: Dict[int, PantryItem] = {}
        self._next_id = 1
        self._user_pantries: Dict[int, List[int]] = {}  # user_id -> list of item_ids
    
    def add_item(self, user_id: int, ingredient_name: str, amount: float, unit: str,
                storage_location: str = "pantry", expiration_date: Optional[str] = None,
                notes: Optional[str] = None) -> PantryItem:
        """
        Add or merge item to pantry.
        
        Args:
            user_id: User adding item
            ingredient_name: Normalized ingredient name (lowercase)
            amount: Quantity
            unit: Unit of measurement
            storage_location: Where item is stored (fridge, freezer, pantry)
            expiration_date: ISO format date string (YYYY-MM-DD)
            notes: Optional notes about item
        
        Returns:
            Created or updated PantryItem
        """
        ingredient_name = ingredient_name.lower().strip()
        
        # Check if ingredient already exists in same location
        existing = self._find_item(user_id, ingredient_name, storage_location)
        
        if existing:
            # Merge quantities
            existing.amount += amount
            existing.updated_at = datetime.now().isoformat()
            return existing
        
        # Create new item
        item = PantryItem(
            pantry_item_id=self._next_id,
            user_id=user_id,
            ingredient_name=ingredient_name,
            amount=amount,
            unit=unit,
            storage_location=storage_location.lower(),
            expiration_date=expiration_date,
            purchased_date=datetime.now().strftime("%Y-%m-%d"),
            notes=notes,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        self._pantry[self._next_id] = item
        
        if user_id not in self._user_pantries:
            self._user_pantries[user_id] = []
        self._user_pantries[user_id].append(self._next_id)
        
        self._next_id += 1
        return item
    
    def update_item(self, pantry_item_id: int, amount: Optional[float] = None,
                   expiration_date: Optional[str] = None, notes: Optional[str] = None) -> Optional[PantryItem]:
        """
        Update pantry item.
        
        Args:
            pantry_item_id: ID of item to update
            amount: New amount (replaces existing)
            expiration_date: New expiration date
            notes: New notes
        
        Returns:
            Updated PantryItem or None if not found
        """
        if pantry_item_id not in self._pantry:
            return None
        
        item = self._pantry[pantry_item_id]
        
        if amount is not None:
            item.amount = amount
        if expiration_date is not None:
            item.expiration_date = expiration_date
        if notes is not None:
            item.notes = notes
        
        item.updated_at = datetime.now().isoformat()
        return item
    
    def remove_item(self, pantry_item_id: int) -> bool:
        """
        Remove item from pantry.
        
        Args:
            pantry_item_id: ID of item to remove
        
        Returns:
            True if removed, False if not found
        """
        if pantry_item_id not in self._pantry:
            return False
        
        item = self._pantry.pop(pantry_item_id)
        if item.user_id in self._user_pantries:
            self._user_pantries[item.user_id].remove(pantry_item_id)
        
        return True
    
    def get_user_pantry(self, user_id: int) -> List[PantryItem]:
        """
        Get all pantry items for user.
        
        Args:
            user_id: User ID
        
        Returns:
            List of PantryItem objects
        """
        if user_id not in self._user_pantries:
            return []
        
        item_ids = self._user_pantries[user_id]
        return [self._pantry[item_id] for item_id in item_ids if item_id in self._pantry]
    
    def get_item(self, pantry_item_id: int) -> Optional[PantryItem]:
        """Get specific pantry item."""
        return self._pantry.get(pantry_item_id)
    
    def _find_item(self, user_id: int, ingredient_name: str, storage_location: str) -> Optional[PantryItem]:
        """Find existing item by ingredient name and location."""
        user_items = self.get_user_pantry(user_id)
        for item in user_items:
            if (item.ingredient_name.lower() == ingredient_name.lower() and
                item.storage_location.lower() == storage_location.lower()):
                return item
        return None
    
    def has_ingredient(self, user_id: int, ingredient_name: str) -> bool:
        """Check if user has ingredient in pantry."""
        user_items = self.get_user_pantry(user_id)
        return any(item.ingredient_name.lower() == ingredient_name.lower() for item in user_items)
    
    def get_ingredient_amount(self, user_id: int, ingredient_name: str) -> Tuple[Optional[float], Optional[str]]:
        """
        Get total amount of ingredient user has.
        
        Returns:
            (total_amount, unit) or (None, None) if not found
        """
        user_items = self.get_user_pantry(user_id)
        matching = [item for item in user_items 
                   if item.ingredient_name.lower() == ingredient_name.lower()]
        
        if not matching:
            return None, None
        
        # Sum amounts (assuming same unit - in real DB would convert units)
        total = sum(item.amount for item in matching)
        unit = matching[0].unit
        
        return total, unit
    
    def get_expiring_soon(self, user_id: int, days: int = 7) -> List[PantryItem]:
        """
        Get items expiring within N days.
        
        Args:
            user_id: User ID
            days: Number of days to check
        
        Returns:
            List of expiring items
        """
        user_items = self.get_user_pantry(user_id)
        expiring = []
        
        for item in user_items:
            days_left = item.days_until_expiration()
            if days_left is not None and 0 <= days_left <= days:
                expiring.append(item)
        
        return sorted(expiring, key=lambda x: x.days_until_expiration() or 999)
    
    def get_expired_items(self, user_id: int) -> List[PantryItem]:
        """Get expired items for user."""
        user_items = self.get_user_pantry(user_id)
        return [item for item in user_items if item.is_expired()]
    
    def get_by_storage_location(self, user_id: int, location: str) -> List[PantryItem]:
        """Get items in specific storage location."""
        user_items = self.get_user_pantry(user_id)
        return [item for item in user_items if item.storage_location.lower() == location.lower()]
    
    def remove_expired_items(self, user_id: int) -> int:
        """
        Remove all expired items for user.
        
        Returns:
            Number of items removed
        """
        expired = self.get_expired_items(user_id)
        count = 0
        for item in expired:
            if self.remove_item(item.pantry_item_id):
                count += 1
        return count
