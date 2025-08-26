from pydantic import BaseModel, Field, validator, root_validator
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from enum import Enum

from app.core.validation import (
    IPAddress, SeverityLevel, ScanTargetType, 
    BaseRequestModel, PaginationParams, DateRangeParams
)


# Response Models
class BaseResponse(BaseModel):
    """Base response model with common fields"""
    success: bool = True
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ErrorResponse(BaseModel):
    """Standardized error response"""
    error: Dict[str, Any] = Field(..., description="Error details")
    
    class Config:
        schema_extra = {
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid input parameters",
                    "details": {"field": "email", "reason": "Invalid format"},
                    "timestamp": "2024-01-01T12:00:00Z",
                    "path": "/api/v1/auth/signup"
                }
            }
        }


class SuccessResponse(BaseResponse):
    """Generic success response"""
    message: str
    data: Optional[Dict[str, Any]] = None
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message": "Operation completed successfully",
                "data": {"id": "123", "status": "created"},
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }


# Authentication Schemas
class LoginRequest(BaseModel):
    """User login request"""
    username: str = Field(..., description="Email address")
    password: str = Field(..., min_length=8, description="User password")
    
    class Config:
        schema_extra = {
            "example": {
                "username": "user@example.com",
                "password": "secure_password123"
            }
        }


class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Token expiration time in seconds")
    user: Dict[str, Any]
    
    class Config:
        schema_extra = {
            "example": {
                "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                "token_type": "bearer",
                "expires_in": 1800,
                "user": {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "email": "user@example.com",
                    "username": "user123",
                    "role": "analyst"
                }
            }
        }


# Threat Detection Schemas
class ScanResponse(BaseModel):
    """Base scan response"""
    status: str = Field(..., description="Scan status: clean, threat_detected, error")
    scan_id: Optional[str] = Field(None, description="Unique scan identifier")
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration: Optional[float] = Field(None, description="Scan duration in seconds")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "threat_detected",
                "scan_id": "scan_123e4567-e89b-12d3-a456-426614174000",
                "started_at": "2024-01-01T12:00:00Z",
                "completed_at": "2024-01-01T12:02:15Z",
                "duration": 135.5
            }
        }


class ThreatDetectedResponse(ScanResponse):
    """Response when threat is detected"""
    status: str = "threat_detected"
    threat_id: str = Field(..., description="ID of created threat record")
    threat_details: Dict[str, Any] = Field(..., description="Detailed threat information")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "threat_detected",
                "threat_id": "123e4567-e89b-12d3-a456-426614174000",
                "threat_details": {
                    "severity": "high",
                    "confidence": 0.95,
                    "attack_type": "exploit_chain",
                    "description": "Potential exploit chain detected in process memory"
                },
                "started_at": "2024-01-01T12:00:00Z",
                "completed_at": "2024-01-01T12:02:15Z"
            }
        }


class CleanScanResponse(ScanResponse):
    """Response when no threats detected"""
    status: str = "clean"
    scanned_items: int = Field(..., description="Number of items scanned")
    scan_summary: Dict[str, Any] = Field(default={}, description="Summary of scan results")
    
    class Config:
        schema_extra = {
            "example": {
                "status": "clean",
                "scanned_items": 1250,
                "scan_summary": {
                    "files_scanned": 1250,
                    "processes_analyzed": 45,
                    "memory_regions_checked": 128
                },
                "started_at": "2024-01-01T12:00:00Z",
                "completed_at": "2024-01-01T12:02:15Z"
            }
        }


class ComprehensiveScanResponse(BaseModel):
    """Response for comprehensive multi-engine scans"""
    status: str = "completed"
    total_engines: int
    engines_run: int
    threats_detected: int
    scan_results: Dict[str, Any]
    threat_summary: List[Dict[str, Any]] = Field(default=[])
    
    class Config:
        schema_extra = {
            "example": {
                "status": "completed",
                "total_engines": 5,
                "engines_run": 5,
                "threats_detected": 2,
                "scan_results": {
                    "exploit_chain": {"status": "threat_detected"},
                    "rop_chain": {"status": "clean"},
                    "payload_analysis": {"status": "threat_detected"}
                },
                "threat_summary": [
                    {"engine": "exploit_chain", "threat_id": "threat-1", "severity": "high"},
                    {"engine": "payload_analysis", "threat_id": "threat-2", "severity": "medium"}
                ]
            }
        }


# System Monitoring Schemas
class SystemStatusResponse(BaseModel):
    """System monitoring status response"""
    hostname: str
    monitoring_type: str
    status: str = Field(..., description="normal, warning, critical, error")
    last_check: datetime
    metrics: Dict[str, Any]
    alerts: List[Dict[str, Any]] = Field(default=[])
    
    class Config:
        schema_extra = {
            "example": {
                "hostname": "server-01",
                "monitoring_type": "kernel",
                "status": "normal",
                "last_check": "2024-01-01T12:00:00Z",
                "metrics": {
                    "cpu_usage": 45.2,
                    "memory_usage": 67.8,
                    "active_processes": 156
                },
                "alerts": []
            }
        }


class SystemHealthResponse(BaseModel):
    """Overall system health response"""
    overall_status: str = Field(..., description="healthy, warning, critical, unknown")
    monitored_systems: int
    active_alerts: int
    performance_score: float = Field(..., ge=0, le=100, description="Performance score 0-100")
    last_updated: datetime
    details: Dict[str, Any] = Field(default={})
    
    class Config:
        schema_extra = {
            "example": {
                "overall_status": "healthy",
                "monitored_systems": 12,
                "active_alerts": 3,
                "performance_score": 87.5,
                "last_updated": "2024-01-01T12:00:00Z",
                "details": {
                    "critical_systems": 0,
                    "warning_systems": 3,
                    "healthy_systems": 9
                }
            }
        }


# Notification Schemas
class NotificationResponse(BaseModel):
    """Notification response model"""
    id: str
    title: str
    message: str
    type: str
    priority: str
    is_read: bool
    created_at: datetime
    action_url: Optional[str] = None
    metadata: Dict[str, Any] = Field(default={})
    
    class Config:
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Critical Threat Detected",
                "message": "High-severity exploit chain detected on server-01",
                "type": "warning",
                "priority": "critical",
                "is_read": False,
                "created_at": "2024-01-01T12:00:00Z",
                "action_url": "/threats/123e4567-e89b-12d3-a456-426614174000",
                "metadata": {"threat_id": "123e4567-e89b-12d3-a456-426614174000"}
            }
        }


class NotificationCountResponse(BaseModel):
    """Notification count response"""
    total_notifications: int
    unread_count: int
    by_priority: Dict[str, int] = Field(default={})
    by_type: Dict[str, int] = Field(default={})
    
    class Config:
        schema_extra = {
            "example": {
                "total_notifications": 25,
                "unread_count": 8,
                "by_priority": {"critical": 2, "high": 3, "medium": 15, "low": 5},
                "by_type": {"warning": 10, "error": 5, "info": 8, "success": 2}
            }
        }


# Dashboard Schemas
class DashboardOverviewResponse(BaseModel):
    """Main dashboard overview response"""
    threat_summary: Dict[str, int]
    system_health: SystemHealthResponse
    recent_activity: List[Dict[str, Any]]
    performance_metrics: Dict[str, float]
    alerts_summary: Dict[str, int]
    
    class Config:
        schema_extra = {
            "example": {
                "threat_summary": {
                    "total_threats": 156,
                    "active_threats": 23,
                    "critical_threats": 5,
                    "resolved_today": 12
                },
                "system_health": {
                    "overall_status": "healthy",
                    "monitored_systems": 12,
                    "active_alerts": 3,
                    "performance_score": 87.5
                },
                "recent_activity": [
                    {"type": "threat_detected", "timestamp": "2024-01-01T12:00:00Z"},
                    {"type": "scan_completed", "timestamp": "2024-01-01T11:45:00Z"}
                ],
                "performance_metrics": {
                    "detection_rate": 98.5,
                    "false_positive_rate": 2.1,
                    "avg_response_time": 45.2
                },
                "alerts_summary": {
                    "critical": 2,
                    "high": 5,
                    "medium": 12,
                    "low": 8
                }
            }
        }


class ThreatDistributionResponse(BaseModel):
    """Threat distribution by category response"""
    category: str
    count: int
    percentage: float
    severity_breakdown: Dict[str, int] = Field(default={})
    
    class Config:
        schema_extra = {
            "example": {
                "category": "exploit_chain",
                "count": 45,
                "percentage": 28.5,
                "severity_breakdown": {
                    "critical": 8,
                    "high": 15,
                    "medium": 18,
                    "low": 4
                }
            }
        }


# API Metadata Schemas
class APIInfoResponse(BaseModel):
    """API information response"""
    name: str
    version: str
    description: str
    documentation_url: str
    status: str
    uptime: float = Field(description="Uptime in seconds")
    
    class Config:
        schema_extra = {
            "example": {
                "name": "AbluSO API",
                "version": "1.0.0",
                "description": "Advanced Security Operations Center API",
                "documentation_url": "/docs",
                "status": "operational",
                "uptime": 3600.5
            }
        }


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    checks: Dict[str, Dict[str, Any]] = Field(default={})
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    version: str
    
    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "checks": {
                    "database": {"status": "healthy", "response_time": 0.045},
                    "cache": {"status": "healthy", "response_time": 0.012},
                    "detection_engines": {"status": "healthy", "active_engines": 8}
                },
                "timestamp": "2024-01-01T12:00:00Z",
                "version": "1.0.0"
            }
        }


# Pagination and Filtering Schemas
class PaginatedResponse(BaseModel):
    """Generic paginated response wrapper"""
    items: List[Any]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool
    
    class Config:
        schema_extra = {
            "example": {
                "items": ["... array of items ..."],
                "total": 250,
                "page": 2,
                "page_size": 50,
                "has_next": True,
                "has_previous": True
            }
        }


class FilterParams(BaseModel):
    """Common filtering parameters"""
    search: Optional[str] = Field(None, max_length=200, description="Search term")
    sort_by: Optional[str] = Field(None, description="Field to sort by")
    sort_order: Optional[str] = Field("desc", regex="^(asc|desc)$", description="Sort order")
    
    @validator("search")
    def validate_search(cls, v):
        if v and len(v.strip()) < 2:
            raise ValueError("Search term must be at least 2 characters")
        return v.strip() if v else None


# WebSocket Schemas
class WebSocketMessage(BaseModel):
    """WebSocket message format"""
    type: str = Field(..., description="Message type")
    data: Dict[str, Any] = Field(..., description="Message payload")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        schema_extra = {
            "example": {
                "type": "threat_alert",
                "data": {
                    "threat_id": "123e4567-e89b-12d3-a456-426614174000",
                    "severity": "high",
                    "title": "Exploit chain detected"
                },
                "timestamp": "2024-01-01T12:00:00Z"
            }
        }