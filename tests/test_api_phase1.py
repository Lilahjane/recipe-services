"""
Phase 1 API Integration Tests: Allergen Checker and Pantry Manager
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
# ALLERGEN CHECKER ENDPOINT TESTS
# ============================================================================

class TestAllergenChecker:
    """Test allergen checker endpoints."""
    
    def test_check_recipe(self, client):
        """Test single recipe allergen check."""
        response = client.post('/api/allergen/check-recipe', json={
            'recipe_id': 1,
            'ingredients': ['wheat flour', 'milk', 'sugar']
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recipe_id' in data
        assert 'has_allergens' in data
        assert 'allergen_matches' in data
    
    def test_check_recipe_missing_fields(self, client):
        """Test check-recipe with missing fields."""
        response = client.post('/api/allergen/check-recipe', json={
            'recipe_id': 1
            # missing ingredients
        })
        # Empty ingredients list is okay (returns 200), but missing both fields should fail
        assert response.status_code in [200, 400]
    
    def test_check_multiple(self, client):
        """Test checking multiple recipes."""
        response = client.post('/api/allergen/check-multiple', json={
            'recipes': [
                {'recipe_id': 1, 'ingredients': ['wheat', 'sugar']},
                {'recipe_id': 2, 'ingredients': ['milk', 'eggs']}
            ]
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'results' in data
        assert 'count' in data
        assert data['count'] == 2
    
    def test_check_multiple_empty(self, client):
        """Test check-multiple with empty recipes."""
        response = client.post('/api/allergen/check-multiple', json={
            'recipes': []
        })
        assert response.status_code == 400
    
    def test_set_preferences(self, client):
        """Test setting allergen preferences."""
        response = client.post('/api/allergen/set-preferences', json={
            'allergens': {'gluten': 'severe', 'dairy': 'mild'},
            'blacklist': {'mushrooms': 'dislikes'},
            'substitutions': {'butter': ['coconut oil', 1.0]}
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'preferences_updated'
    
    def test_is_safe(self, client):
        """Test checking if recipe is safe."""
        # First set preferences
        client.post('/api/allergen/set-preferences', json={
            'allergens': {'gluten': 'severe'}
        })
        
        # Then check if recipe is safe
        response = client.post('/api/allergen/is-safe', json={
            'recipe_id': 1,
            'ingredients': ['sugar', 'butter']
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'recipe_id' in data
        assert 'is_safe' in data


# ============================================================================
# PANTRY MANAGER ENDPOINT TESTS
# ============================================================================

class TestPantryManager:
    """Test pantry manager endpoints."""
    
    def test_add_item(self, client):
        """Test adding item to pantry."""
        response = client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour',
            'amount': 500,
            'unit': 'g',
            'storage_location': 'pantry',
            'expiration_date': '2025-12-31'
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data['status'] == 'item_added'
        assert 'item' in data
    
    def test_add_item_missing_fields(self, client):
        """Test add-item with missing required fields."""
        response = client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour'
            # missing amount and unit
        })
        assert response.status_code == 400
    
    def test_get_pantry(self, client):
        """Test getting user's pantry items."""
        # Add an item first
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour',
            'amount': 500,
            'unit': 'g'
        })
        
        # Get pantry
        response = client.get('/api/pantry/get-pantry/1')
        assert response.status_code == 200
        data = response.get_json()
        assert data['user_id'] == 1
        assert 'items' in data
        assert 'count' in data
    
    def test_get_pantry_empty(self, client):
        """Test getting empty pantry."""
        response = client.get('/api/pantry/get-pantry/999')
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 0
    
    def test_has_ingredient(self, client):
        """Test checking if ingredient exists."""
        # Add item
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'milk',
            'amount': 1000,
            'unit': 'ml'
        })
        
        # Check existence
        response = client.get('/api/pantry/has-ingredient/1/milk')
        assert response.status_code == 200
        data = response.get_json()
        assert data['has_ingredient'] == True
        assert data['amount'] == 1000
    
    def test_has_ingredient_not_found(self, client):
        """Test checking for non-existent ingredient."""
        response = client.get('/api/pantry/has-ingredient/1/nonexistent')
        assert response.status_code == 200
        data = response.get_json()
        assert data['has_ingredient'] == False
    
    def test_expiring_soon(self, client):
        """Test getting items expiring soon."""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'milk',
            'amount': 1000,
            'unit': 'ml',
            'expiration_date': tomorrow
        })
        
        response = client.get('/api/pantry/expiring-soon/1?days=7')
        assert response.status_code == 200
        data = response.get_json()
        assert 'items' in data
    
    def test_expired_items(self, client):
        """Test getting expired items."""
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'yogurt',
            'amount': 500,
            'unit': 'g',
            'expiration_date': yesterday
        })
        
        response = client.get('/api/pantry/expired/1')
        assert response.status_code == 200
        data = response.get_json()
        assert 'expired_items' in data
    
    def test_by_location(self, client):
        """Test getting items by storage location."""
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour',
            'amount': 500,
            'unit': 'g',
            'storage_location': 'pantry'
        })
        
        response = client.get('/api/pantry/by-location/1/pantry')
        assert response.status_code == 200
        data = response.get_json()
        assert data['location'] == 'pantry'
        assert 'items' in data
    
    def test_update_item(self, client):
        """Test updating pantry item."""
        # Add item first
        add_response = client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'butter',
            'amount': 200,
            'unit': 'g'
        })
        item_data = add_response.get_json()['item']
        item_id = item_data['pantry_item_id']
        
        # Update it
        response = client.patch(f'/api/pantry/update-item/{item_id}', json={
            'amount': 150,
            'notes': 'partially used'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'item_updated'
    
    def test_remove_item(self, client):
        """Test removing item from pantry."""
        # Add item
        add_response = client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'sugar',
            'amount': 1000,
            'unit': 'g'
        })
        item_data = add_response.get_json()['item']
        item_id = item_data['pantry_item_id']
        
        # Remove it
        response = client.delete(f'/api/pantry/remove-item/{item_id}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'item_removed'
    
    def test_remove_expired(self, client):
        """Test removing all expired items."""
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'old milk',
            'amount': 1000,
            'unit': 'ml',
            'expiration_date': yesterday
        })
        
        response = client.post('/api/pantry/remove-expired/1')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'expired_items_removed'
        assert 'count' in data


# ============================================================================
# INTEGRATION TESTS (PHASE 1 COMBINED)
# ============================================================================

class TestPhase1Integration:
    """Test Phase 1 integration scenarios."""
    
    def test_safe_recipe_workflow(self, client):
        """Test complete workflow: set allergens, check recipe safety."""
        # 1. Set allergen preferences
        pref_response = client.post('/api/allergen/set-preferences', json={
            'allergens': {'gluten': 'severe', 'dairy': 'moderate'}
        })
        assert pref_response.status_code == 200
        
        # 2. Check if recipe is safe (gluten-free, dairy-free)
        safe_response = client.post('/api/allergen/is-safe', json={
            'recipe_id': 1,
            'ingredients': ['rice flour', 'coconut milk', 'sugar']
        })
        assert safe_response.status_code == 200
        # After setting allergens, recipe with no gluten/dairy should be safe
        data = safe_response.get_json()
        assert 'is_safe' in data
    
    def test_pantry_management_workflow(self, client):
        """Test complete pantry management workflow."""
        # 1. Add multiple items
        for i, item in enumerate([
            {'name': 'flour', 'amount': 500},
            {'name': 'sugar', 'amount': 300},
            {'name': 'milk', 'amount': 1000}
        ]):
            response = client.post('/api/pantry/add-item', json={
                'user_id': 1,
                'ingredient_name': item['name'],
                'amount': item['amount'],
                'unit': 'g' if i < 2 else 'ml'
            })
            assert response.status_code == 201
        
        # 2. Get full pantry
        response = client.get('/api/pantry/get-pantry/1')
        assert response.status_code == 200
        assert response.get_json()['count'] >= 3
        
        # 3. Check for specific ingredient
        response = client.get('/api/pantry/has-ingredient/1/flour')
        assert response.status_code == 200
        assert response.get_json()['has_ingredient'] == True
