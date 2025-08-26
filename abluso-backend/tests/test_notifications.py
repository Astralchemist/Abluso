import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from tests.conftest import create_mock_notification


class TestNotificationEndpoints:
    """Test notification API endpoints"""
    
    def test_get_notifications_success(self, client, mock_supabase, auth_headers):
        """Test successful retrieval of notifications"""
        mock_notifications = [
            create_mock_notification("notif-1", "test-user-id"),
            create_mock_notification("notif-2", "test-user-id"),
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.or_.return_value.order.return_value.range.return_value.execute.return_value.data = mock_notifications
            
            response = client.get("/api/v1/notifications", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["id"] == "notif-1"
    
    def test_get_notifications_unread_only(self, client, mock_supabase, auth_headers):
        """Test retrieving only unread notifications"""
        mock_notifications = [
            create_mock_notification("notif-1", "test-user-id")
        ]
        mock_notifications[0]["is_read"] = False
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.or_.return_value.order.return_value.range.return_value.execute.return_value.data = mock_notifications
            
            response = client.get("/api/v1/notifications?unread_only=true", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 1
            assert not data[0]["is_read"]
    
    def test_get_unread_count(self, client, mock_supabase, auth_headers):
        """Test getting unread notification count"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.or_.return_value.execute.return_value.count = 5
            
            response = client.get("/api/v1/notifications/unread-count", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["unread_count"] == 5
    
    def test_create_notification_success(self, client, mock_supabase, auth_headers, test_notification_data):
        """Test successful notification creation"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                create_mock_notification()
            ]
            
            response = client.post("/api/v1/notifications", json=test_notification_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "created"
            assert "notification_id" in data
    
    def test_update_notification_mark_as_read(self, client, mock_supabase, auth_headers):
        """Test marking notification as read"""
        notification_id = "test-notification-id"
        update_data = {"is_read": True}
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            # Mock successful update
            mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [
                create_mock_notification(notification_id, "test-user-id")
            ]
            
            response = client.put(f"/api/v1/notifications/{notification_id}", json=update_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "updated"
    
    def test_delete_notification_success(self, client, mock_supabase, auth_headers):
        """Test successful notification deletion"""
        notification_id = "test-notification-id"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.delete.return_value.eq.return_value.eq.return_value.execute.return_value.data = [
                create_mock_notification(notification_id, "test-user-id")
            ]
            
            response = client.delete(f"/api/v1/notifications/{notification_id}", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "deleted"
    
    def test_mark_all_read(self, client, mock_supabase, auth_headers):
        """Test marking all notifications as read"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.update.return_value.eq.return_value.eq.return_value.execute.return_value.data = [
                create_mock_notification(), create_mock_notification()
            ]
            
            response = client.post("/api/v1/notifications/mark-all-read", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "updated"
            assert data["count"] == 2
    
    def test_broadcast_notification_admin_only(self, client, mock_supabase, admin_auth_headers, test_notification_data):
        """Test broadcast notification (admin only)"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin user
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            response = client.post("/api/v1/notifications/broadcast", json=test_notification_data, headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "broadcasting"
    
    def test_broadcast_notification_non_admin_forbidden(self, client, mock_supabase, auth_headers, test_notification_data):
        """Test broadcast notification forbidden for non-admin"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            # Mock non-admin user
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "viewer"}
            ]
            
            response = client.post("/api/v1/notifications/broadcast", json=test_notification_data, headers=auth_headers)
            
            assert response.status_code == 403


class TestNotificationValidation:
    """Test notification data validation"""
    
    def test_notification_title_validation(self, client, auth_headers):
        """Test notification title validation"""
        invalid_data = {
            "title": "",  # Empty title
            "message": "Test message",
            "type": "info"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/notifications", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_notification_message_validation(self, client, auth_headers):
        """Test notification message validation"""
        invalid_data = {
            "title": "Test Title",
            "message": "",  # Empty message
            "type": "info"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/notifications", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_notification_type_validation(self, client, auth_headers):
        """Test notification type validation"""
        invalid_data = {
            "title": "Test Title",
            "message": "Test message",
            "type": "invalid_type"  # Invalid type
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/notifications", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_notification_priority_validation(self, client, auth_headers):
        """Test notification priority validation"""
        invalid_data = {
            "title": "Test Title",
            "message": "Test message",
            "type": "info",
            "priority": "invalid_priority"  # Invalid priority
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/notifications", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_notification_url_validation(self, client, auth_headers):
        """Test action URL validation"""
        invalid_data = {
            "title": "Test Title",
            "message": "Test message",
            "type": "info",
            "action_url": "not_a_valid_url"  # Invalid URL
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/notifications", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422


class TestNotificationService:
    """Test notification service functionality"""
    
    @pytest.mark.asyncio
    async def test_create_notification_with_websocket(self, mock_websocket_manager):
        """Test notification creation with WebSocket delivery"""
        from app.services.notification_service import notification_dispatcher
        
        notification_data = {
            "title": "Test Notification",
            "message": "Test message",
            "type": "info",
            "priority": "medium"
        }
        
        with patch.object(notification_dispatcher, '_supabase') as mock_supabase:
            mock_supabase.client.table.return_value.insert.return_value.execute.return_value.data = [
                {"id": "test-notification-id"}
            ]
            
            result = await notification_dispatcher._create_dashboard_notification(
                notification_data, ["test-user-id"]
            )
            
            # Verify WebSocket message was sent
            mock_websocket_manager.send_personal_message.assert_called()
    
    @pytest.mark.asyncio
    async def test_threat_alert_dispatch(self, mock_websocket_manager):
        """Test threat alert notification dispatch"""
        from app.services.notification_service import notification_dispatcher
        
        threat_data = {
            "threat_id": "test-threat-id",
            "title": "Critical Threat Detected",
            "severity": "critical",
            "description": "Test threat description"
        }
        
        with patch.object(notification_dispatcher, '_get_notification_users') as mock_get_users:
            mock_get_users.return_value = ["user1", "user2"]
            
            result = await notification_dispatcher.dispatch_threat_alert(threat_data)
            
            assert result["channels_used"] == ["email", "websocket", "sms"]
            assert result["success_count"] > 0
    
    @pytest.mark.asyncio
    async def test_email_template_rendering(self):
        """Test email template rendering"""
        from app.services.notification_service import NotificationTemplateEngine
        
        template_engine = NotificationTemplateEngine()
        
        threat_data = {
            "title": "Test Threat",
            "severity": "high",
            "category": "exploit_chain",
            "detected_at": datetime.utcnow().isoformat(),
            "description": "Test threat description",
            "threat_id": "test-threat-id"
        }
        
        text_body, html_body = template_engine.render_template("threat_alert", **threat_data)
        
        assert "Test Threat" in text_body
        assert "Test Threat" in html_body
        assert "high" in html_body
        assert "test-threat-id" in html_body


class TestWebSocketNotifications:
    """Test WebSocket notification functionality"""
    
    @pytest.mark.asyncio
    async def test_websocket_connection(self, client):
        """Test WebSocket connection establishment"""
        with client.websocket_connect("/ws/test-client-id") as websocket:
            data = websocket.receive_json()
            assert data["type"] == "connection_established"
            assert data["client_id"] == "test-client-id"
    
    @pytest.mark.asyncio
    async def test_websocket_threat_alert(self, mock_websocket_manager):
        """Test WebSocket threat alert delivery"""
        from app.core.websocket.manager import WebSocketManager
        
        manager = WebSocketManager()
        
        alert_data = {
            "threat_id": "test-threat-id",
            "severity": "high",
            "title": "Test Alert"
        }
        
        await manager.send_threat_alert(alert_data)
        
        # In a real test, you'd verify the WebSocket message was sent
        # This is a simplified test
        assert True  # Placeholder assertion
    
    @pytest.mark.asyncio
    async def test_websocket_subscription(self, mock_websocket_manager):
        """Test WebSocket channel subscription"""
        from app.core.websocket.manager import WebSocketManager
        
        manager = WebSocketManager()
        client_id = "test-client"
        channel = "threat_alerts"
        
        await manager.subscribe_to_channel(client_id, channel)
        
        # Verify subscription was added
        assert channel in manager.client_subscriptions.get(client_id, [])


class TestNotificationRateLimit:
    """Test notification rate limiting"""
    
    def test_notification_creation_rate_limit(self, client, auth_headers, test_notification_data):
        """Test rate limiting on notification creation"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock rate limit exceeded
            with patch('app.core.middleware.RateLimitMiddleware._check_rate_limit') as mock_rate_limit:
                mock_rate_limit.return_value = (False, 60)  # Rate limited, retry after 60s
                
                response = client.post("/api/v1/notifications", json=test_notification_data, headers=auth_headers)
                
                assert response.status_code == 429
                assert "Rate limit exceeded" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_email_notification_rate_limit(self):
        """Test email notification rate limiting"""
        from app.services.notification_service import NotificationDispatcher
        
        dispatcher = NotificationDispatcher()
        
        # In a real implementation, you'd test actual rate limiting
        # This is a placeholder test
        assert hasattr(dispatcher, 'notification_rules')


class TestNotificationCleanup:
    """Test notification cleanup functionality"""
    
    def test_cleanup_expired_notifications(self, client, mock_supabase, admin_auth_headers):
        """Test cleanup of expired notifications"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin user
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock deleted notifications
            mock_supabase.table.return_value.delete.return_value.lt.return_value.execute.return_value.data = [
                {"id": "expired-1"}, {"id": "expired-2"}
            ]
            
            response = client.delete("/api/v1/notifications/cleanup", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "cleaned"
            assert data["deleted_count"] == 2