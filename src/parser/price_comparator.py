"""
Price Comparator Module
Compares prices across grocery stores and finds best deals.
Handles coupons, SNAP eligibility, and price tracking.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class PricePoint:
    """Represents a price for an ingredient at a store."""
    ingredient_name: str
    store_name: str
    unit_size: str  # "1 lb", "500g", "bunch"
    price: float
    currency: str = "USD"
    coupon_code: Optional[str] = None
    coupon_discount_percent: Optional[float] = None
    snap_eligible: Optional[bool] = None
    last_updated: str = None
    api_source: Optional[str] = None
    
    @property
    def effective_price(self) -> float:
        """Price after coupon discount."""
        if self.coupon_discount_percent:
            return self.price * (1 - self.coupon_discount_percent / 100)
        return self.price
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "ingredient_name": self.ingredient_name,
            "store_name": self.store_name,
            "unit_size": self.unit_size,
            "price": self.price,
            "effective_price": self.effective_price,
            "currency": self.currency,
            "coupon_code": self.coupon_code,
            "coupon_discount_percent": self.coupon_discount_percent,
            "snap_eligible": self.snap_eligible,
            "last_updated": self.last_updated,
            "api_source": self.api_source
        }


class PriceComparator:
    """
    Compares ingredient prices across stores.
    Finds best deals and applies coupons.
    Tracks SNAP eligibility.
    """
    
    KNOWN_STORES = ["Walmart", "Target", "Kroger", "Whole Foods", "Safeway", "Trader Joe's"]
    
    def __init__(self):
        """Initialize price comparator."""
        # In-memory storage for testing (would use database in production)
        self._price_database: Dict[str, List[PricePoint]] = {}
    
    def add_price(self, ingredient_name: str, store_name: str, unit_size: str,
                 price: float, coupon_code: Optional[str] = None,
                 coupon_discount_percent: Optional[float] = None,
                 snap_eligible: Optional[bool] = None) -> PricePoint:
        """
        Add or update price for ingredient at store.
        
        Args:
            ingredient_name: Normalized ingredient name
            store_name: Store name
            unit_size: Size/unit (e.g., "1 lb", "500g")
            price: Price in dollars
            coupon_code: Optional coupon code
            coupon_discount_percent: Optional discount percentage
            snap_eligible: Whether item is SNAP eligible
        
        Returns:
            Created/updated PricePoint
        """
        ingredient_name = ingredient_name.lower().strip()
        
        price_point = PricePoint(
            ingredient_name=ingredient_name,
            store_name=store_name,
            unit_size=unit_size,
            price=price,
            coupon_code=coupon_code,
            coupon_discount_percent=coupon_discount_percent,
            snap_eligible=snap_eligible,
            last_updated=datetime.now().isoformat(),
            api_source="manual"
        )
        
        key = f"{ingredient_name}_{store_name}_{unit_size}"
        if key not in self._price_database:
            self._price_database[key] = []
        
        # Update existing or add new
        self._price_database[key] = [price_point]
        
        return price_point
    
    def get_prices_for_ingredient(self, ingredient_name: str) -> List[PricePoint]:
        """Get all available prices for an ingredient."""
        ingredient_name = ingredient_name.lower().strip()
        
        results = []
        for key, prices in self._price_database.items():
            if key.startswith(ingredient_name):
                results.extend(prices)
        
        return sorted(results, key=lambda p: p.effective_price)
    
    def find_best_price(self, ingredient_name: str, snap_only: bool = False) -> Optional[PricePoint]:
        """
        Find cheapest price for ingredient.
        
        Args:
            ingredient_name: Ingredient to find
            snap_only: Only consider SNAP-eligible items
        
        Returns:
            Best price PricePoint or None
        """
        prices = self.get_prices_for_ingredient(ingredient_name)
        
        if snap_only:
            prices = [p for p in prices if p.snap_eligible]
        
        return prices[0] if prices else None
    
    def compare_stores(self, ingredient_name: str) -> Dict[str, float]:
        """
        Compare effective prices across stores.
        
        Args:
            ingredient_name: Ingredient to compare
        
        Returns:
            {store_name: effective_price}
        """
        prices = self.get_prices_for_ingredient(ingredient_name)
        
        by_store = {}
        for price_point in prices:
            if price_point.store_name not in by_store:
                by_store[price_point.store_name] = price_point.effective_price
            else:
                # Keep lowest price for each store
                by_store[price_point.store_name] = min(
                    by_store[price_point.store_name],
                    price_point.effective_price
                )
        
        return by_store
    
    def estimate_grocery_list_cost(self, items: List[Dict],
                                  preferred_store: Optional[str] = None,
                                  use_snap_only: bool = False) -> Dict:
        """
        Estimate total cost of grocery list.
        
        Args:
            items: Grocery list items with amounts
            preferred_store: Prefer prices from specific store
            use_snap_only: Only use SNAP-eligible items
        
        Returns:
            {
                "total_cost": float,
                "by_item": [{"ingredient": str, "store": str, "price": float}],
                "available_coupons": List[coupon_code],
                "snap_eligible_count": int
            }
        """
        total_cost = 0
        by_item = []
        available_coupons = set()
        snap_count = 0
        
        for item in items:
            ing_name = item.get("ingredient_name", "").lower()
            amount_needed = item.get("amount_to_purchase", 0)
            
            if amount_needed <= 0:
                continue
            
            prices = self.get_prices_for_ingredient(ing_name)
            
            # Filter by SNAP if requested
            if use_snap_only:
                prices = [p for p in prices if p.snap_eligible]
            
            # Filter by store if preferred
            if preferred_store:
                store_prices = [p for p in prices if p.store_name == preferred_store]
                if store_prices:
                    prices = store_prices
            
            if prices:
                best = prices[0]  # Already sorted by effective_price
                total_cost += best.effective_price
                
                by_item.append({
                    "ingredient": ing_name,
                    "store": best.store_name,
                    "price": best.effective_price,
                    "coupon": best.coupon_code
                })
                
                if best.coupon_code:
                    available_coupons.add(best.coupon_code)
                
                if best.snap_eligible:
                    snap_count += 1
        
        return {
            "total_cost": round(total_cost, 2),
            "by_item": by_item,
            "available_coupons": list(available_coupons),
            "snap_eligible_count": snap_count,
            "snap_eligible_items": round(snap_count / len([i for i in items if i.get("amount_to_purchase", 0) > 0]) * 100, 1) if items else 0
        }
    
    def get_cheapest_store_for_list(self, items: List[Dict]) -> Optional[Tuple[str, float]]:
        """
        Find cheapest store to shop for entire list.
        
        Args:
            items: Grocery list items
        
        Returns:
            (store_name, total_cost) or None
        """
        store_totals = {}
        
        for store in self.KNOWN_STORES:
            result = self.estimate_grocery_list_cost(items, preferred_store=store)
            if result["by_item"]:  # Store has prices for some items
                store_totals[store] = result["total_cost"]
        
        if store_totals:
            best_store = min(store_totals, key=store_totals.get)
            return (best_store, store_totals[best_store])
        
        return None
    
    def apply_coupon(self, ingredient_name: str, store_name: str,
                    coupon_code: str, discount_percent: float) -> bool:
        """
        Apply coupon to ingredient price.
        
        Args:
            ingredient_name: Ingredient
            store_name: Store
            coupon_code: Coupon code
            discount_percent: Discount percentage
        
        Returns:
            True if applied, False if not found
        """
        ingredient_name = ingredient_name.lower().strip()
        
        for key, prices in self._price_database.items():
            if ingredient_name in key and store_name in key:
                for price_point in prices:
                    price_point.coupon_code = coupon_code
                    price_point.coupon_discount_percent = discount_percent
                return True
        
        return False
    
    def get_snap_eligible_items(self) -> List[Dict]:
        """Get all SNAP-eligible items with prices."""
        snap_items = []
        
        for prices in self._price_database.values():
            for price_point in prices:
                if price_point.snap_eligible:
                    snap_items.append(price_point.to_dict())
        
        return snap_items
    
    def batch_add_prices(self, prices: List[Dict]) -> List[PricePoint]:
        """
        Add multiple prices at once.
        
        Args:
            prices: List of {"ingredient_name": str, "store_name": str, ...}
        
        Returns:
            List of created PricePoint objects
        """
        result = []
        for price_data in prices:
            pp = self.add_price(
                ingredient_name=price_data.get("ingredient_name"),
                store_name=price_data.get("store_name"),
                unit_size=price_data.get("unit_size"),
                price=price_data.get("price"),
                coupon_code=price_data.get("coupon_code"),
                coupon_discount_percent=price_data.get("coupon_discount_percent"),
                snap_eligible=price_data.get("snap_eligible")
            )
            result.append(pp)
        
        return result
