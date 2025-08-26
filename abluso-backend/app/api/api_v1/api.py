from fastapi import APIRouter
from app.api.auth import router as auth_router
from app.api.threat_detection import router as threat_router
from app.api.monitoring import router as monitoring_router
from app.api.notifications import router as notifications_router
from app.api.dashboard import router as dashboard_router
from app.api.admin import router as admin_router
from app.api.files import router as files_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(threat_router, prefix="/threats", tags=["Threat Detection"])
api_router.include_router(monitoring_router, prefix="/monitoring", tags=["System Monitoring"])
api_router.include_router(notifications_router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(admin_router, prefix="/admin", tags=["Administration"])
api_router.include_router(files_router, prefix="/files", tags=["File Management"])