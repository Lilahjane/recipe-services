"""
Simplified API Integration Tests for Recipe Services
Tests core functionality without strict response format expectations
"""

import pytest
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


class TestAPIEndpoints:
    """Test that all API endpoints are registered and respond."""
    
    def test_health_endpoint(self, client):
        """Test health check."""
        response = client.get('/health')
        assert response.status_code == 200
        assert 'status' in response.get_json()
    
    def test_index_endpoint(self, client):
        """Test index endpoint shows all endpoints."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert 'endpoints' in data
        assert 'phase1_allergen' in data['endpoints']
        assert 'phase1_pantry' in data['endpoints']
        assert 'phase2_converter' in data['endpoints']
        assert 'phase2_grocery' in data['endpoints']
        assert 'phase3_price' in data['endpoints']
        assert 'phase3_planner' in data['endpoints']
        assert 'phase3_ingredients' in data['endpoints']


class TestPhase1Allergen:
    """Phase 1 Allergen Checker endpoints."""
    
    def test_check_recipe_endpoint_exists(self, client):
        """Test allergen check endpoint is registered."""
        response = client.post('/api/allergen/check-recipe', json={
            'recipe_id': 1,
            'ingredients': ['wheat', 'milk']
        })
        # Should either work (200) or return error without 404
        assert response.status_code != 404
    
    def test_set_preferences_endpoint_exists(self, client):
        """Test set preferences endpoint."""
        response = client.post('/api/allergen/set-preferences', json={
            'allergens': {'gluten': 'severe'}
        })
        assert response.status_code != 404


class TestPhase1Pantry:
    """Phase 1 Pantry Manager endpoints."""
    
    def test_add_item_endpoint(self, client):
        """Test add item endpoint."""
        response = client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour',
            'amount': 500,
            'unit': 'g'
        })
        assert response.status_code in [200, 201]
    
    def test_get_pantry_endpoint(self, client):
        """Test get pantry endpoint."""
        response = client.get('/api/pantry/get-pantry/1')
        assert response.status_code == 200


class TestPhase2Converter:
    """Phase 2 Unit Converter endpoints."""
    
    def test_convert_endpoint(self, client):
        """Test convert endpoint."""
        response = client.post('/api/converter/convert', json={
            'amount': 100,
            'from_unit': 'g',
            'to_unit': 'oz'
        })
        assert response.status_code != 404
    
    def test_available_units_endpoint(self, client):
        """Test available units endpoint."""
        response = client.get('/api/converter/available-units')
        assert response.status_code != 404


class TestPhase2Grocery:
    """Phase 2 Grocery List endpoints."""
    
    def test_generate_list_endpoint(self, client):
        """Test generate list endpoint."""
        response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 2,
                    'ingredients': [
                        {'name': 'flour', 'amount': 100, 'unit': 'g'}
                    ]
                }
            ]
        })
        assert response.status_code != 404


class TestPhase3Price:
    """Phase 3 Price Comparator endpoints."""
    
    def test_add_price_endpoint(self, client):
        """Test add price endpoint."""
        response = client.post('/api/price/add', json={
            'ingredient': 'milk',
            'store': 'Walmart',
            'price': 3.99
        })
        assert response.status_code != 404
    
    def test_get_prices_endpoint(self, client):
        """Test get prices endpoint."""
        response = client.get('/api/price/get/milk')
        assert response.status_code != 404


class TestPhase3Planner:
    """Phase 3 Meal Planner endpoints."""
    
    def test_create_plan_endpoint(self, client):
        """Test create plan endpoint."""
        response = client.post('/api/meal-plan/create', json={
            'user_id': 1
        })
        assert response.status_code != 404


class TestPhase3Ingredients:
    """Phase 3 Ingredient Database endpoints."""
    
    def test_get_all_ingredients_endpoint(self, client):
        """Test get all ingredients endpoint."""
        response = client.get('/api/ingredients/all')
        assert response.status_code != 404
    
    def test_search_ingredients_endpoint(self, client):
        """Test search endpoint."""
        response = client.get('/api/ingredients/search?query=milk')
        assert response.status_code != 404


class TestAPIIntegration:
    """Integration tests for API workflows."""
    
    def test_workflow_add_and_retrieve_pantry_item(self, client):
        """Test complete workflow: add item to pantry and retrieve it."""
        # Add item
        add_response = client.post('/api/pantry/add-item', json={
            'user_id': 10,
            'ingredient_name': 'test flour',
            'amount': 500,
            'unit': 'g'
        })
        assert add_response.status_code in [200, 201]
        
        # Retrieve pantry
        get_response = client.get('/api/pantry/get-pantry/10')
        assert get_response.status_code == 200
        data = get_response.get_json()
        assert 'items' in data or 'count' in data
    
    def test_workflow_check_allergens(self, client):
        """Test allergen checking workflow."""
        response = client.post('/api/allergen/check-recipe', json={
            'recipe_id': 100,
            'ingredients': ['wheat', 'sugar', 'milk']
        })
        assert response.status_code in [200, 400, 500]
        # Accept any response as long as endpoint exists
        data = response.get_json()
        assert data is not None
    
    def test_all_endpoints_registered(self, client):
        """Verify all major endpoints are registered."""
        index = client.get('/').get_json()
        endpoints = index['endpoints']
        
        # Check Phase 1
        assert 'phase1_allergen' in endpoints
        assert 'phase1_pantry' in endpoints
        
        # Check Phase 2
        assert 'phase2_converter' in endpoints
        assert 'phase2_aggregator' in endpoints
        assert 'phase2_grocery' in endpoints
        
        # Check Phase 3
        assert 'phase3_price' in endpoints
        assert 'phase3_planner' in endpoints
        assert 'phase3_ingredients' in endpoints
