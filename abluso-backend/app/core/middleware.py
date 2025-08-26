from fastapi import Request, Response, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
import time
import logging
import json
import hashlib
from typing import Dict, Optional
import redis
from datetime import datetime, timedelta
import asyncio

from app.core.config import settings

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self' 'unsafe-inline'"
        
        # Remove server information
        if "server" in response.headers:
            del response.headers["server"]
        
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all API requests and responses"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.time()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url.path}", extra={
            "method": request.method,
            "path": request.url.path,
            "query_params": str(request.query_params),
            "client_ip": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent"),
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Log response
        logger.info(f"Response: {response.status_code} - {process_time:.3f}s", extra={
            "status_code": response.status_code,
            "process_time": process_time,
            "path": request.url.path,
            "method": request.method
        })
        
        response.headers["X-Process-Time"] = str(process_time)
        
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Implement rate limiting per IP and user"""
    
    def __init__(self, app, redis_url: str = None):
        super().__init__(app)
        self.redis_client = None
        if redis_url:
            try:
                self.redis_client = redis.from_url(redis_url, decode_responses=True)
            except Exception as e:
                logger.warning(f"Redis connection failed: {e}. Rate limiting disabled.")
        
        # Rate limit configurations
        self.rate_limits = {
            "default": {"requests": 100, "window": 60},  # 100 requests per minute
            "auth": {"requests": 10, "window": 60},      # 10 auth requests per minute
            "scan": {"requests": 20, "window": 300},     # 20 scans per 5 minutes
            "api": {"requests": 1000, "window": 3600}    # 1000 API calls per hour
        }
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if not self.redis_client:
            return await call_next(request)
        
        # Determine rate limit type based on path
        rate_limit_type = self._get_rate_limit_type(request.url.path)
        
        # Get client identifier (IP + User ID if authenticated)
        client_id = self._get_client_id(request)
        
        # Check rate limit
        is_allowed, retry_after = await self._check_rate_limit(client_id, rate_limit_type)
        
        if not is_allowed:
            logger.warning(f"Rate limit exceeded for {client_id} on {request.url.path}")
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Try again in {retry_after} seconds.",
                headers={"Retry-After": str(retry_after)}
            )
        
        return await call_next(request)
    
    def _get_rate_limit_type(self, path: str) -> str:
        """Determine rate limit type based on request path"""
        if "/auth/" in path:
            return "auth"
        elif "/scan" in path or "/threats" in path:
            return "scan"
        elif path.startswith("/api/"):
            return "api"
        return "default"
    
    def _get_client_id(self, request: Request) -> str:
        """Generate client identifier for rate limiting"""
        client_ip = request.client.host if request.client else "unknown"
        
        # Try to get user ID from authorization header
        auth_header = request.headers.get("authorization")
        user_id = "anonymous"
        
        if auth_header and auth_header.startswith("Bearer "):
            # Extract user ID from token (simplified - would need proper JWT parsing)
            token = auth_header.split(" ")[1]
            user_id = hashlib.md5(token.encode()).hexdigest()[:8]
        
        return f"{client_ip}:{user_id}"
    
    async def _check_rate_limit(self, client_id: str, rate_limit_type: str) -> tuple[bool, int]:
        """Check if request is within rate limit"""
        try:
            config = self.rate_limits[rate_limit_type]
            key = f"rate_limit:{rate_limit_type}:{client_id}"
            
            # Get current count
            current_count = await asyncio.get_event_loop().run_in_executor(
                None, self.redis_client.get, key
            )
            
            if current_count is None:
                # First request in window
                await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.setex, key, config["window"], 1
                )
                return True, 0
            
            current_count = int(current_count)
            
            if current_count >= config["requests"]:
                # Rate limit exceeded
                ttl = await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.ttl, key
                )
                return False, ttl
            
            # Increment counter
            await asyncio.get_event_loop().run_in_executor(
                None, self.redis_client.incr, key
            )
            return True, 0
            
        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            return True, 0  # Allow request if rate limiting fails


class InputSanitizationMiddleware(BaseHTTPMiddleware):
    """Sanitize and validate all incoming requests"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Check for common attack patterns in URL
        suspicious_patterns = [
            "../", "..\\", "<script", "javascript:", "vbscript:",
            "onload=", "onerror=", "onclick=", "eval(", "exec(",
            "union select", "drop table", "delete from"
        ]
        
        url_path = request.url.path.lower()
        query_string = str(request.query_params).lower()
        
        for pattern in suspicious_patterns:
            if pattern in url_path or pattern in query_string:
                logger.warning(f"Suspicious request detected: {request.url}", extra={
                    "pattern": pattern,
                    "client_ip": request.client.host if request.client else None,
                    "user_agent": request.headers.get("user-agent")
                })
                raise HTTPException(status_code=400, detail="Invalid request")
        
        # Check request size
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=413, detail="Request too large")
        
        return await call_next(request)


class APIVersioningMiddleware(BaseHTTPMiddleware):
    """Handle API versioning and backward compatibility"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Extract API version from header or URL
        api_version = request.headers.get("API-Version", "v1")
        
        # Add version to request state
        request.state.api_version = api_version
        
        response = await call_next(request)
        
        # Add version info to response headers
        response.headers["API-Version"] = api_version
        response.headers["API-Supported-Versions"] = "v1"
        
        return response


class HealthCheckMiddleware(BaseHTTPMiddleware):
    """Handle health check requests efficiently"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Fast path for health checks
        if request.url.path in ["/health", "/ping", "/status"]:
            return Response(
                content=json.dumps({
                    "status": "healthy",
                    "timestamp": datetime.utcnow().isoformat(),
                    "service": settings.APP_NAME
                }),
                media_type="application/json"
            )
        
        return await call_next(request)


class ResponseCompressionMiddleware(BaseHTTPMiddleware):
    """Add response compression hints"""
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        
        # Add compression hints for large responses
        if "gzip" in request.headers.get("accept-encoding", ""):
            response.headers["Vary"] = "Accept-Encoding"
        
        return response