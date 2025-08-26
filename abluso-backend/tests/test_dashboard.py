import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

from tests.conftest import create_mock_threat


class TestDashboardEndpoints:
    """Test dashboard API endpoints"""
    
    def test_get_dashboard_overview(self, client, mock_supabase, auth_headers):
        """Test dashboard overview endpoint"""
        # Mock threat counts
        mock_supabase.table.return_value.select.return_value.execute.return_value.count = 100
        mock_supabase.table.return_value.select.return_value.in_.return_value.execute.return_value.count = 25
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.count = 15
        mock_supabase.table.return_value.select.return_value.eq.return_value.in_.return_value.execute.return_value.count = 5
        
        # Mock system monitoring data
        mock_monitoring_data = [
            {"status": "normal"},
            {"status": "warning"},
            {"status": "critical"}
        ]
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_monitoring_data
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_threats" in data
            assert "active_threats" in data
            assert "critical_alerts" in data
            assert "system_health" in data
            assert "detection_rate" in data
            assert data["system_health"] in ["healthy", "warning", "critical", "unknown"]
    
    def test_get_threat_distribution(self, client, mock_supabase, auth_headers):
        """Test threat distribution by category"""
        # Mock threat data with different categories
        mock_threats = [
            {"category": "exploit_chain"},
            {"category": "exploit_chain"},
            {"category": "rop_chain"},
            {"category": "persistence"},
            {"category": "persistence"},
            {"category": "persistence"}
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_threats
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/threat-distribution", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3  # 3 unique categories
            
            # Check persistence has highest count
            persistence_item = next(item for item in data if item["category"] == "persistence")
            assert persistence_item["count"] == 3
            assert persistence_item["percentage"] == 50.0  # 3 out of 6 total
    
    def test_get_threat_distribution_with_date_filter(self, client, mock_supabase, auth_headers):
        """Test threat distribution with date range filter"""
        mock_threats = [
            {"category": "exploit_chain"},
            {"category": "rop_chain"}
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_threats
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/threat-distribution?days=30", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
    
    def test_get_threat_timeline(self, client, mock_supabase, auth_headers):
        """Test threat timeline endpoint"""
        # Mock threats with timestamps
        mock_threats = [
            {
                "detected_at": "2024-01-01T10:00:00Z",
                "severity": "high",
                "category": "exploit_chain"
            },
            {
                "detected_at": "2024-01-01T14:00:00Z", 
                "severity": "critical",
                "category": "rop_chain"
            },
            {
                "detected_at": "2024-01-02T09:00:00Z",
                "severity": "medium",
                "category": "persistence"
            }
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.order.return_value.execute.return_value.data = mock_threats
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/threat-timeline", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2  # 2 unique dates
            
            # Check first date has 2 threats
            jan_01_data = next(item for item in data if item["date"] == "2024-01-01")
            assert jan_01_data["total"] == 2
            assert jan_01_data["critical"] == 1
            assert jan_01_data["high"] == 1
    
    def test_get_system_health_summary(self, client, mock_supabase, auth_headers):
        """Test system health summary endpoint"""
        mock_monitoring_data = [
            {"status": "normal", "hostname": "server-01"},
            {"status": "warning", "hostname": "server-02"},
            {"status": "critical", "hostname": "server-03"},
            {"status": "normal", "hostname": "server-04"}
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_monitoring_data
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/system-health", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["overall_status"] == "critical"  # Due to critical system
            assert data["monitored_systems"] == 4
            assert data["active_alerts"] == 2  # 1 warning + 1 critical
            assert data["performance_score"] == 50.0  # 2 normal out of 4 total
    
    def test_get_recent_threats(self, client, mock_supabase, auth_headers):
        """Test recent threats endpoint"""
        mock_recent_threats = [
            create_mock_threat("threat-1", "critical", "detected"),
            create_mock_threat("threat-2", "high", "investigating"),
            create_mock_threat("threat-3", "medium", "resolved")
        ]
        
        mock_supabase.table.return_value.select.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_recent_threats
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/recent-threats", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert data[0]["id"] == "threat-1"
            assert data[0]["severity"] == "critical"
    
    def test_get_recent_threats_with_limit(self, client, mock_supabase, auth_headers):
        """Test recent threats with custom limit"""
        mock_threats = [create_mock_threat(f"threat-{i}") for i in range(5)]
        
        mock_supabase.table.return_value.select.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_threats[:3]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/recent-threats?limit=3", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
    
    def test_get_active_detections(self, client, mock_supabase, auth_headers):
        """Test active detection engines status"""
        # Mock detection engine configurations
        mock_engines = [
            {
                "id": "engine-1",
                "name": "exploit_chain",
                "type": "threat_detection",
                "is_enabled": True,
                "last_update": "2024-01-01T12:00:00Z"
            },
            {
                "id": "engine-2",
                "name": "rop_chain",
                "type": "threat_detection", 
                "is_enabled": True,
                "last_update": "2024-01-01T11:00:00Z"
            }
        ]
        
        mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = mock_engines
        
        # Mock recent threat counts for each engine
        mock_supabase.table.return_value.select.return_value.eq.return_value.gte.return_value.execute.return_value.count = 5
        
        # Mock last detection times
        mock_supabase.table.return_value.select.return_value.eq.return_value.order.return_value.limit.return_value.execute.return_value.data = [
            {"detected_at": "2024-01-01T11:30:00Z"}
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/active-detections", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert all(engine["is_enabled"] for engine in data)
            assert all("recent_detections" in engine for engine in data)
    
    def test_get_performance_metrics(self, client, mock_supabase, auth_headers):
        """Test performance metrics endpoint"""
        # Mock system monitoring metrics
        mock_metrics = [
            {"status": "normal"},
            {"status": "normal"},
            {"status": "warning"},
            {"status": "critical"}
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_metrics
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/performance-metrics", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_metrics" in data
            assert "average_performance" in data
            assert "uptime_percentage" in data
            assert "error_rate" in data
            assert data["total_metrics"] == 4
            assert data["error_rate"] == 25.0  # 1 critical out of 4
    
    def test_get_performance_metrics_custom_timeframe(self, client, mock_supabase, auth_headers):
        """Test performance metrics with custom timeframe"""
        mock_metrics = [{"status": "normal"}, {"status": "normal"}]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_metrics
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/performance-metrics?hours=12", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["measurement_period_hours"] == 12
    
    def test_get_alerts_summary(self, client, mock_supabase, auth_headers):
        """Test alerts summary endpoint"""
        # Mock threat alerts
        mock_threats = [
            {"severity": "critical"},
            {"severity": "high"},
            {"severity": "high"},
            {"severity": "medium"}
        ]
        
        # Mock system monitoring alerts
        mock_monitoring = [
            {"status": "critical"},
            {"status": "warning"},
            {"status": "warning"}
        ]
        
        mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.execute.return_value.data = mock_threats
        
        # Second call for monitoring alerts
        def mock_monitoring_call():
            mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.execute.return_value.data = mock_monitoring
            return mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.execute.return_value
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Setup mock to return different data for different tables
            call_count = 0
            def side_effect(*args, **kwargs):
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    return Mock(data=mock_threats)
                else:
                    return Mock(data=mock_monitoring)
            
            mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.execute.side_effect = side_effect
            
            response = client.get("/api/v1/dashboard/alerts-summary", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_alerts" in data
            assert "threat_alerts" in data
            assert "system_alerts" in data
            assert data["threat_alerts"]["critical"] == 1
            assert data["threat_alerts"]["high"] == 2


class TestDashboardDataAggregation:
    """Test dashboard data aggregation logic"""
    
    def test_empty_data_handling(self, client, mock_supabase, auth_headers):
        """Test dashboard handles empty data gracefully"""
        # Mock empty responses
        mock_supabase.table.return_value.select.return_value.execute.return_value.count = 0
        mock_supabase.table.return_value.select.return_value.execute.return_value.data = []
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["total_threats"] == 0
            assert data["active_threats"] == 0
            assert data["detection_rate"] == 0.0
    
    def test_threat_distribution_empty_data(self, client, mock_supabase, auth_headers):
        """Test threat distribution with no threats"""
        mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = []
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/threat-distribution", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data == []  # Empty list when no threats
    
    def test_threat_timeline_empty_data(self, client, mock_supabase, auth_headers):
        """Test threat timeline with no threats"""
        mock_supabase.table.return_value.select.return_value.gte.return_value.order.return_value.execute.return_value.data = []
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/dashboard/threat-timeline", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data == []


class TestDashboardPerformance:
    """Test dashboard performance and caching"""
    
    def test_dashboard_response_time(self, client, auth_headers):
        """Test dashboard endpoint response times"""
        import time
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            start_time = time.time()
            response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < 5.0  # Should respond within 5 seconds
    
    def test_concurrent_dashboard_requests(self, client, auth_headers):
        """Test multiple concurrent dashboard requests"""
        import threading
        import time
        
        results = []
        
        def make_request():
            with patch('app.api.auth.router.verify_access_token') as mock_verify:
                mock_verify.return_value = "test-user-id"
                
                start = time.time()
                response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
                end = time.time()
                
                results.append({
                    "status_code": response.status_code,
                    "response_time": end - start
                })
        
        # Create 5 concurrent requests
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all requests to complete
        for thread in threads:
            thread.join()
        
        # Verify all requests succeeded
        assert len(results) == 5
        assert all(result["status_code"] == 200 for result in results)
        assert all(result["response_time"] < 10.0 for result in results)


class TestDashboardSecurity:
    """Test dashboard security and access control"""
    
    def test_dashboard_requires_authentication(self, client):
        """Test dashboard endpoints require authentication"""
        response = client.get("/api/v1/dashboard/overview")
        assert response.status_code == 401
    
    def test_dashboard_invalid_token(self, client):
        """Test dashboard with invalid token"""
        headers = {"Authorization": "Bearer invalid-token"}
        response = client.get("/api/v1/dashboard/overview", headers=headers)
        assert response.status_code == 401
    
    def test_dashboard_role_access(self, client, mock_supabase, auth_headers):
        """Test dashboard access for different user roles"""
        # Test viewer access
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "viewer-user-id"
            
            response = client.get("/api/v1/dashboard/overview", headers=auth_headers)
            
            # Viewers should be able to access dashboard
            assert response.status_code == 200


class TestDashboardDataValidation:
    """Test dashboard data validation and sanitization"""
    
    def test_dashboard_invalid_date_range(self, client, auth_headers):
        """Test dashboard with invalid date range parameters"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Test with invalid days parameter
            response = client.get("/api/v1/dashboard/threat-distribution?days=-1", headers=auth_headers)
            
            # Should handle invalid parameters gracefully
            assert response.status_code in [200, 422]  # Depends on validation implementation
    
    def test_dashboard_large_date_range(self, client, auth_headers):
        """Test dashboard with very large date range"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Test with very large days parameter
            response = client.get("/api/v1/dashboard/threat-distribution?days=9999", headers=auth_headers)
            
            # Should handle large ranges appropriately
            assert response.status_code in [200, 422]
    
    def test_dashboard_sql_injection_protection(self, client, auth_headers):
        """Test dashboard SQL injection protection"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Test with potential SQL injection in parameters
            malicious_param = "'; DROP TABLE threats; --"
            response = client.get(f"/api/v1/dashboard/threat-timeline?days={malicious_param}", headers=auth_headers)
            
            # Should not cause server error, should be handled safely
            assert response.status_code in [200, 422, 400]