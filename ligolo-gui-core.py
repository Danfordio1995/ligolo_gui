# core/__init__.py
"""Core functionality for Ligolo-NG GUI"""

from .ligolo_wrapper import LigoloProxy, LigoloAgent
from .tunnel_manager import TunnelManager
from .port_forward import PortForwardManager
from .network_utils import NetworkUtils

__all__ = ['LigoloProxy', 'LigoloAgent', 'TunnelManager', 'PortForwardManager', 'NetworkUtils']

# ============================================
# core/ligolo_wrapper.py
"""Wrapper for Ligolo-ng processes"""

import subprocess
import threading
import queue
import logging
import os
import signal
from typing import Optional, List, Callable
from pathlib import Path

logger = logging.getLogger(__name__)

class LigoloProcess:
    """Base class for Ligolo processes"""
    
    def __init__(self, binary_path: str):
        self.binary_path = binary_path
        self.process: Optional[subprocess.Popen] = None
        self.output_queue = queue.Queue()
        self.error_queue = queue.Queue()
        self.is_running = False
        self.output_thread: Optional[threading.Thread] = None
        self.error_thread: Optional[threading.Thread] = None
        self.callbacks = {
            'output': [],
            'error': [],
            'state_change': []
        }
    
    def _check_binary(self) -> bool:
        """Check if binary exists and is executable"""
        if not os.path.exists(self.binary_path):
            # Try to find in PATH
            from shutil import which
            found = which(self.binary_path)
            if found:
                self.binary_path = found
                return True
            logger.error(f"Binary not found: {self.binary_path}")
            return False
        
        if not os.access(self.binary_path, os.X_OK):
            logger.error(f"Binary not executable: {self.binary_path}")
            return False
        
        return True
    
    def _read_output(self, pipe, queue):
        """Read output from process pipe"""
        try:
            for line in iter(pipe.readline, b''):
                if not self.is_running:
                    break
                queue.put(line.decode('utf-8', errors='replace').strip())
        except Exception as e:
            logger.error(f"Error reading output: {e}")
    
    def _notify_callbacks(self, event_type: str, data: any):
        """Notify registered callbacks"""
        for callback in self.callbacks.get(event_type, []):
            try:
                callback(data)
            except Exception as e:
                logger.error(f"Callback error: {e}")
    
    def register_callback(self, event_type: str, callback: Callable):
        """Register a callback for events"""
        if event_type in self.callbacks:
            self.callbacks[event_type].append(callback)
    
    def start(self, args: List[str]) -> bool:
        """Start the process with given arguments"""
        if not self._check_binary():
            return False
        
        if self.is_running:
            logger.warning("Process already running")
            return False
        
        try:
            cmd = [self.binary_path] + args
            logger.info(f"Starting process: {' '.join(cmd)}")
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                bufsize=1,
                universal_newlines=False
            )
            
            self.is_running = True
            
            # Start output reading threads
            self.output_thread = threading.Thread(
                target=self._read_output,
                args=(self.process.stdout, self.output_queue)
            )
            self.error_thread = threading.Thread(
                target=self._read_output,
                args=(self.process.stderr, self.error_queue)
            )
            
            self.output_thread.daemon = True
            self.error_thread.daemon = True
            self.output_thread.start()
            self.error_thread.start()
            
            # Start monitoring thread
            monitor_thread = threading.Thread(target=self._monitor_process)
            monitor_thread.daemon = True
            monitor_thread.start()
            
            self._notify_callbacks('state_change', 'started')
            return True
            
        except Exception as e:
            logger.error(f"Failed to start process: {e}")
            self.is_running = False
            return False
    
    def _monitor_process(self):
        """Monitor process status"""
        while self.is_running:
            # Check output queue
            try:
                while not self.output_queue.empty():
                    line = self.output_queue.get_nowait()
                    self._notify_callbacks('output', line)
            except queue.Empty:
                pass
            
            # Check error queue
            try:
                while not self.error_queue.empty():
                    line = self.error_queue.get_nowait()
                    self._notify_callbacks('error', line)
            except queue.Empty:
                pass
            
            # Check if process is still running
            if self.process and self.process.poll() is not None:
                self.is_running = False
                self._notify_callbacks('state_change', 'stopped')
                break
            
            threading.Event().wait(0.1)
    
    def stop(self) -> bool:
        """Stop the process"""
        if not self.is_running or not self.process:
            return False
        
        try:
            logger.info("Stopping process...")
            self.is_running = False
            
            # Try graceful shutdown first
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                # Force kill if not responding
                logger.warning("Process not responding, forcing kill")
                self.process.kill()
                self.process.wait()
            
            self._notify_callbacks('state_change', 'stopped')
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop process: {e}")
            return False
    
    def send_command(self, command: str) -> bool:
        """Send command to process stdin"""
        if not self.is_running or not self.process:
            return False
        
        try:
            self.process.stdin.write(f"{command}\n".encode())
            self.process.stdin.flush()
            return True
        except Exception as e:
            logger.error(f"Failed to send command: {e}")
            return False
    
    def get_pid(self) -> Optional[int]:
        """Get process PID"""
        if self.process:
            return self.process.pid
        return None

class LigoloProxy(LigoloProcess):
    """Ligolo-ng proxy wrapper"""
    
    def __init__(self, binary_path: str = "ligolo-proxy"):
        super().__init__(binary_path)
        self.listening_port = None
        self.tls_enabled = False
        self.agents = []
    
    def start_proxy(self, port: int = 11601, bind_addr: str = "0.0.0.0",
                   cert_path: str = "", key_path: str = "",
                   verbosity: str = "info") -> bool:
        """Start the proxy server"""
        args = [
            "-bind", f"{bind_addr}:{port}",
            "-v", verbosity
        ]
        
        if cert_path and key_path:
            args.extend(["-certfile", cert_path, "-keyfile", key_path])
            self.tls_enabled = True
        
        self.listening_port = port
        return self.start(args)
    
    def list_agents(self) -> List[str]:
        """Get list of connected agents"""
        # This would parse output to get agent list
        # For now, return stored list
        return self.agents

class LigoloAgent(LigoloProcess):
    """Ligolo-ng agent wrapper"""
    
    def __init__(self, binary_path: str = "ligolo-agent"):
        super().__init__(binary_path)
        self.proxy_addr = None
        self.connected = False
    
    def connect_to_proxy(self, proxy_addr: str, proxy_port: int = 11601,
                         ignore_cert: bool = False, verbosity: str = "info") -> bool:
        """Connect agent to proxy"""
        args = [
            "-connect", f"{proxy_addr}:{proxy_port}",
            "-v", verbosity
        ]
        
        if ignore_cert:
            args.append("-ignore-cert")
        
        self.proxy_addr = f"{proxy_addr}:{proxy_port}"
        return self.start(args)

# ============================================
# core/tunnel_manager.py
"""Tunnel management functionality"""

import subprocess
import ipaddress
import logging
from typing import List, Dict, Optional, Tuple
import netifaces
import os

logger = logging.getLogger(__name__)

class Tunnel:
    """Represents a network tunnel"""
    
    def __init__(self, name: str, network: str, interface: str):
        self.name = name
        self.network = network
        self.interface = interface
        self.active = False
        self.routes = []
        self.stats = {
            'bytes_sent': 0,
            'bytes_received': 0,
            'packets_sent': 0,
            'packets_received': 0
        }

class TunnelManager:
    """Manage network tunnels"""
    
    def __init__(self):
        self.tunnels: Dict[str, Tunnel] = {}
        self.interfaces = []
        self._refresh_interfaces()
    
    def _refresh_interfaces(self):
        """Refresh list of network interfaces"""
        try:
            self.interfaces = netifaces.interfaces()
        except Exception as e:
            logger.error(f"Failed to get interfaces: {e}")
            self.interfaces = []
    
    def create_tunnel(self, name: str, network: str, interface: str = "ligolo0") -> bool:
        """Create a new tunnel"""
        try:
            # Validate network
            net = ipaddress.ip_network(network)
            
            # Check if interface exists, create if not
            if interface not in self.interfaces:
                if not self._create_tun_interface(interface):
                    return False
            
            # Create tunnel object
            tunnel = Tunnel(name, network, interface)
            
            # Add route
            if self._add_route(network, interface):
                tunnel.active = True
                tunnel.routes.append(network)
                self.tunnels[name] = tunnel
                logger.info(f"Tunnel '{name}' created: {network} -> {interface}")
                return True
            
        except Exception as e:
            logger.error(f"Failed to create tunnel: {e}")
        
        return False
    
    def _create_tun_interface(self, interface: str) -> bool:
        """Create TUN interface"""
        try:
            # Create TUN interface
            cmd = ["ip", "tuntap", "add", "dev", interface, "mode", "tun"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Failed to create interface: {result.stderr}")
                return False
            
            # Bring interface up
            cmd = ["ip", "link", "set", interface, "up"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self._refresh_interfaces()
                logger.info(f"Interface '{interface}' created and brought up")
                return True
            
        except Exception as e:
            logger.error(f"Failed to create TUN interface: {e}")
        
        return False
    
    def _add_route(self, network: str, interface: str) -> bool:
        """Add route for network through interface"""
        try:
            cmd = ["ip", "route", "add", network, "dev", interface]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Route added: {network} -> {interface}")
                return True
            else:
                logger.error(f"Failed to add route: {result.stderr}")
                
        except Exception as e:
            logger.error(f"Failed to add route: {e}")
        
        return False
    
    def remove_tunnel(self, name: str) -> bool:
        """Remove a tunnel"""
        if name not in self.tunnels:
            return False
        
        tunnel = self.tunnels[name]
        
        # Remove routes
        for route in tunnel.routes:
            self._remove_route(route, tunnel.interface)
        
        # Remove from dict
        del self.tunnels[name]
        logger.info(f"Tunnel '{name}' removed")
        return True
    
    def _remove_route(self, network: str, interface: str) -> bool:
        """Remove route"""
        try:
            cmd = ["ip", "route", "del", network, "dev", interface]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Route removed: {network} -> {interface}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to remove route: {e}")
        
        return False
    
    def list_tunnels(self) -> List[Dict]:
        """List all tunnels"""
        return [
            {
                'name': name,
                'network': tunnel.network,
                'interface': tunnel.interface,
                'active': tunnel.active,
                'routes': tunnel.routes
            }
            for name, tunnel in self.tunnels.items()
        ]
    
    def get_tunnel_stats(self, name: str) -> Optional[Dict]:
        """Get tunnel statistics"""
        if name not in self.tunnels:
            return None
        
        tunnel = self.tunnels[name]
        
        # Update stats from interface
        try:
            stats = self._get_interface_stats(tunnel.interface)
            if stats:
                tunnel.stats.update(stats)
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
        
        return tunnel.stats
    
    def _get_interface_stats(self, interface: str) -> Optional[Dict]:
        """Get interface statistics"""
        try:
            stats_path = f"/sys/class/net/{interface}/statistics"
            
            if not os.path.exists(stats_path):
                return None
            
            stats = {}
            
            # Read stats files
            for stat, file in [
                ('bytes_sent', 'tx_bytes'),
                ('bytes_received', 'rx_bytes'),
                ('packets_sent', 'tx_packets'),
                ('packets_received', 'rx_packets')
            ]:
                file_path = os.path.join(stats_path, file)
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        stats[stat] = int(f.read().strip())
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to read interface stats: {e}")
            return None

# ============================================
# core/port_forward.py
"""Port forwarding management"""

import subprocess
import logging
from typing import List, Dict, Optional, Tuple
import socket

logger = logging.getLogger(__name__)

class PortForward:
    """Represents a port forward rule"""
    
    def __init__(self, name: str, local_addr: str, local_port: int,
                 remote_addr: str, remote_port: int, protocol: str = "tcp"):
        self.name = name
        self.local_addr = local_addr
        self.local_port = local_port
        self.remote_addr = remote_addr
        self.remote_port = remote_port
        self.protocol = protocol
        self.active = False
        self.pid = None

class PortForwardManager:
    """Manage port forwarding"""
    
    def __init__(self):
        self.forwards: Dict[str, PortForward] = {}
    
    def add_forward(self, name: str, local_addr: str, local_port: int,
                   remote_addr: str, remote_port: int, protocol: str = "tcp") -> bool:
        """Add a port forward rule"""
        try:
            # Check if port is available
            if not self._is_port_available(local_addr, local_port):
                logger.error(f"Port {local_port} is already in use")
                return False
            
            # Create forward object
            forward = PortForward(name, local_addr, local_port,
                                 remote_addr, remote_port, protocol)
            
            # Add iptables rule for forwarding
            if self._add_iptables_rule(forward):
                forward.active = True
                self.forwards[name] = forward
                logger.info(f"Port forward '{name}' added: {local_addr}:{local_port} -> {remote_addr}:{remote_port}")
                return True
            
        except Exception as e:
            logger.error(f"Failed to add port forward: {e}")
        
        return False
    
    def _is_port_available(self, addr: str, port: int) -> bool:
        """Check if port is available"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((addr, port))
            sock.close()
            return True
        except:
            return False
    
    def _add_iptables_rule(self, forward: PortForward) -> bool:
        """Add iptables rule for port forwarding"""
        try:
            # Enable forwarding
            with open('/proc/sys/net/ipv4/ip_forward', 'w') as f:
                f.write('1')
            
            # Add PREROUTING rule
            cmd = [
                "iptables", "-t", "nat", "-A", "PREROUTING",
                "-p", forward.protocol,
                "-d", forward.local_addr,
                "--dport", str(forward.local_port),
                "-j", "DNAT",
                "--to-destination", f"{forward.remote_addr}:{forward.remote_port}"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                logger.error(f"Failed to add iptables rule: {result.stderr}")
                return False
            
            # Add POSTROUTING rule for masquerading
            cmd = [
                "iptables", "-t", "nat", "-A", "POSTROUTING",
                "-p", forward.protocol,
                "-d", forward.remote_addr,
                "--dport", str(forward.remote_port),
                "-j", "MASQUERADE"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            return result.returncode == 0
            
        except Exception as e:
            logger.error(f"Failed to add iptables rule: {e}")
            return False
    
    def remove_forward(self, name: str) -> bool:
        """Remove a port forward rule"""
        if name not in self.forwards:
            return False
        
        forward = self.forwards[name]
        
        # Remove iptables rules
        self._remove_iptables_rule(forward)
        
        # Remove from dict
        del self.forwards[name]
        logger.info(f"Port forward '{name}' removed")
        return True
    
    def _remove_iptables_rule(self, forward: PortForward) -> bool:
        """Remove iptables rule"""
        try:
            # Remove PREROUTING rule
            cmd = [
                "iptables", "-t", "nat", "-D", "PREROUTING",
                "-p", forward.protocol,
                "-d", forward.local_addr,
                "--dport", str(forward.local_port),
                "-j", "DNAT",
                "--to-destination", f"{forward.remote_addr}:{forward.remote_port}"
            ]
            
            subprocess.run(cmd, capture_output=True, text=True)
            
            # Remove POSTROUTING rule
            cmd = [
                "iptables", "-t", "nat", "-D", "POSTROUTING",
                "-p", forward.protocol,
                "-d", forward.remote_addr,
                "--dport", str(forward.remote_port),
                "-j", "MASQUERADE"
            ]
            
            subprocess.run(cmd, capture_output=True, text=True)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to remove iptables rule: {e}")
            return False
    
    def list_forwards(self) -> List[Dict]:
        """List all port forwards"""
        return [
            {
                'name': name,
                'local': f"{fwd.local_addr}:{fwd.local_port}",
                'remote': f"{fwd.remote_addr}:{fwd.remote_port}",
                'protocol': fwd.protocol,
                'active': fwd.active
            }
            for name, fwd in self.forwards.items()
        ]

# ============================================
# core/network_utils.py
"""Network utility functions"""

import subprocess
import socket
import struct
import logging
from typing import List, Dict, Optional, Tuple
import netifaces
import ipaddress

logger = logging.getLogger(__name__)

class NetworkUtils:
    """Network utility functions"""
    
    @staticmethod
    def get_interfaces() -> List[Dict]:
        """Get list of network interfaces with details"""
        interfaces = []
        
        try:
            for iface in netifaces.interfaces():
                info = {
                    'name': iface,
                    'addresses': [],
                    'status': 'unknown'
                }
                
                # Get addresses
                addrs = netifaces.ifaddresses(iface)
                
                # IPv4 addresses
                if netifaces.AF_INET in addrs:
                    for addr in addrs[netifaces.AF_INET]:
                        info['addresses'].append({
                            'type': 'ipv4',
                            'address': addr.get('addr'),
                            'netmask': addr.get('netmask'),
                            'broadcast': addr.get('broadcast')
                        })
                
                # IPv6 addresses
                if netifaces.AF_INET6 in addrs:
                    for addr in addrs[netifaces.AF_INET6]:
                        info['addresses'].append({
                            'type': 'ipv6',
                            'address': addr.get('addr')
                        })
                
                # Get status
                try:
                    with open(f"/sys/class/net/{iface}/operstate", 'r') as f:
                        info['status'] = f.read().strip()
                except:
                    pass
                
                interfaces.append(info)
                
        except Exception as e:
            logger.error(f"Failed to get interfaces: {e}")
        
        return interfaces
    
    @staticmethod
    def get_routes() -> List[Dict]:
        """Get routing table"""
        routes = []
        
        try:
            result = subprocess.run(
                ["ip", "route", "show"],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    if line:
                        parts = line.split()
                        route = {
                            'destination': parts[0] if parts else 'default',
                            'gateway': None,
                            'interface': None,
                            'metric': None
                        }
                        
                        for i, part in enumerate(parts):
                            if part == 'via' and i + 1 < len(parts):
                                route['gateway'] = parts[i + 1]
                            elif part == 'dev' and i + 1 < len(parts):
                                route['interface'] = parts[i + 1]
                            elif part == 'metric' and i + 1 < len(parts):
                                route['metric'] = parts[i + 1]
                        
                        routes.append(route)
            
        except Exception as e:
            logger.error(f"Failed to get routes: {e}")
        
        return routes
    
    @staticmethod
    def ping(host: str, count: int = 4) -> Optional[Dict]:
        """Ping a host"""
        try:
            cmd = ["ping", "-c", str(count), "-W", "1", host]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Parse output
                lines = result.stdout.strip().split('\n')
                stats_line = lines[-1]
                
                # Extract statistics
                if 'min/avg/max' in stats_line:
                    parts = stats_line.split('=')[-1].strip().split('/')
                    return {
                        'host': host,
                        'success': True,
                        'min': float(parts[0]),
                        'avg': float(parts[1]),
                        'max': float(parts[2])
                    }
            
            return {
                'host': host,
                'success': False,
                'error': 'Host unreachable'
            }
            
        except Exception as e:
            logger.error(f"Ping failed: {e}")
            return None
    
    @staticmethod
    def port_scan(host: str, ports: List[int], timeout: float = 1.0) -> Dict[int, bool]:
        """Scan ports on a host"""
        results = {}
        
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(timeout)
                result = sock.connect_ex((host, port))
                sock.close()
                
                results[port] = (result == 0)
                
            except Exception as e:
                logger.error(f"Port scan error for {host}:{port}: {e}")
                results[port] = False
        
        return results
    
    @staticmethod
    def resolve_hostname(hostname: str) -> Optional[str]:
        """Resolve hostname to IP address"""
        try:
            return socket.gethostbyname(hostname)
        except Exception as e:
            logger.error(f"Failed to resolve {hostname}: {e}")
            return None
    
    @staticmethod
    def get_network_info(network: str) -> Optional[Dict]:
        """Get information about a network"""
        try:
            net = ipaddress.ip_network(network)
            
            return {
                'network': str(net.network_address),
                'broadcast': str(net.broadcast_address),
                'netmask': str(net.netmask),
                'hostmask': str(net.hostmask),
                'num_addresses': net.num_addresses,
                'hosts': [str(ip) for ip in net.hosts()][:10],  # First 10 hosts
                'version': net.version
            }
            
        except Exception as e:
            logger.error(f"Failed to get network info: {e}")
            return None