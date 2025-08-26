from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AbluSO"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # Monitoring
    PROMETHEUS_PORT: int = 8001
    
    # Notifications
    NOTIFICATION_RETENTION_DAYS: int = 30
    
    # File Storage
    FILE_STORAGE_PATH: str = "./storage"
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/abluso.log"
    
    class Config:
        # Look for .env file in the project root (parent directory of app/)
        env_file = Path(__file__).parent.parent.parent / ".env"
        case_sensitive = True


settings = Settings()


def get_settings() -> Settings:
    """
    Get settings instance (useful for dependency injection)
    """
    return settings