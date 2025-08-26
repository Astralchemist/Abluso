import asyncio
import subprocess
import json
import logging
import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import hashlib

from app.core.supabase.client import supabase_client
from app.core.websocket.manager import WebSocketManager
from app.models.threat import ThreatCreate, ThreatSeverity, ThreatCategory
from app.core.exceptions import DetectionEngineError
from app.core.logging_config import security_logger, api_logger

logger = logging.getLogger(__name__)


class DetectionEngineRunner:
    """Handles execution of detection engines"""
    
    def __init__(self):
        self.engines_dir = Path("detection_engines")
        self.engine_configs = self._load_engine_configs()
        self.active_scans = {}  # Track running scans
        
    def _load_engine_configs(self) -> Dict[str, Dict[str, Any]]:
        """Load detection engine configurations"""
        return {
            # Threat Detection Engines
            "exploit_chain": {
                "path": self.engines_dir / "threat_detection" / "exploit_chain_detector.py",
                "category": ThreatCategory.EXPLOIT_CHAIN,
                "timeout": 60,
                "requires_admin": False,
                "max_concurrent": 5
            },
            "rop_chain": {
                "path": self.engines_dir / "threat_detection" / "rop_chain_detector.py",
                "category": ThreatCategory.ROP_CHAIN,
                "timeout": 45,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "payload_analysis": {
                "path": self.engines_dir / "threat_detection" / "staged_payload_detector.py",
                "category": ThreatCategory.PAYLOAD_ANALYSIS,
                "timeout": 120,
                "requires_admin": False,
                "max_concurrent": 2
            },
            "evasion_detection": {
                "path": self.engines_dir / "threat_detection" / "comprehensive_evasion_detector.py",
                "category": ThreatCategory.EVASION,
                "timeout": 90,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "gpu_masquerading": {
                "path": self.engines_dir / "threat_detection" / "gpu_traffic_masquerading_detector.py",
                "category": ThreatCategory.SYSTEM_COMPROMISE,
                "timeout": 75,
                "requires_admin": True,
                "max_concurrent": 2
            },
            
            # System Monitoring Engines
            "kernel_monitor": {
                "path": self.engines_dir / "system_monitoring" / "kernel_monitoring_system.c",
                "category": "system_monitoring",
                "timeout": 30,
                "requires_admin": True,
                "max_concurrent": 1,
                "needs_compilation": True
            },
            "gpu_monitor": {
                "path": self.engines_dir / "system_monitoring" / "gpu_process_monitor.ps1",
                "category": "system_monitoring",
                "timeout": 45,
                "requires_admin": True,
                "max_concurrent": 2,
                "executor": "powershell"
            },
            "sandbox_escape": {
                "path": self.engines_dir / "system_monitoring" / "sandbox_escape_monitor.py",
                "category": "system_monitoring",
                "timeout": 60,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "ipc_validation": {
                "path": self.engines_dir / "system_monitoring" / "ipc_validation_framework.py",
                "category": "system_monitoring",
                "timeout": 30,
                "requires_admin": False,
                "max_concurrent": 5
            },
            
            # Persistence Hunting Engines
            "persistence_hunter": {
                "path": self.engines_dir / "persistence_hunting" / "persistence_hunting_toolkit.py",
                "category": ThreatCategory.PERSISTENCE,
                "timeout": 180,
                "requires_admin": True,
                "max_concurrent": 2
            },
            "redundant_persistence": {
                "path": self.engines_dir / "persistence_hunting" / "redundant_persistence_hunter.py",
                "category": ThreatCategory.PERSISTENCE,
                "timeout": 120,
                "requires_admin": True,
                "max_concurrent": 2
            },
            "subtle_persistence": {
                "path": self.engines_dir / "persistence_hunting" / "subtle_persistence_detector.py",
                "category": ThreatCategory.PERSISTENCE,
                "timeout": 90,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "systemd_override": {
                "path": self.engines_dir / "persistence_hunting" / "systemd_override_detector.py",
                "category": ThreatCategory.PERSISTENCE,
                "timeout": 45,
                "requires_admin": True,
                "max_concurrent": 2
            },
            "wmi_persistence": {
                "path": self.engines_dir / "persistence_hunting" / "wmi_persistence_detector.ps1",
                "category": ThreatCategory.PERSISTENCE,
                "timeout": 60,
                "requires_admin": True,
                "max_concurrent": 2,
                "executor": "powershell"
            },
            
            # Advanced Analysis Engines
            "uaf_analysis": {
                "path": self.engines_dir / "advanced_analysis" / "uaf_exploitation_analysis.py",
                "category": ThreatCategory.PRIVILEGE_ESCALATION,
                "timeout": 150,
                "requires_admin": False,
                "max_concurrent": 2
            },
            "kernel_uaf": {
                "path": self.engines_dir / "advanced_analysis" / "kernel_uaf_analysis.c",
                "category": ThreatCategory.PRIVILEGE_ESCALATION,
                "timeout": 120,
                "requires_admin": True,
                "max_concurrent": 1,
                "needs_compilation": True
            },
            "ioctl_fuzzer": {
                "path": self.engines_dir / "advanced_analysis" / "ioctl_fuzzer.py",
                "category": ThreatCategory.PRIVILEGE_ESCALATION,
                "timeout": 300,
                "requires_admin": True,
                "max_concurrent": 1
            },
            "lotl_detection": {
                "path": self.engines_dir / "advanced_analysis" / "lotl_detection_system.py",
                "category": ThreatCategory.LATERAL_MOVEMENT,
                "timeout": 90,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "mobile_accessibility": {
                "path": self.engines_dir / "advanced_analysis" / "mobile_accessibility_detector.py",
                "category": ThreatCategory.DATA_EXFILTRATION,
                "timeout": 60,
                "requires_admin": False,
                "max_concurrent": 3
            },
            "jit_detection": {
                "path": self.engines_dir / "advanced_analysis" / "jit_detection_rules.js",
                "category": ThreatCategory.EXPLOIT_CHAIN,
                "timeout": 45,
                "requires_admin": False,
                "max_concurrent": 4,
                "executor": "node"
            },
            "shader_exploit": {
                "path": self.engines_dir / "advanced_analysis" / "shader_exploit_detection.yml",
                "category": ThreatCategory.SYSTEM_COMPROMISE,
                "timeout": 30,
                "requires_admin": False,
                "max_concurrent": 3,
                "is_config": True
            }
        }
    
    async def run_engine(
        self, 
        engine_name: str, 
        target_data: Dict[str, Any],
        user_id: str = None,
        scan_options: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Run a specific detection engine"""
        
        if engine_name not in self.engine_configs:
            raise DetectionEngineError(f"Unknown detection engine: {engine_name}")
        
        engine_config = self.engine_configs[engine_name]
        scan_id = self._generate_scan_id(engine_name, target_data)
        
        # Check if engine is already running for this data
        if scan_id in self.active_scans:
            return {
                "status": "already_running",
                "scan_id": scan_id,
                "message": "Scan already in progress for this target"
            }
        
        # Check concurrency limits
        active_count = len([
            s for s in self.active_scans.values() 
            if s["engine_name"] == engine_name and s["status"] == "running"
        ])
        
        if active_count >= engine_config["max_concurrent"]:
            return {
                "status": "rate_limited",
                "message": f"Too many concurrent scans for {engine_name}",
                "retry_after": 30
            }
        
        # Record scan start
        scan_info = {
            "scan_id": scan_id,
            "engine_name": engine_name,
            "user_id": user_id,
            "target_data": target_data,
            "scan_options": scan_options or {},
            "status": "running",
            "started_at": datetime.utcnow(),
            "timeout": engine_config["timeout"]
        }
        
        self.active_scans[scan_id] = scan_info
        
        try:
            # Log scan start
            api_logger.log_scan_operation(
                engine_name, target_data, user_id, 
                duration=None, result="started"
            )
            
            # Execute the engine
            result = await self._execute_engine(engine_config, target_data, scan_options)
            
            # Calculate duration
            duration = (datetime.utcnow() - scan_info["started_at"]).total_seconds()
            
            # Update scan info
            scan_info["status"] = "completed"
            scan_info["completed_at"] = datetime.utcnow()
            scan_info["duration"] = duration
            scan_info["result"] = result
            
            # Log scan completion
            api_logger.log_scan_operation(
                engine_name, target_data, user_id,
                duration=duration, result=result.get("status", "unknown"),
                threat_count=1 if result.get("threat_detected") else 0
            )
            
            return {
                "status": "completed",
                "scan_id": scan_id,
                "duration": duration,
                "result": result
            }
            
        except Exception as e:
            # Update scan info for error
            scan_info["status"] = "failed"
            scan_info["error"] = str(e)
            scan_info["completed_at"] = datetime.utcnow()
            
            logger.error(f"Engine {engine_name} failed: {e}")
            
            return {
                "status": "failed",
                "scan_id": scan_id,
                "error": str(e)
            }
        
        finally:
            # Clean up active scan tracking
            if scan_id in self.active_scans:
                # Keep scan info for a short time for status queries
                asyncio.create_task(self._cleanup_scan_info(scan_id, delay=300))  # 5 minutes
    
    async def _execute_engine(
        self, 
        engine_config: Dict[str, Any], 
        target_data: Dict[str, Any],
        scan_options: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Execute a detection engine"""
        
        engine_path = engine_config["path"]
        timeout = engine_config["timeout"]
        executor = engine_config.get("executor", "python")
        
        # Prepare command based on engine type
        if engine_config.get("is_config"):
            # Config-based engines (like YAML rules)
            return await self._process_config_engine(engine_path, target_data)
        
        elif engine_config.get("needs_compilation"):
            # Compiled engines (C/C++)
            return await self._execute_compiled_engine(engine_path, target_data, timeout)
        
        else:
            # Script-based engines
            return await self._execute_script_engine(
                engine_path, target_data, scan_options, timeout, executor
            )
    
    async def _execute_script_engine(
        self, 
        engine_path: Path, 
        target_data: Dict[str, Any],
        scan_options: Dict[str, Any],
        timeout: int,
        executor: str = "python"
    ) -> Dict[str, Any]:
        """Execute a script-based detection engine"""
        
        # Prepare input data
        input_data = {
            "target_data": target_data,
            "scan_options": scan_options or {},
            "timestamp": datetime.utcnow().isoformat()
        }
        
        input_json = json.dumps(input_data)
        
        # Prepare command
        if executor == "python":
            cmd = ["python", str(engine_path), "--json-input", input_json]
        elif executor == "powershell":
            cmd = ["powershell", "-File", str(engine_path), "-JsonInput", input_json]
        elif executor == "node":
            cmd = ["node", str(engine_path), "--json", input_json]
        else:
            raise DetectionEngineError(f"Unknown executor: {executor}")
        
        # Execute command
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=timeout
            )
            
            if process.returncode == 0:
                result = json.loads(stdout.decode())
                return result
            else:
                error_msg = stderr.decode() if stderr else "Unknown error"
                return {
                    "status": "error",
                    "error": error_msg,
                    "returncode": process.returncode
                }
                
        except asyncio.TimeoutError:
            return {
                "status": "timeout",
                "error": f"Engine execution timed out after {timeout} seconds"
            }
        except json.JSONDecodeError as e:
            return {
                "status": "parse_error",
                "error": f"Failed to parse engine output: {e}"
            }
        except Exception as e:
            return {
                "status": "execution_error",
                "error": str(e)
            }
    
    async def _execute_compiled_engine(
        self, 
        engine_path: Path, 
        target_data: Dict[str, Any], 
        timeout: int
    ) -> Dict[str, Any]:
        """Execute a compiled detection engine"""
        
        # For compiled engines, we need to compile first if needed
        executable_path = engine_path.with_suffix('.exe' if engine_path.suffix == '.c' else '')
        
        if not executable_path.exists() or executable_path.stat().st_mtime < engine_path.stat().st_mtime:
            # Need to compile
            compile_result = await self._compile_engine(engine_path)
            if not compile_result["success"]:
                return {
                    "status": "compilation_error",
                    "error": compile_result["error"]
                }
        
        # Execute compiled binary
        input_json = json.dumps(target_data)
        
        try:
            process = await asyncio.create_subprocess_exec(
                str(executable_path),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(input=input_json.encode()), 
                timeout=timeout
            )
            
            if process.returncode == 0:
                result = json.loads(stdout.decode())
                return result
            else:
                return {
                    "status": "error",
                    "error": stderr.decode() if stderr else "Unknown error"
                }
                
        except asyncio.TimeoutError:
            return {
                "status": "timeout",
                "error": f"Engine execution timed out after {timeout} seconds"
            }
        except Exception as e:
            return {
                "status": "execution_error",
                "error": str(e)
            }
    
    async def _compile_engine(self, source_path: Path) -> Dict[str, Any]:
        """Compile a C/C++ detection engine"""
        
        output_path = source_path.with_suffix('.exe')
        
        if source_path.suffix == '.c':
            # C compilation
            cmd = ["gcc", "-o", str(output_path), str(source_path), "-ljson-c"]
        elif source_path.suffix in ['.cpp', '.cxx']:
            # C++ compilation
            cmd = ["g++", "-o", str(output_path), str(source_path), "-ljsoncpp"]
        else:
            return {"success": False, "error": f"Unsupported source file: {source_path}"}
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return {"success": True}
            else:
                return {
                    "success": False,
                    "error": stderr.decode() if stderr else "Compilation failed"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _process_config_engine(
        self, 
        config_path: Path, 
        target_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process config-based engines (YAML rules, etc.)"""
        
        try:
            if config_path.suffix == '.yml' or config_path.suffix == '.yaml':
                import yaml
                with open(config_path, 'r') as f:
                    rules = yaml.safe_load(f)
                
                # Process YAML rules against target data
                return await self._apply_yaml_rules(rules, target_data)
            
            else:
                return {
                    "status": "unsupported_config",
                    "error": f"Unsupported config format: {config_path.suffix}"
                }
                
        except Exception as e:
            return {
                "status": "config_error",
                "error": str(e)
            }
    
    async def _apply_yaml_rules(
        self, 
        rules: Dict[str, Any], 
        target_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Apply YAML detection rules"""
        
        detections = []
        
        for rule_name, rule_config in rules.get("rules", {}).items():
            if self._match_rule(rule_config, target_data):
                detections.append({
                    "rule_name": rule_name,
                    "severity": rule_config.get("severity", "medium"),
                    "description": rule_config.get("description", "YAML rule matched")
                })
        
        if detections:
            return {
                "status": "threat_detected",
                "threat_detected": True,
                "detections": detections,
                "severity": max(d.get("severity", "low") for d in detections)
            }
        else:
            return {
                "status": "clean",
                "threat_detected": False
            }
    
    def _match_rule(self, rule_config: Dict[str, Any], target_data: Dict[str, Any]) -> bool:
        """Check if a YAML rule matches target data"""
        
        conditions = rule_config.get("conditions", [])
        
        for condition in conditions:
            field = condition.get("field")
            operator = condition.get("operator", "equals")
            value = condition.get("value")
            
            if field in target_data:
                target_value = target_data[field]
                
                if operator == "equals" and target_value == value:
                    return True
                elif operator == "contains" and value in str(target_value):
                    return True
                elif operator == "regex":
                    import re
                    if re.search(value, str(target_value)):
                        return True
        
        return False
    
    def _generate_scan_id(self, engine_name: str, target_data: Dict[str, Any]) -> str:
        """Generate a unique scan ID"""
        data_hash = hashlib.md5(json.dumps(target_data, sort_keys=True).encode()).hexdigest()[:8]
        timestamp = int(time.time())
        return f"{engine_name}_{timestamp}_{data_hash}"
    
    async def _cleanup_scan_info(self, scan_id: str, delay: int = 300):
        """Clean up scan info after delay"""
        await asyncio.sleep(delay)
        if scan_id in self.active_scans:
            del self.active_scans[scan_id]
    
    def get_scan_status(self, scan_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a running or completed scan"""
        return self.active_scans.get(scan_id)
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get status of all detection engines"""
        engine_status = {}
        
        for engine_name, config in self.engine_configs.items():
            active_scans = [
                s for s in self.active_scans.values()
                if s["engine_name"] == engine_name and s["status"] == "running"
            ]
            
            engine_status[engine_name] = {
                "available": config["path"].exists(),
                "active_scans": len(active_scans),
                "max_concurrent": config["max_concurrent"],
                "requires_admin": config["requires_admin"],
                "timeout": config["timeout"],
                "last_used": max(
                    [s["started_at"] for s in self.active_scans.values() 
                     if s["engine_name"] == engine_name],
                    default=None
                )
            }
        
        return engine_status


# Global detection engine runner
detection_runner = DetectionEngineRunner()