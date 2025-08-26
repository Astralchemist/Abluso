from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class ThreatSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ThreatStatus(str, Enum):
    DETECTED = "detected"
    INVESTIGATING = "investigating"
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class ThreatCategory(str, Enum):
    EXPLOIT_CHAIN = "exploit_chain"
    ROP_CHAIN = "rop_chain"
    PAYLOAD_ANALYSIS = "payload_analysis"
    PERSISTENCE = "persistence"
    EVASION = "evasion"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    LATERAL_MOVEMENT = "lateral_movement"
    DATA_EXFILTRATION = "data_exfiltration"
    SYSTEM_COMPROMISE = "system_compromise"


class ThreatBase(BaseModel):
    title: str
    description: str
    category: ThreatCategory
    severity: ThreatSeverity
    source_ip: Optional[str] = None
    target_ip: Optional[str] = None
    source_file: Optional[str] = None
    detection_engine: str
    raw_data: Dict[str, Any] = {}


class ThreatCreate(ThreatBase):
    pass


class ThreatUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[ThreatSeverity] = None
    status: Optional[ThreatStatus] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class ThreatInDB(ThreatBase):
    id: str
    status: ThreatStatus = ThreatStatus.DETECTED
    detected_at: datetime
    updated_at: Optional[datetime] = None
    assigned_to: Optional[str] = None
    resolved_at: Optional[datetime] = None
    notes: Optional[str] = None


class Threat(ThreatInDB):
    pass


class ThreatMetrics(BaseModel):
    total_threats: int
    critical_threats: int
    high_threats: int
    medium_threats: int
    low_threats: int
    resolved_threats: int
    false_positives: int
    detection_rate: float
    resolution_time_avg: float  # in minutes


class ThreatIndicator(BaseModel):
    type: str  # ip, domain, hash, etc.
    value: str
    threat_id: str
    confidence: float
    first_seen: datetime
    last_seen: datetime


class ThreatTimeline(BaseModel):
    threat_id: str
    timestamp: datetime
    event_type: str
    description: str
    user_id: Optional[str] = None
    metadata: Dict[str, Any] = {}