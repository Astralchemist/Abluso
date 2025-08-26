from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List, Optional
from datetime import datetime, timedelta
import asyncio
import subprocess
import json

from app.models.threat import Threat, ThreatCreate, ThreatUpdate, ThreatMetrics
from app.core.supabase.client import supabase_client
from app.api.auth.router import verify_access_token
from app.core.websocket.manager import WebSocketManager

router = APIRouter()


class ThreatDetectionService:
    def __init__(self):
        self.detection_engines = {
            "exploit_chain": "detection_engines/threat_detection/exploit_chain_detector.py",
            "rop_chain": "detection_engines/threat_detection/rop_chain_detector.py",
            "payload_analysis": "detection_engines/threat_detection/staged_payload_detector.py",
            "evasion": "detection_engines/threat_detection/comprehensive_evasion_detector.py",
            "gpu_masquerading": "detection_engines/threat_detection/gpu_traffic_masquerading_detector.py"
        }

    async def run_detection(self, engine_type: str, target_data: dict) -> dict:
        """Run specific detection engine"""
        if engine_type not in self.detection_engines:
            raise ValueError(f"Unknown detection engine: {engine_type}")
        
        engine_path = self.detection_engines[engine_type]
        
        try:
            # Run detection engine as subprocess
            cmd = ["python", engine_path, "--json-input", json.dumps(target_data)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {"error": result.stderr, "status": "failed"}
        except Exception as e:
            return {"error": str(e), "status": "failed"}

    async def create_threat_alert(self, detection_result: dict, engine_type: str) -> str:
        """Create threat in database and send real-time alert"""
        threat_data = {
            "title": detection_result.get("title", f"{engine_type.title()} Detection"),
            "description": detection_result.get("description", "Threat detected by automated system"),
            "category": detection_result.get("category", engine_type),
            "severity": detection_result.get("severity", "medium"),
            "detection_engine": engine_type,
            "raw_data": detection_result,
            "detected_at": datetime.utcnow().isoformat()
        }
        
        # Insert into database
        response = supabase_client.client.table("threats").insert(threat_data).execute()
        
        if response.data:
            threat_id = response.data[0]["id"]
            
            # Send real-time alert via WebSocket
            websocket_manager = WebSocketManager()
            await websocket_manager.send_threat_alert({
                "threat_id": threat_id,
                "title": threat_data["title"],
                "severity": threat_data["severity"],
                "category": threat_data["category"]
            })
            
            return threat_id
        else:
            raise HTTPException(status_code=500, detail="Failed to create threat alert")


detection_service = ThreatDetectionService()


@router.get("/threats", response_model=List[Threat])
async def get_threats(
    limit: int = 100,
    offset: int = 0,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    token: str = Depends(verify_access_token)
):
    """Get list of threats with optional filtering"""
    try:
        query = supabase_client.client.table("threats").select("*")
        
        if severity:
            query = query.eq("severity", severity)
        if status:
            query = query.eq("status", status)
            
        query = query.order("detected_at", desc=True).range(offset, offset + limit - 1)
        
        response = query.execute()
        
        return [Threat(**threat) for threat in response.data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch threats: {str(e)}")


@router.get("/threats/{threat_id}", response_model=Threat)
async def get_threat(threat_id: str, token: str = Depends(verify_access_token)):
    """Get specific threat by ID"""
    try:
        response = supabase_client.client.table("threats").select("*").eq("id", threat_id).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Threat not found")
        
        return Threat(**response.data[0])
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch threat: {str(e)}")


@router.post("/threats", response_model=Threat)
async def create_threat(
    threat: ThreatCreate,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Create new threat manually"""
    try:
        threat_data = threat.dict()
        threat_data["detected_at"] = datetime.utcnow().isoformat()
        
        response = supabase_client.client.table("threats").insert(threat_data).execute()
        
        if response.data:
            # Send real-time notification
            background_tasks.add_task(
                send_threat_notification,
                response.data[0]
            )
            return Threat(**response.data[0])
        else:
            raise HTTPException(status_code=500, detail="Failed to create threat")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create threat: {str(e)}")


@router.put("/threats/{threat_id}", response_model=Threat)
async def update_threat(
    threat_id: str,
    threat_update: ThreatUpdate,
    token: str = Depends(verify_access_token)
):
    """Update existing threat"""
    try:
        update_data = {k: v for k, v in threat_update.dict().items() if v is not None}
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        response = supabase_client.client.table("threats").update(update_data).eq("id", threat_id).execute()
        
        if response.data:
            return Threat(**response.data[0])
        else:
            raise HTTPException(status_code=404, detail="Threat not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update threat: {str(e)}")


@router.post("/scan/exploit-chain")
async def scan_exploit_chain(
    target_data: dict,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Run exploit chain detection"""
    try:
        result = await detection_service.run_detection("exploit_chain", target_data)
        
        if result.get("threat_detected"):
            threat_id = await detection_service.create_threat_alert(result, "exploit_chain")
            return {"status": "threat_detected", "threat_id": threat_id, "details": result}
        else:
            return {"status": "clean", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.post("/scan/rop-chain")
async def scan_rop_chain(
    target_data: dict,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Run ROP chain detection"""
    try:
        result = await detection_service.run_detection("rop_chain", target_data)
        
        if result.get("threat_detected"):
            threat_id = await detection_service.create_threat_alert(result, "rop_chain")
            return {"status": "threat_detected", "threat_id": threat_id, "details": result}
        else:
            return {"status": "clean", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.post("/scan/payload-analysis")
async def scan_payload(
    target_data: dict,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Run payload analysis"""
    try:
        result = await detection_service.run_detection("payload_analysis", target_data)
        
        if result.get("threat_detected"):
            threat_id = await detection_service.create_threat_alert(result, "payload_analysis")
            return {"status": "threat_detected", "threat_id": threat_id, "details": result}
        else:
            return {"status": "clean", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@router.post("/scan/comprehensive")
async def comprehensive_scan(
    target_data: dict,
    background_tasks: BackgroundTasks,
    token: str = Depends(verify_access_token)
):
    """Run comprehensive threat detection across all engines"""
    try:
        results = {}
        threats_detected = []
        
        # Run all detection engines
        for engine_type in detection_service.detection_engines.keys():
            result = await detection_service.run_detection(engine_type, target_data)
            results[engine_type] = result
            
            if result.get("threat_detected"):
                threat_id = await detection_service.create_threat_alert(result, engine_type)
                threats_detected.append({"engine": engine_type, "threat_id": threat_id})
        
        return {
            "status": "completed",
            "threats_detected": len(threats_detected),
            "threat_details": threats_detected,
            "scan_results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comprehensive scan failed: {str(e)}")


@router.get("/metrics", response_model=ThreatMetrics)
async def get_threat_metrics(token: str = Depends(verify_access_token)):
    """Get threat detection metrics and statistics"""
    try:
        # Get threat counts by severity
        total_response = supabase_client.client.table("threats").select("id", count="exact").execute()
        total_threats = total_response.count or 0
        
        critical_response = supabase_client.client.table("threats").select("id", count="exact").eq("severity", "critical").execute()
        critical_threats = critical_response.count or 0
        
        high_response = supabase_client.client.table("threats").select("id", count="exact").eq("severity", "high").execute()
        high_threats = high_response.count or 0
        
        medium_response = supabase_client.client.table("threats").select("id", count="exact").eq("severity", "medium").execute()
        medium_threats = medium_response.count or 0
        
        low_response = supabase_client.client.table("threats").select("id", count="exact").eq("severity", "low").execute()
        low_threats = low_response.count or 0
        
        resolved_response = supabase_client.client.table("threats").select("id", count="exact").eq("status", "resolved").execute()
        resolved_threats = resolved_response.count or 0
        
        false_positive_response = supabase_client.client.table("threats").select("id", count="exact").eq("status", "false_positive").execute()
        false_positives = false_positive_response.count or 0
        
        # Calculate detection rate (threats detected vs resolved + false positives)
        detection_rate = (total_threats / max(total_threats + false_positives, 1)) * 100
        
        # Calculate average resolution time (placeholder - would need more complex query)
        resolution_time_avg = 45.5  # minutes - would calculate from resolved threats
        
        return ThreatMetrics(
            total_threats=total_threats,
            critical_threats=critical_threats,
            high_threats=high_threats,
            medium_threats=medium_threats,
            low_threats=low_threats,
            resolved_threats=resolved_threats,
            false_positives=false_positives,
            detection_rate=detection_rate,
            resolution_time_avg=resolution_time_avg
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")


async def send_threat_notification(threat_data: dict):
    """Background task to send threat notifications"""
    websocket_manager = WebSocketManager()
    await websocket_manager.send_threat_alert({
        "threat_id": threat_data["id"],
        "title": threat_data["title"],
        "severity": threat_data["severity"],
        "category": threat_data["category"]
    })