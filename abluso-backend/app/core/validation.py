from pydantic import BaseModel, Field, validator, root_validator
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import re
import ipaddress
from enum import Enum


class IPAddress(str):
    """Custom IP address type with validation"""
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not isinstance(v, str):
            raise ValueError("IP address must be a string")
        try:
            ipaddress.ip_address(v)
        except ValueError:
            raise ValueError("Invalid IP address format")
        return v


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScanTargetType(str, Enum):
    FILE = "file"
    PROCESS = "process"
    NETWORK = "network"
    MEMORY = "memory"
    SYSTEM = "system"


class BaseRequestModel(BaseModel):
    """Base model for all API requests with common validation"""
    
    class Config:
        # Prevent extra fields
        extra = "forbid"
        # Validate on assignment
        validate_assignment = True
        # Use enum values instead of names
        use_enum_values = True


class ScanRequest(BaseRequestModel):
    """Base model for scan requests"""
    target_type: ScanTargetType
    target_data: Dict[str, Any] = Field(..., min_items=1, max_items=50)
    scan_options: Optional[Dict[str, Any]] = Field(default={}, max_items=20)
    priority: Optional[SeverityLevel] = Field(default=SeverityLevel.MEDIUM)
    timeout: Optional[int] = Field(default=30, ge=1, le=300, description="Scan timeout in seconds")
    
    @validator("target_data")
    def validate_target_data(cls, v):
        """Validate target data based on requirements"""
        if not v:
            raise ValueError("Target data cannot be empty")
        
        # Check for required fields based on target type
        required_fields = {
            "file": ["file_path"],
            "process": ["process_id"],
            "network": ["target_ip"],
            "memory": ["process_id"],
            "system": ["hostname"]
        }
        
        # Validate each field for security
        for key, value in v.items():
            if isinstance(value, str):
                # Check for potential injection attacks
                if any(pattern in value.lower() for pattern in [
                    "../", "..\\", "<script", "javascript:", "eval(",
                    "exec(", "system(", "cmd.exe", "powershell"
                ]):
                    raise ValueError(f"Potentially malicious content in field: {key}")
                
                # Limit string length
                if len(value) > 1000:
                    raise ValueError(f"Field {key} exceeds maximum length")
        
        return v
    
    @validator("scan_options")
    def validate_scan_options(cls, v):
        """Validate scan options"""
        if not v:
            return {}
        
        # Validate option values
        for key, value in v.items():
            if isinstance(value, str) and len(value) > 500:
                raise ValueError(f"Scan option {key} value too long")
        
        return v


class ExploitChainScanRequest(ScanRequest):
    """Specific validation for exploit chain scanning"""
    target_type: ScanTargetType = Field(default=ScanTargetType.MEMORY)
    
    @root_validator
    def validate_exploit_chain_requirements(cls, values):
        target_data = values.get("target_data", {})
        target_type = values.get("target_type")
        
        if target_type == ScanTargetType.MEMORY:
            if "process_id" not in target_data:
                raise ValueError("process_id required for memory scanning")
            
            pid = target_data["process_id"]
            if not isinstance(pid, int) or pid <= 0:
                raise ValueError("process_id must be a positive integer")
        
        elif target_type == ScanTargetType.FILE:
            if "file_path" not in target_data:
                raise ValueError("file_path required for file scanning")
            
            file_path = target_data["file_path"]
            if not isinstance(file_path, str) or len(file_path) > 500:
                raise ValueError("Invalid file_path")
        
        return values


class NetworkScanRequest(ScanRequest):
    """Network-specific scan validation"""
    target_type: ScanTargetType = Field(default=ScanTargetType.NETWORK)
    
    @root_validator
    def validate_network_requirements(cls, values):
        target_data = values.get("target_data", {})
        
        if "target_ip" not in target_data:
            raise ValueError("target_ip required for network scanning")
        
        try:
            ip = ipaddress.ip_address(target_data["target_ip"])
            # Prevent scanning of localhost and private networks in production
            if ip.is_loopback or ip.is_private:
                pass  # Allow for now, could restrict in production
        except ValueError:
            raise ValueError("Invalid target_ip format")
        
        # Validate port if provided
        if "target_port" in target_data:
            port = target_data["target_port"]
            if not isinstance(port, int) or not (1 <= port <= 65535):
                raise ValueError("target_port must be between 1 and 65535")
        
        return values


class ThreatCreateRequest(BaseRequestModel):
    """Validation for manual threat creation"""
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=2000)
    category: str = Field(..., regex=r"^[a-z_]+$")
    severity: SeverityLevel
    source_ip: Optional[IPAddress] = None
    target_ip: Optional[IPAddress] = None
    source_file: Optional[str] = Field(None, max_length=500)
    detection_engine: str = Field(..., min_length=1, max_length=100)
    raw_data: Optional[Dict[str, Any]] = Field(default={})
    
    @validator("title")
    def validate_title(cls, v):
        """Validate threat title"""
        if not v.strip():
            raise ValueError("Title cannot be empty or whitespace only")
        
        # Check for HTML/script injection
        if any(tag in v.lower() for tag in ["<script", "<iframe", "javascript:"]):
            raise ValueError("HTML content not allowed in title")
        
        return v.strip()
    
    @validator("description")
    def validate_description(cls, v):
        """Validate threat description"""
        if not v.strip():
            raise ValueError("Description cannot be empty")
        
        # Basic HTML sanitization
        if any(tag in v.lower() for tag in ["<script", "<iframe", "javascript:"]):
            raise ValueError("Potentially dangerous HTML content detected")
        
        return v.strip()
    
    @validator("raw_data")
    def validate_raw_data(cls, v):
        """Validate raw threat data"""
        if not v:
            return {}
        
        # Limit the size of raw data
        import json
        if len(json.dumps(v)) > 10000:  # 10KB limit
            raise ValueError("Raw data too large")
        
        return v


class NotificationCreateRequest(BaseRequestModel):
    """Validation for notification creation"""
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    type: str = Field(default="info", regex=r"^(info|warning|error|success)$")
    priority: str = Field(default="medium", regex=r"^(low|medium|high|critical)$")
    action_url: Optional[str] = Field(None, max_length=500)
    metadata: Optional[Dict[str, Any]] = Field(default={})
    expires_at: Optional[datetime] = None
    
    @validator("action_url")
    def validate_action_url(cls, v):
        """Validate action URL"""
        if v is None:
            return v
        
        # Basic URL validation
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        if not url_pattern.match(v):
            raise ValueError("Invalid URL format")
        
        return v
    
    @validator("expires_at")
    def validate_expires_at(cls, v):
        """Validate expiration date"""
        if v is None:
            return v
        
        if v <= datetime.utcnow():
            raise ValueError("Expiration date must be in the future")
        
        # Limit to maximum 1 year in the future
        max_date = datetime.utcnow().replace(year=datetime.utcnow().year + 1)
        if v > max_date:
            raise ValueError("Expiration date cannot be more than 1 year in the future")
        
        return v


class UserUpdateRequest(BaseRequestModel):
    """Validation for user profile updates"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    
    @validator("username")
    def validate_username(cls, v):
        """Validate username format"""
        if v is None:
            return v
        
        # Username can only contain alphanumeric characters, underscores, and hyphens
        if not re.match(r"^[a-zA-Z0-9_-]+$", v):
            raise ValueError("Username can only contain letters, numbers, underscores, and hyphens")
        
        # Cannot start with special characters
        if v[0] in "_-":
            raise ValueError("Username cannot start with underscore or hyphen")
        
        return v.lower()
    
    @validator("full_name")
    def validate_full_name(cls, v):
        """Validate full name"""
        if v is None:
            return v
        
        # Remove extra whitespace
        v = " ".join(v.split())
        
        # Check for special characters that might indicate injection
        if any(char in v for char in "<>\"'&;"):
            raise ValueError("Full name contains invalid characters")
        
        return v


class PaginationParams(BaseModel):
    """Validation for pagination parameters"""
    limit: int = Field(default=50, ge=1, le=1000, description="Number of items per page")
    offset: int = Field(default=0, ge=0, description="Number of items to skip")
    
    @validator("limit")
    def validate_limit(cls, v):
        """Ensure reasonable pagination limits"""
        # Smaller limits for expensive queries
        return min(v, 1000)


class DateRangeParams(BaseModel):
    """Validation for date range parameters"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    @root_validator
    def validate_date_range(cls, values):
        """Validate date range logic"""
        start_date = values.get("start_date")
        end_date = values.get("end_date")
        
        if start_date and end_date:
            if start_date >= end_date:
                raise ValueError("start_date must be before end_date")
            
            # Limit range to prevent excessive data queries
            if (end_date - start_date).days > 365:
                raise ValueError("Date range cannot exceed 365 days")
        
        return values