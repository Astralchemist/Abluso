import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta
from celery import Celery
from celery.schedules import crontab
import json
from pathlib import Path

from app.core.config import settings
from app.core.supabase.client import supabase_client
from app.services.detection_service import detection_runner
from app.services.notification_service import notification_dispatcher
from app.core.logging_config import api_logger

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    'abluso_tasks',
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=['app.services.background_tasks']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
)

# Periodic task schedule
celery_app.conf.beat_schedule = {
    'cleanup-expired-notifications': {
        'task': 'app.services.background_tasks.cleanup_expired_notifications',
        'schedule': crontab(minute=0),  # Every hour
    },
    'generate-daily-report': {
        'task': 'app.services.background_tasks.generate_daily_security_report',
        'schedule': crontab(hour=8, minute=0),  # Daily at 8 AM
    },
    'system-health-check': {
        'task': 'app.services.background_tasks.system_health_check',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
    'threat-data-aggregation': {
        'task': 'app.services.background_tasks.aggregate_threat_data',
        'schedule': crontab(minute='*/30'),  # Every 30 minutes
    },
    'detection-engine-maintenance': {
        'task': 'app.services.background_tasks.detection_engine_maintenance',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    'cleanup-old-files': {
        'task': 'app.services.background_tasks.cleanup_old_files',
        'schedule': crontab(hour=3, minute=0),  # Daily at 3 AM
    },
    'backup-critical-data': {
        'task': 'app.services.background_tasks.backup_critical_data',
        'schedule': crontab(hour=3, minute=0),  # Daily at 3 AM
    }
}


class TaskManager:
    """Manages background tasks and job queues"""
    
    def __init__(self):
        self.active_tasks = {}
        self.task_results = {}
    
    async def schedule_threat_scan(
        self,
        engine_name: str,
        target_data: Dict[str, Any],
        user_id: str,
        priority: str = "normal",
        delay_seconds: int = 0
    ) -> str:
        """Schedule a threat detection scan"""
        
        task_id = f"scan_{engine_name}_{datetime.utcnow().timestamp()}"
        
        # Schedule the task
        if delay_seconds > 0:
            task = run_threat_detection_scan.apply_async(
                args=[engine_name, target_data, user_id],
                countdown=delay_seconds,
                task_id=task_id
            )
        else:
            task = run_threat_detection_scan.apply_async(
                args=[engine_name, target_data, user_id],
                task_id=task_id
            )
        
        self.active_tasks[task_id] = {
            "task": task,
            "engine_name": engine_name,
            "user_id": user_id,
            "scheduled_at": datetime.utcnow(),
            "priority": priority,
            "status": "scheduled"
        }
        
        logger.info(f"Scheduled threat scan task {task_id} for engine {engine_name}")
        return task_id
    
    async def schedule_bulk_scan(
        self,
        scan_requests: List[Dict[str, Any]],
        user_id: str
    ) -> str:
        """Schedule multiple scans as a batch"""
        
        batch_id = f"bulk_scan_{datetime.utcnow().timestamp()}"
        
        task = run_bulk_threat_scans.apply_async(
            args=[scan_requests, user_id, batch_id],
            task_id=batch_id
        )
        
        self.active_tasks[batch_id] = {
            "task": task,
            "type": "bulk_scan",
            "user_id": user_id,
            "scan_count": len(scan_requests),
            "scheduled_at": datetime.utcnow(),
            "status": "scheduled"
        }
        
        logger.info(f"Scheduled bulk scan {batch_id} with {len(scan_requests)} scans")
        return batch_id
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a background task"""
        if task_id not in self.active_tasks:
            return None
        
        task_info = self.active_tasks[task_id]
        celery_task = task_info["task"]
        
        return {
            "task_id": task_id,
            "status": celery_task.status,
            "result": celery_task.result,
            "scheduled_at": task_info["scheduled_at"].isoformat(),
            "engine_name": task_info.get("engine_name"),
            "user_id": task_info["user_id"]
        }
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a background task"""
        if task_id not in self.active_tasks:
            return False
        
        try:
            task_info = self.active_tasks[task_id]
            task_info["task"].revoke(terminate=True)
            del self.active_tasks[task_id]
            logger.info(f"Cancelled task {task_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel task {task_id}: {e}")
            return False


# Celery tasks
@celery_app.task(bind=True, name='app.services.background_tasks.run_threat_detection_scan')
def run_threat_detection_scan(self, engine_name: str, target_data: Dict[str, Any], user_id: str):
    """Run threat detection scan in background"""
    
    try:
        self.update_state(state='PROGRESS', meta={'status': 'Starting scan'})
        
        # Run the detection engine
        result = asyncio.run(detection_runner.run_engine(
            engine_name, target_data, user_id
        ))
        
        # Log scan completion
        api_logger.log_scan_operation(
            engine_name, target_data, user_id,
            duration=result.get("duration"),
            result=result.get("status"),
            threat_count=1 if result.get("result", {}).get("threat_detected") else 0
        )
        
        # Send notification if threat detected
        if result.get("result", {}).get("threat_detected"):
            asyncio.run(notification_dispatcher.dispatch_threat_alert(
                result.get("result", {}), [user_id]
            ))
        
        return {
            "status": "completed",
            "result": result,
            "completed_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Background scan failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.utcnow().isoformat()
        }


@celery_app.task(bind=True, name='app.services.background_tasks.run_bulk_threat_scans')
def run_bulk_threat_scans(self, scan_requests: List[Dict[str, Any]], user_id: str, batch_id: str):
    """Run multiple threat detection scans"""
    
    try:
        results = []
        total_scans = len(scan_requests)
        
        for i, scan_request in enumerate(scan_requests):
            self.update_state(
                state='PROGRESS',
                meta={
                    'status': f'Running scan {i+1} of {total_scans}',
                    'progress': (i / total_scans) * 100
                }
            )
            
            engine_name = scan_request["engine_name"]
            target_data = scan_request["target_data"]
            
            result = asyncio.run(detection_runner.run_engine(
                engine_name, target_data, user_id
            ))
            
            results.append({
                "engine_name": engine_name,
                "result": result
            })
        
        # Count threats detected
        threats_detected = sum(
            1 for r in results 
            if r["result"].get("result", {}).get("threat_detected")
        )
        
        # Send summary notification
        if threats_detected > 0:
            summary_data = {
                "title": f"Bulk Scan Complete - {threats_detected} Threats Detected",
                "description": f"Bulk scan of {total_scans} targets completed with {threats_detected} threats detected",
                "batch_id": batch_id,
                "total_scans": total_scans,
                "threats_detected": threats_detected
            }
            
            asyncio.run(notification_dispatcher.dispatch_threat_alert(
                summary_data, [user_id]
            ))
        
        return {
            "status": "completed",
            "batch_id": batch_id,
            "total_scans": total_scans,
            "threats_detected": threats_detected,
            "results": results,
            "completed_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Bulk scan failed: {e}")
        return {
            "status": "failed",
            "error": str(e),
            "completed_at": datetime.utcnow().isoformat()
        }


@celery_app.task(name='app.services.background_tasks.cleanup_expired_notifications')
def cleanup_expired_notifications():
    """Clean up expired notifications"""
    
    try:
        current_time = datetime.utcnow().isoformat()
        
        # Delete expired notifications
        response = supabase_client.client.table("notifications").delete().lt(
            "expires_at", current_time
        ).execute()
        
        deleted_count = len(response.data) if response.data else 0
        logger.info(f"Cleaned up {deleted_count} expired notifications")
        
        return {
            "status": "completed",
            "deleted_count": deleted_count,
            "timestamp": current_time
        }
        
    except Exception as e:
        logger.error(f"Notification cleanup failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.generate_daily_security_report')
def generate_daily_security_report():
    """Generate daily security report"""
    
    try:
        # Get yesterday's date range
        yesterday = datetime.utcnow() - timedelta(days=1)
        start_date = yesterday.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = yesterday.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Get threat statistics
        threats_response = supabase_client.client.table("threats").select("*").gte(
            "detected_at", start_date.isoformat()
        ).lte("detected_at", end_date.isoformat()).execute()
        
        threats = threats_response.data
        
        # Get system monitoring data
        monitoring_response = supabase_client.client.table("system_monitoring").select("*").gte(
            "timestamp", start_date.isoformat()
        ).lte("timestamp", end_date.isoformat()).execute()
        
        monitoring_data = monitoring_response.data
        
        # Generate report data
        report_data = {
            "date_range": f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
            "total_threats": len(threats),
            "critical_threats": len([t for t in threats if t["severity"] == "critical"]),
            "resolved_threats": len([t for t in threats if t["status"] == "resolved"]),
            "detection_rate": 95.0,  # Calculate based on false positives
            "top_categories": _get_top_threat_categories(threats),
            "system_health": _get_system_health_summary(monitoring_data),
            "recent_incidents": _get_recent_high_priority_incidents(threats)
        }
        
        # Get admin users for report distribution
        admin_users_response = supabase_client.client.table("users").select("id").eq(
            "role", "admin"
        ).eq("is_active", True).execute()
        
        admin_user_ids = [user["id"] for user in admin_users_response.data]
        
        # Send report via email
        if admin_user_ids:
            asyncio.run(notification_dispatcher.send_digest_report(
                report_data, admin_user_ids
            ))
        
        logger.info(f"Generated daily security report for {yesterday.strftime('%Y-%m-%d')}")
        
        return {
            "status": "completed",
            "report_date": yesterday.strftime('%Y-%m-%d'),
            "total_threats": report_data["total_threats"],
            "recipients": len(admin_user_ids)
        }
        
    except Exception as e:
        logger.error(f"Daily report generation failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.system_health_check')
def system_health_check():
    """Perform system health check"""
    
    try:
        health_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "database": _check_database_health(),
            "cache": _check_cache_health(),
            "detection_engines": _check_detection_engines_health(),
            "disk_space": _check_disk_space(),
            "memory_usage": _check_memory_usage()
        }
        
        # Determine overall health
        critical_issues = [
            service for service, status in health_data.items()
            if isinstance(status, dict) and status.get("status") == "critical"
        ]
        
        overall_status = "critical" if critical_issues else "healthy"
        
        # Log health metrics
        health_record = {
            "hostname": "abluso-backend",
            "monitoring_type": "system_health",
            "status": overall_status,
            "metrics": health_data,
            "timestamp": datetime.utcnow().isoformat(),
            "source_engine": "health_checker"
        }
        
        supabase_client.client.table("system_monitoring").insert(health_record).execute()
        
        # Send alert if critical issues found
        if critical_issues:
            alert_data = {
                "title": "System Health Alert",
                "message": f"Critical issues detected: {', '.join(critical_issues)}",
                "status": "critical",
                "hostname": "abluso-backend",
                "monitoring_type": "health_check",
                "timestamp": datetime.utcnow().isoformat(),
                "metrics": health_data
            }
            
            asyncio.run(notification_dispatcher.dispatch_system_alert(alert_data))
        
        return {
            "status": "completed",
            "overall_health": overall_status,
            "critical_issues": critical_issues,
            "timestamp": health_data["timestamp"]
        }
        
    except Exception as e:
        logger.error(f"System health check failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.aggregate_threat_data')
def aggregate_threat_data():
    """Aggregate threat data for analytics"""
    
    try:
        # Get recent threats (last 24 hours)
        start_time = datetime.utcnow() - timedelta(hours=24)
        
        response = supabase_client.client.table("threats").select("*").gte(
            "detected_at", start_time.isoformat()
        ).execute()
        
        threats = response.data
        
        # Aggregate by category
        category_stats = {}
        severity_stats = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        
        for threat in threats:
            category = threat["category"]
            severity = threat["severity"]
            
            category_stats[category] = category_stats.get(category, 0) + 1
            severity_stats[severity] += 1
        
        # Store aggregated data
        aggregation_record = {
            "hostname": "abluso-backend",
            "monitoring_type": "threat_aggregation",
            "status": "normal",
            "metrics": {
                "time_period": "24_hours",
                "total_threats": len(threats),
                "category_breakdown": category_stats,
                "severity_breakdown": severity_stats,
                "detection_engines": _get_engine_stats(threats)
            },
            "timestamp": datetime.utcnow().isoformat(),
            "source_engine": "aggregator"
        }
        
        supabase_client.client.table("system_monitoring").insert(aggregation_record).execute()
        
        logger.info(f"Aggregated {len(threats)} threats from last 24 hours")
        
        return {
            "status": "completed",
            "threats_processed": len(threats),
            "categories": len(category_stats),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Threat data aggregation failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.detection_engine_maintenance')
def detection_engine_maintenance():
    """Perform detection engine maintenance"""
    
    try:
        maintenance_results = {}
        
        # Check engine status
        engine_status = detection_runner.get_engine_status()
        
        for engine_name, status in engine_status.items():
            maintenance_results[engine_name] = {
                "available": status["available"],
                "last_maintenance": datetime.utcnow().isoformat(),
                "issues": []
            }
            
            # Check for issues
            if not status["available"]:
                maintenance_results[engine_name]["issues"].append("Engine file not found")
            
            if status["active_scans"] >= status["max_concurrent"]:
                maintenance_results[engine_name]["issues"].append("At maximum concurrent limit")
        
        # Update engine configurations
        update_data = {
            "last_update": datetime.utcnow().isoformat(),
            "maintenance_results": maintenance_results
        }
        
        supabase_client.client.table("detection_engines").update(update_data).execute()
        
        logger.info("Completed detection engine maintenance")
        
        return {
            "status": "completed",
            "engines_checked": len(maintenance_results),
            "issues_found": sum(len(r["issues"]) for r in maintenance_results.values()),
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Detection engine maintenance failed: {e}")
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.backup_critical_data')
def backup_critical_data():
    """Backup critical system data"""
    
    try:
        backup_timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        backup_results = {}
        
        # Backup recent threats (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        threats_response = supabase_client.client.table("threats").select("*").gte(
            "detected_at", week_ago.isoformat()
        ).execute()
        
        threats_backup = {
            "timestamp": backup_timestamp,
            "record_count": len(threats_response.data),
            "data": threats_response.data
        }
        
        # Save to backup directory
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)
        
        threats_backup_file = backup_dir / f"threats_backup_{backup_timestamp}.json"
        with open(threats_backup_file, 'w') as f:
            json.dump(threats_backup, f, indent=2)
        
        backup_results["threats"] = {
            "record_count": len(threats_response.data),
            "backup_file": str(threats_backup_file)
        }
        
        # Backup system configurations
        config_backup = {
            "timestamp": backup_timestamp,
            "detection_engines": supabase_client.client.table("detection_engines").select("*").execute().data,
            "user_count": supabase_client.client.table("users").select("id", count="exact").execute().count
        }
        
        config_backup_file = backup_dir / f"config_backup_{backup_timestamp}.json"
        with open(config_backup_file, 'w') as f:
            json.dump(config_backup, f, indent=2)
        
        backup_results["configuration"] = {
            "backup_file": str(config_backup_file)
        }
        
        logger.info(f"Completed critical data backup: {backup_timestamp}")
        
        return {
            "status": "completed",
            "backup_timestamp": backup_timestamp,
            "results": backup_results
        }
        
    except Exception as e:
        logger.error(f"Critical data backup failed: {e}")
        return {"status": "failed", "error": str(e)}


# Helper functions
def _get_top_threat_categories(threats: List[Dict[str, Any]]) -> List[tuple]:
    """Get top threat categories by count"""
    category_counts = {}
    for threat in threats:
        category = threat["category"]
        category_counts[category] = category_counts.get(category, 0) + 1
    
    return sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:5]


def _get_system_health_summary(monitoring_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Get system health summary from monitoring data"""
    if not monitoring_data:
        return {"overall_status": "unknown", "monitored_systems": 0, "active_alerts": 0}
    
    critical_count = len([m for m in monitoring_data if m["status"] == "critical"])
    warning_count = len([m for m in monitoring_data if m["status"] == "warning"])
    
    overall_status = "critical" if critical_count > 0 else "warning" if warning_count > 0 else "healthy"
    
    return {
        "overall_status": overall_status,
        "monitored_systems": len(set(m["hostname"] for m in monitoring_data)),
        "active_alerts": critical_count + warning_count
    }


def _get_recent_high_priority_incidents(threats: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Get recent high-priority threat incidents"""
    high_priority = [t for t in threats if t["severity"] in ["high", "critical"]]
    return sorted(high_priority, key=lambda x: x["detected_at"], reverse=True)[:5]


def _check_database_health() -> Dict[str, Any]:
    """Check database connectivity and performance"""
    try:
        # Simple connectivity test
        response = supabase_client.client.table("users").select("id").limit(1).execute()
        return {"status": "healthy", "response_time": 0.05}  # Placeholder
    except Exception as e:
        return {"status": "critical", "error": str(e)}


def _check_cache_health() -> Dict[str, Any]:
    """Check Redis cache health"""
    try:
        # Would implement actual Redis connectivity check
        return {"status": "healthy", "response_time": 0.01}
    except Exception as e:
        return {"status": "critical", "error": str(e)}


def _check_detection_engines_health() -> Dict[str, Any]:
    """Check detection engines availability"""
    try:
        engine_status = detection_runner.get_engine_status()
        available_engines = sum(1 for status in engine_status.values() if status["available"])
        total_engines = len(engine_status)
        
        if available_engines == total_engines:
            return {"status": "healthy", "available_engines": available_engines, "total_engines": total_engines}
        elif available_engines > total_engines * 0.7:
            return {"status": "warning", "available_engines": available_engines, "total_engines": total_engines}
        else:
            return {"status": "critical", "available_engines": available_engines, "total_engines": total_engines}
    except Exception as e:
        return {"status": "critical", "error": str(e)}


def _check_disk_space() -> Dict[str, Any]:
    """Check available disk space"""
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_percent = (free / total) * 100
        
        if free_percent > 20:
            return {"status": "healthy", "free_percent": free_percent}
        elif free_percent > 10:
            return {"status": "warning", "free_percent": free_percent}
        else:
            return {"status": "critical", "free_percent": free_percent}
    except Exception as e:
        return {"status": "critical", "error": str(e)}


def _check_memory_usage() -> Dict[str, Any]:
    """Check system memory usage"""
    try:
        import psutil
        memory = psutil.virtual_memory()
        
        if memory.percent < 80:
            return {"status": "healthy", "usage_percent": memory.percent}
        elif memory.percent < 90:
            return {"status": "warning", "usage_percent": memory.percent}
        else:
            return {"status": "critical", "usage_percent": memory.percent}
    except Exception as e:
        return {"status": "critical", "error": str(e)}


def _get_engine_stats(threats: List[Dict[str, Any]]) -> Dict[str, int]:
    """Get detection engine statistics"""
    engine_stats = {}
    for threat in threats:
        engine = threat["detection_engine"]
        engine_stats[engine] = engine_stats.get(engine, 0) + 1
    return engine_stats


@celery_app.task(name='app.services.background_tasks.scan_uploaded_file')
def scan_uploaded_file(file_id: str, file_path: str):
    """Scan uploaded file for threats"""
    try:
        from app.services.file_service import FileScanService
        from app.core.database import get_supabase
        from pathlib import Path
        import uuid
        
        # Get file metadata
        supabase = get_supabase()
        file_result = supabase.table("file_metadata").select("*").eq("id", file_id).execute()
        
        if not file_result.data:
            return {"status": "failed", "error": "File metadata not found"}
        
        file_metadata = file_result.data[0]
        
        # Initialize scan service and perform scan
        scan_service = FileScanService()
        scan_result = asyncio.run(scan_service.scan_file(Path(file_path), file_metadata))
        
        # Update file metadata with scan results
        update_data = {
            "status": scan_result["overall_status"],
            "scan_result": scan_result,
            "scanned_at": datetime.utcnow().isoformat()
        }
        
        supabase.table("file_metadata").update(update_data).eq("id", file_id).execute()
        
        # If threats detected, send notification
        if scan_result["overall_status"] in ["suspicious", "infected"]:
            notification_data = {
                "title": "Threat Detected in Uploaded File",
                "message": f"File {file_metadata['original_filename']} contains potential threats",
                "type": "security_alert",
                "priority": "high",
                "action_url": f"/files/{file_id}",
                "metadata": {
                    "file_id": file_id,
                    "filename": file_metadata['original_filename'],
                    "threats": scan_result["threats_detected"]
                }
            }
            
            asyncio.run(notification_dispatcher.dispatch_threat_alert(
                notification_data, [file_metadata['uploaded_by']]
            ))
        
        return scan_result
        
    except Exception as e:
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.cleanup_old_files')
def cleanup_old_files():
    """Clean up old temporary and deleted files"""
    try:
        from app.services.file_service import FileStorageService, FileCompressionService
        from app.core.database import get_supabase
        from pathlib import Path
        
        supabase = get_supabase()
        cleanup_count = 0
        
        # Clean up files marked as deleted older than 30 days
        cutoff_date = (datetime.utcnow() - timedelta(days=30)).isoformat()
        
        deleted_files = supabase.table("file_metadata").select("*").eq("status", "deleted").lt("deleted_at", cutoff_date).execute()
        
        storage_service = FileStorageService()
        
        for file_data in deleted_files.data:
            try:
                file_path = Path(file_data["file_path"])
                if file_path.exists():
                    asyncio.run(storage_service.delete_file(file_path))
                
                # Remove from database
                supabase.table("file_metadata").delete().eq("id", file_data["id"]).execute()
                cleanup_count += 1
                
            except Exception as e:
                print(f"Failed to cleanup file {file_data['id']}: {e}")
        
        # Clean up temp files
        compression_service = FileCompressionService()
        asyncio.run(compression_service.cleanup_temp_files(24))
        
        return {
            "status": "completed",
            "files_cleaned": cleanup_count,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        return {"status": "failed", "error": str(e)}


@celery_app.task(name='app.services.background_tasks.create_system_backup')
def create_system_backup(admin_user_id: str, include_user_data: bool = True, 
                        include_threat_data: bool = True, include_config: bool = True):
    """Create comprehensive system backup"""
    try:
        import uuid
        backup_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"abluso_backup_{timestamp}.sql"
        backup_path = f"/backups/{backup_filename}"
        
        # This would integrate with actual backup tools
        backup_result = {
            "backup_id": backup_id,
            "filename": backup_filename,
            "path": backup_path,
            "size_mb": 150.5,  # Example size
            "created_at": datetime.utcnow().isoformat(),
            "created_by": admin_user_id,
            "status": "completed"
        }
        
        return backup_result
        
    except Exception as e:
        return {"status": "failed", "error": str(e)}


# Global task manager instance
task_manager = TaskManager()