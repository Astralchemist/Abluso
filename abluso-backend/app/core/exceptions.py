from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from typing import Dict, Any
import logging
import traceback
from datetime import datetime

logger = logging.getLogger(__name__)


class AbluSOException(Exception):
    """Base exception for AbluSO application"""
    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code or "ABLUSO_ERROR"
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(AbluSOException):
    """Raised when input validation fails"""
    def __init__(self, message: str, field: str = None, details: Dict[str, Any] = None):
        super().__init__(message, "VALIDATION_ERROR", details)
        self.field = field


class AuthenticationError(AbluSOException):
    """Raised when authentication fails"""
    def __init__(self, message: str = "Authentication failed", details: Dict[str, Any] = None):
        super().__init__(message, "AUTH_ERROR", details)


class AuthorizationError(AbluSOException):
    """Raised when authorization fails"""
    def __init__(self, message: str = "Insufficient permissions", details: Dict[str, Any] = None):
        super().__init__(message, "AUTHORIZATION_ERROR", details)


class DetectionEngineError(AbluSOException):
    """Raised when detection engine operations fail"""
    def __init__(self, message: str, engine_name: str = None, details: Dict[str, Any] = None):
        super().__init__(message, "DETECTION_ENGINE_ERROR", details)
        self.engine_name = engine_name


class DatabaseError(AbluSOException):
    """Raised when database operations fail"""
    def __init__(self, message: str, operation: str = None, details: Dict[str, Any] = None):
        super().__init__(message, "DATABASE_ERROR", details)
        self.operation = operation


class RateLimitError(AbluSOException):
    """Raised when rate limit is exceeded"""
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = None, details: Dict[str, Any] = None):
        super().__init__(message, "RATE_LIMIT_ERROR", details)
        self.retry_after = retry_after


class ExternalServiceError(AbluSOException):
    """Raised when external service calls fail"""
    def __init__(self, message: str, service_name: str = None, details: Dict[str, Any] = None):
        super().__init__(message, "EXTERNAL_SERVICE_ERROR", details)
        self.service_name = service_name


async def abluso_exception_handler(request: Request, exc: AbluSOException):
    """Custom exception handler for AbluSO exceptions"""
    logger.error(f"AbluSO Exception: {exc.error_code} - {exc.message}", extra={
        "error_code": exc.error_code,
        "details": exc.details,
        "path": request.url.path,
        "method": request.method
    })
    
    status_code = get_status_code_for_error(exc.error_code)
    
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details,
                "timestamp": datetime.utcnow().isoformat(),
                "path": request.url.path
            }
        }
    )


async def validation_exception_handler(request: Request, exc: ValidationError):
    """Handle validation errors specifically"""
    logger.warning(f"Validation Error: {exc.message}", extra={
        "field": exc.field,
        "details": exc.details,
        "path": request.url.path
    })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": exc.message,
                "field": exc.field,
                "details": exc.details,
                "timestamp": datetime.utcnow().isoformat(),
                "path": request.url.path
            }
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    """Enhanced HTTP exception handler"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}", extra={
        "status_code": exc.status_code,
        "path": request.url.path,
        "method": request.method
    })
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
                "timestamp": datetime.utcnow().isoformat(),
                "path": request.url.path
            }
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.critical(f"Unhandled Exception: {type(exc).__name__} - {str(exc)}", extra={
        "traceback": traceback.format_exc(),
        "path": request.url.path,
        "method": request.method
    })
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "timestamp": datetime.utcnow().isoformat(),
                "path": request.url.path
            }
        }
    )


def get_status_code_for_error(error_code: str) -> int:
    """Map error codes to HTTP status codes"""
    status_map = {
        "VALIDATION_ERROR": 422,
        "AUTH_ERROR": 401,
        "AUTHORIZATION_ERROR": 403,
        "DETECTION_ENGINE_ERROR": 500,
        "DATABASE_ERROR": 500,
        "RATE_LIMIT_ERROR": 429,
        "EXTERNAL_SERVICE_ERROR": 502,
        "NOT_FOUND": 404,
        "CONFLICT": 409,
        "ABLUSO_ERROR": 500
    }
    return status_map.get(error_code, 500)