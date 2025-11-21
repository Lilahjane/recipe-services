"""
Phase 3 API Integration Tests: Price Comparator, Meal Planner, Ingredient Database
"""

import pytest
import json
from datetime import datetime, timedelta
from src.api.main import create_app


@pytest.fixture
def app():
    """Create Flask app for testing."""
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


# ============================================================================
# PRICE COMPARATOR ENDPOINT TESTS
# ============================================================================

class TestPriceComparator:
    """Test price comparator endpoints."""
    
    def test_add_price(self, client):
        """Test adding price data."""
        response = client.post('/api/price/add', json={
            'ingredient': 'milk',
            'store': 'Walmart',
            'price': 3.99,
            'unit': 'gallon',
            'quantity': 1
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['status'] == 'price_added'
    
    def test_add_price_missing_fields(self, client):
        """Test adding price with missing fields."""
        response = client.post('/api/price/add', json={
            'ingredient': 'milk',
            'store': 'Walmart'
            # missing price
        })
        assert response.status_code == 400
    
    def test_get_prices(self, client):
        """Test retrieving price data."""
        # Add prices
        client.post('/api/price/add', json={
            'ingredient': 'bread',
            'store': 'Walmart',
            'price': 2.99
        })
        client.post('/api/price/add', json={
            'ingredient': 'bread',
            'store': 'Kroger',
            'price': 3.49
        })
        
        # Get prices
        response = client.get('/api/price/get/bread')
        assert response.status_code == 200
        data = response.get_json()
        assert data['ingredient'] == 'bread'
        assert data['count'] >= 2
    
    def test_get_prices_not_found(self, client):
        """Test getting prices for non-existent ingredient."""
        response = client.get('/api/price/get/nonexistent_ingredient_xyz')
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 0
    
    def test_find_cheapest(self, client):
        """Test finding cheapest option."""
        # Add multiple prices
        client.post('/api/price/add', json={
            'ingredient': 'eggs',
            'store': 'Walmart',
            'price': 3.99,
            'quantity': 12
        })
        client.post('/api/price/add', json={
            'ingredient': 'eggs',
            'store': 'Kroger',
            'price': 4.99,
            'quantity': 12
        })
        
        # Find cheapest
        response = client.post('/api/price/cheapest', json={
            'ingredient': 'eggs',
            'quantity': 12
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'cheapest' in data
    
    def test_compare_stores(self, client):
        """Test comparing prices across stores."""
        # Add prices for multiple ingredients
        for store in ['Walmart', 'Kroger', 'Target']:
            for ingredient, price in [('milk', 3.99 + len(store) * 0.1),
                                      ('bread', 2.99 + len(store) * 0.05)]:
                client.post('/api/price/add', json={
                    'ingredient': ingredient,
                    'store': store,
                    'price': price
                })
        
        # Compare
        response = client.post('/api/price/compare-stores', json={
            'ingredients': ['milk', 'bread']
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'store_comparison' in data
    
    def test_apply_coupon_fixed(self, client):
        """Test applying fixed coupon."""
        response = client.post('/api/price/apply-coupon', json={
            'ingredient': 'milk',
            'original_price': 3.99,
            'coupon_discount': 0.50,
            'coupon_type': 'fixed'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['final_price'] == 3.49
        assert data['savings'] == 0.50
    
    def test_apply_coupon_percentage(self, client):
        """Test applying percentage coupon."""
        response = client.post('/api/price/apply-coupon', json={
            'ingredient': 'bread',
            'original_price': 2.00,
            'coupon_discount': 20,
            'coupon_type': 'percentage'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['final_price'] == 1.60
    
    def test_snap_eligible(self, client):
        """Test getting SNAP-eligible items."""
        response = client.get('/api/price/snap-eligible')
        assert response.status_code == 200
        data = response.get_json()
        assert 'snap_eligible_items' in data


# ============================================================================
# MEAL PLANNER ENDPOINT TESTS
# ============================================================================

class TestMealPlanner:
    """Test meal planner endpoints."""
    
    def test_create_meal_plan(self, client):
        """Test creating meal plan."""
        response = client.post('/api/meal-plan/create', json={
            'user_id': 1,
            'start_date': datetime.now().strftime('%Y-%m-%d')
        })
        assert response.status_code == 201
        data = response.get_json()
        assert 'plan_id' in data
        assert data['user_id'] == 1
        assert data['duration_days'] == 7
    
    def test_create_meal_plan_missing_user(self, client):
        """Test creating plan without user_id."""
        response = client.post('/api/meal-plan/create', json={
            'start_date': datetime.now().strftime('%Y-%m-%d')
        })
        assert response.status_code == 400
    
    def test_get_meal_plan(self, client):
        """Test retrieving meal plan."""
        # Create plan
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        # Retrieve it
        response = client.get(f'/api/meal-plan/plan/{plan_id}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['plan_id'] == plan_id
        assert data['user_id'] == 1
    
    def test_get_nonexistent_plan(self, client):
        """Test retrieving non-existent plan."""
        response = client.get('/api/meal-plan/plan/99999')
        assert response.status_code == 404
    
    def test_add_recipe_to_plan(self, client):
        """Test adding recipe to plan."""
        # Create plan
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        # Add recipe
        response = client.post(f'/api/meal-plan/plan/{plan_id}/add-recipe', json={
            'recipe_id': 123,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'meal_type': 'lunch',
            'servings': 4
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['status'] == 'recipe_added'
    
    def test_add_recipe_missing_date(self, client):
        """Test adding recipe without date."""
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        response = client.post(f'/api/meal-plan/plan/{plan_id}/add-recipe', json={
            'recipe_id': 123
            # missing date
        })
        assert response.status_code == 400
    
    def test_mark_recipe_cooked(self, client):
        """Test marking recipe as cooked."""
        # Create plan and add recipe
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        date = datetime.now().strftime('%Y-%m-%d')
        client.post(f'/api/meal-plan/plan/{plan_id}/add-recipe', json={
            'recipe_id': 123,
            'date': date,
            'meal_type': 'lunch'
        })
        
        # Mark cooked
        response = client.patch(f'/api/meal-plan/plan/{plan_id}/mark-cooked', json={
            'recipe_id': 123,
            'date': date
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'recipe_marked_cooked'
    
    def test_plan_summary(self, client):
        """Test getting plan summary."""
        # Create plan
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        # Get summary
        response = client.get(f'/api/meal-plan/plan/{plan_id}/summary')
        assert response.status_code == 200
        data = response.get_json()
        assert 'total_recipes' in data
        assert 'cooked_count' in data
        assert 'completion_percent' in data
    
    def test_user_plans(self, client):
        """Test retrieving all user plans."""
        # Create plans
        for i in range(2):
            client.post('/api/meal-plan/create', json={
                'user_id': 1
            })
        
        # Get all
        response = client.get('/api/meal-plan/user/1/plans')
        assert response.status_code == 200
        data = response.get_json()
        assert data['user_id'] == 1
        assert data['count'] >= 2


# ============================================================================
# INGREDIENT DATABASE ENDPOINT TESTS
# ============================================================================

class TestIngredientDatabase:
    """Test ingredient database endpoints."""
    
    def test_get_all_ingredients(self, client):
        """Test retrieving all ingredients."""
        response = client.get('/api/ingredients/all')
        assert response.status_code == 200
        data = response.get_json()
        assert 'ingredients' in data
        assert 'count' in data
        assert data['count'] >= 0
    
    def test_add_ingredient(self, client):
        """Test adding new ingredient."""
        response = client.post('/api/ingredients/add', json={
            'name': 'chicken breast',
            'category': 'protein',
            'unit': 'g',
            'cost_estimate': 8.99,
            'allergens': ['none'],
            'aliases': ['chicken', 'breast']
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['status'] == 'ingredient_added'
    
    def test_add_ingredient_missing_name(self, client):
        """Test adding ingredient without name."""
        response = client.post('/api/ingredients/add', json={
            'category': 'protein'
        })
        assert response.status_code == 400
    
    def test_search_ingredients(self, client):
        """Test searching ingredients."""
        response = client.get('/api/ingredients/search?query=milk&limit=10')
        assert response.status_code == 200
        data = response.get_json()
        assert 'results' in data
        assert 'count' in data
    
    def test_search_no_query(self, client):
        """Test search without query parameter."""
        response = client.get('/api/ingredients/search')
        assert response.status_code == 400
    
    def test_get_ingredient(self, client):
        """Test retrieving single ingredient."""
        response = client.get('/api/ingredients/get/milk')
        # May return 200 or 404 depending on database
        assert response.status_code in [200, 404]
    
    def test_get_by_category(self, client):
        """Test retrieving ingredients by category."""
        response = client.get('/api/ingredients/by-category/dairy')
        assert response.status_code == 200
        data = response.get_json()
        assert data['category'] == 'dairy'
        assert 'ingredients' in data
    
    def test_snap_eligible(self, client):
        """Test getting SNAP-eligible ingredients."""
        response = client.get('/api/ingredients/snap-eligible')
        assert response.status_code == 200
        data = response.get_json()
        assert 'snap_eligible' in data
        assert 'count' in data
    
    def test_get_allergens(self, client):
        """Test getting allergens for ingredient."""
        response = client.get('/api/ingredients/allergens/milk')
        assert response.status_code == 200
        data = response.get_json()
        assert 'ingredient' in data
        assert 'allergens' in data
    
    def test_update_allergens(self, client):
        """Test updating allergens."""
        response = client.patch('/api/ingredients/update-allergens', json={
            'ingredient_name': 'peanuts',
            'allergens': ['tree nuts', 'peanuts']
        })
        assert response.status_code in [200, 404]  # May not exist


# ============================================================================
# INTEGRATION TESTS (PHASE 3 COMBINED)
# ============================================================================

class TestPhase3Integration:
    """Test Phase 3 integration scenarios."""
    
    def test_price_and_shopping_workflow(self, client):
        """Test workflow: add prices, compare, find cheapest."""
        # 1. Add prices
        for store, price in [('Walmart', 3.99), ('Kroger', 4.49), ('Target', 3.79)]:
            client.post('/api/price/add', json={
                'ingredient': 'milk',
                'store': store,
                'price': price
            })
        
        # 2. Find cheapest
        response = client.post('/api/price/cheapest', json={
            'ingredient': 'milk'
        })
        assert response.status_code == 200
        assert response.get_json()['cheapest']['store'] == 'Target'
    
    def test_meal_planning_workflow(self, client):
        """Test workflow: create plan, add recipes, track progress."""
        # 1. Create plan
        create_response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        plan_id = create_response.get_json()['plan_id']
        
        # 2. Add recipes for different meal types
        date = datetime.now().strftime('%Y-%m-%d')
        for meal_type, recipe_id in [('breakfast', 1), ('lunch', 2), ('dinner', 3)]:
            client.post(f'/api/meal-plan/plan/{plan_id}/add-recipe', json={
                'recipe_id': recipe_id,
                'date': date,
                'meal_type': meal_type
            })
        
        # 3. Mark some as cooked
        client.patch(f'/api/meal-plan/plan/{plan_id}/mark-cooked', json={
            'recipe_id': 1,
            'date': date
        })
        client.patch(f'/api/meal-plan/plan/{plan_id}/mark-cooked', json={
            'recipe_id': 2,
            'date': date
        })
        
        # 4. Get summary
        response = client.get(f'/api/meal-plan/plan/{plan_id}/summary')
        assert response.status_code == 200
        data = response.get_json()
        assert data['total_recipes'] >= 2
        assert data['cooked_count'] >= 1
    
    def test_ingredient_database_workflow(self, client):
        """Test workflow: add ingredient, search, get allergens."""
        # 1. Add ingredient
        client.post('/api/ingredients/add', json={
            'name': 'peanut butter',
            'category': 'protein',
            'unit': 'g',
            'allergens': ['peanuts', 'tree nuts']
        })
        
        # 2. Search for it
        response = client.get('/api/ingredients/search?query=peanut')
        assert response.status_code == 200
        
        # 3. Get allergens
        response = client.get('/api/ingredients/allergens/peanut butter')
        assert response.status_code in [200, 404]
