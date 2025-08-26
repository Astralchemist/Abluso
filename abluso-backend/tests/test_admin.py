import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, timedelta
from fastapi.testclient import TestClient

from tests.conftest import create_mock_user


class TestAdminUserManagement:
    """Test admin user management endpoints"""
    
    def test_get_users_success(self, client, mock_supabase, admin_auth_headers):
        """Test successful user listing"""
        mock_users = [
            create_mock_user("user-1", "user1@example.com", "admin"),
            create_mock_user("user-2", "user2@example.com", "analyst"),
            create_mock_user("user-3", "user3@example.com", "viewer")
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock user listing
            mock_supabase.table.return_value.select.return_value.range.return_value.execute.return_value.data = mock_users
            mock_supabase.table.return_value.select.return_value.range.return_value.execute.return_value.count = len(mock_users)
            
            response = client.get("/api/v1/admin/users", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["users"]) == 3
            assert data["total"] == 3
    
    def test_get_users_with_filters(self, client, mock_supabase, admin_auth_headers):
        """Test user listing with role filter"""
        mock_admin_users = [
            create_mock_user("admin-1", "admin1@example.com", "admin")
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock filtered results
            mock_supabase.table.return_value.select.return_value.eq.return_value.range.return_value.execute.return_value.data = mock_admin_users
            mock_supabase.table.return_value.select.return_value.eq.return_value.range.return_value.execute.return_value.count = 1
            
            response = client.get("/api/v1/admin/users?role_filter=admin", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["users"]) == 1
            assert data["users"][0]["role"] == "admin"
    
    def test_get_users_non_admin_forbidden(self, client, mock_supabase, auth_headers):
        """Test user listing forbidden for non-admin"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            # Mock non-admin user
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "viewer"}
            ]
            
            response = client.get("/api/v1/admin/users", headers=auth_headers)
            
            assert response.status_code == 403
    
    def test_update_user_success(self, client, mock_supabase, admin_auth_headers):
        """Test successful user update"""
        user_id = "test-user-id"
        update_data = {
            "role": "analyst",
            "status": "active"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock successful update
            mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [
                create_mock_user(user_id, "user@example.com", "analyst")
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            response = client.put(f"/api/v1/admin/users/{user_id}", json=update_data, headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "updated"
            assert data["user_id"] == user_id
    
    def test_delete_user_success(self, client, mock_supabase, admin_auth_headers):
        """Test successful user deletion (soft delete)"""
        user_id = "test-user-id"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock successful soft delete
            mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [
                {"id": user_id, "status": "deleted"}
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            response = client.delete(f"/api/v1/admin/users/{user_id}", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "deleted"
            assert data["user_id"] == user_id
    
    def test_delete_own_account_forbidden(self, client, mock_supabase, admin_auth_headers):
        """Test admin cannot delete their own account"""
        admin_user_id = "admin-user-id"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = admin_user_id
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            response = client.delete(f"/api/v1/admin/users/{admin_user_id}", headers=admin_auth_headers)
            
            assert response.status_code == 400
            assert "Cannot delete your own account" in response.json()["detail"]


class TestAdminSystemConfig:
    """Test admin system configuration endpoints"""
    
    def test_get_system_config(self, client, mock_supabase, admin_auth_headers):
        """Test getting system configuration"""
        mock_config = [
            {"key": "max_upload_size", "value": "100MB", "description": "Maximum file upload size"},
            {"key": "session_timeout", "value": "3600", "description": "Session timeout in seconds"}
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock config data
            mock_supabase.table.return_value.select.return_value.execute.return_value.data = mock_config
            
            response = client.get("/api/v1/admin/system/config", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "max_upload_size" in data
            assert "session_timeout" in data
    
    def test_update_system_config(self, client, mock_supabase, admin_auth_headers):
        """Test updating system configuration"""
        config_updates = {
            "settings": {
                "max_upload_size": "200MB",
                "session_timeout": "7200"
            }
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock config upsert
            mock_supabase.table.return_value.upsert.return_value.execute.return_value = Mock()
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            response = client.put("/api/v1/admin/system/config", json=config_updates, headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "updated"
            assert len(data["keys"]) == 2


class TestAdminDetectionEngines:
    """Test admin detection engine management"""
    
    @pytest.mark.asyncio
    async def test_get_detection_engines(self, client, mock_supabase, admin_auth_headers, mock_detection_runner):
        """Test getting detection engine status"""
        mock_engines = [
            {"name": "rop_chain_detector", "enabled": True, "status": "healthy"},
            {"name": "exploit_hunter", "enabled": True, "status": "healthy"}
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            with patch('app.services.detection_service.detection_runner.get_all_engines_status') as mock_get_status:
                mock_get_status.return_value = mock_engines
                
                response = client.get("/api/v1/admin/detection-engines", headers=admin_auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert len(data) == 2
                assert data[0]["name"] == "rop_chain_detector"
    
    @pytest.mark.asyncio
    async def test_update_detection_engine_config(self, client, mock_supabase, admin_auth_headers):
        """Test updating detection engine configuration"""
        engine_name = "rop_chain_detector"
        config_data = {
            "enabled": True,
            "timeout": 300,
            "max_concurrent": 5
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('app.services.detection_service.detection_runner.update_engine_config') as mock_update:
                mock_update.return_value = config_data
                
                response = client.put(
                    f"/api/v1/admin/detection-engines/{engine_name}/config", 
                    json=config_data, 
                    headers=admin_auth_headers
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "updated"
                assert data["engine"] == engine_name
    
    @pytest.mark.asyncio
    async def test_toggle_detection_engine(self, client, mock_supabase, admin_auth_headers):
        """Test enabling/disabling detection engine"""
        engine_name = "exploit_hunter"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('app.services.detection_service.detection_runner.enable_engine') as mock_enable:
                mock_enable.return_value = {"status": "enabled"}
                
                response = client.post(
                    f"/api/v1/admin/detection-engines/{engine_name}/toggle?enabled=true", 
                    headers=admin_auth_headers
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "updated"
                assert data["enabled"] is True


class TestAdminSystemStats:
    """Test admin system statistics endpoints"""
    
    def test_get_system_stats(self, client, mock_supabase, admin_auth_headers):
        """Test getting system statistics"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            # Mock stats queries
            mock_supabase.table.return_value.select.return_value.execute.return_value.count = 50  # total users
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.count = 45  # active users
            mock_supabase.table.return_value.select.return_value.order.return_value.limit.return_value.execute.return_value.data = [
                {"id": "threat-1", "severity": "high", "detected_at": datetime.utcnow().isoformat()}
            ]
            
            response = client.get("/api/v1/admin/system/stats", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_users" in data
            assert "active_users" in data
            assert "total_threats" in data
            assert "recent_threats" in data
    
    def test_get_system_health(self, client, mock_supabase, admin_auth_headers):
        """Test getting system health status"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            # Mock health check functions
            with patch('app.api.admin.router._check_database_health') as mock_db_health, \
                 patch('app.api.admin.router._check_redis_health') as mock_redis_health, \
                 patch('app.api.admin.router._check_celery_health') as mock_celery_health:
                
                mock_db_health.return_value = {"status": "healthy", "response_time_ms": 50}
                mock_redis_health.return_value = {"status": "healthy", "response_time_ms": 10}
                mock_celery_health.return_value = {"status": "healthy", "active_workers": 2}
                
                with patch('app.services.detection_service.detection_runner.health_check') as mock_engine_health:
                    mock_engine_health.return_value = {"rop_chain_detector": {"status": "healthy"}}
                    
                    response = client.get("/api/v1/admin/system/health", headers=admin_auth_headers)
                    
                    assert response.status_code == 200
                    data = response.json()
                    assert "database" in data
                    assert "redis" in data
                    assert "celery" in data
                    assert "detection_engines" in data


class TestAdminAuditLogs:
    """Test admin audit log functionality"""
    
    def test_get_audit_logs(self, client, mock_supabase, admin_auth_headers):
        """Test getting audit logs"""
        mock_logs = [
            {
                "id": "log-1",
                "user_id": "admin-user-id",
                "action": "user_update",
                "details": {"target_user": "user-1"},
                "timestamp": datetime.utcnow().isoformat()
            }
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock audit logs
            mock_supabase.table.return_value.select.return_value.order.return_value.range.return_value.execute.return_value.data = mock_logs
            mock_supabase.table.return_value.select.return_value.order.return_value.range.return_value.execute.return_value.count = len(mock_logs)
            
            response = client.get("/api/v1/admin/audit-logs", headers=admin_auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["logs"]) == 1
            assert data["logs"][0]["action"] == "user_update"


class TestAdminBackupAndMaintenance:
    """Test admin backup and maintenance operations"""
    
    def test_create_system_backup(self, client, mock_supabase, admin_auth_headers):
        """Test creating system backup"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('app.services.background_tasks.celery_app.send_task') as mock_send_task:
                mock_task = Mock()
                mock_task.id = "backup-task-123"
                mock_send_task.return_value = mock_task
                
                response = client.post("/api/v1/admin/system/backup", headers=admin_auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "backup_started"
                assert data["task_id"] == "backup-task-123"
    
    def test_get_backup_status(self, client, mock_supabase, admin_auth_headers):
        """Test getting backup task status"""
        task_id = "backup-task-123"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            
            with patch('app.services.background_tasks.celery_app.AsyncResult') as mock_async_result:
                mock_result = Mock()
                mock_result.status = "SUCCESS"
                mock_result.result = {"backup_file": "/backups/backup_20231220.sql"}
                mock_result.ready.return_value = True
                mock_async_result.return_value = mock_result
                
                response = client.get(f"/api/v1/admin/system/backup/{task_id}", headers=admin_auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "SUCCESS"
                assert "backup_file" in data["result"]


class TestAdminNotifications:
    """Test admin notification broadcasting"""
    
    @pytest.mark.asyncio
    async def test_broadcast_notification(self, client, mock_supabase, admin_auth_headers):
        """Test broadcasting notification to users"""
        notification_data = {
            "title": "System Maintenance",
            "message": "Scheduled maintenance will begin at 2 AM",
            "type": "warning"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "admin-user-id"
            # Mock admin role check
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "admin"}
            ]
            # Mock users by role
            mock_supabase.table.return_value.select.return_value.in_.return_value.eq.return_value.execute.return_value.data = [
                {"id": "user-1"}, {"id": "user-2"}
            ]
            # Mock audit log insert
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('app.services.notification_service.notification_dispatcher.broadcast_notification') as mock_broadcast:
                mock_broadcast.return_value = {"sent": 2, "failed": 0}
                
                response = client.post(
                    "/api/v1/admin/notifications/broadcast", 
                    json=notification_data, 
                    headers=admin_auth_headers
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "broadcast_sent"
                assert data["user_count"] == 2