"""
Phase 2 API Integration Tests: Unit Converter, Pantry Aggregator, Grocery List Generator
"""

import pytest
import json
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
# UNIT CONVERTER ENDPOINT TESTS
# ============================================================================

class TestUnitConverter:
    """Test unit converter endpoints."""
    
    def test_convert_metric_to_imperial(self, client):
        """Test metric to imperial conversion."""
        response = client.post('/api/converter/convert', json={
            'amount': 100,
            'from_unit': 'g',
            'to_unit': 'oz'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['original']['amount'] == 100
        assert data['original']['unit'] == 'g'
        assert data['converted']['unit'] == 'oz'
        assert 3 < data['converted']['amount'] < 4  # ~3.53 oz
    
    def test_convert_imperial_to_metric(self, client):
        """Test imperial to metric conversion."""
        response = client.post('/api/converter/convert', json={
            'amount': 2,
            'from_unit': 'cups',
            'to_unit': 'ml'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['converted']['unit'] == 'ml'
        assert 470 < data['converted']['amount'] < 480  # ~473.176 ml
    
    def test_convert_invalid_units(self, client):
        """Test conversion with invalid units."""
        response = client.post('/api/converter/convert', json={
            'amount': 100,
            'from_unit': 'invalid_unit',
            'to_unit': 'oz'
        })
        assert response.status_code == 400
    
    def test_convert_missing_fields(self, client):
        """Test conversion with missing fields."""
        response = client.post('/api/converter/convert', json={
            'amount': 100
            # missing units
        })
        assert response.status_code == 400
    
    def test_batch_convert(self, client):
        """Test batch unit conversion."""
        response = client.post('/api/converter/batch-convert', json={
            'conversions': [
                {'amount': 100, 'from_unit': 'g', 'to_unit': 'oz'},
                {'amount': 2, 'from_unit': 'cups', 'to_unit': 'ml'},
                {'amount': 1, 'from_unit': 'tbsp', 'to_unit': 'ml'}
            ]
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['count'] == 3
        assert all('converted' in r or 'error' in r for r in data['results'])
    
    def test_ingredient_convert_flour(self, client):
        """Test ingredient-based conversion for flour."""
        response = client.post('/api/converter/ingredient-convert', json={
            'ingredient': 'flour',
            'amount': 100,
            'from_unit': 'g',
            'to_unit': 'cups'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['ingredient'] == 'flour'
        assert 'converted' in data
    
    def test_available_units(self, client):
        """Test getting available units."""
        response = client.get('/api/converter/available-units')
        assert response.status_code == 200
        data = response.get_json()
        assert 'metric' in data
        assert 'imperial' in data
        assert 'base' in data


# ============================================================================
# PANTRY AGGREGATOR ENDPOINT TESTS
# ============================================================================

class TestPantryAggregator:
    """Test pantry aggregator endpoints."""
    
    def test_aggregate_ingredients(self, client):
        """Test aggregating ingredients from recipes."""
        response = client.post('/api/aggregator/aggregate', json={
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 4,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                },
                {
                    'recipe_id': 2,
                    'servings': 2,
                    'ingredients': [
                        {'name': 'flour', 'amount': 100, 'unit': 'g'},
                        {'name': 'sugar', 'amount': 200, 'unit': 'g'}
                    ]
                }
            ]
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['total_items'] >= 2  # At least flour, milk, sugar
    
    def test_aggregate_empty(self, client):
        """Test aggregating with empty recipes."""
        response = client.post('/api/aggregator/aggregate', json={
            'recipes': []
        })
        assert response.status_code == 400
    
    def test_aggregate_with_pantry(self, client):
        """Test aggregating and calculating what to buy."""
        # First add items to pantry
        client.post('/api/pantry/add-item', json={
            'user_id': 1,
            'ingredient_name': 'flour',
            'amount': 100,
            'unit': 'g'
        })
        
        # Then aggregate
        response = client.post('/api/aggregator/with-pantry', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 4,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                }
            ]
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'shopping_list' in data
    
    def test_aggregate_by_category(self, client):
        """Test aggregating by category."""
        response = client.post('/api/aggregator/by-category', json={
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 2,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                }
            ]
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'categories' in data


# ============================================================================
# GROCERY LIST GENERATOR ENDPOINT TESTS
# ============================================================================

class TestGroceryListGenerator:
    """Test grocery list generator endpoints."""
    
    def test_generate_grocery_list(self, client):
        """Test generating a grocery list."""
        response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 4,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'},
                        {'name': 'sugar', 'amount': 100, 'unit': 'g'}
                    ]
                }
            ]
        })
        assert response.status_code == 201
        data = response.get_json()
        assert 'list_id' in data
        assert data['user_id'] == 1
        assert 'items' in data
    
    def test_generate_list_with_allergens(self, client):
        """Test generating list with allergen filtering."""
        response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 2,
                    'ingredients': [
                        {'name': 'wheat flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                }
            ],
            'user_allergens': ['gluten', 'dairy']
        })
        assert response.status_code == 201
        data = response.get_json()
        assert 'list_id' in data
        # May have allergen warnings
        if data.get('allergen_warnings'):
            assert isinstance(data['allergen_warnings'], list)
    
    def test_generate_list_missing_fields(self, client):
        """Test generating list with missing required fields."""
        response = client.post('/api/grocery/generate', json={
            'user_id': 1
            # missing recipes
        })
        assert response.status_code == 400
    
    def test_get_grocery_list(self, client):
        """Test retrieving a grocery list."""
        # Create list
        create_response = client.post('/api/grocery/generate', json={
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
        list_id = create_response.get_json()['list_id']
        
        # Retrieve it
        response = client.get(f'/api/grocery/list/{list_id}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['list_id'] == list_id
        assert 'items' in data
    
    def test_get_nonexistent_list(self, client):
        """Test retrieving non-existent list."""
        response = client.get('/api/grocery/list/99999')
        assert response.status_code == 404
    
    def test_mark_item_purchased(self, client):
        """Test marking item as purchased."""
        # Create list
        create_response = client.post('/api/grocery/generate', json={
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
        list_id = create_response.get_json()['list_id']
        
        # Mark item purchased
        response = client.patch(f'/api/grocery/list/{list_id}/mark-purchased', json={
            'item_name': 'flour',
            'price': 4.99,
            'store': 'Walmart'
        })
        assert response.status_code == 200
    
    def test_delete_list(self, client):
        """Test deleting a grocery list."""
        # Create list
        create_response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 1,
                    'ingredients': [
                        {'name': 'sugar', 'amount': 100, 'unit': 'g'}
                    ]
                }
            ]
        })
        list_id = create_response.get_json()['list_id']
        
        # Delete it
        response = client.delete(f'/api/grocery/list/{list_id}/delete')
        assert response.status_code == 200
        assert response.get_json()['status'] == 'list_deleted'
    
    def test_user_lists(self, client):
        """Test retrieving all lists for user."""
        # Create multiple lists
        for i in range(2):
            client.post('/api/grocery/generate', json={
                'user_id': 1,
                'recipes': [
                    {
                        'recipe_id': i,
                        'servings': 1,
                        'ingredients': [
                            {'name': f'ingredient_{i}', 'amount': 100, 'unit': 'g'}
                        ]
                    }
                ]
            })
        
        # Get all lists
        response = client.get('/api/grocery/user/1/lists')
        assert response.status_code == 200
        data = response.get_json()
        assert data['user_id'] == 1
        assert data['count'] >= 2
    
    def test_list_summary(self, client):
        """Test getting list summary."""
        # Create list
        create_response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 2,
                    'ingredients': [
                        {'name': 'milk', 'amount': 500, 'unit': 'ml'}
                    ]
                }
            ]
        })
        list_id = create_response.get_json()['list_id']
        
        # Get summary
        response = client.get(f'/api/grocery/list/{list_id}/summary')
        assert response.status_code == 200
        data = response.get_json()
        assert 'total_items' in data
        assert 'purchased' in data
        assert 'completion_percent' in data


# ============================================================================
# INTEGRATION TESTS (PHASE 2 COMBINED)
# ============================================================================

class TestPhase2Integration:
    """Test Phase 2 integration scenarios."""
    
    def test_complete_grocery_workflow(self, client):
        """Test complete workflow: convert, aggregate, generate list."""
        # 1. Convert recipe servings
        conv_response = client.post('/api/converter/convert', json={
            'amount': 2,
            'from_unit': 'cups',
            'to_unit': 'ml'
        })
        assert conv_response.status_code == 200
        converted_amount = conv_response.get_json()['converted']['amount']
        
        # 2. Aggregate recipes
        agg_response = client.post('/api/aggregator/aggregate', json={
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 4,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                }
            ]
        })
        assert agg_response.status_code == 200
        
        # 3. Generate grocery list
        list_response = client.post('/api/grocery/generate', json={
            'user_id': 1,
            'recipes': [
                {
                    'recipe_id': 1,
                    'servings': 4,
                    'ingredients': [
                        {'name': 'flour', 'amount': 200, 'unit': 'g'},
                        {'name': 'milk', 'amount': 1, 'unit': 'cup'}
                    ]
                }
            ]
        })
        assert list_response.status_code == 201
        assert 'list_id' in list_response.get_json()
