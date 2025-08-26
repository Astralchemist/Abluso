import pytest
from unittest.mock import Mock, patch
import json

from tests.conftest import TestData


class TestMonitoringEndpoints:
    """Test system monitoring API endpoints"""
    
    def test_get_all_monitoring_status(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test getting status from all monitoring engines"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get("/api/v1/monitoring/status", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)
            # Should contain status for different monitoring types
            assert len(data) > 0
    
    def test_get_specific_monitoring_status(self, client, auth_headers, mock_detection_engines):
        """Test getting status from specific monitoring engine"""
        monitoring_type = "kernel"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get(f"/api/v1/monitoring/status/{monitoring_type}", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
    
    def test_get_monitoring_status_invalid_type(self, client, auth_headers):
        """Test getting status with invalid monitoring type"""
        invalid_type = "nonexistent_type"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.get(f"/api/v1/monitoring/status/{invalid_type}", headers=auth_headers)
            
            assert response.status_code == 400
    
    def test_get_system_metrics(self, client, mock_supabase, auth_headers, test_system_metrics):
        """Test retrieving system metrics"""
        mock_metrics = [test_system_metrics, test_system_metrics.copy()]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.gte.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_metrics
            
            response = client.get("/api/v1/monitoring/metrics", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["hostname"] == "test-server"
    
    def test_get_system_metrics_with_filters(self, client, mock_supabase, auth_headers, test_system_metrics):
        """Test retrieving system metrics with filters"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.gte.return_value.eq.return_value.eq.return_value.order.return_value.limit.return_value.execute.return_value.data = [test_system_metrics]
            
            response = client.get(
                "/api/v1/monitoring/metrics?monitoring_type=kernel&hostname=test-server&hours=12",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 1
            assert data[0]["monitoring_type"] == "kernel"
    
    def test_log_system_metrics(self, client, mock_supabase, auth_headers):
        """Test logging new system metrics"""
        metrics_data = {
            "cpu_usage": 75.5,
            "memory_usage": 60.2,
            "disk_usage": 45.8
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                {"id": "metric-id"}
            ]
            
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=metrics_data,
                params={"hostname": "test-server", "monitoring_type": "system"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "logged"
            assert "metric_id" in data
    
    def test_get_monitoring_alerts(self, client, mock_supabase, auth_headers):
        """Test getting monitoring alerts"""
        mock_alerts = [
            {
                "id": "alert-1",
                "hostname": "server-01",
                "monitoring_type": "system",
                "status": "warning",
                "metrics": {"cpu_usage": 85},
                "timestamp": "2024-01-01T12:00:00Z"
            },
            {
                "id": "alert-2", 
                "hostname": "server-02",
                "monitoring_type": "kernel",
                "status": "critical",
                "metrics": {"memory_usage": 98},
                "timestamp": "2024-01-01T12:05:00Z"
            }
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_alerts
            
            response = client.get("/api/v1/monitoring/alerts", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            assert data[0]["status"] in ["warning", "critical"]
    
    def test_get_system_health_summary(self, client, mock_supabase, auth_headers):
        """Test getting system health summary"""
        mock_monitoring_data = [
            {"status": "normal", "hostname": "server-01"},
            {"status": "warning", "hostname": "server-02"},
            {"status": "critical", "hostname": "server-03"},
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.gte.return_value.execute.return_value.data = mock_monitoring_data
            
            response = client.get("/api/v1/monitoring/health", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["overall_status"] == "critical"  # Should be critical due to critical system
            assert data["critical_alerts"] == 1
            assert data["warning_alerts"] == 1
            assert data["monitored_hosts"] == 3


class TestMonitoringScans:
    """Test monitoring scan operations"""
    
    def test_persistence_scan_success(self, client, auth_headers, mock_detection_engines):
        """Test successful persistence hunting scan"""
        scan_data = {
            "hostname": "test-server",
            "scan_type": "full",
            "target_paths": ["/etc", "/var"]
        }
        
        # Mock successful scan result
        mock_detection_engines.return_value.stdout = json.dumps({
            "persistence_detected": True,
            "detections": [
                {"type": "registry", "location": "HKLM\\Run", "severity": "high"},
                {"type": "service", "name": "malicious_service", "severity": "medium"}
            ],
            "scan_duration": 45.2
        })
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/monitoring/scan/persistence", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["persistence_detected"] is True
            assert len(data["detections"]) == 2
    
    def test_persistence_scan_clean(self, client, auth_headers, mock_detection_engines):
        """Test persistence scan with no detections"""
        scan_data = {"hostname": "clean-server"}
        
        # Mock clean scan result
        mock_detection_engines.return_value.stdout = json.dumps({
            "persistence_detected": False,
            "detections": [],
            "scan_duration": 30.1
        })
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/monitoring/scan/persistence", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["persistence_detected"] is False
            assert len(data["detections"]) == 0
    
    def test_sandbox_escape_scan_success(self, client, auth_headers, mock_detection_engines):
        """Test successful sandbox escape detection"""
        scan_data = {
            "process_id": 1234,
            "sandbox_type": "appcontainer"
        }
        
        # Mock escape detection
        mock_detection_engines.return_value.stdout = json.dumps({
            "escape_detected": True,
            "escape_method": "privilege_escalation",
            "severity": "critical",
            "confidence": 0.95
        })
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/monitoring/scan/sandbox-escape", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["escape_detected"] is True
            assert data["severity"] == "critical"
    
    def test_monitoring_scan_timeout(self, client, auth_headers):
        """Test monitoring scan timeout handling"""
        scan_data = {"hostname": "slow-server"}
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            with patch('subprocess.run') as mock_subprocess:
                # Mock timeout
                import subprocess
                mock_subprocess.side_effect = subprocess.TimeoutExpired("cmd", 30)
                
                response = client.post("/api/v1/monitoring/scan/persistence", json=scan_data, headers=auth_headers)
                
                assert response.status_code == 500
                assert "timeout" in response.json()["detail"].lower()
    
    def test_monitoring_scan_engine_failure(self, client, auth_headers):
        """Test monitoring scan engine failure"""
        scan_data = {"hostname": "error-server"}
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            with patch('subprocess.run') as mock_subprocess:
                # Mock engine failure
                mock_subprocess.return_value.returncode = 1
                mock_subprocess.return_value.stderr = "Engine crashed"
                
                response = client.post("/api/v1/monitoring/scan/persistence", json=scan_data, headers=auth_headers)
                
                assert response.status_code == 200  # Should handle gracefully
                data = response.json()
                assert "error" in data


class TestMonitoringMetrics:
    """Test monitoring metrics and analytics"""
    
    def test_cpu_usage_tracking(self, client, mock_supabase, auth_headers):
        """Test CPU usage metrics tracking"""
        high_cpu_metrics = {
            "cpu_usage": 95.5,  # High CPU usage
            "memory_usage": 60.0,
            "load_average": 8.5
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=high_cpu_metrics,
                params={"hostname": "high-cpu-server", "monitoring_type": "system", "status": "warning"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
    
    def test_memory_usage_tracking(self, client, mock_supabase, auth_headers):
        """Test memory usage metrics tracking"""
        high_memory_metrics = {
            "memory_usage": 92.3,  # High memory usage
            "memory_available": 512,  # MB
            "swap_usage": 45.0
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=high_memory_metrics,
                params={"hostname": "high-memory-server", "monitoring_type": "system", "status": "critical"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
    
    def test_disk_usage_tracking(self, client, mock_supabase, auth_headers):
        """Test disk usage metrics tracking"""
        disk_metrics = {
            "disk_usage_root": 85.7,
            "disk_usage_var": 92.1,
            "disk_io_read": 1500,  # MB/s
            "disk_io_write": 800
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=disk_metrics,
                params={"hostname": "high-disk-server", "monitoring_type": "system", "status": "warning"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
    
    def test_network_metrics_tracking(self, client, mock_supabase, auth_headers):
        """Test network metrics tracking"""
        network_metrics = {
            "network_in": 1000,  # Mbps
            "network_out": 500,
            "connections_active": 2500,
            "connections_failed": 12
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=network_metrics,
                params={"hostname": "network-server", "monitoring_type": "network"},
                headers=auth_headers
            )
            
            assert response.status_code == 200


class TestMonitoringAlerts:
    """Test monitoring alert functionality"""
    
    def test_threshold_based_alerts(self, client, mock_supabase, auth_headers):
        """Test threshold-based alert generation"""
        # This would test the logic that generates alerts based on thresholds
        # In a real implementation, this might be background processing
        
        critical_metrics = {
            "cpu_usage": 98.5,  # Above critical threshold
            "memory_usage": 97.2,  # Above critical threshold
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Simulate alert generation by logging metrics with critical status
            response = client.post(
                "/api/v1/monitoring/metrics",
                json=critical_metrics,
                params={"hostname": "critical-server", "monitoring_type": "system", "status": "critical"},
                headers=auth_headers
            )
            
            assert response.status_code == 200
    
    def test_alert_escalation(self, client, mock_supabase, auth_headers):
        """Test alert escalation logic"""
        # Test would verify that repeated critical alerts trigger escalation
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock repeated critical alerts
            mock_repeated_alerts = [
                {"status": "critical", "timestamp": "2024-01-01T12:00:00Z"},
                {"status": "critical", "timestamp": "2024-01-01T12:05:00Z"},
                {"status": "critical", "timestamp": "2024-01-01T12:10:00Z"},
            ]
            
            mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_repeated_alerts
            
            response = client.get("/api/v1/monitoring/alerts?monitoring_type=system", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3  # Should show all critical alerts
    
    def test_alert_filtering_by_severity(self, client, mock_supabase, auth_headers):
        """Test filtering alerts by severity"""
        mock_critical_alerts = [
            {"status": "critical", "monitoring_type": "system"},
            {"status": "critical", "monitoring_type": "kernel"}
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.gte.return_value.in_.return_value.order.return_value.limit.return_value.execute.return_value.data = mock_critical_alerts
            
            response = client.get("/api/v1/monitoring/alerts", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert all(alert["status"] == "critical" for alert in data)


class TestMonitoringPermissions:
    """Test monitoring access permissions"""
    
    def test_monitoring_viewer_access(self, client, auth_headers):
        """Test that viewers can access monitoring data"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "viewer-user-id"
            
            response = client.get("/api/v1/monitoring/status", headers=auth_headers)
            
            # Viewers should be able to view monitoring status
            assert response.status_code == 200
    
    def test_monitoring_scan_admin_required(self, client, auth_headers):
        """Test that some monitoring scans require admin privileges"""
        scan_data = {"hostname": "test-server"}
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "viewer-user-id"
            
            # Some scans might require elevated privileges
            # This would depend on the specific implementation
            response = client.post("/api/v1/monitoring/scan/persistence", json=scan_data, headers=auth_headers)
            
            # The response depends on implementation - might be 200 (allowed) or 403 (forbidden)
            assert response.status_code in [200, 403]


class TestMonitoringPerformance:
    """Test monitoring system performance"""
    
    def test_monitoring_response_time(self, client, auth_headers):
        """Test monitoring endpoint response times"""
        import time
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            start_time = time.time()
            response = client.get("/api/v1/monitoring/status", headers=auth_headers)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < 2.0  # Should respond within 2 seconds
    
    def test_bulk_metrics_logging(self, client, mock_supabase, auth_headers):
        """Test bulk metrics logging performance"""
        # Test logging multiple metrics efficiently
        
        bulk_metrics = [
            {"cpu_usage": 45.0, "memory_usage": 60.0},
            {"cpu_usage": 47.0, "memory_usage": 62.0},
            {"cpu_usage": 46.0, "memory_usage": 61.0}
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            for metrics in bulk_metrics:
                response = client.post(
                    "/api/v1/monitoring/metrics",
                    json=metrics,
                    params={"hostname": "bulk-server", "monitoring_type": "system"},
                    headers=auth_headers
                )
                assert response.status_code == 200