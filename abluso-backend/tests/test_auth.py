import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json
from datetime import datetime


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


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_signup_success(self, client, mock_supabase, test_user_data):
        """Test successful user signup"""
        # Mock Supabase responses
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []  # No existing user
        mock_supabase.auth.sign_up.return_value.user = Mock(id="new-user-id")
        mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
            create_mock_user("new-user-id")
        ]
        
        response = client.post("/api/v1/auth/signup", json=test_user_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
    
    def test_signup_existing_email(self, client, mock_supabase, test_user_data):
        """Test signup with existing email"""
        # Mock existing user
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
            create_mock_user()
        ]
        
        response = client.post("/api/v1/auth/signup", json=test_user_data)
        
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]
    
    def test_signup_invalid_data(self, client):
        """Test signup with invalid data"""
        invalid_data = {
            "email": "invalid-email",
            "password": "123",  # Too short
            "username": "",     # Empty
            "full_name": ""     # Empty
        }
        
        response = client.post("/api/v1/auth/signup", json=invalid_data)
        
        assert response.status_code == 422
    
    def test_login_success(self, client, mock_supabase, test_user_data):
        """Test successful login"""
        # Mock Supabase responses
        mock_supabase.auth.sign_in_with_password.return_value.user = Mock(id="test-user-id")
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
            create_mock_user()
        ]
        
        login_data = {
            "username": test_user_data["email"],  # FastAPI OAuth2 uses 'username' field
            "password": test_user_data["password"]
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
    
    def test_login_invalid_credentials(self, client, mock_supabase):
        """Test login with invalid credentials"""
        mock_supabase.auth.sign_in_with_password.return_value.user = None
        
        login_data = {
            "username": "wrong@example.com",
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 401
        assert "Invalid credentials" in response.json()["detail"]
    
    def test_login_inactive_user(self, client, mock_supabase):
        """Test login with inactive user"""
        mock_supabase.auth.sign_in_with_password.return_value.user = Mock(id="test-user-id")
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
            create_mock_user(is_active=False)
        ]
        
        login_data = {
            "username": "test@example.com",
            "password": "testpassword"
        }
        
        response = client.post("/api/v1/auth/login", data=login_data)
        
        assert response.status_code == 401
        assert "Account is inactive" in response.json()["detail"]
    
    def test_logout_success(self, client, mock_supabase):
        """Test successful logout"""
        response = client.post("/api/v1/auth/logout")
        
        assert response.status_code == 200
        assert "Successfully logged out" in response.json()["message"]
    
    def test_get_current_user_success(self, client, mock_supabase, auth_headers):
        """Test getting current user info"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                create_mock_user()
            ]
            
            response = client.get("/api/v1/auth/me", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == "test-user-id"
            assert data["email"] == "test@example.com"
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token"""
        headers = {"Authorization": "Bearer invalid-token"}
        
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == 401


class TestAuthValidation:
    """Test authentication validation and security"""
    
    def test_password_requirements(self, client):
        """Test password strength requirements"""
        weak_passwords = [
            "123",           # Too short
            "password",      # Too common
            "12345678",      # Only numbers
            "abcdefgh",      # Only letters
        ]
        
        for weak_password in weak_passwords:
            signup_data = {
                "email": "test@example.com",
                "password": weak_password,
                "username": "testuser",
                "full_name": "Test User"
            }
            
            response = client.post("/api/v1/auth/signup", json=signup_data)
            
            # Should fail validation (422) or business logic (400)
            assert response.status_code in [400, 422]
    
    def test_email_validation(self, client):
        """Test email format validation"""
        invalid_emails = [
            "not-an-email",
            "@example.com",
            "test@",
            "test.com",
            "test@@example.com"
        ]
        
        for invalid_email in invalid_emails:
            signup_data = {
                "email": invalid_email,
                "password": "validpassword123",
                "username": "testuser",
                "full_name": "Test User"
            }
            
            response = client.post("/api/v1/auth/signup", json=signup_data)
            
            assert response.status_code == 422
    
    def test_username_validation(self, client):
        """Test username validation"""
        invalid_usernames = [
            "ab",              # Too short
            "a" * 51,          # Too long
            "user name",       # Contains space
            "user@name",       # Contains @
            "user.name.",      # Ends with dot
            "<script>",        # Potential XSS
        ]
        
        for invalid_username in invalid_usernames:
            signup_data = {
                "email": "test@example.com",
                "password": "validpassword123",
                "username": invalid_username,
                "full_name": "Test User"
            }
            
            response = client.post("/api/v1/auth/signup", json=signup_data)
            
            assert response.status_code == 422
    
    def test_sql_injection_protection(self, client):
        """Test protection against SQL injection in auth fields"""
        malicious_inputs = [
            "'; DROP TABLE users; --",
            "admin'--",
            "' OR '1'='1",
            "' UNION SELECT * FROM users --"
        ]
        
        for malicious_input in malicious_inputs:
            login_data = {
                "username": malicious_input,
                "password": "password"
            }
            
            response = client.post("/api/v1/auth/login", data=login_data)
            
            # Should not cause server error (500), should be handled gracefully
            assert response.status_code in [400, 401, 422]
    
    def test_xss_protection(self, client):
        """Test protection against XSS in auth fields"""
        xss_inputs = [
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            "<img src=x onerror=alert('xss')>",
            "';alert('xss');//"
        ]
        
        for xss_input in xss_inputs:
            signup_data = {
                "email": "test@example.com",
                "password": "validpassword123",
                "username": "testuser",
                "full_name": xss_input
            }
            
            response = client.post("/api/v1/auth/signup", json=signup_data)
            
            # Should be rejected or sanitized
            assert response.status_code in [400, 422]


class TestJWTTokens:
    """Test JWT token functionality"""
    
    def test_token_structure(self, client, mock_supabase, test_user_data):
        """Test that JWT tokens have correct structure"""
        # Mock successful auth
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
        mock_supabase.auth.sign_up.return_value.user = Mock(id="test-user-id")
        mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
            create_mock_user()
        ]
        
        response = client.post("/api/v1/auth/signup", json=test_user_data)
        
        assert response.status_code == 200
        token = response.json()["access_token"]
        
        # JWT tokens should have 3 parts separated by dots
        parts = token.split('.')
        assert len(parts) == 3
    
    @patch('app.core.security.verify_token')
    def test_token_verification(self, mock_verify, client, auth_headers):
        """Test token verification process"""
        mock_verify.return_value = "test-user-id"
        
        response = client.get("/api/v1/auth/me", headers=auth_headers)
        
        # Should call verification function
        mock_verify.assert_called()
    
    def test_expired_token_handling(self, client):
        """Test handling of expired tokens"""
        # This would require mocking datetime or using a real expired token
        # For now, we'll test with an obviously invalid token
        headers = {"Authorization": "Bearer expired.token.here"}
        
        response = client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 401
    
    def test_malformed_token_handling(self, client):
        """Test handling of malformed tokens"""
        malformed_tokens = [
            "Bearer",                    # No token
            "Bearer invalid",            # Single part
            "Bearer invalid.token",      # Two parts
            "Bearer invalid.token.signature.extra",  # Too many parts
            "InvalidPrefix token",       # Wrong prefix
            "",                         # Empty
        ]
        
        for token in malformed_tokens:
            headers = {"Authorization": token}
            
            response = client.get("/api/v1/auth/me", headers=headers)
            
            assert response.status_code == 401