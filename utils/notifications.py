"""Notification system for alerts"""

import logging
import requests
import json
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class NotificationLevel(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class NotificationHandler:
    """Base notification handler"""
    
    def send(self, title: str, message: str, level: NotificationLevel):
        raise NotImplementedError

class DesktopNotificationHandler(NotificationHandler):
    """Desktop notifications"""
    
    def __init__(self):
        self.available = False
        try:
            from plyer import notification
            self.notification = notification
            self.available = True
        except ImportError:
            logger.warning("Desktop notifications not available (install plyer)")
    
    def send(self, title: str, message: str, level: NotificationLevel):
        if not self.available:
            return
        
        try:
            icon = {
                NotificationLevel.INFO: 'info',
                NotificationLevel.WARNING: 'warning',
                NotificationLevel.ERROR: 'error',
                NotificationLevel.CRITICAL: 'error'
            }.get(level, 'info')
            
            self.notification.notify(
                title=title,
                message=message,
                app_icon=None,
                timeout=10
            )
        except Exception as e:
            logger.error(f"Desktop notification failed: {e}")

class WebhookNotificationHandler(NotificationHandler):
    """Webhook notifications (Slack, Discord, etc)"""
    
    def __init__(self, webhook_url: str, webhook_type: str = "slack"):
        self.webhook_url = webhook_url
        self.webhook_type = webhook_type
    
    def send(self, title: str, message: str, level: NotificationLevel):
        try:
            if self.webhook_type == "slack":
                payload = self._format_slack(title, message, level)
            elif self.webhook_type == "discord":
                payload = self._format_discord(title, message, level)
            else:
                payload = {"text": f"{title}: {message}"}
            
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=5
            )
            
            if response.status_code != 200:
                logger.error(f"Webhook notification failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Webhook notification failed: {e}")
    
    def _format_slack(self, title: str, message: str, level: NotificationLevel) -> Dict:
        """Format for Slack webhook"""
        color = {
            NotificationLevel.INFO: "#36a64f",
            NotificationLevel.WARNING: "#ff9900",
            NotificationLevel.ERROR: "#ff0000",
            NotificationLevel.CRITICAL: "#990000"
        }.get(level, "#808080")
        
        return {
            "attachments": [{
                "color": color,
                "title": title,
                "text": message,
                "footer": "Ligolo-NG GUI",
                "ts": int(datetime.now().timestamp())
            }]
        }
    
    def _format_discord(self, title: str, message: str, level: NotificationLevel) -> Dict:
        """Format for Discord webhook"""
        color = {
            NotificationLevel.INFO: 3447003,
            NotificationLevel.WARNING: 16776960,
            NotificationLevel.ERROR: 16711680,
            NotificationLevel.CRITICAL: 10027008
        }.get(level, 8421504)
        
        return {
            "embeds": [{
                "title": title,
                "description": message,
                "color": color,
                "footer": {"text": "Ligolo-NG GUI"},
                "timestamp": datetime.now().isoformat()
            }]
        }

class EmailNotificationHandler(NotificationHandler):
    """Email notifications"""
    
    def __init__(self, smtp_server: str, smtp_port: int, 
                 username: str, password: str, to_email: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.to_email = to_email
    
    def send(self, title: str, message: str, level: NotificationLevel):
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = self.to_email
            msg['Subject'] = f"[Ligolo-NG {level.value.upper()}] {title}"
            
            body = f"{message}\n\n---\nSent from Ligolo-NG GUI at {datetime.now()}"
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
                
        except Exception as e:
            logger.error(f"Email notification failed: {e}")

class NotificationManager:
    """Manage notifications and alerts"""
    
    def __init__(self):
        self.handlers: List[NotificationHandler] = []
        self.enabled = True
        self.notification_history = []
        self.filters = {
            NotificationLevel.INFO: True,
            NotificationLevel.WARNING: True,
            NotificationLevel.ERROR: True,
            NotificationLevel.CRITICAL: True
        }
    
    def add_handler(self, handler: NotificationHandler):
        """Add notification handler"""
        self.handlers.append(handler)
        logger.info(f"Added notification handler: {handler.__class__.__name__}")
    
    def remove_handler(self, handler: NotificationHandler):
        """Remove notification handler"""
        if handler in self.handlers:
            self.handlers.remove(handler)
    
    def notify(self, title: str, message: str, level: NotificationLevel = NotificationLevel.INFO):
        """Send notification"""
        if not self.enabled or not self.filters.get(level, True):
            return
        
        # Add to history
        self.notification_history.append({
            'timestamp': datetime.now().isoformat(),
            'title': title,
            'message': message,
            'level': level.value
        })
        
        # Limit history size
        if len(self.notification_history) > 1000:
            self.notification_history = self.notification_history[-1000:]
        
        # Send to all handlers
        for handler in self.handlers:
            try:
                handler.send(title, message, level)
            except Exception as e:
                logger.error(f"Handler {handler.__class__.__name__} failed: {e}")
    
    def set_filter(self, level: NotificationLevel, enabled: bool):
        """Enable/disable notifications for specific level"""
        self.filters[level] = enabled
    
    def clear_history(self):
        """Clear notification history"""
        self.notification_history = []
    
    def get_history(self, limit: int = 100) -> List[Dict]:
        """Get notification history"""
        return self.notification_history[-limit:]
