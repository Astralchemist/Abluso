from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio

from app.core.auth import verify_access_token, require_admin_role
from app.core.database import get_supabase
from app.core.config import get_settings
from app.schemas.admin import (
    UserManagement, SystemConfig, DetectionEngineConfig,
    UserListResponse, SystemStatsResponse, AuditLogResponse,
    BackupResponse, SystemHealthResponse
)
from app.services.notification_service import notification_dispatcher
from app.services.detection_service import detection_runner
from app.services.background_tasks import celery_app

router = APIRouter(prefix="/admin", tags=["admin"])
settings = get_settings()


@router.get("/users", response_model=UserListResponse)
async def get_users(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    role_filter: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get all users with filtering and pagination (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        query = supabase.table("users").select("*")
        
        if role_filter:
            query = query.eq("role", role_filter)
        if status_filter:
            query = query.eq("status", status_filter)
        if search:
            query = query.or_(f"email.ilike.%{search}%,full_name.ilike.%{search}%")
        
        # Get total count
        total_query = query
        total_count = total_query.execute().count or 0
        
        # Apply pagination
        offset = (page - 1) * limit
        result = query.range(offset, offset + limit - 1).execute()
        
        return UserListResponse(
            users=result.data,
            total=total_count,
            page=page,
            limit=limit,
            total_pages=(total_count + limit - 1) // limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch users: {str(e)}")


@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    user_data: UserManagement,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Update user details (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        update_data = user_data.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        result = supabase.table("users").update(update_data).eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Log admin action
        await _log_admin_action(
            current_user, "user_update", 
            {"target_user": user_id, "changes": update_data}, 
            supabase
        )
        
        return {"status": "updated", "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update user: {str(e)}")


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Delete user account (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    if user_id == current_user:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    try:
        # Soft delete - mark as deleted instead of removing
        result = supabase.table("users").update({
            "status": "deleted",
            "deleted_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Log admin action
        await _log_admin_action(
            current_user, "user_deletion", 
            {"target_user": user_id}, 
            supabase
        )
        
        return {"status": "deleted", "user_id": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete user: {str(e)}")


@router.get("/system/config", response_model=Dict[str, Any])
async def get_system_config(
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get system configuration (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        result = supabase.table("system_config").select("*").execute()
        
        config = {}
        for item in result.data:
            config[item["key"]] = {
                "value": item["value"],
                "description": item.get("description"),
                "updated_at": item.get("updated_at")
            }
        
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch config: {str(e)}")


@router.put("/system/config")
async def update_system_config(
    config_data: SystemConfig,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Update system configuration (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        updated_keys = []
        for key, value in config_data.settings.items():
            # Update or insert configuration
            result = supabase.table("system_config").upsert({
                "key": key,
                "value": value,
                "updated_at": datetime.utcnow().isoformat(),
                "updated_by": current_user
            }).execute()
            updated_keys.append(key)
        
        # Log admin action
        await _log_admin_action(
            current_user, "config_update", 
            {"updated_keys": updated_keys}, 
            supabase
        )
        
        return {"status": "updated", "keys": updated_keys}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update config: {str(e)}")


@router.get("/detection-engines", response_model=List[Dict[str, Any]])
async def get_detection_engines(
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get all detection engines status (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        engines = await detection_runner.get_all_engines_status()
        return engines
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch engines: {str(e)}")


@router.put("/detection-engines/{engine_name}/config")
async def update_detection_engine_config(
    engine_name: str,
    config_data: DetectionEngineConfig,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Update detection engine configuration (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        result = await detection_runner.update_engine_config(engine_name, config_data.dict())
        
        # Log admin action
        await _log_admin_action(
            current_user, "engine_config_update", 
            {"engine": engine_name, "config": config_data.dict()}, 
            supabase
        )
        
        return {"status": "updated", "engine": engine_name, "config": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update engine config: {str(e)}")


@router.post("/detection-engines/{engine_name}/toggle")
async def toggle_detection_engine(
    engine_name: str,
    enabled: bool,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Enable/disable detection engine (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        if enabled:
            result = await detection_runner.enable_engine(engine_name)
        else:
            result = await detection_runner.disable_engine(engine_name)
        
        # Log admin action
        await _log_admin_action(
            current_user, "engine_toggle", 
            {"engine": engine_name, "enabled": enabled}, 
            supabase
        )
        
        return {"status": "updated", "engine": engine_name, "enabled": enabled}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to toggle engine: {str(e)}")


@router.get("/system/stats", response_model=SystemStatsResponse)
async def get_system_stats(
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get system statistics (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        # Get user statistics
        users_result = supabase.table("users").select("status", count="exact").execute()
        total_users = users_result.count or 0
        
        active_users_result = supabase.table("users").select("*", count="exact").eq("status", "active").execute()
        active_users = active_users_result.count or 0
        
        # Get threat statistics
        threats_result = supabase.table("threats").select("severity", count="exact").execute()
        total_threats = threats_result.count or 0
        
        # Get recent activity
        recent_threats = supabase.table("threats").select("*").order("detected_at", desc=True).limit(10).execute()
        
        # Get system monitoring data
        monitoring_result = supabase.table("system_monitoring").select("*").order("timestamp", desc=True).limit(1).execute()
        system_health = monitoring_result.data[0] if monitoring_result.data else {}
        
        return SystemStatsResponse(
            total_users=total_users,
            active_users=active_users,
            total_threats=total_threats,
            recent_threats=recent_threats.data,
            system_health=system_health,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {str(e)}")


@router.get("/audit-logs", response_model=AuditLogResponse)
async def get_audit_logs(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    action_filter: Optional[str] = Query(None),
    user_filter: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get audit logs with filtering (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        query = supabase.table("audit_logs").select("*")
        
        if action_filter:
            query = query.eq("action", action_filter)
        if user_filter:
            query = query.eq("user_id", user_filter)
        if date_from:
            query = query.gte("timestamp", date_from.isoformat())
        if date_to:
            query = query.lte("timestamp", date_to.isoformat())
        
        # Get total count
        total_count = query.execute().count or 0
        
        # Apply pagination and ordering
        offset = (page - 1) * limit
        result = query.order("timestamp", desc=True).range(offset, offset + limit - 1).execute()
        
        return AuditLogResponse(
            logs=result.data,
            total=total_count,
            page=page,
            limit=limit,
            total_pages=(total_count + limit - 1) // limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch audit logs: {str(e)}")


@router.post("/system/backup")
async def create_system_backup(
    background_tasks: BackgroundTasks,
    include_user_data: bool = Query(True),
    include_threat_data: bool = Query(True),
    include_config: bool = Query(True),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Create system backup (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        # Queue backup task
        task = celery_app.send_task(
            'app.services.background_tasks.create_system_backup',
            args=[current_user, include_user_data, include_threat_data, include_config]
        )
        
        # Log admin action
        await _log_admin_action(
            current_user, "system_backup", 
            {
                "task_id": task.id,
                "include_user_data": include_user_data,
                "include_threat_data": include_threat_data,
                "include_config": include_config
            }, 
            supabase
        )
        
        return {"status": "backup_started", "task_id": task.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start backup: {str(e)}")


@router.get("/system/backup/{task_id}")
async def get_backup_status(
    task_id: str,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get backup task status (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        task_result = celery_app.AsyncResult(task_id)
        
        return {
            "task_id": task_id,
            "status": task_result.status,
            "result": task_result.result if task_result.ready() else None,
            "progress": task_result.info if hasattr(task_result, 'info') else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get backup status: {str(e)}")


@router.get("/system/health", response_model=SystemHealthResponse)
async def get_system_health(
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get comprehensive system health status (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        # Check database connectivity
        db_health = await _check_database_health(supabase)
        
        # Check Redis connectivity
        redis_health = await _check_redis_health()
        
        # Check detection engines
        engines_health = await detection_runner.health_check()
        
        # Check Celery workers
        celery_health = await _check_celery_health()
        
        # Get recent system monitoring data
        monitoring_result = supabase.table("system_monitoring").select("*").order("timestamp", desc=True).limit(5).execute()
        
        return SystemHealthResponse(
            database=db_health,
            redis=redis_health,
            detection_engines=engines_health,
            celery=celery_health,
            monitoring_data=monitoring_result.data,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get system health: {str(e)}")


@router.post("/notifications/broadcast")
async def broadcast_notification(
    notification_data: Dict[str, Any],
    target_roles: List[str] = Query(["admin", "analyst"]),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Broadcast notification to users by role (Admin only)"""
    await require_admin_role(current_user, supabase)
    
    try:
        # Get users by roles
        users_result = supabase.table("users").select("id").in_("role", target_roles).eq("status", "active").execute()
        user_ids = [user["id"] for user in users_result.data]
        
        # Dispatch notification
        result = await notification_dispatcher.broadcast_notification(notification_data, user_ids)
        
        # Log admin action
        await _log_admin_action(
            current_user, "notification_broadcast", 
            {"target_roles": target_roles, "user_count": len(user_ids)}, 
            supabase
        )
        
        return {"status": "broadcast_sent", "user_count": len(user_ids), "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to broadcast notification: {str(e)}")


# Helper functions
async def _log_admin_action(user_id: str, action: str, details: Dict[str, Any], supabase):
    """Log admin actions for audit trail"""
    try:
        supabase.table("audit_logs").insert({
            "user_id": user_id,
            "action": action,
            "details": details,
            "timestamp": datetime.utcnow().isoformat(),
            "ip_address": "127.0.0.1",  # This should come from request context
            "user_agent": "admin_panel"  # This should come from request context
        }).execute()
    except Exception as e:
        # Log error but don't fail the main operation
        print(f"Failed to log admin action: {e}")


async def _check_database_health(supabase):
    """Check database connectivity and performance"""
    try:
        start_time = datetime.utcnow()
        result = supabase.table("users").select("id", count="exact").limit(1).execute()
        end_time = datetime.utcnow()
        
        return {
            "status": "healthy",
            "response_time_ms": (end_time - start_time).total_seconds() * 1000,
            "last_check": end_time.isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "last_check": datetime.utcnow().isoformat()
        }


async def _check_redis_health():
    """Check Redis connectivity"""
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        start_time = datetime.utcnow()
        r.ping()
        end_time = datetime.utcnow()
        
        return {
            "status": "healthy",
            "response_time_ms": (end_time - start_time).total_seconds() * 1000,
            "last_check": end_time.isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "last_check": datetime.utcnow().isoformat()
        }


async def _check_celery_health():
    """Check Celery worker status"""
    try:
        # Get active workers
        inspect = celery_app.control.inspect()
        active_workers = inspect.active()
        
        return {
            "status": "healthy" if active_workers else "degraded",
            "active_workers": len(active_workers) if active_workers else 0,
            "workers": list(active_workers.keys()) if active_workers else [],
            "last_check": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "last_check": datetime.utcnow().isoformat()
        }