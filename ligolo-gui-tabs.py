# gui/tabs/__init__.py
"""Tab components for Ligolo-NG GUI"""

from .proxy_tab import ProxyTab
from .agent_tab import AgentTab
from .tunnel_tab import TunnelTab
from .forward_tab import ForwardTab
from .monitor_tab import MonitorTab

__all__ = ['ProxyTab', 'AgentTab', 'TunnelTab', 'ForwardTab', 'MonitorTab']

# ============================================
# gui/tabs/proxy_tab.py
"""Proxy management tab"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging

logger = logging.getLogger(__name__)

class ProxyTab:
    """Proxy management tab"""
    
    def __init__(self, parent, proxy, console):
        self.proxy = proxy
        self.console = console
        self.frame = ttk.Frame(parent)
        
        # Variables
        self.bind_addr = tk.StringVar(value="0.0.0.0")
        self.bind_port = tk.IntVar(value=11601)
        self.use_tls = tk.BooleanVar(value=True)
        self.cert_path = tk.StringVar()
        self.key_path = tk.StringVar()
        self.verbosity = tk.StringVar(value="info")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup tab UI"""
        # Main container with padding
        main_frame = ttk.Frame(self.frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configuration frame
        config_frame = ttk.LabelFrame(main_frame, text="Proxy Configuration", padding="10")
        config_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Bind address
        ttk.Label(config_frame, text="Bind Address:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(config_frame, textvariable=self.bind_addr, width=20).grid(row=0, column=1, pady=5)
        
        # Bind port
        ttk.Label(config_frame, text="Bind Port:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0), pady=5)
        ttk.Spinbox(config_frame, textvariable=self.bind_port, from_=1, to=65535, width=10).grid(row=0, column=3, pady=5)
        
        # TLS configuration
        tls_frame = ttk.LabelFrame(main_frame, text="TLS Configuration", padding="10")
        tls_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Checkbutton(tls_frame, text="Enable TLS", variable=self.use_tls, 
                       command=self._toggle_tls).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        ttk.Label(tls_frame, text="Certificate:").grid(row=1, column=0, sticky=tk.W, pady=5)
        cert_entry = ttk.Entry(tls_frame, textvariable=self.cert_path, width=40)
        cert_entry.grid(row=1, column=1, pady=5)
        ttk.Button(tls_frame, text="Browse", 
                  command=lambda: self._browse_file(self.cert_path, "Certificate")).grid(row=1, column=2, padx=5, pady=5)
        
        ttk.Label(tls_frame, text="Private Key:").grid(row=2, column=0, sticky=tk.W, pady=5)
        key_entry = ttk.Entry(tls_frame, textvariable=self.key_path, width=40)
        key_entry.grid(row=2, column=1, pady=5)
        ttk.Button(tls_frame, text="Browse",
                  command=lambda: self._browse_file(self.key_path, "Private Key")).grid(row=2, column=2, padx=5, pady=5)
        
        ttk.Button(tls_frame, text="Generate Certificate", 
                  command=self._generate_cert).grid(row=3, column=1, pady=10)
        
        # Advanced options
        adv_frame = ttk.LabelFrame(main_frame, text="Advanced Options", padding="10")
        adv_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(adv_frame, text="Verbosity:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Combobox(adv_frame, textvariable=self.verbosity, 
                    values=["debug", "info", "warning", "error"], 
                    width=15, state="readonly").grid(row=0, column=1, pady=5)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = ttk.Button(control_frame, text="Start Proxy", 
                                   command=self.start_proxy, style="Success.TButton")
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="Stop Proxy", 
                                  command=self.stop_proxy, style="Danger.TButton", 
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="View Status", 
                  command=self.view_status).pack(side=tk.LEFT, padx=5)
        
        # Connected agents frame
        agents_frame = ttk.LabelFrame(main_frame, text="Connected Agents", padding="10")
        agents_frame.pack(fill=tk.BOTH, expand=True)
        
        # Agents list
        self.agents_tree = ttk.Treeview(agents_frame, columns=("ID", "Address", "Status"), 
                                       show="tree headings", height=8)
        self.agents_tree.heading("#0", text="")
        self.agents_tree.heading("ID", text="Agent ID")
        self.agents_tree.heading("Address", text="Address")
        self.agents_tree.heading("Status", text="Status")
        
        self.agents_tree.column("#0", width=0, stretch=tk.NO)
        self.agents_tree.column("ID", width=200)
        self.agents_tree.column("Address", width=200)
        self.agents_tree.column("Status", width=100)
        
        self.agents_tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar for agents list
        scrollbar = ttk.Scrollbar(agents_frame, orient=tk.VERTICAL, command=self.agents_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.agents_tree.configure(yscrollcommand=scrollbar.set)
        
        # Refresh button
        ttk.Button(agents_frame, text="Refresh", command=self.refresh_agents).pack(pady=5)
    
    def _toggle_tls(self):
        """Toggle TLS options"""
        # Implementation for enabling/disabling TLS fields
        pass
    
    def _browse_file(self, var, title):
        """Browse for file"""
        filename = filedialog.askopenfilename(title=f"Select {title}")
        if filename:
            var.set(filename)
    
    def _generate_cert(self):
        """Generate TLS certificate"""
        # This would open certificate generator dialog
        self.console.log("Opening certificate generator...", "info")
    
    def start_proxy(self):
        """Start the proxy"""
        try:
            cert = self.cert_path.get() if self.use_tls.get() else ""
            key = self.key_path.get() if self.use_tls.get() else ""
            
            if self.proxy.start_proxy(
                port=self.bind_port.get(),
                bind_addr=self.bind_addr.get(),
                cert_path=cert,
                key_path=key,
                verbosity=self.verbosity.get()
            ):
                self.console.log(f"Proxy started on {self.bind_addr.get()}:{self.bind_port.get()}", "success")
                self.start_btn.config(state=tk.DISABLED)
                self.stop_btn.config(state=tk.NORMAL)
            else:
                messagebox.showerror("Error", "Failed to start proxy")
                
        except Exception as e:
            logger.error(f"Failed to start proxy: {e}")
            messagebox.showerror("Error", f"Failed to start proxy: {e}")
    
    def stop_proxy(self):
        """Stop the proxy"""
        if self.proxy.stop():
            self.console.log("Proxy stopped", "warning")
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
        else:
            messagebox.showerror("Error", "Failed to stop proxy")
    
    def view_status(self):
        """View proxy status"""
        if self.proxy.is_running:
            status = f"Running on {self.bind_addr.get()}:{self.bind_port.get()}"
            if self.use_tls.get():
                status += " (TLS enabled)"
            messagebox.showinfo("Proxy Status", status)
        else:
            messagebox.showinfo("Proxy Status", "Proxy is not running")
    
    def refresh_agents(self):
        """Refresh connected agents list"""
        # Clear current items
        for item in self.agents_tree.get_children():
            self.agents_tree.delete(item)
        
        # Get agents from proxy
        agents = self.proxy.list_agents()
        
        for i, agent in enumerate(agents):
            self.agents_tree.insert("", "end", values=(f"Agent-{i+1}", agent, "Connected"))
    
    def refresh(self):
        """Refresh tab"""
        self.refresh_agents()

# ============================================
# gui/tabs/agent_tab.py
"""Agent management tab"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)

class AgentTab:
    """Agent management tab"""
    
    def __init__(self, parent, agent, console):
        self.agent = agent
        self.console = console
        self.frame = ttk.Frame(parent)
        
        # Variables
        self.proxy_addr = tk.StringVar(value="127.0.0.1")
        self.proxy_port = tk.IntVar(value=11601)
        self.ignore_cert = tk.BooleanVar(value=False)
        self.verbosity = tk.StringVar(value="info")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup tab UI"""
        # Main container
        main_frame = ttk.Frame(self.frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Connection frame
        conn_frame = ttk.LabelFrame(main_frame, text="Proxy Connection", padding="10")
        conn_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(conn_frame, text="Proxy Address:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(conn_frame, textvariable=self.proxy_addr, width=20).grid(row=0, column=1, pady=5)
        
        ttk.Label(conn_frame, text="Proxy Port:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0), pady=5)
        ttk.Spinbox(conn_frame, textvariable=self.proxy_port, from_=1, to=65535, width=10).grid(row=0, column=3, pady=5)
        
        ttk.Checkbutton(conn_frame, text="Ignore Certificate", 
                       variable=self.ignore_cert).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        ttk.Label(conn_frame, text="Verbosity:").grid(row=1, column=2, sticky=tk.W, padx=(20, 0), pady=5)
        ttk.Combobox(conn_frame, textvariable=self.verbosity,
                    values=["debug", "info", "warning", "error"],
                    width=15, state="readonly").grid(row=1, column=3, pady=5)
        
        # Control buttons
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=10)
        
        self.connect_btn = ttk.Button(control_frame, text="Connect to Proxy",
                                     command=self.connect_agent, style="Success.TButton")
        self.connect_btn.pack(side=tk.LEFT, padx=5)
        
        self.disconnect_btn = ttk.Button(control_frame, text="Disconnect",
                                        command=self.disconnect_agent, style="Danger.TButton",
                                        state=tk.DISABLED)
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Agent Status", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        self.status_text = tk.Text(status_frame, height=10, width=60)
        self.status_text.pack(fill=tk.BOTH, expand=True)
        
        # Update status
        self.update_status()
    
    def connect_agent(self):
        """Connect agent to proxy"""
        try:
            if self.agent.connect_to_proxy(
                proxy_addr=self.proxy_addr.get(),
                proxy_port=self.proxy_port.get(),
                ignore_cert=self.ignore_cert.get(),
                verbosity=self.verbosity.get()
            ):
                self.console.log(f"Agent connecting to {self.proxy_addr.get()}:{self.proxy_port.get()}", "info")
                self.connect_btn.config(state=tk.DISABLED)
                self.disconnect_btn.config(state=tk.NORMAL)
                self.update_status()
            else:
                messagebox.showerror("Error", "Failed to connect agent")
                
        except Exception as e:
            logger.error(f"Failed to connect agent: {e}")
            messagebox.showerror("Error", f"Failed to connect: {e}")
    
    def disconnect_agent(self):
        """Disconnect agent"""
        if self.agent.stop():
            self.console.log("Agent disconnected", "warning")
            self.connect_btn.config(state=tk.NORMAL)
            self.disconnect_btn.config(state=tk.DISABLED)
            self.update_status()
        else:
            messagebox.showerror("Error", "Failed to disconnect agent")
    
    def update_status(self):
        """Update status display"""
        self.status_text.delete(1.0, tk.END)
        
        if self.agent.is_running:
            status = f"""Status: Connected
Proxy: {self.agent.proxy_addr}
Process PID: {self.agent.get_pid()}
"""
        else:
            status = "Status: Disconnected"
        
        self.status_text.insert(tk.END, status)
    
    def refresh(self):
        """Refresh tab"""
        self.update_status()

# ============================================
# gui/tabs/tunnel_tab.py
"""Tunnel management tab"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)

class TunnelTab:
    """Tunnel management tab"""
    
    def __init__(self, parent, tunnel_manager, console):
        self.tunnel_manager = tunnel_manager
        self.console = console
        self.frame = ttk.Frame(parent)
        
        # Variables
        self.tunnel_name = tk.StringVar()
        self.network = tk.StringVar()
        self.interface = tk.StringVar(value="ligolo0")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup tab UI"""
        # Main container
        main_frame = ttk.Frame(self.frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create tunnel frame
        create_frame = ttk.LabelFrame(main_frame, text="Create Tunnel", padding="10")
        create_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(create_frame, text="Tunnel Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.tunnel_name, width=30).grid(row=0, column=1, pady=5)
        
        ttk.Label(create_frame, text="Network (CIDR):").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.network, width=30).grid(row=1, column=1, pady=5)
        ttk.Label(create_frame, text="e.g., 192.168.1.0/24").grid(row=1, column=2, padx=5)
        
        ttk.Label(create_frame, text="Interface:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.interface, width=30).grid(row=2, column=1, pady=5)
        
        ttk.Button(create_frame, text="Create Tunnel", 
                  command=self.create_tunnel, style="Success.TButton").grid(row=3, column=1, pady=10)
        
        # Active tunnels frame
        tunnels_frame = ttk.LabelFrame(main_frame, text="Active Tunnels", padding="10")
        tunnels_frame.pack(fill=tk.BOTH, expand=True)
        
        # Tunnels tree
        self.tunnels_tree = ttk.Treeview(tunnels_frame, 
                                        columns=("Name", "Network", "Interface", "Status"),
                                        show="tree headings", height=10)
        
        self.tunnels_tree.heading("#0", text="")
        self.tunnels_tree.heading("Name", text="Name")
        self.tunnels_tree.heading("Network", text="Network")
        self.tunnels_tree.heading("Interface", text="Interface")
        self.tunnels_tree.heading("Status", text="Status")
        
        self.tunnels_tree.column("#0", width=0, stretch=tk.NO)
        self.tunnels_tree.column("Name", width=150)
        self.tunnels_tree.column("Network", width=150)
        self.tunnels_tree.column("Interface", width=100)
        self.tunnels_tree.column("Status", width=100)
        
        self.tunnels_tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tunnels_frame, orient=tk.VERTICAL, command=self.tunnels_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tunnels_tree.configure(yscrollcommand=scrollbar.set)
        
        # Control buttons
        btn_frame = ttk.Frame(tunnels_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="Remove Selected", 
                  command=self.remove_tunnel, style="Danger.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="View Stats", 
                  command=self.view_stats).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh", 
                  command=self.refresh_tunnels).pack(side=tk.LEFT, padx=5)
        
        # Initial refresh
        self.refresh_tunnels()
    
    def create_tunnel(self):
        """Create a new tunnel"""
        name = self.tunnel_name.get()
        network = self.network.get()
        interface = self.interface.get()
        
        if not name or not network:
            messagebox.showwarning("Warning", "Please fill in all fields")
            return
        
        try:
            if self.tunnel_manager.create_tunnel(name, network, interface):
                self.console.log(f"Tunnel '{name}' created: {network} -> {interface}", "success")
                self.refresh_tunnels()
                
                # Clear fields
                self.tunnel_name.set("")
                self.network.set("")
            else:
                messagebox.showerror("Error", "Failed to create tunnel")
                
        except Exception as e:
            logger.error(f"Failed to create tunnel: {e}")
            messagebox.showerror("Error", f"Failed to create tunnel: {e}")
    
    def remove_tunnel(self):
        """Remove selected tunnel"""
        selection = self.tunnels_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a tunnel to remove")
            return
        
        item = self.tunnels_tree.item(selection[0])
        name = item['values'][0]
        
        if messagebox.askyesno("Confirm", f"Remove tunnel '{name}'?"):
            if self.tunnel_manager.remove_tunnel(name):
                self.console.log(f"Tunnel '{name}' removed", "warning")
                self.refresh_tunnels()
            else:
                messagebox.showerror("Error", "Failed to remove tunnel")
    
    def view_stats(self):
        """View tunnel statistics"""
        selection = self.tunnels_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a tunnel")
            return
        
        item = self.tunnels_tree.item(selection[0])
        name = item['values'][0]
        
        stats = self.tunnel_manager.get_tunnel_stats(name)
        if stats:
            info = f"""Tunnel: {name}
            
Bytes Sent: {stats['bytes_sent']:,}
Bytes Received: {stats['bytes_received']:,}
Packets Sent: {stats['packets_sent']:,}
Packets Received: {stats['packets_received']:,}"""
            
            messagebox.showinfo("Tunnel Statistics", info)
    
    def refresh_tunnels(self):
        """Refresh tunnels list"""
        # Clear current items
        for item in self.tunnels_tree.get_children():
            self.tunnels_tree.delete(item)
        
        # Get tunnels
        tunnels = self.tunnel_manager.list_tunnels()
        
        for tunnel in tunnels:
            status = "Active" if tunnel['active'] else "Inactive"
            self.tunnels_tree.insert("", "end", 
                values=(tunnel['name'], tunnel['network'], tunnel['interface'], status))
    
    def refresh(self):
        """Refresh tab"""
        self.refresh_tunnels()

# ============================================
# gui/tabs/forward_tab.py
"""Port forwarding tab"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)

class ForwardTab:
    """Port forwarding management tab"""
    
    def __init__(self, parent, forward_manager, console):
        self.forward_manager = forward_manager
        self.console = console
        self.frame = ttk.Frame(parent)
        
        # Variables
        self.forward_name = tk.StringVar()
        self.local_addr = tk.StringVar(value="127.0.0.1")
        self.local_port = tk.IntVar()
        self.remote_addr = tk.StringVar()
        self.remote_port = tk.IntVar()
        self.protocol = tk.StringVar(value="tcp")
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup tab UI"""
        # Main container
        main_frame = ttk.Frame(self.frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create forward frame
        create_frame = ttk.LabelFrame(main_frame, text="Create Port Forward", padding="10")
        create_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Name
        ttk.Label(create_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.forward_name, width=30).grid(row=0, column=1, columnspan=3, pady=5)
        
        # Local
        ttk.Label(create_frame, text="Local Address:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.local_addr, width=15).grid(row=1, column=1, pady=5)
        ttk.Label(create_frame, text="Port:").grid(row=1, column=2, sticky=tk.W, padx=(10, 0), pady=5)
        ttk.Spinbox(create_frame, textvariable=self.local_port, from_=1, to=65535, width=10).grid(row=1, column=3, pady=5)
        
        # Remote
        ttk.Label(create_frame, text="Remote Address:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(create_frame, textvariable=self.remote_addr, width=15).grid(row=2, column=1, pady=5)
        ttk.Label(create_frame, text="Port:").grid(row=2, column=2, sticky=tk.W, padx=(10, 0), pady=5)
        ttk.Spinbox(create_frame, textvariable=self.remote_port, from_=1, to=65535, width=10).grid(row=2, column=3, pady=5)
        
        # Protocol
        ttk.Label(create_frame, text="Protocol:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Combobox(create_frame, textvariable=self.protocol, 
                    values=["tcp", "udp"], width=10, state="readonly").grid(row=3, column=1, pady=5)
        
        ttk.Button(create_frame, text="Add Forward", 
                  command=self.add_forward, style="Success.TButton").grid(row=4, column=1, pady=10)
        
        # Active forwards frame
        forwards_frame = ttk.LabelFrame(main_frame, text="Active Port Forwards", padding="10")
        forwards_frame.pack(fill=tk.BOTH, expand=True)
        
        # Forwards tree
        self.forwards_tree = ttk.Treeview(forwards_frame,
                                         columns=("Name", "Local", "Remote", "Protocol", "Status"),
                                         show="tree headings", height=10)
        
        self.forwards_tree.heading("#0", text="")
        self.forwards_tree.heading("Name", text="Name")
        self.forwards_tree.heading("Local", text="Local")
        self.forwards_tree.heading("Remote", text="Remote")
        self.forwards_tree.heading("Protocol", text="Protocol")
        self.forwards_tree.heading("Status", text="Status")
        
        self.forwards_tree.column("#0", width=0, stretch=tk.NO)
        self.forwards_tree.column("Name", width=150)
        self.forwards_tree.column("Local", width=150)
        self.forwards_tree.column("Remote", width=150)
        self.forwards_tree.column("Protocol", width=80)
        self.forwards_tree.column("Status", width=80)
        
        self.forwards_tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(forwards_frame, orient=tk.VERTICAL, command=self.forwards_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.forwards_tree.configure(yscrollcommand=scrollbar.set)
        
        # Control buttons
        btn_frame = ttk.Frame(forwards_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="Remove Selected",
                  command=self.remove_forward, style="Danger.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Refresh",
                  command=self.refresh_forwards).pack(side=tk.LEFT, padx=5)
        
        # Initial refresh
        self.refresh_forwards()
    
    def add_forward(self):
        """Add port forward"""
        name = self.forward_name.get()
        
        if not name or not self.remote_addr.get():
            messagebox.showwarning("Warning", "Please fill in all fields")
            return
        
        try:
            if self.forward_manager.add_forward(
                name=name,
                local_addr=self.local_addr.get(),
                local_port=self.local_port.get(),
                remote_addr=self.remote_addr.get(),
                remote_port=self.remote_port.get(),
                protocol=self.protocol.get()
            ):
                self.console.log(f"Port forward '{name}' added", "success")
                self.refresh_forwards()
                
                # Clear fields
                self.forward_name.set("")
                self.remote_addr.set("")
            else:
                messagebox.showerror("Error", "Failed to add port forward")
                
        except Exception as e:
            logger.error(f"Failed to add forward: {e}")
            messagebox.showerror("Error", f"Failed to add forward: {e}")
    
    def remove_forward(self):
        """Remove selected forward"""
        selection = self.forwards_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a forward to remove")
            return
        
        item = self.forwards_tree.item(selection[0])
        name = item['values'][0]
        
        if messagebox.askyesno("Confirm", f"Remove forward '{name}'?"):
            if self.forward_manager.remove_forward(name):
                self.console.log(f"Forward '{name}' removed", "warning")
                self.refresh_forwards()
            else:
                messagebox.showerror("Error", "Failed to remove forward")
    
    def refresh_forwards(self):
        """Refresh forwards list"""
        # Clear current items
        for item in self.forwards_tree.get_children():
            self.forwards_tree.delete(item)
        
        # Get forwards
        forwards = self.forward_manager.list_forwards()
        
        for forward in forwards:
            status = "Active" if forward['active'] else "Inactive"
            self.forwards_tree.insert("", "end",
                values=(forward['name'], forward['local'], forward['remote'], 
                       forward['protocol'], status))
    
    def refresh(self):
        """Refresh tab"""
        self.refresh_forwards()

# ============================================
# gui/tabs/monitor_tab.py
"""System monitoring tab"""

import tkinter as tk
from tkinter import ttk
import logging
import threading
import time

logger = logging.getLogger(__name__)

class MonitorTab:
    """System monitoring tab"""
    
    def __init__(self, parent, proxy, tunnel_manager, forward_manager, network_utils, console):
        self.proxy = proxy
        self.tunnel_manager = tunnel_manager
        self.forward_manager = forward_manager
        self.network_utils = network_utils
        self.console = console
        self.frame = ttk.Frame(parent)
        
        self.monitoring = False
        self.monitor_thread = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup tab UI"""
        # Main container
        main_frame = ttk.Frame(self.frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Control frame
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.monitor_btn = ttk.Button(control_frame, text="Start Monitoring",
                                     command=self.toggle_monitoring)
        self.monitor_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="Refresh Now",
                  command=self.refresh_all).pack(side=tk.LEFT, padx=5)
        
        # Create notebook for different monitors
        monitor_notebook = ttk.Notebook(main_frame)
        monitor_notebook.pack(fill=tk.BOTH, expand=True)
        
        # System status tab
        system_frame = ttk.Frame(monitor_notebook)
        monitor_notebook.add(system_frame, text="System Status")
        
        self.system_text = tk.Text(system_frame, height=15, width=80)
        self.system_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Network interfaces tab
        interfaces_frame = ttk.Frame(monitor_notebook)
        monitor_notebook.add(interfaces_frame, text="Network Interfaces")
        
        self.interfaces_tree = ttk.Treeview(interfaces_frame,
                                           columns=("Interface", "IP", "Status"),
                                           show="tree headings", height=10)
        
        self.interfaces_tree.heading("#0", text="")
        self.interfaces_tree.heading("Interface", text="Interface")
        self.interfaces_tree.heading("IP", text="IP Address")
        self.interfaces_tree.heading("Status", text="Status")
        
        self.interfaces_tree.column("#0", width=0, stretch=tk.NO)
        self.interfaces_tree.column("Interface", width=150)
        self.interfaces_tree.column("IP", width=200)
        self.interfaces_tree.column("Status", width=100)
        
        self.interfaces_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Routes tab
        routes_frame = ttk.Frame(monitor_notebook)
        monitor_notebook.add(routes_frame, text="Routing Table")
        
        self.routes_tree = ttk.Treeview(routes_frame,
                                       columns=("Destination", "Gateway", "Interface", "Metric"),
                                       show="tree headings", height=10)
        
        self.routes_tree.heading("#0", text="")
        self.routes_tree.heading("Destination", text="Destination")
        self.routes_tree.heading("Gateway", text="Gateway")
        self.routes_tree.heading("Interface", text="Interface")
        self.routes_tree.heading("Metric", text="Metric")
        
        self.routes_tree.column("#0", width=0, stretch=tk.NO)
        self.routes_tree.column("Destination", width=150)
        self.routes_tree.column("Gateway", width=150)
        self.routes_tree.column("Interface", width=100)
        self.routes_tree.column("Metric", width=80)
        
        self.routes_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Initial refresh
        self.refresh_all()
    
    def toggle_monitoring(self):
        """Toggle monitoring on/off"""
        if self.monitoring:
            self.monitoring = False
            self.monitor_btn.config(text="Start Monitoring")
            self.console.log("Monitoring stopped", "warning")
        else:
            self.monitoring = True
            self.monitor_btn.config(text="Stop Monitoring")
            self.console.log("Monitoring started", "info")
            
            # Start monitoring thread
            self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
    
    def _monitor_loop(self):
        """Monitoring loop"""
        while self.monitoring:
            try:
                self.refresh_all()
                time.sleep(5)  # Update every 5 seconds
            except Exception as e:
                logger.error(f"Monitor error: {e}")
    
    def refresh_all(self):
        """Refresh all monitors"""
        self.refresh_system_status()
        self.refresh_interfaces()
        self.refresh_routes()
    
    def refresh_system_status(self):
        """Refresh system status"""
        try:
            status = []
            
            # Proxy status
            if self.proxy.is_running:
                status.append(f"Proxy: Running (Port {self.proxy.listening_port})")
                status.append(f"  TLS: {'Enabled' if self.proxy.tls_enabled else 'Disabled'}")
                status.append(f"  Connected Agents: {len(self.proxy.agents)}")
            else:
                status.append("Proxy: Not Running")
            
            status.append("")
            
            # Tunnels
            tunnels = self.tunnel_manager.list_tunnels()
            status.append(f"Active Tunnels: {len(tunnels)}")
            for tunnel in tunnels:
                status.append(f"  - {tunnel['name']}: {tunnel['network']} -> {tunnel['interface']}")
            
            status.append("")
            
            # Port forwards
            forwards = self.forward_manager.list_forwards()
            status.append(f"Active Port Forwards: {len(forwards)}")
            for forward in forwards:
                status.append(f"  - {forward['name']}: {forward['local']} -> {forward['remote']}")
            
            # Update display
            self.system_text.delete(1.0, tk.END)
            self.system_text.insert(tk.END, "\n".join(status))
            
        except Exception as e:
            logger.error(f"Failed to refresh system status: {e}")
    
    def refresh_interfaces(self):
        """Refresh network interfaces"""
        try:
            # Clear current items
            for item in self.interfaces_tree.get_children():
                self.interfaces_tree.delete(item)
            
            # Get interfaces
            interfaces = self.network_utils.get_interfaces()
            
            for iface in interfaces:
                ip = "N/A"
                for addr in iface['addresses']:
                    if addr['type'] == 'ipv4':
                        ip = addr['address']
                        break
                
                self.interfaces_tree.insert("", "end",
                    values=(iface['name'], ip, iface['status']))
            
        except Exception as e:
            logger.error(f"Failed to refresh interfaces: {e}")
    
    def refresh_routes(self):
        """Refresh routing table"""
        try:
            # Clear current items
            for item in self.routes_tree.get_children():
                self.routes_tree.delete(item)
            
            # Get routes
            routes = self.network_utils.get_routes()
            
            for route in routes:
                self.routes_tree.insert("", "end",
                    values=(route['destination'], 
                           route['gateway'] or "N/A",
                           route['interface'] or "N/A",
                           route['metric'] or "N/A"))
            
        except Exception as e:
            logger.error(f"Failed to refresh routes: {e}")
    
    def refresh(self):
        """Refresh tab"""
        self.refresh_all()