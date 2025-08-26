from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.core.supabase.client import supabase_client
from app.api.auth.router import verify_access_token
from app.core.websocket.manager import WebSocketManager

router = APIRouter()


class NotificationCreate(BaseModel):
    title: str
    message: str
    type: str = "info"  # info, warning, error, success
    priority: str = "medium"  # low, medium, high, critical
    action_url: Optional[str] = None
    metadata: dict = {}
    expires_at: Optional[datetime] = None


class NotificationUpdate(BaseModel):
    is_read: Optional[bool] = None


class Notification(BaseModel):
    id: str
    user_id: str
    title: str
    message: str
    type: str
    priority: str
    is_read: bool
    action_url: Optional[str]
    metadata: dict
    created_at: datetime
    expires_at: Optional[datetime]


class NotificationService:
    def __init__(self):
        self.websocket_manager = WebSocketManager()

    async def create_notification(
        self, 
        user_id: str, 
        title: str, 
        message: str, 
        notification_type: str = "info",
        priority: str = "medium",
        action_url: Optional[str] = None,
        metadata: dict = {},
        expires_at: Optional[datetime] = None,
        send_realtime: bool = True
    ) -> str:
        """Create a notification and optionally send real-time alert"""
        
        # Set default expiration (30 days from now)
        if expires_at is None:
            expires_at = datetime.utcnow() + timedelta(days=30)
        
        notification_data = {
            "user_id": user_id,
            "title": title,
            "message": message,
            "type": notification_type,
            "priority": priority,
            "action_url": action_url,
            "metadata": metadata,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": expires_at.isoformat() if expires_at else None,
            "is_read": False
        }
        
        # Insert into database
        response = supabase_client.client.table("notifications").insert(notification_data).execute()
        
        if response.data:
            notification_id = response.data[0]["id"]
            
            # Send real-time notification if requested
            if send_realtime:
                await self.websocket_manager.send_personal_message(
                    f"""{{
                        "type": "notification",
                        "data": {{
                            "id": "{notification_id}",
                            "title": "{title}",
                            "message": "{message}",
                            "notification_type": "{notification_type}",
                            "priority": "{priority}",
                            "action_url": "{action_url or ''}",
                            "created_at": "{notification_data['created_at']}"
                        }}
                    }}""",
                    user_id
                )
            
            return notification_id
        else:
            raise Exception("Failed to create notification")

    async def broadcast_notification(
        self,
        title: str,
        message: str,
        notification_type: str = "info",
        priority: str = "medium",
        action_url: Optional[str] = None,
        metadata: dict = {},
        user_role_filter: Optional[str] = None
    ):
        """Broadcast notification to all users or filtered by role"""
        
        # Get users to notify
        query = supabase_client.client.table("users").select("id, role")
        if user_role_filter:
            query = query.eq("role", user_role_filter)
        
        users_response = query.execute()
        
        for user in users_response.data:
            await self.create_notification(
                user["id"],
                title,
                message,
                notification_type,
                priority,
                action_url,
                metadata
            )

    async def mark_as_read(self, notification_id: str, user_id: str) -> bool:
        """Mark notification as read"""
        response = supabase_client.client.table("notifications").update({
            "is_read": True
        }).eq("id", notification_id).eq("user_id", user_id).execute()
        
        return bool(response.data)

    async def delete_notification(self, notification_id: str, user_id: str) -> bool:
        """Delete notification"""
        response = supabase_client.client.table("notifications").delete().eq(
            "id", notification_id
        ).eq("user_id", user_id).execute()
        
        return bool(response.data)

    async def cleanup_expired_notifications(self):
        """Clean up expired notifications"""
        current_time = datetime.utcnow().isoformat()
        
        response = supabase_client.client.table("notifications").delete().lt(
            "expires_at", current_time
        ).execute()
        
        return len(response.data) if response.data else 0


notification_service = NotificationService()


@router.get("/", response_model=List[Notification])
async def get_notifications(
    limit: int = 50,
    offset: int = 0,
    unread_only: bool = False,
    priority: Optional[str] = None,
    token: str = Depends(verify_access_token)
):
    """Get user notifications"""
    try:
        user_id = token  # verify_access_token returns user_id
        
        query = supabase_client.client.table("notifications").select("*").eq("user_id", user_id)
        
        if unread_only:
            query = query.eq("is_read", False)
        if priority:
            query = query.eq("priority", priority)
        
        # Only get non-expired notifications
        current_time = datetime.utcnow().isoformat()
        query = query.or_(f"expires_at.gte.{current_time},expires_at.is.null")
        
        query = query.order("created_at", desc=True).range(offset, offset + limit - 1)
        
        response = query.execute()
        
        return [Notification(**notification) for notification in response.data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch notifications: {str(e)}")


@router.get("/unread-count")
async def get_unread_count(token: str = Depends(verify_access_token)):
    """Get count of unread notifications"""
    try:
        user_id = token
        
        current_time = datetime.utcnow().isoformat()
        response = supabase_client.client.table("notifications").select(
            "id", count="exact"
        ).eq("user_id", user_id).eq("is_read", False).or_(
            f"expires_at.gte.{current_time},expires_at.is.null"
        ).execute()
        
        return {"unread_count": response.count or 0}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get unread count: {str(e)}")


@router.post("/", response_model=dict)
async def create_notification(
    notification: NotificationCreate,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Create a new notification for the current user"""
    try:
        user_id = token
        
        notification_id = await notification_service.create_notification(
            user_id=user_id,
            title=notification.title,
            message=notification.message,
            notification_type=notification.type,
            priority=notification.priority,
            action_url=notification.action_url,
            metadata=notification.metadata,
            expires_at=notification.expires_at
        )
        
        return {"status": "created", "notification_id": notification_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create notification: {str(e)}")


@router.put("/{notification_id}")
async def update_notification(
    notification_id: str,
    notification_update: NotificationUpdate,
    token: str = Depends(verify_access_token)
):
    """Update notification (mark as read/unread)"""
    try:
        user_id = token
        
        if notification_update.is_read is not None:
            success = await notification_service.mark_as_read(notification_id, user_id)
            if success:
                return {"status": "updated"}
            else:
                raise HTTPException(status_code=404, detail="Notification not found")
        
        return {"status": "no_changes"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update notification: {str(e)}")


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    token: str = Depends(verify_access_token)
):
    """Delete notification"""
    try:
        user_id = token
        
        success = await notification_service.delete_notification(notification_id, user_id)
        if success:
            return {"status": "deleted"}
        else:
            raise HTTPException(status_code=404, detail="Notification not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete notification: {str(e)}")


@router.post("/mark-all-read")
async def mark_all_read(token: str = Depends(verify_access_token)):
    """Mark all notifications as read for the current user"""
    try:
        user_id = token
        
        response = supabase_client.client.table("notifications").update({
            "is_read": True
        }).eq("user_id", user_id).eq("is_read", False).execute()
        
        updated_count = len(response.data) if response.data else 0
        
        return {"status": "updated", "count": updated_count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to mark all as read: {str(e)}")


@router.post("/broadcast")
async def broadcast_notification(
    notification: NotificationCreate,
    background_tasks: BackgroundTasks,
    role_filter: Optional[str] = None,
    token: str = Depends(verify_access_token)
):
    """Broadcast notification to all users (admin only)"""
    try:
        # Verify user is admin
        user_id = token
        user_response = supabase_client.client.table("users").select("role").eq("id", user_id).execute()
        
        if not user_response.data or user_response.data[0]["role"] != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Broadcast notification
        background_tasks.add_task(
            notification_service.broadcast_notification,
            notification.title,
            notification.message,
            notification.type,
            notification.priority,
            notification.action_url,
            notification.metadata,
            role_filter
        )
        
        return {"status": "broadcasting"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to broadcast notification: {str(e)}")


@router.post("/test-realtime")
async def test_realtime_notification(
    message: str = "Test notification",
    token: str = Depends(verify_access_token)
):
    """Test real-time notification (development only)"""
    try:
        user_id = token
        
        await notification_service.create_notification(
            user_id=user_id,
            title="Test Notification",
            message=message,
            notification_type="info",
            priority="low"
        )
        
        return {"status": "test_sent"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send test notification: {str(e)}")


@router.delete("/cleanup")
async def cleanup_expired(token: str = Depends(verify_access_token)):
    """Clean up expired notifications (admin only)"""
    try:
        # Verify user is admin
        user_id = token
        user_response = supabase_client.client.table("users").select("role").eq("id", user_id).execute()
        
        if not user_response.data or user_response.data[0]["role"] != "admin":
            raise HTTPException(status_code=403, detail="Admin access required")
        
        deleted_count = await notification_service.cleanup_expired_notifications()
        
        return {"status": "cleaned", "deleted_count": deleted_count}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to cleanup notifications: {str(e)}")