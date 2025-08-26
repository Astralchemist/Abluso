from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class FileType(str, Enum):
    threat_sample = "threat_sample"
    config = "config"
    report = "report"
    backup = "backup"


class FileStatus(str, Enum):
    uploaded = "uploaded"
    scanning = "scanning"
    clean = "clean"
    infected = "infected"
    quarantined = "quarantined"
    deleted = "deleted"
    failed = "failed"


class FileUploadResponse(BaseModel):
    """Response model for file upload operations"""
    file_id: str
    filename: str
    status: str
    message: Optional[str] = None
    file_size: Optional[int] = None
    file_hash: Optional[str] = None


class FileMetadata(BaseModel):
    """File metadata model"""
    id: str
    original_filename: str
    stored_filename: str
    file_path: str
    file_size: int
    file_hash: str
    mime_type: Optional[str]
    file_type: FileType
    config_type: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    uploaded_by: str
    uploaded_at: datetime
    status: FileStatus
    scan_result: Optional[Dict[str, Any]] = None
    deleted_at: Optional[datetime] = None
    deleted_by: Optional[str] = None


class FileListResponse(BaseModel):
    """Paginated file list response"""
    files: List[FileMetadata]
    total: int
    page: int
    limit: int
    total_pages: int


class DownloadRequest(BaseModel):
    """File download request"""
    file_id: str
    include_metadata: bool = False


class BulkDownloadRequest(BaseModel):
    """Bulk file download request"""
    file_ids: List[str]
    archive_name: Optional[str] = None
    
    @validator('file_ids')
    def validate_file_ids(cls, v):
        if not v:
            raise ValueError('At least one file ID is required')
        if len(v) > 50:
            raise ValueError('Maximum 50 files allowed for bulk download')
        return v


class FileShareRequest(BaseModel):
    """File sharing request"""
    file_id: str
    share_with_users: List[str]
    expires_at: Optional[datetime] = None
    permissions: List[str] = ["read"]  # read, download, delete
    
    @validator('permissions')
    def validate_permissions(cls, v):
        valid_permissions = {"read", "download", "delete"}
        for perm in v:
            if perm not in valid_permissions:
                raise ValueError(f'Invalid permission: {perm}')
        return v


class FileScanResult(BaseModel):
    """File scan result model"""
    file_id: str
    scan_engine: str
    scan_status: str  # completed, failed, in_progress
    threat_detected: bool
    threat_type: Optional[str] = None
    threat_level: Optional[str] = None
    scan_details: Optional[Dict[str, Any]] = None
    scanned_at: datetime


class FileActivityLog(BaseModel):
    """File activity log model"""
    id: str
    file_id: str
    user_id: str
    action: str  # upload, download, delete, share, scan
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime
    ip_address: Optional[str] = None


class FileStorageStats(BaseModel):
    """File storage statistics"""
    total_files: int
    files_by_type: Dict[str, int]
    total_storage_bytes: int
    total_storage_mb: float
    files_by_status: Dict[str, int]
    recent_uploads: List[FileMetadata]


class FileConfigValidation(BaseModel):
    """Configuration file validation result"""
    is_valid: bool
    validation_errors: List[str] = []
    warnings: List[str] = []
    parsed_config: Optional[Dict[str, Any]] = None


class ThreatSampleMetadata(BaseModel):
    """Extended metadata for threat samples"""
    file_id: str
    original_hash: str
    file_format: Optional[str] = None
    architecture: Optional[str] = None  # x86, x64, arm
    os_target: Optional[str] = None     # windows, linux, macos
    threat_family: Optional[str] = None
    detection_engines: List[str] = []
    analysis_status: str = "pending"  # pending, analyzing, completed, failed
    analysis_results: Optional[Dict[str, Any]] = None
    submitted_for_analysis: Optional[datetime] = None
    analysis_completed: Optional[datetime] = None


class ReportGenerationRequest(BaseModel):
    """Report generation request"""
    report_type: str  # threat_analysis, system_summary, audit_log
    file_ids: Optional[List[str]] = None
    date_range: Optional[Dict[str, datetime]] = None
    filters: Optional[Dict[str, Any]] = None
    format: str = "pdf"  # pdf, html, json, csv
    include_charts: bool = True
    
    @validator('report_type')
    def validate_report_type(cls, v):
        valid_types = {"threat_analysis", "system_summary", "audit_log", "detection_report"}
        if v not in valid_types:
            raise ValueError(f'Invalid report type: {v}')
        return v
    
    @validator('format')
    def validate_format(cls, v):
        valid_formats = {"pdf", "html", "json", "csv", "xlsx"}
        if v not in valid_formats:
            raise ValueError(f'Invalid format: {v}')
        return v


class FileQuarantineRequest(BaseModel):
    """File quarantine request"""
    file_id: str
    reason: str
    quarantine_duration: Optional[int] = None  # days, None for indefinite
    notify_user: bool = True


class FileRestoreRequest(BaseModel):
    """File restore from quarantine request"""
    file_id: str
    reason: str
    restore_original_location: bool = True


class BulkFileOperation(BaseModel):
    """Bulk file operation request"""
    file_ids: List[str]
    operation: str  # delete, quarantine, restore, tag, move
    parameters: Optional[Dict[str, Any]] = None
    
    @validator('file_ids')
    def validate_file_ids(cls, v):
        if not v:
            raise ValueError('At least one file ID is required')
        if len(v) > 100:
            raise ValueError('Maximum 100 files allowed for bulk operations')
        return v
    
    @validator('operation')
    def validate_operation(cls, v):
        valid_operations = {"delete", "quarantine", "restore", "tag", "move", "scan"}
        if v not in valid_operations:
            raise ValueError(f'Invalid operation: {v}')
        return v


class FileAccessControl(BaseModel):
    """File access control settings"""
    file_id: str
    owner_id: str
    access_level: str = "private"  # private, shared, public
    allowed_users: List[str] = []
    allowed_roles: List[str] = []
    expires_at: Optional[datetime] = None
    
    @validator('access_level')
    def validate_access_level(cls, v):
        valid_levels = {"private", "shared", "public"}
        if v not in valid_levels:
            raise ValueError(f'Invalid access level: {v}')
        return v


class FileVersionInfo(BaseModel):
    """File version information"""
    file_id: str
    version_number: int
    is_current: bool
    changes_description: Optional[str] = None
    created_by: str
    created_at: datetime
    file_size: int
    file_hash: str