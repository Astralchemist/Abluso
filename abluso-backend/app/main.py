from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import uvicorn

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings
from app.core.websocket.manager import WebSocketManager
from app.api.api_v1.api import api_router
from app.core.exceptions import (
    abluso_exception_handler, validation_exception_handler,
    http_exception_handler, general_exception_handler,
    AbluSOException, ValidationError
)
from app.core.middleware import (
    SecurityHeadersMiddleware, RequestLoggingMiddleware, 
    RateLimitMiddleware, InputSanitizationMiddleware,
    APIVersioningMiddleware, HealthCheckMiddleware
)
from app.core.documentation import create_openapi_schema, OPENAPI_TAGS
from app.core.logging_config import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    print(f"Starting {settings.APP_NAME}")
    yield
    # Shutdown
    print(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    description="Advanced Security Operations Center Tool",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json" if settings.DEBUG else None,
    openapi_tags=OPENAPI_TAGS,
    lifespan=lifespan
)

# WebSocket Manager
websocket_manager = WebSocketManager()

# Exception Handlers
app.add_exception_handler(AbluSOException, abluso_exception_handler)
app.add_exception_handler(ValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Security Middleware (order matters!)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(InputSanitizationMiddleware)
app.add_middleware(RateLimitMiddleware, redis_url=settings.REDIS_URL)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(APIVersioningMiddleware)
app.add_middleware(HealthCheckMiddleware)

# CORS Configuration
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Trusted Host Middleware
app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=["localhost", "127.0.0.1", "*.abluso.com"]
)

# Custom OpenAPI Schema
app.openapi = lambda: create_openapi_schema(app)

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await websocket_manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket_manager.send_personal_message(f"Echo: {data}", client_id)
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket, client_id)


@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME} API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )