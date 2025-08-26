from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
import logging
from functools import wraps

from app.core.security import verify_token
from app.core.database.connection import supabase_client

logger = logging.getLogger(__name__)

# HTTP Bearer token security scheme
security = HTTPBearer()


async def verify_access_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Verify JWT access token and return user ID
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return user_id
        
    except Exception as e:
        logger.error(f"Token verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(user_id: str = Depends(verify_access_token)) -> dict:
    """
    Get current user information from database
    """
    try:
        response = supabase_client.client.table("users").select("*").eq("id", user_id).execute()
        
        if not response.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        user = response.data[0]
        
        # Check if user is active
        if not user.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get user info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user information"
        )


async def require_admin_role(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Require admin role for access
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    
    return current_user


async def require_analyst_role(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Require analyst or admin role for access
    """
    user_role = current_user.get("role")
    if user_role not in ["admin", "analyst"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Analyst or admin privileges required"
        )
    
    return current_user


async def require_any_role(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Require any authenticated user (viewer, analyst, or admin)
    """
    return current_user


def check_permission(permission: str):
    """
    Decorator to check specific permissions
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current user from kwargs (injected by FastAPI)
            current_user = None
            for key, value in kwargs.items():
                if isinstance(value, dict) and "role" in value:
                    current_user = value
                    break
            
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )
            
            user_permissions = current_user.get("permissions", [])
            user_role = current_user.get("role")
            
            # Admin has all permissions
            if user_role == "admin":
                return await func(*args, **kwargs)
            
            # Check specific permission
            if permission not in user_permissions:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission '{permission}' required"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator


async def update_last_login(user_id: str):
    """
    Update user's last login timestamp
    """
    try:
        from datetime import datetime
        
        supabase_client.client.table("users").update({
            "last_login": datetime.utcnow().isoformat()
        }).eq("id", user_id).execute()
        
    except Exception as e:
        logger.error(f"Failed to update last login for user {user_id}: {e}")
        # Don't raise exception as this is not critical


async def create_user_session(user_id: str, session_data: dict):
    """
    Create a user session record
    """
    try:
        from datetime import datetime, timedelta
        
        session_record = {
            "user_id": user_id,
            "session_id": session_data.get("session_id"),
            "ip_address": session_data.get("ip_address"),
            "user_agent": session_data.get("user_agent"),
            "expires_at": (datetime.utcnow() + timedelta(hours=24)).isoformat(),
            "is_active": True
        }
        
        supabase_client.client.table("user_sessions").insert(session_record).execute()
        
    except Exception as e:
        logger.error(f"Failed to create user session: {e}")


async def invalidate_user_sessions(user_id: str):
    """
    Invalidate all active sessions for a user
    """
    try:
        supabase_client.client.table("user_sessions").update({
            "is_active": False
        }).eq("user_id", user_id).eq("is_active", True).execute()
        
    except Exception as e:
        logger.error(f"Failed to invalidate sessions for user {user_id}: {e}")


class RoleBasedAccess:
    """
    Role-based access control helper
    """
    
    ROLE_HIERARCHY = {
        "admin": 3,
        "analyst": 2,
        "viewer": 1
    }
    
    @staticmethod
    def has_role_access(user_role: str, required_role: str) -> bool:
        """
        Check if user role has access to required role level
        """
        user_level = RoleBasedAccess.ROLE_HIERARCHY.get(user_role, 0)
        required_level = RoleBasedAccess.ROLE_HIERARCHY.get(required_role, 999)
        
        return user_level >= required_level
    
    @staticmethod
    def get_accessible_roles(user_role: str) -> list:
        """
        Get list of roles that user can access
        """
        user_level = RoleBasedAccess.ROLE_HIERARCHY.get(user_role, 0)
        
        accessible_roles = []
        for role, level in RoleBasedAccess.ROLE_HIERARCHY.items():
            if user_level >= level:
                accessible_roles.append(role)
        
        return accessible_roles


# Convenience dependency aliases
CurrentUser = Depends(get_current_user)
AdminUser = Depends(require_admin_role)
AnalystUser = Depends(require_analyst_role)
AuthenticatedUser = Depends(require_any_role)