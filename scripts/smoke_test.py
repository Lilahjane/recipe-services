#!/usr/bin/env python
"""
Smoke test for Recipe Services API endpoints.
Tests health check, scraper, and pipeline routes.
"""
import requests
import json
import sys
from pathlib import Path

# Add repo root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

BASE_URL = "http://127.0.0.1:5000"

def test_health():
    """Test health check endpoint"""
    print("\n=== Testing Health Check ===")
    try:
        resp = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        print("✓ Health check passed")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_index():
    """Test index endpoint"""
    print("\n=== Testing Index Endpoint ===")
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"Status: {resp.status_code}")
        data = resp.json()
        print(f"Service: {data.get('service')}")
        print(f"Available endpoints: {list(data.get('endpoints', {}).keys())}")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        print("✓ Index endpoint passed")
        return True
    except Exception as e:
        print(f"✗ Index endpoint failed: {e}")
        return False

def test_scrape_recipe_missing_url():
    """Test scrape-recipe with missing URL (should fail gracefully)"""
    print("\n=== Testing Scrape Recipe (Error Case - No URL) ===")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/scrape-recipe",
            json={},
            timeout=5
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("✓ Scrape recipe error handling passed")
        return True
    except Exception as e:
        print(f"✗ Scrape recipe error test failed: {e}")
        return False

def test_bulk_scrape_missing_urls():
    """Test bulk-scrape with missing URLs (should fail gracefully)"""
    print("\n=== Testing Bulk Scrape (Error Case - No URLs) ===")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/bulk-scrape",
            json={},
            timeout=5
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("✓ Bulk scrape error handling passed")
        return True
    except Exception as e:
        print(f"✗ Bulk scrape error test failed: {e}")
        return False

def test_format_and_scrape_missing_text():
    """Test format-and-scrape with missing text (should fail gracefully)"""
    print("\n=== Testing Format and Scrape (Error Case - No Text) ===")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/format-and-scrape",
            json={},
            timeout=5
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("✓ Format and scrape error handling passed")
        return True
    except Exception as e:
        print(f"✗ Format and scrape error test failed: {e}")
        return False

def test_process_recipes_missing_urls():
    """Test process-recipes with missing URLs (should fail gracefully)"""
    print("\n=== Testing Process Recipes (Error Case - No URLs) ===")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/process-recipes",
            json={},
            timeout=5
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("✓ Process recipes error handling passed")
        return True
    except Exception as e:
        print(f"✗ Process recipes error test failed: {e}")
        return False

def test_save_recipes_missing_pipeline_output():
    """Test save-recipes-to-db with missing pipeline output (should fail gracefully)"""
    print("\n=== Testing Save Recipes to DB (Error Case - No Pipeline Output) ===")
    try:
        resp = requests.post(
            f"{BASE_URL}/api/save-recipes-to-db",
            json={},
            timeout=5
        )
        print(f"Status: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("✓ Save recipes to DB error handling passed")
        return True
    except Exception as e:
        print(f"✗ Save recipes to DB error test failed: {e}")
        return False

def main():
    print("=" * 60)
    print("Recipe Services API Smoke Test")
    print("=" * 60)
    print(f"Testing against: {BASE_URL}")
    
    results = []
    
    # Test basic endpoints
    results.append(("Health Check", test_health()))
    results.append(("Index", test_index()))
    
    # Test error cases (endpoints should exist but reject invalid input)
    results.append(("Scrape Recipe (Error)", test_scrape_recipe_missing_url()))
    results.append(("Bulk Scrape (Error)", test_bulk_scrape_missing_urls()))
    results.append(("Format and Scrape (Error)", test_format_and_scrape_missing_text()))
    results.append(("Process Recipes (Error)", test_process_recipes_missing_urls()))
    results.append(("Save Recipes to DB (Error)", test_save_recipes_missing_pipeline_output()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Smoke Test Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
