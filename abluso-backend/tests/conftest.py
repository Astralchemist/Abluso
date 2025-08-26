import pytest
import asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
import tempfile
import os
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

# Import the main app
from app.main import app
from app.core.config import settings
from app.core.supabase.client import supabase_client


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client():
    """Create a test client for the FastAPI app"""
    with TestClient(app) as c:
        yield c


@pytest.fixture
async def async_client():
    """Create an async test client"""
    async with AsyncClient(app=app, base_url="http://testserver") as ac:
        yield ac


@pytest.fixture
def mock_supabase():
    """Mock Supabase client for testing"""
    with patch.object(supabase_client, 'client') as mock_client:
        # Mock common database operations
        mock_client.table.return_value.select.return_value.execute.return_value.data = []
        mock_client.table.return_value.insert.return_value.execute.return_value.data = [
            {"id": "test-id", "created_at": datetime.utcnow().isoformat()}
        ]
        mock_client.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [
            {"id": "test-id", "updated_at": datetime.utcnow().isoformat()}
        ]
        mock_client.table.return_value.delete.return_value.eq.return_value.execute.return_value.data = [
            {"id": "test-id"}
        ]
        
        # Mock auth operations
        mock_client.auth.sign_up.return_value.user = Mock(id="test-user-id", email="test@example.com")
        mock_client.auth.sign_in_with_password.return_value.user = Mock(id="test-user-id", email="test@example.com")
        mock_client.auth.sign_out.return_value = Mock()
        
        yield mock_client


@pytest.fixture
def test_user_data():
    """Test user data for authentication tests"""
    return {
        "email": "test@example.com",
        "password": "testpassword123",
        "username": "testuser",
        "full_name": "Test User"
    }


@pytest.fixture
def test_threat_data():
    """Test threat data for threat detection tests"""
    return {
        "title": "Test Threat",
        "description": "This is a test threat for unit testing purposes",
        "category": "exploit_chain",
        "severity": "medium",
        "source_ip": "192.168.1.100",
        "target_ip": "192.168.1.200",
        "detection_engine": "test_engine",
        "raw_data": {"test": "data"}
    }


@pytest.fixture
def test_scan_data():
    """Test scan data for detection engine tests"""
    return {
        "target_type": "memory",
        "target_data": {
            "process_id": 1234,
            "hostname": "test-host"
        },
        "scan_options": {
            "deep_scan": True,
            "timeout": 30
        },
        "priority": "medium"
    }


@pytest.fixture
def auth_headers(test_user_data):
    """Generate auth headers for authenticated requests"""
    # In a real scenario, this would generate a valid JWT token
    # For testing, we'll use a mock token
    return {
        "Authorization": "Bearer test-jwt-token"
    }


@pytest.fixture
def admin_auth_headers():
    """Generate admin auth headers"""
    return {
        "Authorization": "Bearer admin-jwt-token"
    }


@pytest.fixture
def mock_detection_engines():
    """Mock detection engines for testing"""
    with patch('subprocess.run') as mock_subprocess:
        # Mock successful detection
        mock_subprocess.return_value.returncode = 0
        mock_subprocess.return_value.stdout = '{"threat_detected": true, "severity": "high", "details": "Test detection"}'
        mock_subprocess.return_value.stderr = ""
        yield mock_subprocess


@pytest.fixture
def mock_redis():
    """Mock Redis for rate limiting tests"""
    with patch('redis.from_url') as mock_redis_client:
        mock_instance = Mock()
        mock_instance.get.return_value = None
        mock_instance.setex.return_value = True
        mock_instance.incr.return_value = 1
        mock_instance.ttl.return_value = 60
        mock_redis_client.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def temp_file():
    """Create a temporary file for file-based tests"""
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test file content")
        tmp.flush()
        yield tmp.name
    os.unlink(tmp.name)


@pytest.fixture
def mock_websocket_manager():
    """Mock WebSocket manager for real-time features"""
    with patch('app.core.websocket.manager.WebSocketManager') as mock_manager:
        mock_instance = Mock()
        mock_instance.send_threat_alert = asyncio.coroutine(lambda x: None)
        mock_instance.send_personal_message = asyncio.coroutine(lambda x, y: None)
        mock_instance.broadcast = asyncio.coroutine(lambda x: None)
        mock_manager.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def test_notification_data():
    """Test notification data"""
    return {
        "title": "Test Notification",
        "message": "This is a test notification",
        "type": "info",
        "priority": "medium",
        "metadata": {"test": True}
    }


@pytest.fixture
def test_system_metrics():
    """Test system monitoring metrics"""
    return {
        "hostname": "test-server",
        "monitoring_type": "kernel",
        "status": "normal",
        "metrics": {
            "cpu_usage": 45.2,
            "memory_usage": 67.8,
            "disk_usage": 23.1,
            "active_processes": 156
        }
    }


class TestData:
    """Container for test data that can be reused across tests"""
    
    VALID_IP_ADDRESSES = [
        "192.168.1.1",
        "10.0.0.1",
        "172.16.0.1",
        "8.8.8.8"
    ]
    
    INVALID_IP_ADDRESSES = [
        "256.256.256.256",
        "not.an.ip",
        "192.168.1",
        "192.168.1.1.1"
    ]
    
    MALICIOUS_INPUTS = [
        "<script>alert('xss')</script>",
        "'; DROP TABLE users; --",
        "../../../etc/passwd",
        "javascript:alert('xss')",
        "eval(malicious_code)",
        "system('rm -rf /')"
    ]
    
    SCAN_TARGETS = {
        "file": {
            "target_type": "file",
            "target_data": {"file_path": "/tmp/test.exe"}
        },
        "process": {
            "target_type": "process", 
            "target_data": {"process_id": 1234}
        },
        "network": {
            "target_type": "network",
            "target_data": {"target_ip": "192.168.1.100", "target_port": 80}
        },
        "memory": {
            "target_type": "memory",
            "target_data": {"process_id": 5678}
        }
    }


# Helper functions for tests
def create_mock_user(user_id="test-user-id", role="viewer", is_active=True):
    """Create a mock user object"""
    return {
        "id": user_id,
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "role": role,
        "is_active": is_active,
        "created_at": datetime.utcnow().isoformat(),
        "last_login": datetime.utcnow().isoformat(),
        "status": "active"
    }


def create_mock_threat(threat_id="test-threat-id", severity="medium", status="detected"):
    """Create a mock threat object"""
    return {
        "id": threat_id,
        "title": "Test Threat",
        "description": "Test threat description",
        "category": "exploit_chain",
        "severity": severity,
        "status": status,
        "detection_engine": "test_engine",
        "detected_at": datetime.utcnow().isoformat(),
        "raw_data": {"test": "data"}
    }


def create_mock_notification(notification_id="test-notification-id", user_id="test-user-id"):
    """Create a mock notification object"""
    return {
        "id": notification_id,
        "user_id": user_id,
        "title": "Test Notification",
        "message": "Test message",
        "type": "info",
        "priority": "medium",
        "is_read": False,
        "created_at": datetime.utcnow().isoformat(),
        "metadata": {}
    }


def create_mock_file_metadata(file_id="test-file-id", user_id="test-user-id", file_type="threat_sample"):
    """Create mock file metadata"""
    return {
        "id": file_id,
        "original_filename": f"test_file_{file_id}.txt",
        "stored_filename": f"{file_id}_stored.txt",
        "file_path": f"/storage/{file_type}s/{file_id}_stored.txt",
        "file_size": 1024,
        "file_hash": "abc123def456",
        "mime_type": "text/plain",
        "file_type": file_type,
        "description": "Test file for unit testing",
        "tags": ["test", "sample"],
        "uploaded_by": user_id,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "uploaded",
        "scan_result": {},
        "scanned_at": None,
        "deleted_at": None,
        "deleted_by": None
    }