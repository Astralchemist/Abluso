import os
import json
import yaml
import hashlib
import mimetypes
import aiofiles
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import xml.etree.ElementTree as ET
from datetime import datetime
import configparser
import shutil
import asyncio

from app.core.config import get_settings
from app.core.exceptions import AbluSOException

settings = get_settings()


class FileStorageService:
    """Service for managing file storage operations"""
    
    def __init__(self):
        self.base_storage_path = Path(settings.FILE_STORAGE_PATH)
        self.ensure_storage_directories()
    
    def ensure_storage_directories(self):
        """Ensure all storage directories exist"""
        directories = [
            "threat_samples",
            "configs", 
            "reports",
            "backups",
            "quarantine",
            "temp"
        ]
        
        for directory in directories:
            dir_path = self.base_storage_path / directory
            dir_path.mkdir(parents=True, exist_ok=True)
    
    async def save_file(self, file_content: bytes, filename: str, category: str) -> Path:
        """Save file to storage and return the path"""
        try:
            # Create category directory if it doesn't exist
            category_path = self.base_storage_path / category
            category_path.mkdir(parents=True, exist_ok=True)
            
            # Generate full file path
            file_path = category_path / filename
            
            # Ensure filename is unique
            counter = 1
            original_path = file_path
            while file_path.exists():
                stem = original_path.stem
                suffix = original_path.suffix
                file_path = category_path / f"{stem}_{counter}{suffix}"
                counter += 1
            
            # Write file asynchronously
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            # Set appropriate permissions
            os.chmod(file_path, 0o644)
            
            return file_path
            
        except Exception as e:
            raise AbluSOException(f"Failed to save file: {str(e)}")
    
    async def delete_file(self, file_path: Union[str, Path]) -> bool:
        """Delete file from storage"""
        try:
            file_path = Path(file_path)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except Exception as e:
            raise AbluSOException(f"Failed to delete file: {str(e)}")
    
    async def move_file(self, source_path: Union[str, Path], destination_path: Union[str, Path]) -> Path:
        """Move file from source to destination"""
        try:
            source_path = Path(source_path)
            destination_path = Path(destination_path)
            
            # Ensure destination directory exists
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Move file
            shutil.move(str(source_path), str(destination_path))
            
            return destination_path
            
        except Exception as e:
            raise AbluSOException(f"Failed to move file: {str(e)}")
    
    async def copy_file(self, source_path: Union[str, Path], destination_path: Union[str, Path]) -> Path:
        """Copy file from source to destination"""
        try:
            source_path = Path(source_path)
            destination_path = Path(destination_path)
            
            # Ensure destination directory exists
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Copy file
            shutil.copy2(str(source_path), str(destination_path))
            
            return destination_path
            
        except Exception as e:
            raise AbluSOException(f"Failed to copy file: {str(e)}")
    
    async def quarantine_file(self, file_path: Union[str, Path]) -> Path:
        """Move file to quarantine directory"""
        try:
            file_path = Path(file_path)
            quarantine_path = self.base_storage_path / "quarantine" / file_path.name
            
            # Ensure unique filename in quarantine
            counter = 1
            original_quarantine_path = quarantine_path
            while quarantine_path.exists():
                stem = original_quarantine_path.stem
                suffix = original_quarantine_path.suffix
                quarantine_path = self.base_storage_path / "quarantine" / f"{stem}_quarantined_{counter}{suffix}"
                counter += 1
            
            return await self.move_file(file_path, quarantine_path)
            
        except Exception as e:
            raise AbluSOException(f"Failed to quarantine file: {str(e)}")
    
    def get_file_info(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Get file information"""
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                raise AbluSOException("File not found")
            
            stat = file_path.stat()
            
            return {
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime),
                "modified": datetime.fromtimestamp(stat.st_mtime),
                "mime_type": mimetypes.guess_type(str(file_path))[0],
                "extension": file_path.suffix,
                "is_file": file_path.is_file(),
                "is_directory": file_path.is_dir()
            }
            
        except Exception as e:
            raise AbluSOException(f"Failed to get file info: {str(e)}")
    
    async def calculate_file_hash(self, file_path: Union[str, Path], algorithm: str = "sha256") -> str:
        """Calculate file hash"""
        try:
            file_path = Path(file_path)
            
            if algorithm == "sha256":
                hasher = hashlib.sha256()
            elif algorithm == "md5":
                hasher = hashlib.md5()
            elif algorithm == "sha1":
                hasher = hashlib.sha1()
            else:
                raise ValueError(f"Unsupported hash algorithm: {algorithm}")
            
            async with aiofiles.open(file_path, 'rb') as f:
                while chunk := await f.read(8192):
                    hasher.update(chunk)
            
            return hasher.hexdigest()
            
        except Exception as e:
            raise AbluSOException(f"Failed to calculate file hash: {str(e)}")


class FileValidationService:
    """Service for validating file contents"""
    
    def __init__(self):
        self.max_config_size = 10 * 1024 * 1024  # 10MB for config files
    
    async def validate_config_file(self, file_content: bytes, file_extension: str) -> Dict[str, Any]:
        """Validate configuration file content"""
        try:
            if len(file_content) > self.max_config_size:
                raise AbluSOException("Configuration file too large")
            
            content_str = file_content.decode('utf-8')
            
            if file_extension in ['.json']:
                return await self._validate_json(content_str)
            elif file_extension in ['.yaml', '.yml']:
                return await self._validate_yaml(content_str)
            elif file_extension in ['.xml']:
                return await self._validate_xml(content_str)
            elif file_extension in ['.ini', '.conf', '.cfg']:
                return await self._validate_ini(content_str)
            elif file_extension in ['.txt']:
                return {"valid": True, "content": content_str}
            else:
                raise AbluSOException(f"Unsupported configuration file type: {file_extension}")
                
        except UnicodeDecodeError:
            raise AbluSOException("Invalid file encoding. Expected UTF-8")
        except Exception as e:
            raise AbluSOException(f"Configuration validation failed: {str(e)}")
    
    async def _validate_json(self, content: str) -> Dict[str, Any]:
        """Validate JSON configuration"""
        try:
            parsed_data = json.loads(content)
            return {
                "valid": True,
                "format": "json",
                "data": parsed_data,
                "size": len(content)
            }
        except json.JSONDecodeError as e:
            raise AbluSOException(f"Invalid JSON format: {str(e)}")
    
    async def _validate_yaml(self, content: str) -> Dict[str, Any]:
        """Validate YAML configuration"""
        try:
            parsed_data = yaml.safe_load(content)
            return {
                "valid": True,
                "format": "yaml",
                "data": parsed_data,
                "size": len(content)
            }
        except yaml.YAMLError as e:
            raise AbluSOException(f"Invalid YAML format: {str(e)}")
    
    async def _validate_xml(self, content: str) -> Dict[str, Any]:
        """Validate XML configuration"""
        try:
            root = ET.fromstring(content)
            return {
                "valid": True,
                "format": "xml",
                "root_tag": root.tag,
                "size": len(content)
            }
        except ET.ParseError as e:
            raise AbluSOException(f"Invalid XML format: {str(e)}")
    
    async def _validate_ini(self, content: str) -> Dict[str, Any]:
        """Validate INI configuration"""
        try:
            config = configparser.ConfigParser()
            config.read_string(content)
            
            sections = {}
            for section_name in config.sections():
                sections[section_name] = dict(config[section_name])
            
            return {
                "valid": True,
                "format": "ini",
                "sections": sections,
                "size": len(content)
            }
        except configparser.Error as e:
            raise AbluSOException(f"Invalid INI format: {str(e)}")
    
    def is_potentially_malicious(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Basic malware detection for uploaded files"""
        try:
            # Check file size (suspiciously small or large files)
            file_size = len(file_content)
            suspicious_indicators = []
            
            if file_size < 10:  # Very small files
                suspicious_indicators.append("Unusually small file size")
            elif file_size > 100 * 1024 * 1024:  # Very large files
                suspicious_indicators.append("Unusually large file size")
            
            # Check for common malware signatures (basic patterns)
            suspicious_strings = [
                b'eval(',
                b'exec(',
                b'system(',
                b'shell_exec',
                b'passthru',
                b'<script',
                b'javascript:',
                b'onload=',
                b'onerror=',
                b'\\x90\\x90',  # NOP sled
                b'MZ',  # PE header
            ]
            
            for pattern in suspicious_strings:
                if pattern in file_content:
                    suspicious_indicators.append(f"Contains suspicious pattern: {pattern.decode('utf-8', errors='ignore')}")
            
            # Check filename for suspicious patterns
            suspicious_extensions = ['.exe', '.scr', '.bat', '.cmd', '.com', '.pif', '.vbs', '.js']
            if any(filename.lower().endswith(ext) for ext in suspicious_extensions):
                suspicious_indicators.append("Suspicious file extension")
            
            return {
                "is_suspicious": len(suspicious_indicators) > 0,
                "indicators": suspicious_indicators,
                "risk_level": "high" if len(suspicious_indicators) > 2 else "medium" if suspicious_indicators else "low"
            }
            
        except Exception as e:
            return {
                "is_suspicious": True,
                "indicators": [f"Analysis failed: {str(e)}"],
                "risk_level": "unknown"
            }


class FileCompressionService:
    """Service for file compression and archival"""
    
    def __init__(self):
        self.temp_dir = Path(settings.FILE_STORAGE_PATH) / "temp"
        self.temp_dir.mkdir(exist_ok=True)
    
    async def create_archive(self, file_paths: List[Path], archive_name: str, format: str = "zip") -> Path:
        """Create archive from multiple files"""
        try:
            import zipfile
            import tarfile
            
            archive_path = self.temp_dir / f"{archive_name}.{format}"
            
            if format == "zip":
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as archive:
                    for file_path in file_paths:
                        if file_path.exists():
                            archive.write(file_path, file_path.name)
            
            elif format in ["tar", "tar.gz", "tgz"]:
                mode = "w:gz" if format in ["tar.gz", "tgz"] else "w"
                with tarfile.open(archive_path, mode) as archive:
                    for file_path in file_paths:
                        if file_path.exists():
                            archive.add(file_path, file_path.name)
            
            else:
                raise AbluSOException(f"Unsupported archive format: {format}")
            
            return archive_path
            
        except Exception as e:
            raise AbluSOException(f"Failed to create archive: {str(e)}")
    
    async def extract_archive(self, archive_path: Path, extract_dir: Optional[Path] = None) -> List[Path]:
        """Extract files from archive"""
        try:
            import zipfile
            import tarfile
            
            if extract_dir is None:
                extract_dir = self.temp_dir / f"extract_{archive_path.stem}"
            
            extract_dir.mkdir(exist_ok=True, parents=True)
            extracted_files = []
            
            if archive_path.suffix == '.zip':
                with zipfile.ZipFile(archive_path, 'r') as archive:
                    archive.extractall(extract_dir)
                    extracted_files = [extract_dir / name for name in archive.namelist()]
            
            elif archive_path.suffix in ['.tar', '.gz', '.tgz']:
                with tarfile.open(archive_path, 'r:*') as archive:
                    archive.extractall(extract_dir)
                    extracted_files = [extract_dir / member.name for member in archive.getmembers()]
            
            return extracted_files
            
        except Exception as e:
            raise AbluSOException(f"Failed to extract archive: {str(e)}")
    
    async def cleanup_temp_files(self, max_age_hours: int = 24):
        """Clean up temporary files older than specified hours"""
        try:
            current_time = datetime.now()
            
            for file_path in self.temp_dir.rglob("*"):
                if file_path.is_file():
                    file_age = current_time - datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_age.total_seconds() > max_age_hours * 3600:
                        file_path.unlink()
                        
        except Exception as e:
            # Log error but don't raise exception for cleanup operations
            print(f"Cleanup warning: {str(e)}")


class FileScanService:
    """Service for scanning uploaded files for threats"""
    
    def __init__(self):
        self.quarantine_service = FileStorageService()
        self.validation_service = FileValidationService()
    
    async def scan_file(self, file_path: Path, file_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Perform comprehensive file scan"""
        try:
            scan_results = {
                "file_id": file_metadata.get("id"),
                "scan_timestamp": datetime.utcnow().isoformat(),
                "scan_engines": [],
                "threats_detected": [],
                "overall_status": "clean",
                "risk_level": "low"
            }
            
            # Read file content for analysis
            async with aiofiles.open(file_path, 'rb') as f:
                file_content = await f.read()
            
            # Basic malware detection
            malware_result = self.validation_service.is_potentially_malicious(
                file_content, file_metadata.get("original_filename", "")
            )
            
            scan_results["scan_engines"].append("basic_malware_detector")
            
            if malware_result["is_suspicious"]:
                scan_results["threats_detected"].extend(malware_result["indicators"])
                scan_results["overall_status"] = "suspicious"
                scan_results["risk_level"] = malware_result["risk_level"]
            
            # File integrity check
            calculated_hash = hashlib.sha256(file_content).hexdigest()
            expected_hash = file_metadata.get("file_hash")
            
            if expected_hash and calculated_hash != expected_hash:
                scan_results["threats_detected"].append("File integrity check failed")
                scan_results["overall_status"] = "corrupted"
                scan_results["risk_level"] = "high"
            
            # If threats detected, quarantine the file
            if scan_results["overall_status"] in ["suspicious", "infected"]:
                quarantine_path = await self.quarantine_service.quarantine_file(file_path)
                scan_results["quarantine_path"] = str(quarantine_path)
            
            return scan_results
            
        except Exception as e:
            return {
                "file_id": file_metadata.get("id"),
                "scan_timestamp": datetime.utcnow().isoformat(),
                "scan_engines": ["error"],
                "threats_detected": [f"Scan failed: {str(e)}"],
                "overall_status": "error",
                "risk_level": "unknown"
            }