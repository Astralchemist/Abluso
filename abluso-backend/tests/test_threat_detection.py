import pytest
from unittest.mock import Mock, patch
import json

from tests.conftest import create_mock_threat, TestData


class TestThreatDetectionEndpoints:
    """Test threat detection API endpoints"""
    
    def test_get_threats_success(self, client, mock_supabase, auth_headers):
        """Test successful retrieval of threats"""
        mock_threats = [
            create_mock_threat("threat-1", "critical", "detected"),
            create_mock_threat("threat-2", "high", "investigating"),
            create_mock_threat("threat-3", "medium", "resolved")
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.order.return_value.range.return_value.execute.return_value.data = mock_threats
            
            response = client.get("/api/v1/threats", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert data[0]["id"] == "threat-1"
    
    def test_get_threats_with_filters(self, client, mock_supabase, auth_headers):
        """Test threat retrieval with severity and status filters"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.order.return_value.range.return_value.execute.return_value.data = [
                create_mock_threat("threat-1", "critical", "detected")
            ]
            
            response = client.get(
                "/api/v1/threats?severity=critical&status=detected&limit=10&offset=0",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 1
            assert data[0]["severity"] == "critical"
            assert data[0]["status"] == "detected"
    
    def test_get_threat_by_id(self, client, mock_supabase, auth_headers):
        """Test retrieving specific threat by ID"""
        threat_id = "specific-threat-id"
        mock_threat = create_mock_threat(threat_id)
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [mock_threat]
            
            response = client.get(f"/api/v1/threats/{threat_id}", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == threat_id
    
    def test_get_threat_not_found(self, client, mock_supabase, auth_headers):
        """Test retrieving non-existent threat"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
            
            response = client.get("/api/v1/threats/non-existent-id", headers=auth_headers)
            
            assert response.status_code == 404
    
    def test_create_threat_success(self, client, mock_supabase, auth_headers, test_threat_data):
        """Test successful threat creation"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                create_mock_threat()
            ]
            
            response = client.post("/api/v1/threats", json=test_threat_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["title"] == test_threat_data["title"]
            assert data["severity"] == test_threat_data["severity"]
    
    def test_create_threat_invalid_data(self, client, auth_headers):
        """Test threat creation with invalid data"""
        invalid_data = {
            "title": "",  # Empty title
            "description": "Short",  # Too short description
            "category": "invalid_category",  # Invalid category
            "severity": "invalid_severity",  # Invalid severity
            "detection_engine": ""  # Empty engine name
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/threats", json=invalid_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_update_threat_success(self, client, mock_supabase, auth_headers):
        """Test successful threat update"""
        threat_id = "test-threat-id"
        update_data = {
            "status": "resolved",
            "notes": "False positive after investigation"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            updated_threat = create_mock_threat(threat_id, status="resolved")
            updated_threat["notes"] = update_data["notes"]
            mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value.data = [updated_threat]
            
            response = client.put(f"/api/v1/threats/{threat_id}", json=update_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "resolved"
            assert data["notes"] == update_data["notes"]


class TestScanEndpoints:
    """Test security scanning endpoints"""
    
    def test_exploit_chain_scan_success(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test successful exploit chain scan"""
        scan_data = TestData.SCAN_TARGETS["memory"]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/exploit-chain", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert data["status"] in ["threat_detected", "clean"]
    
    def test_exploit_chain_scan_threat_detected(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test exploit chain scan with threat detection"""
        scan_data = TestData.SCAN_TARGETS["memory"]
        
        # Mock threat detection
        mock_detection_engines.return_value.stdout = json.dumps({
            "threat_detected": True,
            "severity": "high",
            "description": "Exploit chain detected",
            "confidence": 0.95
        })
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                create_mock_threat()
            ]
            
            response = client.post("/api/v1/scan/exploit-chain", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "threat_detected"
            assert "threat_id" in data
            assert "details" in data
    
    def test_rop_chain_scan_success(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test successful ROP chain scan"""
        scan_data = TestData.SCAN_TARGETS["memory"]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/rop-chain", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
    
    def test_payload_analysis_scan(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test payload analysis scan"""
        scan_data = TestData.SCAN_TARGETS["file"]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/payload-analysis", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "status" in data
    
    def test_comprehensive_scan_success(self, client, mock_supabase, auth_headers, mock_detection_engines):
        """Test comprehensive scan across all engines"""
        scan_data = TestData.SCAN_TARGETS["system"]
        scan_data["target_data"]["hostname"] = "test-host"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/comprehensive", json=scan_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "completed"
            assert "threats_detected" in data
            assert "scan_results" in data
    
    def test_scan_invalid_target_data(self, client, auth_headers):
        """Test scan with invalid target data"""
        invalid_scan_data = {
            "target_type": "memory",
            "target_data": {},  # Empty target data
            "scan_options": {}
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/exploit-chain", json=invalid_scan_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_scan_malicious_input(self, client, auth_headers):
        """Test scan with potentially malicious input"""
        malicious_scan_data = {
            "target_type": "file",
            "target_data": {
                "file_path": "../../../etc/passwd"  # Path traversal attempt
            }
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/scan/exploit-chain", json=malicious_scan_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_scan_engine_failure(self, client, mock_supabase, auth_headers):
        """Test handling of detection engine failures"""
        scan_data = TestData.SCAN_TARGETS["memory"]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            with patch('subprocess.run') as mock_subprocess:
                # Mock engine failure
                mock_subprocess.return_value.returncode = 1
                mock_subprocess.return_value.stderr = "Engine error"
                
                response = client.post("/api/v1/scan/exploit-chain", json=scan_data, headers=auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "clean"  # Graceful degradation
                assert "error" in data["details"]


class TestThreatMetrics:
    """Test threat metrics and analytics endpoints"""
    
    def test_get_threat_metrics(self, client, mock_supabase, auth_headers):
        """Test retrieving threat metrics"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock various count queries
            mock_supabase.table.return_value.select.return_value.execute.return_value.count = 100
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.count = 25
            
            response = client.get("/api/v1/metrics", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_threats" in data
            assert "critical_threats" in data
            assert "high_threats" in data
            assert "detection_rate" in data
            assert "resolution_time_avg" in data
    
    def test_metrics_unauthorized(self, client):
        """Test metrics endpoint without authentication"""
        response = client.get("/api/v1/metrics")
        
        assert response.status_code == 401


class TestThreatValidation:
    """Test threat data validation and security"""
    
    def test_ip_address_validation(self, client, auth_headers):
        """Test IP address validation in threat data"""
        threat_data = {
            "title": "Test Threat",
            "description": "Test description for validation",
            "category": "exploit_chain",
            "severity": "medium",
            "source_ip": "256.256.256.256",  # Invalid IP
            "detection_engine": "test_engine"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/threats", json=threat_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_xss_protection_in_threat_data(self, client, auth_headers):
        """Test XSS protection in threat creation"""
        xss_threat_data = {
            "title": "<script>alert('xss')</script>",
            "description": "Test description <img src=x onerror=alert('xss')>",
            "category": "exploit_chain",
            "severity": "medium",
            "detection_engine": "test_engine"
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/threats", json=xss_threat_data, headers=auth_headers)
            
            assert response.status_code == 422
    
    def test_large_raw_data_handling(self, client, auth_headers):
        """Test handling of large raw data in threats"""
        large_raw_data = {"data": "x" * 100000}  # Very large data
        
        threat_data = {
            "title": "Test Threat",
            "description": "Test description with large raw data",
            "category": "exploit_chain",
            "severity": "medium",
            "detection_engine": "test_engine",
            "raw_data": large_raw_data
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/threats", json=threat_data, headers=auth_headers)
            
            assert response.status_code == 422