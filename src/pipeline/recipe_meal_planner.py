"""
Recipe Meal Planner Module
Plans meals for the week and generates grocery lists.
Tracks cooking schedule and pantry usage.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class MealPlanEntry:
    """Single meal plan entry."""
    plan_recipe_id: Optional[int]
    recipe_id: int
    recipe_title: str
    planned_date: str  # YYYY-MM-DD
    servings: int
    meal_type: str  # breakfast, lunch, dinner, snack
    notes: Optional[str] = None
    cooked: bool = False
    cooked_at: Optional[str] = None


@dataclass
class MealPlan:
    """Weekly meal plan."""
    plan_id: Optional[int]
    user_id: int
    week_start_date: str
    entries: List[MealPlanEntry]
    created_at: str
    generated_grocery_list_id: Optional[int] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "plan_id": self.plan_id,
            "user_id": self.user_id,
            "week_start_date": self.week_start_date,
            "entries": [
                {
                    "recipe_id": e.recipe_id,
                    "recipe_title": e.recipe_title,
                    "planned_date": e.planned_date,
                    "servings": e.servings,
                    "meal_type": e.meal_type,
                    "notes": e.notes,
                    "cooked": e.cooked,
                    "cooked_at": e.cooked_at
                }
                for e in self.entries
            ],
            "created_at": self.created_at,
            "generated_grocery_list_id": self.generated_grocery_list_id
        }


class RecipeMealPlanner:
    """
    Plans meals for the week.
    Generates grocery lists from meal plans.
    Tracks what's been cooked.
    """
    
    def __init__(self):
        """Initialize meal planner."""
        self._meal_plans: Dict[int, MealPlan] = {}
        self._next_plan_id = 1
        self._next_entry_id = 1
    
    def create_meal_plan(self, user_id: int,
                        week_start_date: Optional[str] = None) -> MealPlan:
        """
        Create new weekly meal plan.
        
        Args:
            user_id: User creating plan
            week_start_date: ISO format date (YYYY-MM-DD)
        
        Returns:
            New MealPlan
        """
        if not week_start_date:
            # Find next Monday
            today = datetime.now()
            days_until_monday = (7 - today.weekday()) % 7
            if days_until_monday == 0:
                days_until_monday = 7
            week_start_date = (today + timedelta(days=days_until_monday)).strftime("%Y-%m-%d")
        
        plan = MealPlan(
            plan_id=self._next_plan_id,
            user_id=user_id,
            week_start_date=week_start_date,
            entries=[],
            created_at=datetime.now().isoformat()
        )
        
        self._meal_plans[self._next_plan_id] = plan
        self._next_plan_id += 1
        
        return plan
    
    def add_recipe_to_plan(self, plan_id: int, recipe_id: int, recipe_title: str,
                          planned_date: str, servings: int = 1,
                          meal_type: str = "dinner", notes: Optional[str] = None) -> Optional[MealPlan]:
        """
        Add recipe to meal plan.
        
        Args:
            plan_id: ID of meal plan
            recipe_id: Recipe to add
            recipe_title: Recipe name
            planned_date: YYYY-MM-DD when to cook
            servings: Number of servings to prepare
            meal_type: breakfast, lunch, dinner, snack
            notes: Optional notes
        
        Returns:
            Updated MealPlan or None if not found
        """
        if plan_id not in self._meal_plans:
            return None
        
        plan = self._meal_plans[plan_id]
        
        entry = MealPlanEntry(
            plan_recipe_id=self._next_entry_id,
            recipe_id=recipe_id,
            recipe_title=recipe_title,
            planned_date=planned_date,
            servings=servings,
            meal_type=meal_type,
            notes=notes
        )
        
        plan.entries.append(entry)
        self._next_entry_id += 1
        
        return plan
    
    def remove_recipe_from_plan(self, plan_id: int, recipe_id: int) -> Optional[MealPlan]:
        """
        Remove recipe from meal plan.
        
        Args:
            plan_id: ID of meal plan
            recipe_id: Recipe to remove
        
        Returns:
            Updated MealPlan or None
        """
        if plan_id not in self._meal_plans:
            return None
        
        plan = self._meal_plans[plan_id]
        plan.entries = [e for e in plan.entries if e.recipe_id != recipe_id]
        
        return plan
    
    def mark_recipe_cooked(self, plan_id: int, recipe_id: int) -> Optional[MealPlan]:
        """
        Mark recipe as cooked (for tracking).
        
        Args:
            plan_id: ID of meal plan
            recipe_id: Recipe that was cooked
        
        Returns:
            Updated MealPlan or None
        """
        if plan_id not in self._meal_plans:
            return None
        
        plan = self._meal_plans[plan_id]
        for entry in plan.entries:
            if entry.recipe_id == recipe_id:
                entry.cooked = True
                entry.cooked_at = datetime.now().isoformat()
        
        return plan
    
    def get_meal_plan(self, plan_id: int) -> Optional[MealPlan]:
        """Get meal plan by ID."""
        return self._meal_plans.get(plan_id)
    
    def get_day_meals(self, plan_id: int, date: str) -> List[MealPlanEntry]:
        """Get all meals for specific day."""
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return []
        
        return [e for e in plan.entries if e.planned_date == date]
    
    def get_uncooked_meals(self, plan_id: int) -> List[MealPlanEntry]:
        """Get meals not yet cooked."""
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return []
        
        return [e for e in plan.entries if not e.cooked]
    
    def get_upcoming_meals(self, plan_id: int) -> List[MealPlanEntry]:
        """Get meals on or after today."""
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return []
        
        today = datetime.now().strftime("%Y-%m-%d")
        return [e for e in plan.entries if e.planned_date >= today]
    
    def get_recipes_for_week(self, plan_id: int) -> List[Dict]:
        """
        Get all recipes in meal plan for grocery list generation.
        
        Args:
            plan_id: ID of meal plan
        
        Returns:
            List of {"recipe_id": int, "recipe_title": str, "servings": int}
        """
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return []
        
        recipes = []
        for entry in plan.entries:
            # Group by recipe ID (sum servings if recipe appears multiple times)
            existing = next((r for r in recipes if r["recipe_id"] == entry.recipe_id), None)
            if existing:
                existing["servings"] += entry.servings
            else:
                recipes.append({
                    "recipe_id": entry.recipe_id,
                    "recipe_title": entry.recipe_title,
                    "servings": entry.servings
                })
        
        return recipes
    
    def generate_grocery_list_from_plan(self, plan_id: int) -> Optional[Dict]:
        """
        Generate grocery list structure from meal plan.
        
        Args:
            plan_id: ID of meal plan
        
        Returns:
            Dictionary with recipes for grocery_list_generator
        """
        recipes = self.get_recipes_for_week(plan_id)
        
        if not recipes:
            return None
        
        # This would typically call grocery_list_generator.generate_list()
        # For now, return structure
        return {
            "plan_id": plan_id,
            "recipes": recipes,
            "week_start_date": self._meal_plans[plan_id].week_start_date
        }
    
    def get_cooking_schedule(self, plan_id: int) -> Dict[str, List[MealPlanEntry]]:
        """
        Get cooking schedule by date.
        
        Args:
            plan_id: ID of meal plan
        
        Returns:
            {date: [MealPlanEntry]}
        """
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return {}
        
        schedule = {}
        for entry in plan.entries:
            if entry.planned_date not in schedule:
                schedule[entry.planned_date] = []
            schedule[entry.planned_date].append(entry)
        
        return dict(sorted(schedule.items()))
    
    def get_plan_statistics(self, plan_id: int) -> Dict:
        """Get statistics for meal plan."""
        plan = self.get_meal_plan(plan_id)
        if not plan:
            return {}
        
        total_meals = len(plan.entries)
        cooked = sum(1 for e in plan.entries if e.cooked)
        
        meal_type_count = {}
        for entry in plan.entries:
            meal_type = entry.meal_type
            meal_type_count[meal_type] = meal_type_count.get(meal_type, 0) + 1
        
        total_servings = sum(e.servings for e in plan.entries)
        
        return {
            "plan_id": plan_id,
            "total_meals": total_meals,
            "meals_cooked": cooked,
            "meals_remaining": total_meals - cooked,
            "progress_percent": round(cooked / total_meals * 100, 1) if total_meals > 0 else 0,
            "by_meal_type": meal_type_count,
            "total_servings": total_servings,
            "week_start_date": plan.week_start_date
        }
