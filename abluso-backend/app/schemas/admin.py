from pydantic import BaseModel, EmailStr, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class UserStatus(str, Enum):
    active = "active"
    inactive = "inactive"
    suspended = "suspended"
    deleted = "deleted"


class UserManagement(BaseModel):
    """User management schema for admin operations"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    permissions: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    @validator('full_name')
    def validate_full_name(cls, v):
        if v is not None and len(v.strip()) < 2:
            raise ValueError('Full name must be at least 2 characters')
        return v


class UserResponse(BaseModel):
    """User response model for admin endpoints"""
    id: str
    email: str
    full_name: Optional[str]
    role: str
    status: str
    permissions: Optional[List[str]]
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]
    metadata: Optional[Dict[str, Any]]


class UserListResponse(BaseModel):
    """Paginated user list response"""
    users: List[UserResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class SystemConfig(BaseModel):
    """System configuration update schema"""
    settings: Dict[str, Union[str, int, float, bool, Dict[str, Any]]]
    
    @validator('settings')
    def validate_settings(cls, v):
        if not v:
            raise ValueError('Settings cannot be empty')
        return v


class DetectionEngineConfig(BaseModel):
    """Detection engine configuration schema"""
    enabled: Optional[bool] = None
    timeout: Optional[int] = None
    max_concurrent: Optional[int] = None
    priority: Optional[int] = None
    custom_args: Optional[Dict[str, Any]] = None
    schedule: Optional[Dict[str, Any]] = None
    
    @validator('timeout')
    def validate_timeout(cls, v):
        if v is not None and v < 1:
            raise ValueError('Timeout must be at least 1 second')
        return v
    
    @validator('max_concurrent')
    def validate_max_concurrent(cls, v):
        if v is not None and v < 1:
            raise ValueError('Max concurrent must be at least 1')
        return v


class SystemStatsResponse(BaseModel):
    """System statistics response"""
    total_users: int
    active_users: int
    total_threats: int
    recent_threats: List[Dict[str, Any]]
    system_health: Dict[str, Any]
    timestamp: datetime


class AuditLogEntry(BaseModel):
    """Audit log entry model"""
    id: str
    user_id: str
    action: str
    details: Dict[str, Any]
    timestamp: datetime
    ip_address: Optional[str]
    user_agent: Optional[str]


class AuditLogResponse(BaseModel):
    """Paginated audit log response"""
    logs: List[AuditLogEntry]
    total: int
    page: int
    limit: int
    total_pages: int


class BackupResponse(BaseModel):
    """Backup operation response"""
    task_id: str
    status: str
    started_at: datetime
    estimated_completion: Optional[datetime]


class SystemHealthComponent(BaseModel):
    """Individual system component health"""
    status: str  # healthy, degraded, unhealthy
    response_time_ms: Optional[float]
    error: Optional[str]
    details: Optional[Dict[str, Any]]
    last_check: datetime


class SystemHealthResponse(BaseModel):
    """Comprehensive system health response"""
    database: SystemHealthComponent
    redis: SystemHealthComponent
    detection_engines: Dict[str, SystemHealthComponent]
    celery: SystemHealthComponent
    monitoring_data: List[Dict[str, Any]]
    timestamp: datetime


class BroadcastNotification(BaseModel):
    """Broadcast notification schema"""
    title: str
    message: str
    type: str = "info"
    priority: str = "medium"
    action_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    
    @validator('title')
    def validate_title(cls, v):
        if not v or len(v.strip()) < 1:
            raise ValueError('Title cannot be empty')
        return v.strip()
    
    @validator('message')
    def validate_message(cls, v):
        if not v or len(v.strip()) < 1:
            raise ValueError('Message cannot be empty')
        return v.strip()


class DetectionEngineStatus(BaseModel):
    """Detection engine status model"""
    name: str
    enabled: bool
    status: str
    last_run: Optional[datetime]
    success_rate: Optional[float]
    avg_runtime: Optional[float]
    error_count: int
    config: Dict[str, Any]


class AdminDashboardStats(BaseModel):
    """Admin dashboard statistics"""
    users: Dict[str, int]
    threats: Dict[str, int]
    system_performance: Dict[str, float]
    detection_engines: List[DetectionEngineStatus]
    recent_activity: List[Dict[str, Any]]
    alerts: List[Dict[str, Any]]


class SystemMaintenanceMode(BaseModel):
    """System maintenance mode configuration"""
    enabled: bool
    message: Optional[str] = None
    allowed_ips: Optional[List[str]] = None
    scheduled_end: Optional[datetime] = None


class SecurityPolicy(BaseModel):
    """Security policy configuration"""
    password_policy: Dict[str, Any]
    session_timeout: int
    max_login_attempts: int
    lockout_duration: int
    two_factor_required: bool
    allowed_domains: Optional[List[str]] = None
    
    @validator('session_timeout')
    def validate_session_timeout(cls, v):
        if v < 300:  # 5 minutes minimum
            raise ValueError('Session timeout must be at least 5 minutes')
        return v


class NotificationSettings(BaseModel):
    """System notification settings"""
    email_enabled: bool
    sms_enabled: bool
    webhook_enabled: bool
    default_channels: List[str]
    rate_limits: Dict[str, int]
    templates: Dict[str, str]


class IntegrationConfig(BaseModel):
    """External integration configuration"""
    name: str
    type: str
    enabled: bool
    config: Dict[str, Any]
    api_key: Optional[str] = None
    webhook_url: Optional[str] = None
    
    @validator('name')
    def validate_name(cls, v):
        if not v or len(v.strip()) < 1:
            raise ValueError('Integration name cannot be empty')
        return v.strip()


class SystemResourceUsage(BaseModel):
    """System resource usage metrics"""
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_io: Dict[str, float]
    database_connections: int
    active_sessions: int
    timestamp: datetime


class AdminActivitySummary(BaseModel):
    """Admin activity summary"""
    admin_id: str
    admin_name: str
    actions_count: int
    last_activity: datetime
    recent_actions: List[str]
    risk_score: Optional[float]