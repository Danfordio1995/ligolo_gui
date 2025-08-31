# config/__init__.py
"""Configuration module for Ligolo-NG GUI"""

from .settings import Settings
from .constants import *

__all__ = ['Settings', 'DEFAULT_PROXY_PORT', 'DEFAULT_AGENT_PORT']

# ============================================
# config/constants.py
"""Application constants and defaults"""

# Network defaults
DEFAULT_PROXY_PORT = 11601
DEFAULT_AGENT_PORT = 11601
DEFAULT_BIND_ADDR = "0.0.0.0"
DEFAULT_CONNECT_ADDR = "127.0.0.1"

# Timeouts (in seconds)
CONNECTION_TIMEOUT = 30
COMMAND_TIMEOUT = 10
KEEPALIVE_INTERVAL = 60

# File paths
LIGOLO_PROXY_PATH = "ligolo-proxy"
LIGOLO_AGENT_PATH = "ligolo-agent"
DEFAULT_CERT_PATH = "/tmp/ligolo_cert.pem"
DEFAULT_KEY_PATH = "/tmp/ligolo_key.pem"

# UI Constants
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
CONSOLE_BUFFER_SIZE = 10000
UPDATE_INTERVAL = 1000  # milliseconds

# Logging
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# Interface naming
TUN_INTERFACE_PREFIX = "ligolo"
DEFAULT_TUN_NAME = "ligolo0"

# Port ranges
MIN_PORT = 1
MAX_PORT = 65535
PRIVILEGED_PORT_BOUNDARY = 1024

# Process management
MAX_RESTART_ATTEMPTS = 3
RESTART_DELAY = 5  # seconds

# ============================================
# config/settings.py
"""Application settings management"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class Settings:
    """Manage application settings"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "data/configs/settings.json"
        self.settings = self._get_defaults()
        self.load()
    
    def _get_defaults(self) -> Dict[str, Any]:
        """Get default settings"""
        return {
            # Network settings
            "proxy": {
                "default_port": 11601,
                "default_bind": "0.0.0.0",
                "auto_tls": True,
                "cert_path": "",
                "key_path": "",
                "verbosity": "info"
            },
            "agent": {
                "default_port": 11601,
                "retry_count": 3,
                "retry_delay": 5,
                "ignore_cert": False,
                "verbosity": "info"
            },
            
            # Tunnel settings
            "tunnel": {
                "auto_route": True,
                "mtu": 1500,
                "interface_prefix": "ligolo",
                "preserve_routes": False
            },
            
            # Port forwarding
            "forward": {
                "allow_privileged": True,
                "max_forwards": 50,
                "default_listen": "127.0.0.1"
            },
            
            # UI settings
            "ui": {
                "theme": "dark",
                "auto_scroll_console": True,
                "console_buffer": 10000,
                "show_timestamps": True,
                "confirm_exit": True,
                "save_layout": True,
                "default_tab": "proxy"
            },
            
            # Paths
            "paths": {
                "ligolo_proxy": "ligolo-proxy",
                "ligolo_agent": "ligolo-agent",
                "sessions_dir": "data/sessions",
                "logs_dir": "data/logs",
                "temp_dir": "data/temp"
            },
            
            # Monitoring
            "monitor": {
                "update_interval": 1000,
                "show_bandwidth": True,
                "show_connections": True,
                "alert_on_disconnect": True,
                "log_connections": True
            },
            
            # Security
            "security": {
                "require_confirmation": True,
                "auto_gen_certs": True,
                "cert_validity_days": 365,
                "min_tls_version": "1.2"
            },
            
            # Advanced
            "advanced": {
                "debug_mode": False,
                "experimental_features": False,
                "process_priority": "normal",
                "max_log_size_mb": 100,
                "log_rotation_count": 5
            }
        }
    
    def load(self) -> bool:
        """Load settings from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    self._merge_settings(loaded)
                logger.info(f"Settings loaded from {self.config_file}")
                return True
        except Exception as e:
            logger.error(f"Failed to load settings: {e}")
        return False
    
    def save(self) -> bool:
        """Save settings to file"""
        try:
            Path(os.path.dirname(self.config_file)).mkdir(parents=True, exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
            logger.info(f"Settings saved to {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            return False
    
    def load_from_file(self, filepath: str) -> bool:
        """Load settings from specific file"""
        try:
            with open(filepath, 'r') as f:
                loaded = json.load(f)
                self._merge_settings(loaded)
            logger.info(f"Settings loaded from {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to load settings from {filepath}: {e}")
            return False
    
    def _merge_settings(self, new_settings: Dict[str, Any]):
        """Merge new settings with existing ones"""
        def merge_dict(base: dict, updates: dict):
            for key, value in updates.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    merge_dict(base[key], value)
                else:
                    base[key] = value
        
        merge_dict(self.settings, new_settings)
    
    def get(self, path: str, default: Any = None) -> Any:
        """Get setting value by path (e.g., 'ui.theme')"""
        keys = path.split('.')
        value = self.settings
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    def set(self, path: str, value: Any):
        """Set setting value by path"""
        keys = path.split('.')
        target = self.settings
        
        for key in keys[:-1]:
            if key not in target:
                target[key] = {}
            target = target[key]
        
        target[keys[-1]] = value
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self.settings = self._get_defaults()
        logger.info("Settings reset to defaults")
    
    def export_session(self, filepath: str) -> bool:
        """Export current session configuration"""
        try:
            session = {
                "version": "1.0",
                "settings": self.settings,
                "timestamp": str(Path.ctime(Path.cwd()))
            }
            with open(filepath, 'w') as f:
                json.dump(session, f, indent=4)
            logger.info(f"Session exported to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to export session: {e}")
            return False
    
    def import_session(self, filepath: str) -> bool:
        """Import session configuration"""
        try:
            with open(filepath, 'r') as f:
                session = json.load(f)
                if "settings" in session:
                    self._merge_settings(session["settings"])
                    logger.info(f"Session imported from {filepath}")
                    return True
        except Exception as e:
            logger.error(f"Failed to import session: {e}")
        return False
    
    # Convenience properties
    @property
    def theme(self):
        return self.get("ui.theme", "dark")
    
    @theme.setter
    def theme(self, value):
        self.set("ui.theme", value)
    
    @property
    def proxy_port(self):
        return self.get("proxy.default_port", 11601)
    
    @property
    def agent_port(self):
        return self.get("agent.default_port", 11601)
    
    @property
    def debug_mode(self):
        return self.get("advanced.debug_mode", False)