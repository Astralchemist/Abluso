from fastapi.openapi.utils import get_openapi
from fastapi import FastAPI
from typing import Dict, Any

def create_openapi_schema(app: FastAPI) -> Dict[str, Any]:
    """Create comprehensive OpenAPI schema with custom documentation"""
    
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="AbluSO - Advanced Security Operations Center API",
        version="1.0.0",
        description="""
## AbluSO API Documentation

AbluSO (Advanced Blue Security Operations) is a comprehensive Security Operations Center (SOC) tool 
designed for real-time threat detection, analysis, and response.

### Features

- **Real-time Threat Detection**: Advanced detection engines for exploit chains, ROP chains, and payload analysis
- **System Monitoring**: Comprehensive monitoring of kernel, GPU, and system processes
- **Persistence Hunting**: Advanced detection of persistence mechanisms and stealth techniques
- **Real-time Notifications**: WebSocket-based real-time alerts and notifications
- **Role-based Access Control**: Secure authentication with granular permissions
- **Analytics Dashboard**: Comprehensive metrics and reporting capabilities

### Authentication

All API endpoints require authentication using JWT tokens. Include the token in the Authorization header:

```
Authorization: Bearer <your_jwt_token>
```

### Rate Limiting

API requests are rate-limited based on endpoint type:
- **Authentication**: 10 requests per minute
- **Scanning Operations**: 20 requests per 5 minutes  
- **General API**: 1000 requests per hour

### Error Handling

All errors follow a consistent format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable error message",
    "details": {},
    "timestamp": "2024-01-01T00:00:00Z",
    "path": "/api/v1/endpoint"
  }
}
```

### WebSocket Connections

Real-time updates are available via WebSocket at `/ws/{client_id}`. 
Authentication is required for WebSocket connections.

### Supported Detection Engines

1. **Threat Detection**
   - Exploit Chain Detector
   - ROP Chain Detector  
   - Staged Payload Detector
   - Comprehensive Evasion Detector
   - GPU Traffic Masquerading Detector

2. **System Monitoring**
   - Kernel Monitoring System
   - GPU Process Monitor
   - Sandbox Escape Monitor
   - IPC Validation Framework

3. **Persistence Hunting**
   - Persistence Hunting Toolkit
   - Redundant Persistence Hunter
   - Subtle Persistence Detector
   - Systemd Override Detector
   - WMI Persistence Detector

4. **Advanced Analysis**
   - Use-After-Free Analysis
   - IOCTL Fuzzer
   - Living off the Land Detection
   - Mobile Accessibility Detector
   - JIT Detection Rules

### Contact & Support

For technical support and API questions, please contact the development team.
        """,
        routes=app.routes,
        servers=[
            {"url": "http://localhost:8000", "description": "Development server"},
            {"url": "https://api.abluso.com", "description": "Production server"}
        ],
        tags=[
            {
                "name": "Authentication",
                "description": "User authentication and authorization endpoints"
            },
            {
                "name": "Threat Detection", 
                "description": "Threat detection and scanning operations"
            },
            {
                "name": "System Monitoring",
                "description": "System health and monitoring endpoints"
            },
            {
                "name": "Notifications",
                "description": "Real-time notification management"
            },
            {
                "name": "Dashboard",
                "description": "Analytics and dashboard data endpoints"
            }
        ]
    )
    
    # Add security schemes
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT token for API authentication"
        }
    }
    
    # Add global security requirement
    openapi_schema["security"] = [{"BearerAuth": []}]
    
    # Add response examples
    openapi_schema["components"]["examples"] = {
        "ThreatDetected": {
            "summary": "Threat Detection Response",
            "value": {
                "status": "threat_detected",
                "threat_id": "123e4567-e89b-12d3-a456-426614174000",
                "details": {
                    "threat_type": "exploit_chain",
                    "severity": "high",
                    "confidence": 0.95,
                    "description": "Potential exploit chain detected in process memory"
                }
            }
        },
        "ScanClean": {
            "summary": "Clean Scan Response",
            "value": {
                "status": "clean",
                "details": {
                    "scanned_items": 1250,
                    "scan_duration": "00:02:15",
                    "last_updated": "2024-01-01T12:00:00Z"
                }
            }
        },
        "ErrorResponse": {
            "summary": "Error Response",
            "value": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid input parameters",
                    "details": {
                        "field": "target_ip",
                        "reason": "Invalid IP address format"
                    },
                    "timestamp": "2024-01-01T12:00:00Z",
                    "path": "/api/v1/scan/exploit-chain"
                }
            }
        }
    }
    
    # Add custom extensions
    openapi_schema["x-logo"] = {
        "url": "/static/logo.png",
        "altText": "AbluSO Logo"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


# Custom OpenAPI tags metadata
OPENAPI_TAGS = [
    {
        "name": "Authentication",
        "description": """
        User authentication and session management endpoints.
        
        **Key Features:**
        - JWT-based authentication
        - Multi-factor authentication support
        - Role-based access control
        - Session management
        """,
        "externalDocs": {
            "description": "Authentication Guide",
            "url": "/docs/authentication"
        }
    },
    {
        "name": "Threat Detection",
        "description": """
        Advanced threat detection and analysis endpoints.
        
        **Detection Engines:**
        - Exploit chain detection
        - ROP chain analysis  
        - Payload inspection
        - Evasion technique detection
        - GPU-based attack detection
        
        **Capabilities:**
        - Real-time scanning
        - Batch analysis
        - Historical threat data
        - Custom detection rules
        """,
        "externalDocs": {
            "description": "Detection Engine Documentation",
            "url": "/docs/detection-engines"
        }
    },
    {
        "name": "System Monitoring",
        "description": """
        Comprehensive system monitoring and health check endpoints.
        
        **Monitoring Areas:**
        - Kernel-level activities
        - GPU processes and security
        - Sandbox escape detection
        - Inter-process communication
        - System performance metrics
        
        **Features:**
        - Real-time monitoring
        - Historical metrics
        - Alert thresholds
        - Custom monitoring rules
        """,
        "externalDocs": {
            "description": "Monitoring Guide", 
            "url": "/docs/monitoring"
        }
    },
    {
        "name": "Notifications",
        "description": """
        Real-time notification and alert management system.
        
        **Notification Types:**
        - Security alerts
        - System status updates
        - Scan completion notices
        - Custom notifications
        
        **Delivery Methods:**
        - Real-time WebSocket
        - In-app notifications
        - Email alerts (future)
        - SMS alerts (future)
        """,
        "externalDocs": {
            "description": "Notification Configuration",
            "url": "/docs/notifications"
        }
    },
    {
        "name": "Dashboard",
        "description": """
        Analytics and dashboard data endpoints for SOC operations.
        
        **Dashboard Components:**
        - Threat overview metrics
        - System health summaries
        - Detection engine status
        - Performance analytics
        - Custom KPI tracking
        
        **Data Visualization:**
        - Real-time charts
        - Historical trends
        - Comparative analysis
        - Export capabilities
        """,
        "externalDocs": {
            "description": "Dashboard Guide",
            "url": "/docs/dashboard"
        }
    }
]