# gui/widgets/__init__.py
"""Widget components for Ligolo-NG GUI"""

from .console import ConsoleWidget
from .status_bar import StatusBar

__all__ = ['ConsoleWidget', 'StatusBar']

# ============================================
# gui/widgets/console.py
"""Console output widget"""

import tkinter as tk
from tkinter import ttk, scrolledtext
from datetime import datetime
import queue
import threading

class ConsoleWidget(ttk.Frame):
    """Console output widget with colored text support"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.queue = queue.Queue()
        self.auto_scroll = True
        
        self._setup_ui()
        self._setup_tags()
        self._start_queue_processor()
    
    def _setup_ui(self):
        """Setup widget UI"""
        # Console text widget with scrollbar
        self.text = scrolledtext.ScrolledText(
            self,
            height=10,
            width=80,
            bg='black',
            fg='white',
            font=('Courier', 9),
            wrap=tk.WORD
        )
        self.text.pack(fill=tk.BOTH, expand=True)
        
        # Control frame
        control_frame = ttk.Frame(self)
        control_frame.pack(fill=tk.X)
        
        ttk.Button(control_frame, text="Clear", 
                  command=self.clear).pack(side=tk.LEFT, padx=2)
        
        self.auto_scroll_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control_frame, text="Auto-scroll",
                       variable=self.auto_scroll_var,
                       command=self._toggle_auto_scroll).pack(side=tk.LEFT, padx=5)
    
    def _setup_tags(self):
        """Setup text tags for coloring"""
        self.text.tag_config('info', foreground='cyan')
        self.text.tag_config('success', foreground='green')
        self.text.tag_config('warning', foreground='yellow')
        self.text.tag_config('error', foreground='red')
        self.text.tag_config('debug', foreground='gray')
        self.text.tag_config('timestamp', foreground='gray')
    
    def _start_queue_processor(self):
        """Start queue processing thread"""
        thread = threading.Thread(target=self._process_queue, daemon=True)
        thread.start()
    
    def _process_queue(self):
        """Process log queue"""
        while True:
            try:
                msg, level = self.queue.get(timeout=0.1)
                self._write_message(msg, level)
            except queue.Empty:
                continue
    
    def _write_message(self, msg: str, level: str = 'info'):
        """Write message to console"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Thread-safe GUI update
        self.text.after(0, self._insert_text, f"[{timestamp}] ", 'timestamp')
        self.text.after(0, self._insert_text, f"{msg}\n", level)
        
        if self.auto_scroll:
            self.text.after(0, self.text.see, tk.END)
    
    def _insert_text(self, text: str, tag: str):
        """Insert text with tag"""
        self.text.insert(tk.END, text, tag)
        
        # Limit buffer size
        lines = int(self.text.index('end-1c').split('.')[0])
        if lines > 1000:
            self.text.delete('1.0', '2.0')
    
    def log(self, message: str, level: str = 'info'):
        """Log a message"""
        self.queue.put((message, level))
    
    def clear(self):
        """Clear console"""
        self.text.delete(1.0, tk.END)
    
    def _toggle_auto_scroll(self):
        """Toggle auto-scroll"""
        self.auto_scroll = self.auto_scroll_var.get()

# ============================================
# gui/widgets/status_bar.py
"""Status bar widget"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime

class StatusBar(ttk.Frame):
    """Application status bar"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup status bar UI"""
        # Status label
        self.status_label = ttk.Label(self, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        # Separator
        ttk.Separator(self, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=2)
        
        # Connection status
        self.connection_label = ttk.Label(self, text="Disconnected", relief=tk.SUNKEN, width=15)
        self.connection_label.pack(side=tk.LEFT, padx=2)
        
        # Separator
        ttk.Separator(self, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=2)
        
        # Time label
        self.time_label = ttk.Label(self, text="", relief=tk.SUNKEN, width=20)
        self.time_label.pack(side=tk.LEFT, padx=2)
        
        # Start time updater
        self._update_time()
    
    def set_status(self, status: str):
        """Set status text"""
        self.status_label.config(text=status)
    
    def set_connection_status(self, connected: bool, details: str = ""):
        """Set connection status"""
        if connected:
            text = f"Connected: {details}" if details else "Connected"
            self.connection_label.config(text=text, foreground="green")
        else:
            self.connection_label.config(text="Disconnected", foreground="red")
    
    def _update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        
        # Schedule next update
        self.after(1000, self._update_time)

# ============================================
# utils/__init__.py
"""Utility modules for Ligolo-NG GUI"""

from .logger import setup_logging
from .validators import *
from .helpers import *

# ============================================
# utils/logger.py
"""Logging utilities"""

import logging
import logging.handlers
import os
from pathlib import Path

def setup_logging(log_file: str, level: int = logging.INFO):
    """Setup application logging"""
    # Create logs directory
    log_dir = os.path.dirname(log_file)
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Set levels for specific loggers
    logging.getLogger('paramiko').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)

# ============================================
# utils/validators.py
"""Input validation utilities"""

import re
import ipaddress
import os

def validate_ip(ip: str) -> bool:
    """Validate IP address"""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False

def validate_network(network: str) -> bool:
    """Validate network in CIDR notation"""
    try:
        ipaddress.ip_network(network)
        return True
    except ValueError:
        return False

def validate_port(port: int) -> bool:
    """Validate port number"""
    return 1 <= port <= 65535

def validate_hostname(hostname: str) -> bool:
    """Validate hostname"""
    if len(hostname) > 255:
        return False
    
    if hostname[-1] == ".":
        hostname = hostname[:-1]
    
    allowed = re.compile(r"(?!-)[A-Z\d-]{1,63}(?<!-)$", re.IGNORECASE)
    return all(allowed.match(x) for x in hostname.split("."))

def validate_file_path(path: str, must_exist: bool = False) -> bool:
    """Validate file path"""
    if must_exist:
        return os.path.exists(path) and os.path.isfile(path)
    
    directory = os.path.dirname(path)
    if directory and not os.path.exists(directory):
        return False
    
    return True

def validate_interface_name(name: str) -> bool:
    """Validate network interface name"""
    # Linux interface name constraints
    if not name or len(name) > 15:
        return False
    
    # Must start with letter
    if not name[0].isalpha():
        return False
    
    # Can contain alphanumeric and some special chars
    allowed = re.compile(r'^[a-zA-Z][a-zA-Z0-9_-]*$')
    return bool(allowed.match(name))

# ============================================
# utils/helpers.py
"""Helper utilities"""

import subprocess
import os
import socket
from typing import List, Optional
import shutil

def check_root() -> bool:
    """Check if running as root"""
    return os.geteuid() == 0

def check_requirements() -> List[str]:
    """Check system requirements"""
    missing = []
    
    # Check for required binaries
    required_binaries = ['ip', 'iptables']
    
    for binary in required_binaries:
        if not shutil.which(binary):
            missing.append(binary)
    
    # Check for ligolo binaries
    if not (shutil.which('ligolo-proxy') or os.path.exists('/usr/local/bin/ligolo-proxy')):
        missing.append('ligolo-proxy')
    
    if not (shutil.which('ligolo-agent') or os.path.exists('/usr/local/bin/ligolo-agent')):
        missing.append('ligolo-agent')
    
    # Check for TUN module
    if not os.path.exists('/dev/net/tun'):
        missing.append('TUN kernel module')
    
    return missing

def get_local_ip() -> Optional[str]:
    """Get local IP address"""
    try:
        # Create a socket to external address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None

def run_command(cmd: List[str], sudo: bool = False) -> tuple:
    """Run system command"""
    if sudo and not check_root():
        cmd = ['sudo'] + cmd
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def format_bytes(bytes_value: int) -> str:
    """Format bytes to human readable"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} PB"

def parse_address(address: str) -> tuple:
    """Parse address string to host and port"""
    if ':' in address:
        parts = address.rsplit(':', 1)
        try:
            return parts[0], int(parts[1])
        except ValueError:
            pass
    return address, None

def generate_self_signed_cert(cert_path: str, key_path: str, days: int = 365) -> bool:
    """Generate self-signed certificate"""
    try:
        cmd = [
            'openssl', 'req', '-x509', '-newkey', 'rsa:4096',
            '-keyout', key_path, '-out', cert_path,
            '-days', str(days), '-nodes',
            '-subj', '/CN=ligolo-proxy'
        ]
        
        success, _, error = run_command(cmd)
        return success
    except Exception as e:
        return False

def get_process_info(pid: int) -> Optional[dict]:
    """Get process information"""
    try:
        import psutil
        process = psutil.Process(pid)
        return {
            'pid': pid,
            'name': process.name(),
            'status': process.status(),
            'cpu_percent': process.cpu_percent(),
            'memory_percent': process.memory_percent(),
            'connections': len(process.connections())
        }
    except:
        return None

def kill_process_by_port(port: int, protocol: str = 'tcp') -> bool:
    """Kill process using specific port"""
    try:
        import psutil
        for conn in psutil.net_connections():
            if conn.laddr.port == port and conn.status == 'LISTEN':
                if conn.pid:
                    process = psutil.Process(conn.pid)
                    process.terminate()
                    return True
    except:
        pass
    return False