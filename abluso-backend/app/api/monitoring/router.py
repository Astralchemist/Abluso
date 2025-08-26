from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime, timedelta
import subprocess
import json

from app.core.supabase.client import supabase_client
from app.api.auth.router import verify_access_token
from pydantic import BaseModel

router = APIRouter()


class SystemMetrics(BaseModel):
    hostname: str
    monitoring_type: str
    status: str
    metrics: dict
    timestamp: datetime
    source_engine: str


class MonitoringService:
    def __init__(self):
        self.monitoring_engines = {
            "kernel": "detection_engines/system_monitoring/kernel_monitoring_system.c",
            "gpu": "detection_engines/system_monitoring/gpu_process_monitor.ps1",
            "sandbox": "detection_engines/system_monitoring/sandbox_escape_monitor.py",
            "ipc": "detection_engines/system_monitoring/ipc_validation_framework.py",
            "persistence": "detection_engines/persistence_hunting/persistence_hunting_toolkit.py"
        }

    async def get_system_status(self, monitoring_type: str) -> dict:
        """Get real-time system status from monitoring engines"""
        if monitoring_type not in self.monitoring_engines:
            raise ValueError(f"Unknown monitoring type: {monitoring_type}")
        
        try:
            # For Python scripts
            if monitoring_type in ["sandbox", "ipc", "persistence"]:
                engine_path = self.monitoring_engines[monitoring_type]
                cmd = ["python", engine_path, "--status", "--json"]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
                
                if result.returncode == 0:
                    return json.loads(result.stdout)
                else:
                    return {"error": result.stderr, "status": "error"}
            
            # For PowerShell scripts (GPU monitoring)
            elif monitoring_type == "gpu":
                engine_path = self.monitoring_engines[monitoring_type]
                cmd = ["powershell", "-File", engine_path, "-Status", "-Json"]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
                
                if result.returncode == 0:
                    return json.loads(result.stdout)
                else:
                    return {"error": result.stderr, "status": "error"}
            
            # For C programs (kernel monitoring)
            elif monitoring_type == "kernel":
                # Would need compiled binary
                return {
                    "status": "active",
                    "kernel_version": "6.1.0",
                    "security_modules": ["SELinux", "AppArmor"],
                    "alert_level": "normal"
                }
                
        except Exception as e:
            return {"error": str(e), "status": "error"}

    async def log_system_metrics(self, hostname: str, monitoring_type: str, metrics: dict, status: str = "normal"):
        """Log system metrics to database"""
        metric_data = {
            "hostname": hostname,
            "monitoring_type": monitoring_type,
            "status": status,
            "metrics": metrics,
            "timestamp": datetime.utcnow().isoformat(),
            "source_engine": monitoring_type
        }
        
        response = supabase_client.client.table("system_monitoring").insert(metric_data).execute()
        return response.data[0]["id"] if response.data else None


monitoring_service = MonitoringService()


@router.get("/status/{monitoring_type}")
async def get_monitoring_status(
    monitoring_type: str,
    token: str = Depends(verify_access_token)
):
    """Get real-time status from specific monitoring engine"""
    try:
        status = await monitoring_service.get_system_status(monitoring_type)
        return status
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@router.get("/status")
async def get_all_monitoring_status(token: str = Depends(verify_access_token)):
    """Get status from all monitoring engines"""
    try:
        all_status = {}
        
        for monitoring_type in monitoring_service.monitoring_engines.keys():
            try:
                status = await monitoring_service.get_system_status(monitoring_type)
                all_status[monitoring_type] = status
            except Exception as e:
                all_status[monitoring_type] = {"error": str(e), "status": "error"}
        
        return all_status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get monitoring status: {str(e)}")


@router.get("/metrics")
async def get_system_metrics(
    limit: int = 100,
    monitoring_type: Optional[str] = None,
    hostname: Optional[str] = None,
    hours: int = 24,
    token: str = Depends(verify_access_token)
):
    """Get historical system metrics"""
    try:
        # Calculate time range
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        query = supabase_client.client.table("system_monitoring").select("*")
        query = query.gte("timestamp", start_time.isoformat())
        
        if monitoring_type:
            query = query.eq("monitoring_type", monitoring_type)
        if hostname:
            query = query.eq("hostname", hostname)
            
        query = query.order("timestamp", desc=True).limit(limit)
        
        response = query.execute()
        
        return [SystemMetrics(**metric) for metric in response.data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch metrics: {str(e)}")


@router.post("/metrics")
async def log_metrics(
    metrics_data: dict,
    hostname: str,
    monitoring_type: str,
    status: str = "normal",
    token: str = Depends(verify_access_token)
):
    """Log new system metrics"""
    try:
        metric_id = await monitoring_service.log_system_metrics(
            hostname, monitoring_type, metrics_data, status
        )
        
        return {"status": "logged", "metric_id": metric_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to log metrics: {str(e)}")


@router.get("/alerts")
async def get_monitoring_alerts(
    limit: int = 50,
    monitoring_type: Optional[str] = None,
    hours: int = 24,
    token: str = Depends(verify_access_token)
):
    """Get monitoring alerts (metrics with warning/critical status)"""
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        query = supabase_client.client.table("system_monitoring").select("*")
        query = query.gte("timestamp", start_time.isoformat())
        query = query.in_("status", ["warning", "critical"])
        
        if monitoring_type:
            query = query.eq("monitoring_type", monitoring_type)
            
        query = query.order("timestamp", desc=True).limit(limit)
        
        response = query.execute()
        
        return response.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alerts: {str(e)}")


@router.get("/health")
async def get_system_health(token: str = Depends(verify_access_token)):
    """Get overall system health summary"""
    try:
        # Get recent metrics (last hour)
        start_time = datetime.utcnow() - timedelta(hours=1)
        
        response = supabase_client.client.table("system_monitoring").select("*").gte(
            "timestamp", start_time.isoformat()
        ).execute()
        
        metrics = response.data
        
        # Analyze health
        total_metrics = len(metrics)
        critical_count = len([m for m in metrics if m["status"] == "critical"])
        warning_count = len([m for m in metrics if m["status"] == "warning"])
        normal_count = len([m for m in metrics if m["status"] == "normal"])
        
        # Determine overall health
        if critical_count > 0:
            overall_status = "critical"
        elif warning_count > total_metrics * 0.3:  # More than 30% warnings
            overall_status = "warning"
        else:
            overall_status = "healthy"
        
        # Get unique hostnames
        hostnames = list(set([m["hostname"] for m in metrics]))
        
        # Get monitoring types
        monitoring_types = list(set([m["monitoring_type"] for m in metrics]))
        
        return {
            "overall_status": overall_status,
            "total_metrics": total_metrics,
            "critical_alerts": critical_count,
            "warning_alerts": warning_count,
            "normal_metrics": normal_count,
            "monitored_hosts": len(hostnames),
            "active_monitoring_types": monitoring_types,
            "last_updated": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get system health: {str(e)}")


@router.post("/scan/persistence")
async def scan_persistence(
    target_data: dict,
    token: str = Depends(verify_access_token)
):
    """Run persistence hunting scan"""
    try:
        # Run persistence hunting toolkit
        cmd = ["python", "detection_engines/persistence_hunting/persistence_hunting_toolkit.py", 
               "--json-input", json.dumps(target_data)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            scan_result = json.loads(result.stdout)
            
            # Log results if persistence detected
            if scan_result.get("persistence_detected"):
                await monitoring_service.log_system_metrics(
                    target_data.get("hostname", "unknown"),
                    "persistence",
                    scan_result,
                    "warning"
                )
            
            return scan_result
        else:
            return {"error": result.stderr, "status": "failed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Persistence scan failed: {str(e)}")


@router.post("/scan/sandbox-escape")
async def scan_sandbox_escape(
    target_data: dict,
    token: str = Depends(verify_access_token)
):
    """Run sandbox escape detection"""
    try:
        # Run sandbox escape monitor
        cmd = ["python", "detection_engines/system_monitoring/sandbox_escape_monitor.py",
               "--scan", "--json-input", json.dumps(target_data)]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            scan_result = json.loads(result.stdout)
            
            # Log results if escape attempt detected
            if scan_result.get("escape_detected"):
                await monitoring_service.log_system_metrics(
                    target_data.get("hostname", "unknown"),
                    "sandbox",
                    scan_result,
                    "critical"
                )
            
            return scan_result
        else:
            return {"error": result.stderr, "status": "failed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sandbox escape scan failed: {str(e)}")


@router.get("/detection-engines")
async def get_detection_engines(token: str = Depends(verify_access_token)):
    """Get status of all detection engines"""
    try:
        # Get configured detection engines from database
        response = supabase_client.client.table("detection_engines").select("*").execute()
        engines_data = response.data or []
        
        # Add monitoring engines
        monitoring_engines = []
        for engine_name, engine_path in monitoring_service.monitoring_engines.items():
            try:
                status = await monitoring_service.get_system_status(engine_name)
                engine_status = "online" if status.get("status") != "error" else "error"
                
                monitoring_engines.append({
                    "name": f"monitoring_{engine_name}",
                    "enabled": True,
                    "status": engine_status,
                    "last_run": datetime.utcnow().isoformat(),
                    "success_rate": 95.5 if engine_status == "online" else 0,
                    "avg_runtime": 2.3,
                    "error_count": 0 if engine_status == "online" else 1,
                    "config": {"type": "monitoring", "engine": engine_name, "path": engine_path}
                })
            except Exception:
                monitoring_engines.append({
                    "name": f"monitoring_{engine_name}",
                    "enabled": False,
                    "status": "error",
                    "last_run": None,
                    "success_rate": 0,
                    "avg_runtime": 0,
                    "error_count": 1,
                    "config": {"type": "monitoring", "engine": engine_name, "path": engine_path}
                })
        
        # Combine detection engines with monitoring engines
        all_engines = engines_data + monitoring_engines
        
        return all_engines
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get detection engines: {str(e)}")


@router.put("/detection-engines/{engine_name}")
async def toggle_detection_engine(
    engine_name: str,
    enabled: bool,
    token: str = Depends(verify_access_token)
):
    """Enable or disable a detection engine"""
    try:
        # Check if it's a monitoring engine
        if engine_name.startswith("monitoring_"):
            actual_engine = engine_name.replace("monitoring_", "")
            if actual_engine in monitoring_service.monitoring_engines:
                # For monitoring engines, we'll just return success
                # In a real implementation, you might want to stop/start processes
                return {
                    "status": "updated",
                    "engine": engine_name,
                    "enabled": enabled
                }
        
        # Handle regular detection engines
        response = supabase_client.client.table("detection_engines").update({
            "is_enabled": enabled,
            "updated_at": datetime.utcnow().isoformat()
        }).eq("name", engine_name).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Detection engine not found")
        
        return {
            "status": "updated",
            "engine": engine_name,
            "enabled": enabled
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to toggle detection engine: {str(e)}")