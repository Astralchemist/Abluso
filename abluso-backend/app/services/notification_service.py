import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime, timedelta
import asyncio
from jinja2 import Template

from app.core.config import settings
from app.core.supabase.client import supabase_client
from app.core.websocket.manager import WebSocketManager

logger = logging.getLogger(__name__)


class EmailService:
    """Email notification service"""
    
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"  # Configure based on provider
        self.smtp_port = 587
        self.username = None  # Set from environment
        self.password = None  # Set from environment
        self.use_tls = True
        
    def configure_smtp(
        self, 
        server: str, 
        port: int, 
        username: str, 
        password: str, 
        use_tls: bool = True
    ):
        """Configure SMTP settings"""
        self.smtp_server = server
        self.smtp_port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        body_html: str = None,
        attachments: List[Dict[str, Any]] = None,
        from_email: str = None
    ) -> Dict[str, Any]:
        """Send email notification"""
        
        if not self.username or not self.password:
            logger.error("SMTP credentials not configured")
            return {"success": False, "error": "SMTP not configured"}
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = from_email or self.username
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add text body
            text_part = MIMEText(body, 'plain')
            msg.attach(text_part)
            
            # Add HTML body if provided
            if body_html:
                html_part = MIMEText(body_html, 'html')
                msg.attach(html_part)
            
            # Add attachments if provided
            if attachments:
                for attachment in attachments:
                    await self._add_attachment(msg, attachment)
            
            # Send email
            await asyncio.get_event_loop().run_in_executor(
                None, self._send_smtp_email, msg, to_email
            )
            
            logger.info(f"Email sent successfully to {to_email}")
            return {"success": True, "message": "Email sent successfully"}
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return {"success": False, "error": str(e)}
    
    def _send_smtp_email(self, msg: MIMEMultipart, to_email: str):
        """Send email via SMTP (blocking operation)"""
        context = ssl.create_default_context()
        
        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
            if self.use_tls:
                server.starttls(context=context)
            server.login(self.username, self.password)
            server.sendmail(self.username, to_email, msg.as_string())
    
    async def _add_attachment(self, msg: MIMEMultipart, attachment: Dict[str, Any]):
        """Add attachment to email message"""
        try:
            filename = attachment.get('filename', 'attachment')
            content = attachment.get('content', b'')
            content_type = attachment.get('content_type', 'application/octet-stream')
            
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(content)
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            msg.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to add attachment {attachment.get('filename')}: {e}")


class NotificationTemplateEngine:
    """Email template engine"""
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, str]:
        """Load email templates"""
        return {
            "threat_alert": """
<!DOCTYPE html>
<html>
<head>
    <style>
        .alert { background-color: #f44336; color: white; padding: 20px; }
        .warning { background-color: #ff9800; color: white; padding: 20px; }
        .info { background-color: #2196F3; color: white; padding: 20px; }
        .content { padding: 20px; font-family: Arial, sans-serif; }
        .footer { background-color: #f1f1f1; padding: 10px; text-align: center; }
    </style>
</head>
<body>
    <div class="{{ alert_class }}">
        <h2>🚨 Security Alert - {{ severity|upper }}</h2>
    </div>
    <div class="content">
        <h3>{{ title }}</h3>
        <p><strong>Severity:</strong> {{ severity }}</p>
        <p><strong>Category:</strong> {{ category }}</p>
        <p><strong>Detected At:</strong> {{ detected_at }}</p>
        <p><strong>Description:</strong></p>
        <p>{{ description }}</p>
        
        {% if source_ip %}
        <p><strong>Source IP:</strong> {{ source_ip }}</p>
        {% endif %}
        
        {% if target_ip %}
        <p><strong>Target IP:</strong> {{ target_ip }}</p>
        {% endif %}
        
        <p><strong>Detection Engine:</strong> {{ detection_engine }}</p>
        
        <p style="margin-top: 20px;">
            <a href="{{ dashboard_url }}/threats/{{ threat_id }}" 
               style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                View Threat Details
            </a>
        </p>
    </div>
    <div class="footer">
        <p>This alert was generated by AbluSO Security Operations Center</p>
        <p>If you believe this is a false positive, please update the threat status in the dashboard.</p>
    </div>
</body>
</html>
            """,
            
            "system_alert": """
<!DOCTYPE html>
<html>
<head>
    <style>
        .system-alert { background-color: #ff5722; color: white; padding: 20px; }
        .content { padding: 20px; font-family: Arial, sans-serif; }
        .metrics { background-color: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #2196F3; }
    </style>
</head>
<body>
    <div class="system-alert">
        <h2>⚠️ System Alert</h2>
    </div>
    <div class="content">
        <h3>{{ title }}</h3>
        <p><strong>Hostname:</strong> {{ hostname }}</p>
        <p><strong>Alert Type:</strong> {{ monitoring_type }}</p>
        <p><strong>Status:</strong> {{ status }}</p>
        <p><strong>Timestamp:</strong> {{ timestamp }}</p>
        
        <div class="metrics">
            <h4>System Metrics:</h4>
            {% for key, value in metrics.items() %}
            <p><strong>{{ key }}:</strong> {{ value }}</p>
            {% endfor %}
        </div>
        
        <p>{{ message }}</p>
    </div>
</body>
</html>
            """,
            
            "digest_report": """
<!DOCTYPE html>
<html>
<head>
    <style>
        .header { background-color: #1976d2; color: white; padding: 20px; text-align: center; }
        .summary { display: flex; justify-content: space-around; padding: 20px; }
        .metric { text-align: center; padding: 15px; background-color: #f5f5f5; margin: 5px; border-radius: 8px; }
        .metric-value { font-size: 2em; font-weight: bold; color: #1976d2; }
        .content { padding: 20px; font-family: Arial, sans-serif; }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Daily Security Report</h1>
        <p>{{ date_range }}</p>
    </div>
    
    <div class="summary">
        <div class="metric">
            <div class="metric-value">{{ total_threats }}</div>
            <div>Total Threats</div>
        </div>
        <div class="metric">
            <div class="metric-value">{{ critical_threats }}</div>
            <div>Critical</div>
        </div>
        <div class="metric">
            <div class="metric-value">{{ resolved_threats }}</div>
            <div>Resolved</div>
        </div>
        <div class="metric">
            <div class="metric-value">{{ detection_rate }}%</div>
            <div>Detection Rate</div>
        </div>
    </div>
    
    <div class="content">
        <h3>Top Threats by Category</h3>
        {% for category, count in top_categories %}
        <p><strong>{{ category }}:</strong> {{ count }} threats</p>
        {% endfor %}
        
        <h3>System Health Summary</h3>
        <p><strong>Overall Status:</strong> {{ system_health.overall_status }}</p>
        <p><strong>Monitored Systems:</strong> {{ system_health.monitored_systems }}</p>
        <p><strong>Active Alerts:</strong> {{ system_health.active_alerts }}</p>
        
        <h3>Recent High-Priority Incidents</h3>
        {% for incident in recent_incidents %}
        <div style="border-left: 4px solid #f44336; padding-left: 15px; margin: 10px 0;">
            <h4>{{ incident.title }}</h4>
            <p><strong>Severity:</strong> {{ incident.severity }}</p>
            <p><strong>Time:</strong> {{ incident.detected_at }}</p>
            <p>{{ incident.description[:200] }}...</p>
        </div>
        {% endfor %}
    </div>
</body>
</html>
            """
        }
    
    def render_template(self, template_name: str, **kwargs) -> tuple[str, str]:
        """Render email template"""
        if template_name not in self.templates:
            raise ValueError(f"Template {template_name} not found")
        
        template = Template(self.templates[template_name])
        
        # Set alert class based on severity
        if 'severity' in kwargs:
            severity = kwargs['severity'].lower()
            if severity == 'critical':
                kwargs['alert_class'] = 'alert'
            elif severity in ['high', 'medium']:
                kwargs['alert_class'] = 'warning'
            else:
                kwargs['alert_class'] = 'info'
        
        # Add dashboard URL if not provided
        if 'dashboard_url' not in kwargs:
            kwargs['dashboard_url'] = 'http://localhost:3000'  # Configure based on frontend URL
        
        html_body = template.render(**kwargs)
        
        # Generate text version (simple HTML stripping)
        import re
        text_body = re.sub('<[^<]+?>', '', html_body)
        text_body = '\n'.join(line.strip() for line in text_body.split('\n') if line.strip())
        
        return text_body, html_body


class NotificationDispatcher:
    """Centralized notification dispatcher"""
    
    def __init__(self):
        self.email_service = EmailService()
        self.template_engine = NotificationTemplateEngine()
        self.websocket_manager = WebSocketManager()
        self.notification_rules = self._load_notification_rules()
    
    def _load_notification_rules(self) -> Dict[str, Any]:
        """Load notification routing rules"""
        return {
            "threat_alerts": {
                "critical": ["email", "websocket", "sms"],  # Future: SMS
                "high": ["email", "websocket"],
                "medium": ["websocket", "dashboard"],
                "low": ["dashboard"]
            },
            "system_alerts": {
                "critical": ["email", "websocket"],
                "warning": ["websocket"],
                "normal": ["dashboard"]
            },
            "user_preferences": {
                # User-specific notification preferences
                # Could be stored in database and loaded dynamically
            }
        }
    
    async def dispatch_threat_alert(
        self,
        threat_data: Dict[str, Any],
        users: List[str] = None
    ) -> Dict[str, Any]:
        """Dispatch threat alert notifications"""
        
        severity = threat_data.get('severity', 'medium')
        channels = self.notification_rules["threat_alerts"].get(severity, ['dashboard'])
        
        results = {
            "channels_used": channels,
            "success_count": 0,
            "failure_count": 0,
            "errors": []
        }
        
        # Get users to notify
        if not users:
            users = await self._get_notification_users(threat_data)
        
        # WebSocket notification (real-time)
        if "websocket" in channels:
            try:
                await self._send_websocket_notification("threat_alert", threat_data, users)
                results["success_count"] += 1
            except Exception as e:
                results["failure_count"] += 1
                results["errors"].append(f"WebSocket error: {e}")
        
        # Email notification
        if "email" in channels:
            try:
                await self._send_email_notification("threat_alert", threat_data, users)
                results["success_count"] += 1
            except Exception as e:
                results["failure_count"] += 1
                results["errors"].append(f"Email error: {e}")
        
        # Dashboard notification (persistent)
        if "dashboard" in channels:
            try:
                await self._create_dashboard_notification(threat_data, users)
                results["success_count"] += 1
            except Exception as e:
                results["failure_count"] += 1
                results["errors"].append(f"Dashboard error: {e}")
        
        return results
    
    async def dispatch_system_alert(
        self,
        system_data: Dict[str, Any],
        users: List[str] = None
    ) -> Dict[str, Any]:
        """Dispatch system monitoring alert"""
        
        status = system_data.get('status', 'normal')
        channels = self.notification_rules["system_alerts"].get(status, ['dashboard'])
        
        results = {
            "channels_used": channels,
            "success_count": 0,
            "failure_count": 0,
            "errors": []
        }
        
        if not users:
            users = await self._get_system_notification_users()
        
        # Similar dispatch logic as threat alerts
        if "websocket" in channels:
            try:
                await self._send_websocket_notification("system_alert", system_data, users)
                results["success_count"] += 1
            except Exception as e:
                results["failure_count"] += 1
                results["errors"].append(f"WebSocket error: {e}")
        
        if "email" in channels:
            try:
                await self._send_email_notification("system_alert", system_data, users)
                results["success_count"] += 1
            except Exception as e:
                results["failure_count"] += 1
                results["errors"].append(f"Email error: {e}")
        
        return results
    
    async def send_digest_report(self, report_data: Dict[str, Any], users: List[str]) -> Dict[str, Any]:
        """Send periodic digest report"""
        
        results = {
            "success_count": 0,
            "failure_count": 0,
            "errors": []
        }
        
        try:
            await self._send_email_notification("digest_report", report_data, users)
            results["success_count"] += 1
        except Exception as e:
            results["failure_count"] += 1
            results["errors"].append(f"Digest email error: {e}")
        
        return results
    
    async def _send_websocket_notification(
        self,
        notification_type: str,
        data: Dict[str, Any],
        users: List[str]
    ):
        """Send WebSocket notification to users"""
        
        message = {
            "type": notification_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        for user_id in users:
            await self.websocket_manager.send_personal_message(
                json.dumps(message), user_id
            )
    
    async def _send_email_notification(
        self,
        template_name: str,
        data: Dict[str, Any],
        users: List[str]
    ):
        """Send email notification using template"""
        
        # Get user email addresses
        user_emails = await self._get_user_emails(users)
        
        # Render email template
        text_body, html_body = self.template_engine.render_template(template_name, **data)
        
        # Determine subject based on template
        subject_map = {
            "threat_alert": f"🚨 Security Alert: {data.get('title', 'Threat Detected')}",
            "system_alert": f"⚠️ System Alert: {data.get('title', 'System Issue')}",
            "digest_report": f"📊 Daily Security Report - {data.get('date_range', 'Today')}"
        }
        
        subject = subject_map.get(template_name, "AbluSO Notification")
        
        # Send email to each user
        for email in user_emails:
            await self.email_service.send_email(
                to_email=email,
                subject=subject,
                body=text_body,
                body_html=html_body
            )
    
    async def _create_dashboard_notification(self, data: Dict[str, Any], users: List[str]):
        """Create persistent dashboard notification"""
        
        for user_id in users:
            notification_data = {
                "user_id": user_id,
                "title": data.get('title', 'Security Alert'),
                "message": data.get('description', 'A security event has been detected'),
                "type": "warning" if data.get('severity') in ['critical', 'high'] else "info",
                "priority": data.get('severity', 'medium'),
                "action_url": f"/threats/{data.get('threat_id')}" if 'threat_id' in data else None,
                "metadata": {"threat_id": data.get('threat_id')} if 'threat_id' in data else {},
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Insert into notifications table
            supabase_client.client.table("notifications").insert(notification_data).execute()
    
    async def _get_notification_users(self, threat_data: Dict[str, Any]) -> List[str]:
        """Get users who should receive threat notifications"""
        
        # Get users with analyst or admin roles
        response = supabase_client.client.table("users").select("id").in_(
            "role", ["admin", "analyst"]
        ).eq("is_active", True).execute()
        
        return [user["id"] for user in response.data]
    
    async def _get_system_notification_users(self) -> List[str]:
        """Get users who should receive system notifications"""
        
        # Get admin users for system notifications
        response = supabase_client.client.table("users").select("id").eq(
            "role", "admin"
        ).eq("is_active", True).execute()
        
        return [user["id"] for user in response.data]
    
    async def _get_user_emails(self, user_ids: List[str]) -> List[str]:
        """Get email addresses for user IDs"""
        
        if not user_ids:
            return []
        
        response = supabase_client.client.table("users").select("email").in_(
            "id", user_ids
        ).execute()
        
        return [user["email"] for user in response.data]


# Global notification dispatcher
notification_dispatcher = NotificationDispatcher()