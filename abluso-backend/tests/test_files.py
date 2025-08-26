import pytest
from unittest.mock import Mock, patch, AsyncMock, mock_open
from fastapi.testclient import TestClient
from fastapi import UploadFile
import io
from datetime import datetime
from pathlib import Path

from tests.conftest import create_mock_file_metadata


class TestFileUpload:
    """Test file upload functionality"""
    
    def test_upload_threat_sample_success(self, client, mock_supabase, auth_headers):
        """Test successful threat sample upload"""
        # Mock file content
        file_content = b"sample malware content"
        file_data = {
            "file": ("malware.exe", file_content, "application/octet-stream")
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file storage and database operations
            with patch('app.services.file_service.FileStorageService.save_file') as mock_save, \
                 patch('app.services.background_tasks.celery_app.send_task') as mock_task:
                
                mock_save.return_value = Path("/storage/threat_samples/file123.exe")
                mock_task.return_value = Mock(id="task-123")
                
                # Mock database operations
                mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []  # No duplicates
                mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                    create_mock_file_metadata("file-123", "test-user-id")
                ]
                
                response = client.post("/api/v1/files/upload/threat-sample", files=file_data, headers=auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "uploaded"
                assert "file_id" in data
    
    def test_upload_duplicate_file(self, client, mock_supabase, auth_headers):
        """Test upload of duplicate file"""
        file_content = b"sample content"
        file_data = {
            "file": ("sample.txt", file_content, "text/plain")
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock existing file with same hash
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                create_mock_file_metadata("existing-file-id", "test-user-id")
            ]
            
            response = client.post("/api/v1/files/upload/threat-sample", files=file_data, headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "duplicate"
    
    def test_upload_config_file_success(self, client, mock_supabase, auth_headers):
        """Test successful config file upload"""
        config_content = b'{"detection_enabled": true, "scan_timeout": 300}'
        file_data = {
            "file": ("engine_config.json", config_content, "application/json")
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            with patch('app.services.file_service.FileStorageService.save_file') as mock_save, \
                 patch('app.services.file_service.FileValidationService.validate_config_file') as mock_validate:
                
                mock_save.return_value = Path("/storage/configs/config123.json")
                mock_validate.return_value = {"valid": True, "format": "json"}
                
                mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                    create_mock_file_metadata("config-123", "test-user-id", file_type="config")
                ]
                
                response = client.post(
                    "/api/v1/files/upload/config?config_type=engine_config", 
                    files=file_data, 
                    headers=auth_headers
                )
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "uploaded"
    
    def test_upload_file_too_large(self, client, auth_headers):
        """Test upload rejection for oversized file"""
        # Create a mock large file
        large_content = b"x" * (101 * 1024 * 1024)  # 101MB, over the limit
        file_data = {
            "file": ("large_file.exe", large_content, "application/octet-stream")
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/files/upload/threat-sample", files=file_data, headers=auth_headers)
            
            assert response.status_code == 400
            assert "File too large" in response.json()["detail"]
    
    def test_upload_invalid_file_type(self, client, auth_headers):
        """Test upload rejection for invalid file type"""
        file_content = b"some content"
        file_data = {
            "file": ("script.vbs", file_content, "text/plain")  # .vbs not allowed for threat samples
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            response = client.post("/api/v1/files/upload/threat-sample", files=file_data, headers=auth_headers)
            
            assert response.status_code == 400
            assert "File type not allowed" in response.json()["detail"]
    
    def test_bulk_upload_success(self, client, mock_supabase, auth_headers):
        """Test successful bulk file upload"""
        files_data = [
            ("files", ("file1.txt", b"content1", "text/plain")),
            ("files", ("file2.txt", b"content2", "text/plain"))
        ]
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            with patch('app.services.file_service.FileStorageService.save_file') as mock_save:
                mock_save.side_effect = [
                    Path("/storage/threat_samples/file1.txt"),
                    Path("/storage/threat_samples/file2.txt")
                ]
                
                mock_supabase.table.return_value.insert.return_value.execute.return_value.data = [
                    create_mock_file_metadata("file-1", "test-user-id")
                ]
                
                response = client.post("/api/v1/files/upload/bulk", files=files_data, headers=auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert len(data) == 2
                assert all(result["status"] in ["uploaded", "failed"] for result in data)


class TestFileDownload:
    """Test file download functionality"""
    
    def test_download_file_success(self, client, mock_supabase, auth_headers):
        """Test successful file download"""
        file_id = "test-file-id"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file metadata
            file_metadata = create_mock_file_metadata(file_id, "test-user-id")
            file_metadata["file_path"] = "/storage/test_file.txt"
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [file_metadata]
            
            # Mock file activity logging
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('pathlib.Path.exists') as mock_exists:
                mock_exists.return_value = True
                
                with patch('fastapi.responses.FileResponse') as mock_file_response:
                    mock_file_response.return_value = Mock()
                    
                    response = client.get(f"/api/v1/files/download/{file_id}", headers=auth_headers)
                    
                    assert response.status_code == 200
    
    def test_download_file_not_found(self, client, mock_supabase, auth_headers):
        """Test download of non-existent file"""
        file_id = "non-existent-file"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
            
            response = client.get(f"/api/v1/files/download/{file_id}", headers=auth_headers)
            
            assert response.status_code == 404
    
    def test_download_access_denied(self, client, mock_supabase, auth_headers):
        """Test download access denied for other user's file"""
        file_id = "other-user-file"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file owned by different user
            file_metadata = create_mock_file_metadata(file_id, "other-user-id")
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [file_metadata]
            
            # Mock non-admin user
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [
                {"role": "viewer"}
            ]
            
            response = client.get(f"/api/v1/files/download/{file_id}", headers=auth_headers)
            
            assert response.status_code == 403
    
    def test_bulk_download_success(self, client, mock_supabase, auth_headers):
        """Test successful bulk download"""
        request_data = {
            "file_ids": ["file-1", "file-2"]
        }
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file metadata
            files_metadata = [
                create_mock_file_metadata("file-1", "test-user-id"),
                create_mock_file_metadata("file-2", "test-user-id")
            ]
            for i, file_data in enumerate(files_metadata):
                file_data["file_path"] = f"/storage/file_{i+1}.txt"
                file_data["original_filename"] = f"file_{i+1}.txt"
            
            mock_supabase.table.return_value.select.return_value.in_.return_value.execute.return_value.data = files_metadata
            
            # Mock file activity logging
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('pathlib.Path.exists') as mock_exists, \
                 patch('zipfile.ZipFile') as mock_zip, \
                 patch('io.BytesIO') as mock_bytesio:
                
                mock_exists.return_value = True
                mock_zip_instance = Mock()
                mock_zip.return_value.__enter__.return_value = mock_zip_instance
                mock_bytesio.return_value = io.BytesIO(b"zip content")
                
                response = client.post("/api/v1/files/download/bulk", json=request_data, headers=auth_headers)
                
                assert response.status_code == 200


class TestFileManagement:
    """Test file management operations"""
    
    def test_list_files_success(self, client, mock_supabase, auth_headers):
        """Test successful file listing"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file list
            files_data = [
                create_mock_file_metadata("file-1", "test-user-id"),
                create_mock_file_metadata("file-2", "test-user-id")
            ]
            
            mock_supabase.table.return_value.select.return_value.eq.return_value.order.return_value.range.return_value.execute.return_value.data = files_data
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.count = len(files_data)
            
            response = client.get("/api/v1/files/list", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["files"]) == 2
            assert data["total"] == 2
    
    def test_list_files_with_filters(self, client, mock_supabase, auth_headers):
        """Test file listing with type filter"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock filtered file list
            config_files = [
                create_mock_file_metadata("config-1", "test-user-id", file_type="config")
            ]
            
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.order.return_value.range.return_value.execute.return_value.data = config_files
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.execute.return_value.count = 1
            
            response = client.get("/api/v1/files/list?file_type=config", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert len(data["files"]) == 1
            assert data["files"][0]["file_type"] == "config"
    
    def test_delete_file_success(self, client, mock_supabase, auth_headers):
        """Test successful file deletion"""
        file_id = "test-file-id"
        
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock file metadata
            file_metadata = create_mock_file_metadata(file_id, "test-user-id")
            file_metadata["file_path"] = "/storage/test_file.txt"
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [file_metadata]
            
            # Mock successful update (soft delete)
            mock_supabase.table.return_value.update.return_value.eq.return_value.execute.return_value = Mock()
            
            # Mock file activity logging
            mock_supabase.table.return_value.insert.return_value.execute.return_value = Mock()
            
            with patch('app.services.file_service.FileStorageService.delete_file') as mock_delete, \
                 patch('pathlib.Path.exists') as mock_exists:
                
                mock_exists.return_value = True
                mock_delete.return_value = True
                
                response = client.delete(f"/api/v1/files/delete/{file_id}", headers=auth_headers)
                
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "deleted"
    
    def test_get_file_stats(self, client, mock_supabase, auth_headers):
        """Test getting file statistics"""
        with patch('app.api.auth.router.verify_access_token') as mock_verify:
            mock_verify.return_value = "test-user-id"
            
            # Mock total file count
            mock_supabase.table.return_value.select.return_value.eq.return_value.execute.return_value.count = 10
            
            # Mock type-specific counts
            mock_supabase.table.return_value.select.return_value.eq.return_value.eq.return_value.execute.return_value.count = 5
            
            # Mock file size data
            mock_supabase.table.return_value.select.return_value.eq.return_value.neq.return_value.execute.return_value.data = [
                {"file_size": 1024}, {"file_size": 2048}, {"file_size": 512}
            ]
            
            response = client.get("/api/v1/files/stats", headers=auth_headers)
            
            assert response.status_code == 200
            data = response.json()
            assert "total_files" in data
            assert "files_by_type" in data
            assert "total_storage_bytes" in data


class TestFileValidation:
    """Test file validation functionality"""
    
    @pytest.mark.asyncio
    async def test_config_file_validation_json(self):
        """Test JSON config file validation"""
        from app.services.file_service import FileValidationService
        
        validator = FileValidationService()
        json_content = b'{"enabled": true, "timeout": 300}'
        
        result = await validator.validate_config_file(json_content, '.json')
        
        assert result["valid"] is True
        assert result["format"] == "json"
        assert result["data"]["enabled"] is True
    
    @pytest.mark.asyncio
    async def test_config_file_validation_yaml(self):
        """Test YAML config file validation"""
        from app.services.file_service import FileValidationService
        
        validator = FileValidationService()
        yaml_content = b'enabled: true\ntimeout: 300\n'
        
        result = await validator.validate_config_file(yaml_content, '.yaml')
        
        assert result["valid"] is True
        assert result["format"] == "yaml"
        assert result["data"]["enabled"] is True
    
    @pytest.mark.asyncio
    async def test_malware_detection_basic(self):
        """Test basic malware detection"""
        from app.services.file_service import FileValidationService
        
        validator = FileValidationService()
        suspicious_content = b'<script>alert("xss")</script>'
        
        result = validator.is_potentially_malicious(suspicious_content, "test.html")
        
        assert result["is_suspicious"] is True
        assert len(result["indicators"]) > 0


class TestFileStorage:
    """Test file storage operations"""
    
    @pytest.mark.asyncio
    async def test_save_file_success(self):
        """Test successful file saving"""
        from app.services.file_service import FileStorageService
        
        with patch('pathlib.Path.mkdir'), \
             patch('aiofiles.open', mock_open()) as mock_file, \
             patch('os.chmod'):
            
            storage = FileStorageService()
            file_content = b"test content"
            filename = "test_file.txt"
            category = "test_category"
            
            result = await storage.save_file(file_content, filename, category)
            
            assert isinstance(result, Path)
            assert filename in str(result)
    
    @pytest.mark.asyncio
    async def test_delete_file_success(self):
        """Test successful file deletion"""
        from app.services.file_service import FileStorageService
        
        with patch('pathlib.Path.exists') as mock_exists, \
             patch('pathlib.Path.unlink') as mock_unlink:
            
            mock_exists.return_value = True
            
            storage = FileStorageService()
            result = await storage.delete_file("/test/path/file.txt")
            
            assert result is True
            mock_unlink.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_quarantine_file(self):
        """Test file quarantine operation"""
        from app.services.file_service import FileStorageService
        
        with patch('pathlib.Path.exists') as mock_exists, \
             patch('shutil.move') as mock_move:
            
            mock_exists.return_value = False  # Destination doesn't exist
            
            storage = FileStorageService()
            source_path = Path("/storage/threat_samples/malware.exe")
            
            result = await storage.quarantine_file(source_path)
            
            assert "quarantine" in str(result)
            mock_move.assert_called_once()


class TestFileScanService:
    """Test file scanning functionality"""
    
    @pytest.mark.asyncio
    async def test_scan_file_clean(self):
        """Test scanning clean file"""
        from app.services.file_service import FileScanService
        
        with patch('aiofiles.open', mock_open(read_data=b"clean file content")):
            scanner = FileScanService()
            file_path = Path("/storage/test_file.txt")
            file_metadata = {"id": "file-123", "original_filename": "test.txt", "file_hash": "abc123"}
            
            result = await scanner.scan_file(file_path, file_metadata)
            
            assert result["overall_status"] in ["clean", "suspicious"]
            assert "scan_timestamp" in result
    
    @pytest.mark.asyncio
    async def test_scan_file_with_threats(self):
        """Test scanning file with potential threats"""
        from app.services.file_service import FileScanService
        
        suspicious_content = b'<script>alert("malicious")</script>'
        
        with patch('aiofiles.open', mock_open(read_data=suspicious_content)):
            scanner = FileScanService()
            file_path = Path("/storage/test_file.html")
            file_metadata = {"id": "file-123", "original_filename": "test.html", "file_hash": "abc123"}
            
            result = await scanner.scan_file(file_path, file_metadata)
            
            assert result["overall_status"] == "suspicious"
            assert len(result["threats_detected"]) > 0