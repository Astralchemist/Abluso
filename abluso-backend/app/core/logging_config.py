import logging
import logging.config
import structlog
import sys
from datetime import datetime
from typing import Dict, Any
import json
from pathlib import Path

from app.core.config import settings


def setup_logging():
    """Configure comprehensive logging for the application"""
    
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure standard logging
    logging_config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S"
            },
            "detailed": {
                "format": "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s",
                "datefmt": "%Y-%m-%d %H:%M:%S"
            },
            "json": {
                "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
            }
        },
        "handlers": {
            "console": {
                "level": "INFO",
                "class": "logging.StreamHandler",
                "formatter": "standard",
                "stream": sys.stdout
            },
            "file": {
                "level": "DEBUG",
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "detailed",
                "filename": "logs/abluso.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf8"
            },
            "error_file": {
                "level": "ERROR",
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "detailed", 
                "filename": "logs/abluso_errors.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf8"
            },
            "security_file": {
                "level": "WARNING",
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "json",
                "filename": "logs/abluso_security.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 10,
                "encoding": "utf8"
            },
            "api_file": {
                "level": "INFO",
                "class": "logging.handlers.RotatingFileHandler",
                "formatter": "json",
                "filename": "logs/abluso_api.log",
                "maxBytes": 10485760,  # 10MB
                "backupCount": 5,
                "encoding": "utf8"
            }
        },
        "loggers": {
            "": {  # Root logger
                "handlers": ["console", "file", "error_file"],
                "level": "DEBUG" if settings.DEBUG else "INFO",
                "propagate": False
            },
            "app.security": {
                "handlers": ["security_file", "console"],
                "level": "WARNING",
                "propagate": False
            },
            "app.api": {
                "handlers": ["api_file", "console"],
                "level": "INFO",
                "propagate": False
            },
            "uvicorn": {
                "handlers": ["console", "file"],
                "level": "INFO",
                "propagate": False
            },
            "fastapi": {
                "handlers": ["console", "file"],
                "level": "INFO",
                "propagate": False
            }
        }
    }
    
    logging.config.dictConfig(logging_config)
    
    # Configure structured logging
    configure_structlog()


def configure_structlog():
    """Configure structured logging with additional context"""
    
    def add_app_context(logger, method_name, event_dict):
        """Add application context to log events"""
        event_dict["service"] = settings.APP_NAME
        event_dict["environment"] = "development" if settings.DEBUG else "production"
        return event_dict
    
    def add_timestamp(logger, method_name, event_dict):
        """Add timestamp to log events"""
        event_dict["timestamp"] = datetime.utcnow().isoformat()
        return event_dict
    
    def filter_sensitive_data(logger, method_name, event_dict):
        """Filter out sensitive information from logs"""
        sensitive_keys = [
            "password", "token", "secret", "key", "auth", "authorization",
            "cookie", "session", "credential", "private"
        ]
        
        def clean_dict(d):
            if isinstance(d, dict):
                return {
                    k: "***REDACTED***" if any(sensitive in k.lower() for sensitive in sensitive_keys)
                    else clean_dict(v) for k, v in d.items()
                }
            elif isinstance(d, list):
                return [clean_dict(item) for item in d]
            return d
        
        return clean_dict(event_dict)
    
    structlog.configure(
        processors=[
            add_app_context,
            add_timestamp,
            filter_sensitive_data,
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="ISO"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


class SecurityLogger:
    """Specialized logger for security events"""
    
    def __init__(self):
        self.logger = logging.getLogger("app.security")
    
    def log_auth_attempt(self, email: str, success: bool, ip_address: str = None, user_agent: str = None):
        """Log authentication attempts"""
        self.logger.warning("Authentication attempt", extra={
            "event_type": "auth_attempt",
            "email": email,
            "success": success,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_rate_limit_exceeded(self, client_id: str, endpoint: str, ip_address: str = None):
        """Log rate limit violations"""
        self.logger.warning("Rate limit exceeded", extra={
            "event_type": "rate_limit_exceeded",
            "client_id": client_id,
            "endpoint": endpoint,
            "ip_address": ip_address,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_suspicious_request(self, request_path: str, pattern: str, ip_address: str = None, user_agent: str = None):
        """Log suspicious requests"""
        self.logger.warning("Suspicious request detected", extra={
            "event_type": "suspicious_request",
            "request_path": request_path,
            "detected_pattern": pattern,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_unauthorized_access(self, user_id: str, resource: str, action: str, ip_address: str = None):
        """Log unauthorized access attempts"""
        self.logger.warning("Unauthorized access attempt", extra={
            "event_type": "unauthorized_access",
            "user_id": user_id,
            "resource": resource,
            "action": action,
            "ip_address": ip_address,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_threat_detected(self, threat_id: str, threat_type: str, severity: str, source: str):
        """Log threat detections"""
        self.logger.warning("Threat detected", extra={
            "event_type": "threat_detected",
            "threat_id": threat_id,
            "threat_type": threat_type,
            "severity": severity,
            "source": source,
            "timestamp": datetime.utcnow().isoformat()
        })


class APILogger:
    """Specialized logger for API events"""
    
    def __init__(self):
        self.logger = logging.getLogger("app.api")
    
    def log_request(self, method: str, path: str, user_id: str = None, ip_address: str = None, 
                   query_params: Dict[str, Any] = None, body_size: int = None):
        """Log API requests"""
        self.logger.info("API request", extra={
            "event_type": "api_request",
            "method": method,
            "path": path,
            "user_id": user_id,
            "ip_address": ip_address,
            "query_params": query_params,
            "body_size": body_size,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_response(self, method: str, path: str, status_code: int, response_time: float,
                    user_id: str = None, response_size: int = None):
        """Log API responses"""
        self.logger.info("API response", extra={
            "event_type": "api_response",
            "method": method,
            "path": path,
            "status_code": status_code,
            "response_time": response_time,
            "user_id": user_id,
            "response_size": response_size,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_scan_operation(self, scan_type: str, target_data: Dict[str, Any], user_id: str,
                          duration: float = None, result: str = None, threat_count: int = None):
        """Log security scan operations"""
        self.logger.info("Scan operation", extra={
            "event_type": "scan_operation",
            "scan_type": scan_type,
            "target_data": target_data,
            "user_id": user_id,
            "duration": duration,
            "result": result,
            "threat_count": threat_count,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    def log_database_operation(self, operation: str, table: str, record_id: str = None,
                              user_id: str = None, duration: float = None, success: bool = True):
        """Log database operations"""
        self.logger.info("Database operation", extra={
            "event_type": "database_operation",
            "operation": operation,
            "table": table,
            "record_id": record_id,
            "user_id": user_id,
            "duration": duration,
            "success": success,
            "timestamp": datetime.utcnow().isoformat()
        })


class PerformanceLogger:
    """Logger for performance monitoring"""
    
    def __init__(self):
        self.logger = logging.getLogger("app.performance")
    
    def log_slow_request(self, method: str, path: str, duration: float, threshold: float = 2.0):
        """Log slow API requests"""
        if duration > threshold:
            self.logger.warning("Slow request detected", extra={
                "event_type": "slow_request",
                "method": method,
                "path": path,
                "duration": duration,
                "threshold": threshold,
                "timestamp": datetime.utcnow().isoformat()
            })
    
    def log_resource_usage(self, cpu_percent: float, memory_percent: float, disk_percent: float):
        """Log system resource usage"""
        self.logger.info("Resource usage", extra={
            "event_type": "resource_usage",
            "cpu_percent": cpu_percent,
            "memory_percent": memory_percent,
            "disk_percent": disk_percent,
            "timestamp": datetime.utcnow().isoformat()
        })


# Global logger instances
security_logger = SecurityLogger()
api_logger = APILogger()
performance_logger = PerformanceLogger()