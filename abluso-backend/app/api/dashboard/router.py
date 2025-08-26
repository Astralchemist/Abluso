from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.core.supabase.client import supabase_client
from app.api.auth.router import verify_access_token
from pydantic import BaseModel

router = APIRouter()


class DashboardMetrics(BaseModel):
    total_threats: int
    active_threats: int
    resolved_threats: int
    critical_alerts: int
    system_health: str
    detection_rate: float
    last_updated: datetime


class ThreatDistribution(BaseModel):
    category: str
    count: int
    percentage: float


class SystemHealthSummary(BaseModel):
    overall_status: str
    monitored_systems: int
    active_alerts: int
    performance_score: float


@router.get("/overview", response_model=DashboardMetrics)
async def get_dashboard_overview(token: str = Depends(verify_access_token)):
    """Get main dashboard overview metrics"""
    try:
        # Get threat metrics
        total_threats_response = supabase_client.client.table("threats").select("id", count="exact").execute()
        total_threats = total_threats_response.count or 0
        
        active_threats_response = supabase_client.client.table("threats").select("id", count="exact").in_(
            "status", ["detected", "investigating", "confirmed"]
        ).execute()
        active_threats = active_threats_response.count or 0
        
        resolved_threats_response = supabase_client.client.table("threats").select("id", count="exact").eq(
            "status", "resolved"
        ).execute()
        resolved_threats = resolved_threats_response.count or 0
        
        critical_threats_response = supabase_client.client.table("threats").select("id", count="exact").eq(
            "severity", "critical"
        ).in_("status", ["detected", "investigating", "confirmed"]).execute()
        critical_alerts = critical_threats_response.count or 0
        
        # Get system health from monitoring data
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        system_monitoring_response = supabase_client.client.table("system_monitoring").select("status").gte(
            "timestamp", one_hour_ago.isoformat()
        ).execute()
        
        monitoring_data = system_monitoring_response.data
        if monitoring_data:
            critical_systems = len([m for m in monitoring_data if m["status"] == "critical"])
            warning_systems = len([m for m in monitoring_data if m["status"] == "warning"])
            total_systems = len(monitoring_data)
            
            if critical_systems > 0:
                system_health = "critical"
            elif warning_systems > total_systems * 0.3:
                system_health = "warning"
            else:
                system_health = "healthy"
        else:
            system_health = "unknown"
        
        # Calculate detection rate
        false_positives_response = supabase_client.client.table("threats").select("id", count="exact").eq(
            "status", "false_positive"
        ).execute()
        false_positives = false_positives_response.count or 0
        
        detection_rate = (total_threats / max(total_threats + false_positives, 1)) * 100
        
        return DashboardMetrics(
            total_threats=total_threats,
            active_threats=active_threats,
            resolved_threats=resolved_threats,
            critical_alerts=critical_alerts,
            system_health=system_health,
            detection_rate=round(detection_rate, 2),
            last_updated=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard overview: {str(e)}")


@router.get("/threat-distribution", response_model=List[ThreatDistribution])
async def get_threat_distribution(
    days: int = 7,
    token: str = Depends(verify_access_token)
):
    """Get threat distribution by category for the last N days"""
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        response = supabase_client.client.table("threats").select("category").gte(
            "detected_at", start_date.isoformat()
        ).execute()
        
        threats = response.data
        total_threats = len(threats)
        
        if total_threats == 0:
            return []
        
        # Count by category
        category_counts = {}
        for threat in threats:
            category = threat["category"]
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Convert to response format
        distribution = []
        for category, count in category_counts.items():
            percentage = (count / total_threats) * 100
            distribution.append(ThreatDistribution(
                category=category,
                count=count,
                percentage=round(percentage, 2)
            ))
        
        # Sort by count descending
        distribution.sort(key=lambda x: x.count, reverse=True)
        
        return distribution
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get threat distribution: {str(e)}")


@router.get("/threat-timeline")
async def get_threat_timeline(
    days: int = 30,
    token: str = Depends(verify_access_token)
):
    """Get threat detection timeline for the last N days"""
    try:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        response = supabase_client.client.table("threats").select(
            "detected_at, severity, category"
        ).gte("detected_at", start_date.isoformat()).order("detected_at", desc=False).execute()
        
        threats = response.data
        
        # Group by day
        timeline_data = {}
        for threat in threats:
            date_str = threat["detected_at"][:10]  # Extract YYYY-MM-DD
            
            if date_str not in timeline_data:
                timeline_data[date_str] = {
                    "date": date_str,
                    "total": 0,
                    "critical": 0,
                    "high": 0,
                    "medium": 0,
                    "low": 0
                }
            
            timeline_data[date_str]["total"] += 1
            severity = threat["severity"]
            if severity in timeline_data[date_str]:
                timeline_data[date_str][severity] += 1
        
        # Convert to list and sort by date
        timeline = list(timeline_data.values())
        timeline.sort(key=lambda x: x["date"])
        
        return timeline
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get threat timeline: {str(e)}")


@router.get("/system-health", response_model=SystemHealthSummary)
async def get_system_health(token: str = Depends(verify_access_token)):
    """Get comprehensive system health summary"""
    try:
        # Get recent monitoring data (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        response = supabase_client.client.table("system_monitoring").select("*").gte(
            "timestamp", one_hour_ago.isoformat()
        ).execute()
        
        monitoring_data = response.data
        
        if not monitoring_data:
            return SystemHealthSummary(
                overall_status="unknown",
                monitored_systems=0,
                active_alerts=0,
                performance_score=0.0
            )
        
        # Count unique hostnames
        unique_hostnames = len(set([m["hostname"] for m in monitoring_data]))
        
        # Count alerts
        critical_count = len([m for m in monitoring_data if m["status"] == "critical"])
        warning_count = len([m for m in monitoring_data if m["status"] == "warning"])
        active_alerts = critical_count + warning_count
        
        # Determine overall status
        if critical_count > 0:
            overall_status = "critical"
        elif warning_count > len(monitoring_data) * 0.3:
            overall_status = "warning"
        else:
            overall_status = "healthy"
        
        # Calculate performance score (0-100)
        normal_count = len([m for m in monitoring_data if m["status"] == "normal"])
        performance_score = (normal_count / len(monitoring_data)) * 100 if monitoring_data else 0
        
        return SystemHealthSummary(
            overall_status=overall_status,
            monitored_systems=unique_hostnames,
            active_alerts=active_alerts,
            performance_score=round(performance_score, 2)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get system health: {str(e)}")


@router.get("/recent-threats")
async def get_recent_threats(
    limit: int = 10,
    token: str = Depends(verify_access_token)
):
    """Get most recent threats for dashboard display"""
    try:
        response = supabase_client.client.table("threats").select(
            "id, title, severity, category, status, detected_at"
        ).order("detected_at", desc=True).limit(limit).execute()
        
        return response.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recent threats: {str(e)}")


@router.get("/active-detections")
async def get_active_detections(token: str = Depends(verify_access_token)):
    """Get currently active detection engines and their status"""
    try:
        # Get detection engine configurations
        response = supabase_client.client.table("detection_engines").select("*").eq(
            "is_enabled", True
        ).execute()
        
        engines = response.data
        
        # Get recent activity for each engine (last hour)
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        
        for engine in engines:
            # Count recent threats detected by this engine
            threat_response = supabase_client.client.table("threats").select("id", count="exact").eq(
                "detection_engine", engine["name"]
            ).gte("detected_at", one_hour_ago.isoformat()).execute()
            
            engine["recent_detections"] = threat_response.count or 0
            
            # Get last detection time
            last_detection_response = supabase_client.client.table("threats").select(
                "detected_at"
            ).eq("detection_engine", engine["name"]).order("detected_at", desc=True).limit(1).execute()
            
            if last_detection_response.data:
                engine["last_detection"] = last_detection_response.data[0]["detected_at"]
            else:
                engine["last_detection"] = None
        
        return engines
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get active detections: {str(e)}")


@router.get("/performance-metrics")
async def get_performance_metrics(
    hours: int = 24,
    token: str = Depends(verify_access_token)
):
    """Get system performance metrics for the last N hours"""
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        # Get system monitoring metrics
        response = supabase_client.client.table("system_monitoring").select("*").gte(
            "timestamp", start_time.isoformat()
        ).execute()
        
        metrics = response.data
        
        if not metrics:
            return {
                "total_metrics": 0,
                "average_performance": 0,
                "uptime_percentage": 0,
                "error_rate": 0
            }
        
        # Calculate performance metrics
        total_metrics = len(metrics)
        normal_metrics = len([m for m in metrics if m["status"] == "normal"])
        error_metrics = len([m for m in metrics if m["status"] == "critical"])
        
        average_performance = (normal_metrics / total_metrics) * 100
        uptime_percentage = ((total_metrics - error_metrics) / total_metrics) * 100
        error_rate = (error_metrics / total_metrics) * 100
        
        return {
            "total_metrics": total_metrics,
            "average_performance": round(average_performance, 2),
            "uptime_percentage": round(uptime_percentage, 2),
            "error_rate": round(error_rate, 2),
            "measurement_period_hours": hours
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get performance metrics: {str(e)}")


@router.get("/alerts-summary")
async def get_alerts_summary(
    hours: int = 24,
    token: str = Depends(verify_access_token)
):
    """Get summary of alerts for the last N hours"""
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)
        
        # Get threat alerts
        threat_response = supabase_client.client.table("threats").select("severity").gte(
            "detected_at", start_time.isoformat()
        ).in_("status", ["detected", "investigating", "confirmed"]).execute()
        
        threats = threat_response.data
        
        # Get system monitoring alerts
        monitoring_response = supabase_client.client.table("system_monitoring").select("status").gte(
            "timestamp", start_time.isoformat()
        ).in_("status", ["warning", "critical"]).execute()
        
        monitoring_alerts = monitoring_response.data
        
        # Count by severity/status
        threat_summary = {
            "critical": len([t for t in threats if t["severity"] == "critical"]),
            "high": len([t for t in threats if t["severity"] == "high"]),
            "medium": len([t for t in threats if t["severity"] == "medium"]),
            "low": len([t for t in threats if t["severity"] == "low"])
        }
        
        system_summary = {
            "critical": len([m for m in monitoring_alerts if m["status"] == "critical"]),
            "warning": len([m for m in monitoring_alerts if m["status"] == "warning"])
        }
        
        total_alerts = (
            threat_summary["critical"] + threat_summary["high"] + 
            threat_summary["medium"] + threat_summary["low"] +
            system_summary["critical"] + system_summary["warning"]
        )
        
        return {
            "total_alerts": total_alerts,
            "threat_alerts": threat_summary,
            "system_alerts": system_summary,
            "period_hours": hours,
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get alerts summary: {str(e)}")