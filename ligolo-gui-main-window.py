# gui/__init__.py
"""GUI components for Ligolo-NG GUI"""

from .main_window import LigoloGUI

__all__ = ['LigoloGUI']

# ============================================
# gui/main_window.py
"""Main application window"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
from typing import Optional
import sys

from config.settings import Settings
from core import LigoloProxy, LigoloAgent, TunnelManager, PortForwardManager, NetworkUtils
from .tabs import ProxyTab, AgentTab, TunnelTab, ForwardTab, MonitorTab
from .widgets import ConsoleWidget, StatusBar

logger = logging.getLogger(__name__)

class LigoloGUI:
    """Main GUI application"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.root = tk.Tk()
        self.root.title("Ligolo-NG GUI - Network Pivoting Tool")
        
        # Set window size
        width = self.settings.get("ui.window_width", 1200)
        height = self.settings.get("ui.window_height", 700)
        self.root.geometry(f"{width}x{height}")
        
        # Core components
        self.proxy = LigoloProxy(self.settings.get("paths.ligolo_proxy"))
        self.agent = LigoloAgent(self.settings.get("paths.ligolo_agent"))
        self.tunnel_manager = TunnelManager()
        self.forward_manager = PortForwardManager()
        self.network_utils = NetworkUtils()
        
        # GUI components
        self.notebook = None
        self.console = None
        self.status_bar = None
        
        # Tabs
        self.proxy_tab = None
        self.agent_tab = None
        self.tunnel_tab = None
        self.forward_tab = None
        self.monitor_tab = None
        
        # Setup GUI
        self._setup_ui()
        self._setup_menu()
        self._setup_bindings()
        self._apply_theme()
        
        # Register callbacks
        self._register_callbacks()
        
        # Protocol handler for window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _setup_ui(self):
        """Setup main UI components"""
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Paned window for resizable layout
        paned = ttk.PanedWindow(main_frame, orient=tk.VERTICAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # Top frame for tabs
        top_frame = ttk.Frame(paned)
        paned.add(top_frame, weight=3)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(top_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create tabs
        self._create_tabs()
        
        # Bottom frame for console
        bottom_frame = ttk.Frame(paned)
        paned.add(bottom_frame, weight=1)
        
        # Console
        console_label = ttk.Label(bottom_frame, text="Console Output", font=('', 10, 'bold'))
        console_label.pack(anchor=tk.W, padx=5, pady=(5, 0))
        
        self.console = ConsoleWidget(bottom_frame)
        self.console.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar
        self.status_bar = StatusBar(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Set initial status
        self.status_bar.set_status("Ready")
    
    def _create_tabs(self):
        """Create notebook tabs"""
        # Proxy tab
        self.proxy_tab = ProxyTab(self.notebook, self.proxy, self.console)
        self.notebook.add(self.proxy_tab.frame, text="Proxy")
        
        # Agent tab
        self.agent_tab = AgentTab(self.notebook, self.agent, self.console)
        self.notebook.add(self.agent_tab.frame, text="Agent")
        
        # Tunnel tab
        self.tunnel_tab = TunnelTab(self.notebook, self.tunnel_manager, self.console)
        self.notebook.add(self.tunnel_tab.frame, text="Tunnels")
        
        # Port Forward tab
        self.forward_tab = ForwardTab(self.notebook, self.forward_manager, self.console)
        self.notebook.add(self.forward_tab.frame, text="Port Forward")
        
        # Monitor tab
        self.monitor_tab = MonitorTab(
            self.notebook, 
            self.proxy, 
            self.tunnel_manager,
            self.forward_manager,
            self.network_utils,
            self.console
        )
        self.notebook.add(self.monitor_tab.frame, text="Monitor")
        
        # Select default tab
        default_tab = self.settings.get("ui.default_tab", "proxy")
        tab_index = {
            "proxy": 0,
            "agent": 1,
            "tunnels": 2,
            "forward": 3,
            "monitor": 4
        }.get(default_tab, 0)
        
        self.notebook.select(tab_index)
    
    def _setup_menu(self):
        """Setup menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        
        file_menu.add_command(label="Load Session", command=self.load_session)
        file_menu.add_command(label="Save Session", command=self.save_session)
        file_menu.add_separator()
        file_menu.add_command(label="Import Config", command=self.import_config)
        file_menu.add_command(label="Export Config", command=self.export_config)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        
        edit_menu.add_command(label="Settings", command=self.open_settings)
        edit_menu.add_command(label="Clear Console", command=self.console.clear)
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        
        tools_menu.add_command(label="Network Scanner", command=self.open_network_scanner)
        tools_menu.add_command(label="Port Scanner", command=self.open_port_scanner)
        tools_menu.add_command(label="Certificate Generator", command=self.generate_certificate)
        tools_menu.add_separator()
        tools_menu.add_command(label="View Logs", command=self.view_logs)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        help_menu.add_command(label="Documentation", command=self.open_docs)
        help_menu.add_command(label="About", command=self.show_about)
    
    def _setup_bindings(self):
        """Setup keyboard bindings"""
        # Global bindings
        self.root.bind('<Control-q>', lambda e: self.on_closing())
        self.root.bind('<Control-s>', lambda e: self.save_session())
        self.root.bind('<Control-o>', lambda e: self.load_session())
        self.root.bind('<F5>', lambda e: self.refresh_all())
        self.root.bind('<F1>', lambda e: self.open_docs())
        
        # Tab navigation
        self.root.bind('<Control-Tab>', lambda e: self.next_tab())
        self.root.bind('<Control-Shift-Tab>', lambda e: self.prev_tab())
    
    def _apply_theme(self):
        """Apply UI theme"""
        theme = self.settings.get("ui.theme", "dark")
        
        if theme == "dark":
            # Dark theme colors
            bg_color = "#2b2b2b"
            fg_color = "#ffffff"
            select_bg = "#404040"
            
            self.root.configure(bg=bg_color)
            
            # Apply to ttk widgets
            style = ttk.Style()
            style.theme_use('clam')
            
            style.configure(".", background=bg_color, foreground=fg_color)
            style.configure("TFrame", background=bg_color)
            style.configure("TLabel", background=bg_color, foreground=fg_color)
            style.configure("TButton", background=select_bg)
            style.map("TButton", background=[('active', '#505050')])
            style.configure("TEntry", fieldbackground=select_bg)
            style.configure("TNotebook", background=bg_color)
            style.configure("TNotebook.Tab", background=select_bg)
            style.map("TNotebook.Tab", background=[('selected', bg_color)])
    
    def _register_callbacks(self):
        """Register process callbacks"""
        # Proxy callbacks
        self.proxy.register_callback('output', 
            lambda msg: self.console.log(f"[PROXY] {msg}", "info"))
        self.proxy.register_callback('error',
            lambda msg: self.console.log(f"[PROXY] {msg}", "error"))
        self.proxy.register_callback('state_change',
            lambda state: self.status_bar.set_status(f"Proxy {state}"))
        
        # Agent callbacks
        self.agent.register_callback('output',
            lambda msg: self.console.log(f"[AGENT] {msg}", "info"))
        self.agent.register_callback('error',
            lambda msg: self.console.log(f"[AGENT] {msg}", "error"))
        self.agent.register_callback('state_change',
            lambda state: self.status_bar.set_status(f"Agent {state}"))
    
    def next_tab(self):
        """Switch to next tab"""
        current = self.notebook.index(self.notebook.select())
        next_idx = (current + 1) % self.notebook.index("end")
        self.notebook.select(next_idx)
    
    def prev_tab(self):
        """Switch to previous tab"""
        current = self.notebook.index(self.notebook.select())
        prev_idx = (current - 1) % self.notebook.index("end")
        self.notebook.select(prev_idx)
    
    def refresh_all(self):
        """Refresh all tabs"""
        self.console.log("Refreshing all components...", "info")
        
        # Refresh each tab
        for tab in [self.proxy_tab, self.agent_tab, self.tunnel_tab, 
                   self.forward_tab, self.monitor_tab]:
            if hasattr(tab, 'refresh'):
                tab.refresh()
    
    def load_session(self):
        """Load a saved session"""
        filename = filedialog.askopenfilename(
            title="Load Session",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialdir=self.settings.get("paths.sessions_dir")
        )
        
        if filename:
            if self.settings.import_session(filename):
                self.console.log(f"Session loaded from {filename}", "success")
                self.refresh_all()
            else:
                messagebox.showerror("Error", "Failed to load session")
    
    def save_session(self):
        """Save current session"""
        filename = filedialog.asksaveasfilename(
            title="Save Session",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialdir=self.settings.get("paths.sessions_dir")
        )
        
        if filename:
            if self.settings.export_session(filename):
                self.console.log(f"Session saved to {filename}", "success")
            else:
                messagebox.showerror("Error", "Failed to save session")
    
    def import_config(self):
        """Import configuration"""
        filename = filedialog.askopenfilename(
            title="Import Configuration",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            if self.settings.load_from_file(filename):
                self.console.log(f"Configuration imported from {filename}", "success")
                self._apply_theme()
            else:
                messagebox.showerror("Error", "Failed to import configuration")
    
    def export_config(self):
        """Export configuration"""
        filename = filedialog.asksaveasfilename(
            title="Export Configuration",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            self.settings.config_file = filename
            if self.settings.save():
                self.console.log(f"Configuration exported to {filename}", "success")
            else:
                messagebox.showerror("Error", "Failed to export configuration")
    
    def open_settings(self):
        """Open settings dialog"""
        from .dialogs import SettingsDialog
        dialog = SettingsDialog(self.root, self.settings)
        if dialog.result:
            self.settings.save()
            self._apply_theme()
            self.console.log("Settings updated", "info")
    
    def open_network_scanner(self):
        """Open network scanner tool"""
        from .dialogs import NetworkScannerDialog
        NetworkScannerDialog(self.root, self.network_utils, self.console)
    
    def open_port_scanner(self):
        """Open port scanner tool"""
        from .dialogs import PortScannerDialog
        PortScannerDialog(self.root, self.network_utils, self.console)
    
    def generate_certificate(self):
        """Generate TLS certificate"""
        from .dialogs import CertificateGeneratorDialog
        CertificateGeneratorDialog(self.root, self.console)
    
    def view_logs(self):
        """View application logs"""
        from .dialogs import LogViewerDialog
        LogViewerDialog(self.root, self.settings.get("paths.logs_dir"))
    
    def open_docs(self):
        """Open documentation"""
        import webbrowser
        webbrowser.open("https://github.com/nicocha30/ligolo-ng")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Ligolo-NG GUI
Version 1.0.0

A graphical interface for Ligolo-NG
Network pivoting and tunneling tool

Created for the pentesting community
        
Based on Ligolo-NG by nicocha30
https://github.com/nicocha30/ligolo-ng"""
        
        messagebox.showinfo("About Ligolo-NG GUI", about_text)
    
    def on_closing(self):
        """Handle window closing"""
        if self.settings.get("ui.confirm_exit", True):
            if not messagebox.askyesno("Exit", "Are you sure you want to exit?"):
                return
        
        # Stop all processes
        self.console.log("Shutting down...", "warning")
        
        if self.proxy.is_running:
            self.proxy.stop()
        
        if self.agent.is_running:
            self.agent.stop()
        
        # Save settings
        self.settings.save()
        
        # Destroy window
        self.root.destroy()
        sys.exit(0)
    
    def run(self):
        """Run the application"""
        try:
            self.console.log("Ligolo-NG GUI started", "success")
            self.console.log("Ready to configure tunnels and pivoting", "info")
            self.root.mainloop()
        except KeyboardInterrupt:
            self.on_closing()
        except Exception as e:
            logger.exception(f"Application error: {e}")
            messagebox.showerror("Fatal Error", f"Application crashed: {e}")
            self.on_closing()