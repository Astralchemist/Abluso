"""
Basic tests to verify application functionality
"""
import pytest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_app_import():
    """Test that the FastAPI app can be imported without errors"""
    try:
        from app.main import app
        assert app is not None
        assert hasattr(app, 'title')
        assert app.title == "AbluSO"
    except Exception as e:
        pytest.fail(f"Failed to import app: {e}")

def test_health_endpoint_structure():
    """Test that health endpoint is defined"""
    from app.main import app
    routes = []
    for route in app.routes:
        if hasattr(route, 'path'):
            routes.append(route.path)
    
    assert "/health" in routes, "Health endpoint not found in routes"

def test_basic_config():
    """Test basic configuration loading"""
    try:
        from app.core.config import settings
        assert settings is not None
        assert hasattr(settings, 'APP_NAME')
        assert settings.APP_NAME == "AbluSO"
    except Exception as e:
        pytest.fail(f"Failed to load config: {e}")

def test_websocket_endpoint():
    """Test that websocket endpoint is defined"""
    from app.main import app
    websocket_routes = []
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'endpoint'):
            if '/ws/' in route.path:
                websocket_routes.append(route.path)
    
    assert len(websocket_routes) > 0, "No websocket routes found"

if __name__ == "__main__":
    test_app_import()
    test_health_endpoint_structure() 
    test_basic_config()
    test_websocket_endpoint()
    print("All basic tests passed!")