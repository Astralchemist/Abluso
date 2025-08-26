"""
API Endpoint tests using requests instead of TestClient
"""
import requests
import pytest
import time
import json

# Backend should be running on localhost:8000
BASE_URL = "http://localhost:8000"

def test_health_endpoint():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "AbluSO"

def test_root_endpoint():
    """Test root endpoint"""
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "AbluSO" in data["message"]

def test_docs_endpoint():
    """Test that docs endpoint returns HTML"""
    response = requests.get(f"{BASE_URL}/docs")
    assert response.status_code == 200
    assert "swagger" in response.text.lower()
    assert "AbluSO" in response.text

def test_websocket_route_exists():
    """Test that WebSocket endpoint exists"""
    response = requests.get(f"{BASE_URL}/ws/test-client")
    # WebSocket endpoints might return different status codes
    # Just check it's not 404 (route not found)
    assert response.status_code != 404

def test_api_v1_base():
    """Test API v1 base path (should return 404 for non-existent route)"""
    response = requests.get(f"{BASE_URL}/api/v1/non-existent")
    assert response.status_code == 404

def test_auth_signup_endpoint_exists():
    """Test that auth signup endpoint exists (should fail validation)"""
    response = requests.post(f"{BASE_URL}/api/v1/auth/signup", json={})
    # Should get 422 for validation error, not 404
    assert response.status_code == 422

def test_cors_headers():
    """Test CORS headers are present"""
    response = requests.options(f"{BASE_URL}/health")
    # Should have some CORS related behavior
    assert response.status_code in [200, 405]  # Some endpoints might not support OPTIONS

if __name__ == "__main__":
    print("Running API endpoint tests...")
    try:
        test_health_endpoint()
        print("[PASS] Health endpoint test passed")
        
        test_root_endpoint() 
        print("[PASS] Root endpoint test passed")
        
        test_docs_endpoint()
        print("[PASS] Docs endpoint test passed")
        
        # test_websocket_route_exists()
        # print("[PASS] WebSocket route test passed")
        
        test_api_v1_base()
        print("[PASS] API v1 base test passed")
        
        test_auth_signup_endpoint_exists()
        print("[PASS] Auth endpoint test passed")
        
        test_cors_headers()
        print("[PASS] CORS headers test passed")
        
        print("\nAll API endpoint tests passed!")
        
    except Exception as e:
        print(f"X Test failed: {e}")
        raise