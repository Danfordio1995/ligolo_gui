# gui/dialogs/__init__.py
"""Dialog components for Ligolo-NG GUI"""

from .settings_dialog import SettingsDialog
from .network_scanner_dialog import NetworkScannerDialog
from .port_scanner_dialog import PortScannerDialog
from .certificate_generator_dialog import CertificateGeneratorDialog
from .log_viewer_dialog import LogViewerDialog

__all__ = [
    'SettingsDialog',
    'NetworkScannerDialog',
    'PortScannerDialog',
    'CertificateGeneratorDialog',
    'LogViewerDialog'
]

# ============================================
# gui/dialogs/settings_dialog.py
"""Settings dialog"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)

class SettingsDialog:
    """Application settings dialog"""
    
    def __init__(self, parent, settings):
        self.settings = settings
        self.result = False
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._setup_ui()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Setup dialog UI"""
        # Create notebook for categories
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General settings
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        self._setup_general_settings(general_frame)
        
        # Network settings
        network_frame = ttk.Frame(notebook)
        notebook.add(network_frame, text="Network")
        self._setup_network_settings(network_frame)
        
        # UI settings
        ui_frame = ttk.Frame(notebook)
        notebook.add(ui_frame, text="Interface")
        self._setup_ui_settings(ui_frame)
        
        # Advanced settings
        advanced_frame = ttk.Frame(notebook)
        notebook.add(advanced_frame, text="Advanced")
        self._setup_advanced_settings(advanced_frame)
        
        # Buttons
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Save", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self._cancel).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Reset to Defaults", command=self._reset).pack(side=tk.LEFT, padx=5)
    
    def _setup_general_settings(self, parent):
        """Setup general settings"""
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Auto-start proxy
        self.auto_start_proxy = tk.BooleanVar(
            value=self.settings.get("general.auto_start_proxy", False)
        )
        ttk.Checkbutton(frame, text="Auto-start proxy on launch",
                       variable=self.auto_start_proxy).pack(anchor=tk.W, pady=5)
        
        # Auto-save session
        self.auto_save = tk.BooleanVar(
            value=self.settings.get("general.auto_save_session", True)
        )
        ttk.Checkbutton(frame, text="Auto-save session on exit",
                       variable=self.auto_save).pack(anchor=tk.W, pady=5)
        
        # Confirm exit
        self.confirm_exit = tk.BooleanVar(
            value=self.settings.get("ui.confirm_exit", True)
        )
        ttk.Checkbutton(frame, text="Confirm before exit",
                       variable=self.confirm_exit).pack(anchor=tk.W, pady=5)
    
    def _setup_network_settings(self, parent):
        """Setup network settings"""
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Default proxy port
        ttk.Label(frame, text="Default Proxy Port:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.proxy_port = tk.IntVar(value=self.settings.get("proxy.default_port", 11601))
        ttk.Spinbox(frame, textvariable=self.proxy_port, 
                   from_=1, to=65535, width=10).grid(row=0, column=1, pady=5)
        
        # Default bind address
        ttk.Label(frame, text="Default Bind Address:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.bind_addr = tk.StringVar(value=self.settings.get("proxy.default_bind", "0.0.0.0"))
        ttk.Entry(frame, textvariable=self.bind_addr, width=20).grid(row=1, column=1, pady=5)
        
        # Auto TLS
        self.auto_tls = tk.BooleanVar(value=self.settings.get("proxy.auto_tls", True))
        ttk.Checkbutton(frame, text="Enable TLS by default",
                       variable=self.auto_tls).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # MTU
        ttk.Label(frame, text="Tunnel MTU:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.mtu = tk.IntVar(value=self.settings.get("tunnel.mtu", 1500))
        ttk.Spinbox(frame, textvariable=self.mtu,
                   from_=576, to=9000, width=10).grid(row=3, column=1, pady=5)
    
    def _setup_ui_settings(self, parent):
        """Setup UI settings"""
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Theme
        ttk.Label(frame, text="Theme:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.theme = tk.StringVar(value=self.settings.get("ui.theme", "dark"))
        ttk.Combobox(frame, textvariable=self.theme,
                    values=["light", "dark"], state="readonly",
                    width=15).grid(row=0, column=1, pady=5)
        
        # Auto-scroll console
        self.auto_scroll = tk.BooleanVar(
            value=self.settings.get("ui.auto_scroll_console", True)
        )
        ttk.Checkbutton(frame, text="Auto-scroll console",
                       variable=self.auto_scroll).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Show timestamps
        self.show_timestamps = tk.BooleanVar(
            value=self.settings.get("ui.show_timestamps", True)
        )
        ttk.Checkbutton(frame, text="Show timestamps in console",
                       variable=self.show_timestamps).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Console buffer size
        ttk.Label(frame, text="Console Buffer (lines):").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.console_buffer = tk.IntVar(
            value=self.settings.get("ui.console_buffer", 10000)
        )
        ttk.Spinbox(frame, textvariable=self.console_buffer,
                   from_=100, to=100000, width=10).grid(row=3, column=1, pady=5)
    
    def _setup_advanced_settings(self, parent):
        """Setup advanced settings"""
        frame = ttk.Frame(parent, padding="10")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Debug mode
        self.debug_mode = tk.BooleanVar(
            value=self.settings.get("advanced.debug_mode", False)
        )
        ttk.Checkbutton(frame, text="Enable debug mode",
                       variable=self.debug_mode).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Experimental features
        self.experimental = tk.BooleanVar(
            value=self.settings.get("advanced.experimental_features", False)
        )
        ttk.Checkbutton(frame, text="Enable experimental features",
                       variable=self.experimental).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Log rotation
        ttk.Label(frame, text="Max Log Size (MB):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.max_log_size = tk.IntVar(
            value=self.settings.get("advanced.max_log_size_mb", 100)
        )
        ttk.Spinbox(frame, textvariable=self.max_log_size,
                   from_=1, to=1000, width=10).grid(row=2, column=1, pady=5)
        
        # Log rotation count
        ttk.Label(frame, text="Log Rotation Count:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.log_rotation = tk.IntVar(
            value=self.settings.get("advanced.log_rotation_count", 5)
        )
        ttk.Spinbox(frame, textvariable=self.log_rotation,
                   from_=1, to=20, width=10).grid(row=3, column=1, pady=5)
    
    def _save(self):
        """Save settings"""
        # Update settings
        self.settings.set("general.auto_start_proxy", self.auto_start_proxy.get())
        self.settings.set("general.auto_save_session", self.auto_save.get())
        self.settings.set("ui.confirm_exit", self.confirm_exit.get())
        
        self.settings.set("proxy.default_port", self.proxy_port.get())
        self.settings.set("proxy.default_bind", self.bind_addr.get())
        self.settings.set("proxy.auto_tls", self.auto_tls.get())
        self.settings.set("tunnel.mtu", self.mtu.get())
        
        self.settings.set("ui.theme", self.theme.get())
        self.settings.set("ui.auto_scroll_console", self.auto_scroll.get())
        self.settings.set("ui.show_timestamps", self.show_timestamps.get())
        self.settings.set("ui.console_buffer", self.console_buffer.get())
        
        self.settings.set("advanced.debug_mode", self.debug_mode.get())
        self.settings.set("advanced.experimental_features", self.experimental.get())
        self.settings.set("advanced.max_log_size_mb", self.max_log_size.get())
        self.settings.set("advanced.log_rotation_count", self.log_rotation.get())
        
        self.result = True
        self.dialog.destroy()
    
    def _cancel(self):
        """Cancel dialog"""
        self.dialog.destroy()
    
    def _reset(self):
        """Reset to defaults"""
        if messagebox.askyesno("Reset Settings", "Reset all settings to defaults?"):
            self.settings.reset_to_defaults()
            self.dialog.destroy()
            # Reopen with default values
            self.__init__(self.dialog.master, self.settings)

# ============================================
# gui/dialogs/network_scanner_dialog.py
"""Network scanner dialog"""

import tkinter as tk
from tkinter import ttk
import threading
import ipaddress

class NetworkScannerDialog:
    """Network scanner dialog"""
    
    def __init__(self, parent, network_utils, console):
        self.network_utils = network_utils
        self.console = console
        self.scanning = False
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Network Scanner")
        self.dialog.geometry("600x400")
        self.dialog.transient(parent)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup dialog UI"""
        # Input frame
        input_frame = ttk.Frame(self.dialog, padding="10")
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Network (CIDR):").pack(side=tk.LEFT, padx=5)
        self.network_entry = ttk.Entry(input_frame, width=20)
        self.network_entry.pack(side=tk.LEFT, padx=5)
        self.network_entry.insert(0, "192.168.1.0/24")
        
        self.scan_btn = ttk.Button(input_frame, text="Scan", command=self._start_scan)
        self.scan_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(input_frame, text="Stop", command=self._stop_scan, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Results frame
        results_frame = ttk.Frame(self.dialog, padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results tree
        self.results_tree = ttk.Treeview(results_frame,
                                        columns=("IP", "Status", "Hostname"),
                                        show="tree headings")
        
        self.results_tree.heading("#0", text="")
        self.results_tree.heading("IP", text="IP Address")
        self.results_tree.heading("Status", text="Status")
        self.results_tree.heading("Hostname", text="Hostname")
        
        self.results_tree.column("#0", width=0, stretch=tk.NO)
        self.results_tree.column("IP", width=150)
        self.results_tree.column("Status", width=100)
        self.results_tree.column("Hostname", width=200)
        
        self.results_tree.pack(fill=tk.BOTH, expand=True)
        
        # Progress bar
        self.progress = ttk.Progressbar(self.dialog, mode='indeterminate')
        self.progress.pack(fill=tk.X, padx=10, pady=5)
    
    def _start_scan(self):
        """Start network scan"""
        network = self.network_entry.get()
        
        try:
            net = ipaddress.ip_network(network)
        except ValueError:
            tk.messagebox.showerror("Error", "Invalid network format")
            return
        
        self.scanning = True
        self.scan_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.progress.start()
        
        # Clear results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Start scan thread
        thread = threading.Thread(target=self._scan_network, args=(net,), daemon=True)
        thread.start()
        
        self.console.log(f"Scanning network: {network}", "info")
    
    def _scan_network(self, network):
        """Scan network for active hosts"""
        for ip in network.hosts():
            if not self.scanning:
                break
            
            ip_str = str(ip)
            result = self.network_utils.ping(ip_str, count=1)
            
            if result and result['success']:
                hostname = self.network_utils.resolve_hostname(ip_str) or "N/A"
                self.dialog.after(0, self._add_result, ip_str, "Active", hostname)
        
        self.dialog.after(0, self._scan_complete)
    
    def _add_result(self, ip, status, hostname):
        """Add scan result"""
        self.results_tree.insert("", "end", values=(ip, status, hostname))
    
    def _stop_scan(self):
        """Stop scanning"""
        self.scanning = False
    
    def _scan_complete(self):
        """Scan completed"""
        self.scanning = False
        self.scan_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.progress.stop()
        self.console.log("Network scan completed", "success")

# ============================================
# gui/dialogs/port_scanner_dialog.py
"""Port scanner dialog"""

import tkinter as tk
from tkinter import ttk
import threading

class PortScannerDialog:
    """Port scanner dialog"""
    
    def __init__(self, parent, network_utils, console):
        self.network_utils = network_utils
        self.console = console
        self.scanning = False
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Port Scanner")
        self.dialog.geometry("600x400")
        self.dialog.transient(parent)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup dialog UI"""
        # Input frame
        input_frame = ttk.Frame(self.dialog, padding="10")
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Host:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.host_entry = ttk.Entry(input_frame, width=20)
        self.host_entry.grid(row=0, column=1, pady=5)
        
        ttk.Label(input_frame, text="Port Range:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.start_port = ttk.Spinbox(input_frame, from_=1, to=65535, width=10)
        self.start_port.grid(row=1, column=1, pady=5)
        self.start_port.set(1)
        
        ttk.Label(input_frame, text="-").grid(row=1, column=2, pady=5)
        self.end_port = ttk.Spinbox(input_frame, from_=1, to=65535, width=10)
        self.end_port.grid(row=1, column=3, pady=5)
        self.end_port.set(1000)
        
        # Common ports button
        ttk.Button(input_frame, text="Common Ports",
                  command=self._set_common_ports).grid(row=1, column=4, padx=5, pady=5)
        
        # Scan button
        self.scan_btn = ttk.Button(input_frame, text="Scan", command=self._start_scan)
        self.scan_btn.grid(row=2, column=1, pady=10)
        
        # Results frame
        results_frame = ttk.Frame(self.dialog, padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results text
        self.results_text = tk.Text(results_frame, height=15, width=60)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Progress bar
        self.progress = ttk.Progressbar(self.dialog)
        self.progress.pack(fill=tk.X, padx=10, pady=5)
    
    def _set_common_ports(self):
        """Set common ports for scanning"""
        # Common ports list
        common_ports = [21, 22, 23, 25, 53, 80, 110, 443, 445, 3306, 3389, 8080, 8443]
        self.start_port.set(min(common_ports))
        self.end_port.set(max(common_ports))
    
    def _start_scan(self):
        """Start port scan"""
        host = self.host_entry.get()
        if not host:
            tk.messagebox.showwarning("Warning", "Please enter a host")
            return
        
        start = int(self.start_port.get())
        end = int(self.end_port.get())
        
        if start > end:
            tk.messagebox.showwarning("Warning", "Invalid port range")
            return
        
        self.scanning = True
        self.scan_btn.config(state=tk.DISABLED)
        self.results_text.delete(1.0, tk.END)
        
        # Start scan thread
        thread = threading.Thread(
            target=self._scan_ports,
            args=(host, range(start, end + 1)),
            daemon=True
        )
        thread.start()
        
        self.console.log(f"Scanning {host} ports {start}-{end}", "info")
    
    def _scan_ports(self, host, ports):
        """Scan ports"""
        total = len(ports)
        self.progress.config(maximum=total)
        
        open_ports = []
        
        for i, port in enumerate(ports):
            if not self.scanning:
                break
            
            # Update progress
            self.dialog.after(0, self.progress.config, {'value': i + 1})
            
            # Scan port
            results = self.network_utils.port_scan(host, [port], timeout=0.5)
            
            if results.get(port, False):
                open_ports.append(port)
                self.dialog.after(0, self._add_result, f"Port {port}: OPEN")
        
        # Scan complete
        self.dialog.after(0, self._scan_complete, len(open_ports))
    
    def _add_result(self, text):
        """Add scan result"""
        self.results_text.insert(tk.END, f"{text}\n")
        self.results_text.see(tk.END)
    
    def _scan_complete(self, open_count):
        """Scan completed"""
        self.scanning = False
        self.scan_btn.config(state=tk.NORMAL)
        self.progress.config(value=0)
        
        self.results_text.insert(tk.END, f"\nScan complete. {open_count} open ports found.\n")
        self.console.log(f"Port scan completed: {open_count} open ports", "success")

# ============================================
# gui/dialogs/certificate_generator_dialog.py
"""Certificate generator dialog"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from utils.helpers import generate_self_signed_cert

class CertificateGeneratorDialog:
    """TLS certificate generator dialog"""
    
    def __init__(self, parent, console):
        self.console = console
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Certificate Generator")
        self.dialog.geometry("500x300")
        self.dialog.transient(parent)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup dialog UI"""
        frame = ttk.Frame(self.dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Certificate path
        ttk.Label(frame, text="Certificate Path:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.cert_path = tk.StringVar(value="/tmp/ligolo_cert.pem")
        cert_entry = ttk.Entry(frame, textvariable=self.cert_path, width=40)
        cert_entry.grid(row=0, column=1, pady=5)
        ttk.Button(frame, text="Browse",
                  command=lambda: self._browse_save(self.cert_path, "Certificate")).grid(row=0, column=2, padx=5)
        
        # Key path
        ttk.Label(frame, text="Private Key Path:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.key_path = tk.StringVar(value="/tmp/ligolo_key.pem")
        key_entry = ttk.Entry(frame, textvariable=self.key_path, width=40)
        key_entry.grid(row=1, column=1, pady=5)
        ttk.Button(frame, text="Browse",
                  command=lambda: self._browse_save(self.key_path, "Private Key")).grid(row=1, column=2, padx=5)
        
        # Validity
        ttk.Label(frame, text="Validity (days):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.validity = tk.IntVar(value=365)
        ttk.Spinbox(frame, textvariable=self.validity,
                   from_=1, to=3650, width=10).grid(row=2, column=1, sticky=tk.W, pady=5)
        
        # Generate button
        ttk.Button(frame, text="Generate Certificate",
                  command=self._generate, style="Success.TButton").grid(row=3, column=1, pady=20)
        
        # Info label
        info_text = """This will generate a self-signed certificate for TLS encryption.
The certificate and private key will be saved to the specified paths.
Use these files when starting the Ligolo proxy with TLS enabled."""
        
        info_label = ttk.Label(frame, text=info_text, wraplength=450, justify=tk.LEFT)
        info_label.grid(row=4, column=0, columnspan=3, pady=10)
    
    def _browse_save(self, var, title):
        """Browse for save location"""
        filename = filedialog.asksaveasfilename(
            title=f"Save {title}",
            defaultextension=".pem",
            filetypes=[("PEM files", "*.pem"), ("All files", "*.*")]
        )
        if filename:
            var.set(filename)
    
    def _generate(self):
        """Generate certificate"""
        cert = self.cert_path.get()
        key = self.key_path.get()
        days = self.validity.get()
        
        if not cert or not key:
            messagebox.showwarning("Warning", "Please specify certificate and key paths")
            return
        
        if generate_self_signed_cert(cert, key, days):
            self.console.log(f"Certificate generated: {cert}", "success")
            self.console.log(f"Private key generated: {key}", "success")
            messagebox.showinfo("Success", "Certificate generated successfully!")
            self.dialog.destroy()
        else:
            messagebox.showerror("Error", "Failed to generate certificate")

# ============================================
# gui/dialogs/log_viewer_dialog.py
"""Log viewer dialog"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import os
from pathlib import Path

class LogViewerDialog:
    """Application log viewer dialog"""
    
    def __init__(self, parent, logs_dir):
        self.logs_dir = logs_dir
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Log Viewer")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        
        self._setup_ui()
        self._load_logs()
    
    def _setup_ui(self):
        """Setup dialog UI"""
        # Top frame for controls
        control_frame = ttk.Frame(self.dialog)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(control_frame, text="Log File:").pack(side=tk.LEFT, padx=5)
        
        self.log_combo = ttk.Combobox(control_frame, width=40, state="readonly")
        self.log_combo.pack(side=tk.LEFT, padx=5)
        self.log_combo.bind('<<ComboboxSelected>>', self._on_log_selected)
        
        ttk.Button(control_frame, text="Refresh", command=self._load_logs).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Clear Log", command=self._clear_log).pack(side=tk.LEFT, padx=5)
        
        # Search frame
        search_frame = ttk.Frame(self.dialog)
        search_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', self._search)
        
        ttk.Button(search_frame, text="Find", command=self._search).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Clear", command=self._clear_search).pack(side=tk.LEFT, padx=5)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(
            self.dialog,
            wrap=tk.WORD,
            width=100,
            height=30,
            font=('Courier', 9)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Configure tags for highlighting
        self.log_text.tag_config('error', foreground='red')
        self.log_text.tag_config('warning', foreground='orange')
        self.log_text.tag_config('info', foreground='blue')
        self.log_text.tag_config('debug', foreground='gray')
        self.log_text.tag_config('search', background='yellow')
        
        # Status bar
        self.status_label = ttk.Label(self.dialog, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, padx=10, pady=5)
    
    def _load_logs(self):
        """Load available log files"""
        try:
            # Find all log files
            log_files = []
            if os.path.exists(self.logs_dir):
                for file in Path(self.logs_dir).glob("*.log*"):
                    log_files.append(str(file))
            
            # Update combo box
            self.log_combo['values'] = log_files
            if log_files:
                self.log_combo.current(0)
                self._on_log_selected()
            else:
                self.status_label.config(text="No log files found")
        except Exception as e:
            self.status_label.config(text=f"Error loading logs: {e}")
    
    def _on_log_selected(self, event=None):
        """Handle log file selection"""
        log_file = self.log_combo.get()
        if log_file:
            self._load_log_file(log_file)
    
    def _load_log_file(self, filepath):
        """Load and display log file"""
        try:
            self.log_text.delete(1.0, tk.END)
            
            with open(filepath, 'r') as f:
                content = f.read()
            
            # Insert content with syntax highlighting
            for line in content.split('\n'):
                if 'ERROR' in line:
                    self.log_text.insert(tk.END, line + '\n', 'error')
                elif 'WARNING' in line:
                    self.log_text.insert(tk.END, line + '\n', 'warning')
                elif 'INFO' in line:
                    self.log_text.insert(tk.END, line + '\n', 'info')
                elif 'DEBUG' in line:
                    self.log_text.insert(tk.END, line + '\n', 'debug')
                else:
                    self.log_text.insert(tk.END, line + '\n')
            
            # Scroll to end
            self.log_text.see(tk.END)
            
            # Update status
            file_size = os.path.getsize(filepath)
            lines = content.count('\n')
            self.status_label.config(text=f"Loaded: {filepath} ({lines} lines, {file_size:,} bytes)")
            
        except Exception as e:
            self.status_label.config(text=f"Error loading file: {e}")
    
    def _search(self, event=None):
        """Search in log text"""
        search_text = self.search_entry.get()
        if not search_text:
            return
        
        # Remove previous search tags
        self.log_text.tag_remove('search', 1.0, tk.END)
        
        # Search and highlight
        start = 1.0
        count = 0
        while True:
            pos = self.log_text.search(search_text, start, tk.END, nocase=True)
            if not pos:
                break
            
            end = f"{pos}+{len(search_text)}c"
            self.log_text.tag_add('search', pos, end)
            start = end
            count += 1
        
        if count > 0:
            self.status_label.config(text=f"Found {count} occurrences")
            # Move to first occurrence
            first_pos = self.log_text.search(search_text, 1.0, tk.END, nocase=True)
            if first_pos:
                self.log_text.see(first_pos)
        else:
            self.status_label.config(text="No matches found")
    
    def _clear_search(self):
        """Clear search highlighting"""
        self.search_entry.delete(0, tk.END)
        self.log_text.tag_remove('search', 1.0, tk.END)
        self.status_label.config(text="Search cleared")
    
    def _clear_log(self):
        """Clear selected log file"""
        log_file = self.log_combo.get()
        if not log_file:
            return
        
        if tk.messagebox.askyesno("Clear Log", f"Clear log file: {log_file}?"):
            try:
                with open(log_file, 'w') as f:
                    f.write("")
                self.log_text.delete(1.0, tk.END)
                self.status_label.config(text=f"Log cleared: {log_file}")
            except Exception as e:
                tk.messagebox.showerror("Error", f"Failed to clear log: {e}")