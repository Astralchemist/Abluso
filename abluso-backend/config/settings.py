from typing import Dict, Any, List, Optional
import os
from pathlib import Path
import json
import yaml


class ConfigManager:
    """Centralized configuration management"""
    
    def __init__(self):
        self.config_dir = Path("config")
        self.config_dir.mkdir(exist_ok=True)
        self._config_cache = {}
        self._load_default_configs()
    
    def _load_default_configs(self):
        """Load default configuration files"""
        self._create_default_configs()
        
        # Load detection engine configs
        self.detection_engines = self._load_config("detection_engines.yml")
        
        # Load notification configs
        self.notifications = self._load_config("notifications.yml")
        
        # Load monitoring configs
        self.monitoring = self._load_config("monitoring.yml")
        
        # Load security configs
        self.security = self._load_config("security.yml")
    
    def _create_default_configs(self):
        """Create default configuration files if they don't exist"""
        
        # Detection engines configuration
        detection_config = {
            "engines": {
                "exploit_chain": {
                    "enabled": True,
                    "timeout": 60,
                    "max_concurrent": 5,
                    "requires_admin": False,
                    "priority": "high",
                    "config": {
                        "deep_analysis": True,
                        "memory_scan": True,
                        "network_analysis": False
                    }
                },
                "rop_chain": {
                    "enabled": True,
                    "timeout": 45,
                    "max_concurrent": 3,
                    "requires_admin": False,
                    "priority": "high",
                    "config": {
                        "gadget_analysis": True,
                        "payload_reconstruction": True,
                        "shellcode_detection": True
                    }
                },
                "payload_analysis": {
                    "enabled": True,
                    "timeout": 120,
                    "max_concurrent": 2,
                    "requires_admin": False,
                    "priority": "medium",
                    "config": {
                        "static_analysis": True,
                        "dynamic_analysis": False,
                        "sandbox_execution": False
                    }
                },
                "persistence_hunter": {
                    "enabled": True,
                    "timeout": 180,
                    "max_concurrent": 2,
                    "requires_admin": True,
                    "priority": "medium",
                    "config": {
                        "registry_scan": True,
                        "service_scan": True,
                        "startup_scan": True,
                        "wmi_scan": True
                    }
                },
                "kernel_monitor": {
                    "enabled": False,  # Disabled by default due to admin requirements
                    "timeout": 30,
                    "max_concurrent": 1,
                    "requires_admin": True,
                    "priority": "low",
                    "config": {
                        "syscall_monitoring": False,
                        "driver_monitoring": True,
                        "memory_protection": True
                    }
                }
            },
            "global_settings": {
                "max_total_concurrent": 10,
                "default_timeout": 60,
                "result_retention_days": 30,
                "auto_cleanup": True
            }
        }
        
        # Notifications configuration
        notifications_config = {
            "channels": {
                "email": {
                    "enabled": False,  # Disabled until SMTP configured
                    "smtp_server": "smtp.gmail.com",
                    "smtp_port": 587,
                    "use_tls": True,
                    "username": "",
                    "password": "",
                    "from_address": "noreply@abluso.com"
                },
                "websocket": {
                    "enabled": True,
                    "max_connections": 1000,
                    "heartbeat_interval": 30
                },
                "sms": {
                    "enabled": False,
                    "provider": "twilio",
                    "api_key": "",
                    "api_secret": ""
                }
            },
            "rules": {
                "threat_alerts": {
                    "critical": ["email", "websocket", "sms"],
                    "high": ["email", "websocket"],
                    "medium": ["websocket", "dashboard"],
                    "low": ["dashboard"]
                },
                "system_alerts": {
                    "critical": ["email", "websocket"],
                    "warning": ["websocket"],
                    "normal": ["dashboard"]
                }
            },
            "templates": {
                "email_subject_prefix": "[AbluSO]",
                "include_logo": True,
                "custom_footer": "Generated by AbluSO Security Operations Center"
            },
            "rate_limiting": {
                "max_emails_per_hour": 100,
                "max_sms_per_hour": 20,
                "digest_email_interval": 3600  # 1 hour
            }
        }
        
        # Monitoring configuration
        monitoring_config = {
            "system_monitoring": {
                "enabled": True,
                "check_interval": 60,  # seconds
                "metrics_retention_days": 7,
                "thresholds": {
                    "cpu_warning": 80,
                    "cpu_critical": 95,
                    "memory_warning": 85,
                    "memory_critical": 95,
                    "disk_warning": 80,
                    "disk_critical": 90
                }
            },
            "application_monitoring": {
                "enabled": True,
                "performance_tracking": True,
                "error_tracking": True,
                "slow_query_threshold": 1000,  # milliseconds
                "max_log_size_mb": 100
            },
            "health_checks": {
                "database": {
                    "enabled": True,
                    "timeout": 5,
                    "interval": 30
                },
                "cache": {
                    "enabled": True,
                    "timeout": 2,
                    "interval": 60
                },
                "external_apis": {
                    "enabled": False,
                    "timeout": 10,
                    "interval": 300
                }
            }
        }
        
        # Security configuration
        security_config = {
            "authentication": {
                "jwt_expire_minutes": 30,
                "refresh_token_expire_days": 7,
                "max_login_attempts": 5,
                "lockout_duration_minutes": 30,
                "password_requirements": {
                    "min_length": 8,
                    "require_uppercase": True,
                    "require_lowercase": True,
                    "require_numbers": True,
                    "require_special": True
                }
            },
            "rate_limiting": {
                "enabled": True,
                "default_rate": "100/minute",
                "auth_rate": "10/minute",
                "scan_rate": "20/5minutes",
                "burst_multiplier": 2
            },
            "data_protection": {
                "encrypt_sensitive_data": True,
                "mask_logs": True,
                "audit_trail": True,
                "data_retention_days": 90
            },
            "ip_filtering": {
                "enabled": False,
                "whitelist": [],
                "blacklist": [],
                "allow_private_ips": True
            },
            "cors": {
                "allowed_origins": ["http://localhost:3000"],
                "allowed_methods": ["GET", "POST", "PUT", "DELETE"],
                "allowed_headers": ["*"],
                "allow_credentials": True
            }
        }
        
        # Write config files
        self._write_config("detection_engines.yml", detection_config)
        self._write_config("notifications.yml", notifications_config)
        self._write_config("monitoring.yml", monitoring_config)
        self._write_config("security.yml", security_config)
    
    def _load_config(self, filename: str) -> Dict[str, Any]:
        """Load configuration from file"""
        config_path = self.config_dir / filename
        
        if not config_path.exists():
            return {}
        
        try:
            with open(config_path, 'r') as f:
                if filename.endswith('.yml') or filename.endswith('.yaml'):
                    return yaml.safe_load(f)
                elif filename.endswith('.json'):
                    return json.load(f)
                else:
                    return {}
        except Exception as e:
            print(f"Error loading config {filename}: {e}")
            return {}
    
    def _write_config(self, filename: str, config: Dict[str, Any]):
        """Write configuration to file"""
        config_path = self.config_dir / filename
        
        # Don't overwrite existing configs
        if config_path.exists():
            return
        
        try:
            with open(config_path, 'w') as f:
                if filename.endswith('.yml') or filename.endswith('.yaml'):
                    yaml.dump(config, f, default_flow_style=False, indent=2)
                elif filename.endswith('.json'):
                    json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error writing config {filename}: {e}")
    
    def get_detection_engine_config(self, engine_name: str) -> Dict[str, Any]:
        """Get configuration for specific detection engine"""
        engines = self.detection_engines.get("engines", {})
        return engines.get(engine_name, {})
    
    def update_detection_engine_config(self, engine_name: str, config: Dict[str, Any]):
        """Update configuration for detection engine"""
        if "engines" not in self.detection_engines:
            self.detection_engines["engines"] = {}
        
        self.detection_engines["engines"][engine_name] = config
        self._write_config("detection_engines.yml", self.detection_engines)
    
    def get_notification_config(self, channel: str = None) -> Dict[str, Any]:
        """Get notification configuration"""
        if channel:
            return self.notifications.get("channels", {}).get(channel, {})
        return self.notifications
    
    def update_notification_config(self, channel: str, config: Dict[str, Any]):
        """Update notification channel configuration"""
        if "channels" not in self.notifications:
            self.notifications["channels"] = {}
        
        self.notifications["channels"][channel] = config
        self._write_config("notifications.yml", self.notifications)
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Get monitoring configuration"""
        return self.monitoring
    
    def get_security_config(self) -> Dict[str, Any]:
        """Get security configuration"""
        return self.security
    
    def is_engine_enabled(self, engine_name: str) -> bool:
        """Check if detection engine is enabled"""
        engine_config = self.get_detection_engine_config(engine_name)
        return engine_config.get("enabled", False)
    
    def get_engine_timeout(self, engine_name: str) -> int:
        """Get timeout for detection engine"""
        engine_config = self.get_detection_engine_config(engine_name)
        return engine_config.get("timeout", self.detection_engines.get("global_settings", {}).get("default_timeout", 60))
    
    def get_max_concurrent(self, engine_name: str) -> int:
        """Get max concurrent runs for detection engine"""
        engine_config = self.get_detection_engine_config(engine_name)
        return engine_config.get("max_concurrent", 1)
    
    def requires_admin(self, engine_name: str) -> bool:
        """Check if detection engine requires admin privileges"""
        engine_config = self.get_detection_engine_config(engine_name)
        return engine_config.get("requires_admin", False)
    
    def get_rate_limit_config(self) -> Dict[str, Any]:
        """Get rate limiting configuration"""
        return self.security.get("rate_limiting", {})
    
    def reload_configs(self):
        """Reload all configurations from files"""
        self._config_cache.clear()
        self._load_default_configs()


# Global configuration manager
config_manager = ConfigManager()