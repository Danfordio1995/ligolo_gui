"""SOCKS proxy management"""

import subprocess
import threading
import socket
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class SocksProxy:
    """Individual SOCKS proxy instance"""
    
    def __init__(self, port: int, agent_id: str):
        self.port = port
        self.agent_id = agent_id
        self.active = False
        self.connections = 0
        self.bytes_transferred = 0
        self.process = None

class SocksManager:
    """Manage SOCKS proxy functionality"""
    
    def __init__(self, ligolo_proxy):
        self.proxy = ligolo_proxy
        self.socks_proxies: Dict[int, SocksProxy] = {}
        self.monitor_thread = None
        self.monitoring = False
    
    def create_socks_listener(self, port: int, agent_id: str) -> bool:
        """Create SOCKS5 proxy through agent"""
        try:
            # Check if port is available
            if not self._is_port_available(port):
                logger.error(f"Port {port} is already in use")
                return False
            
            # Check if agent exists
            if agent_id not in self.proxy.agents:
                logger.error(f"Agent {agent_id} not found")
                return False
            
            # Create SOCKS proxy
            socks = SocksProxy(port, agent_id)
            
            # Send command to ligolo proxy to start SOCKS
            cmd = f"listener_add --addr 0.0.0.0:{port} --to {agent_id} --socks5\n"
            if self.proxy.send_command(cmd):
                socks.active = True
                self.socks_proxies[port] = socks
                logger.info(f"SOCKS5 proxy created on port {port} for agent {agent_id}")
                
                # Start monitoring
                if not self.monitoring:
                    self._start_monitoring()
                
                return True
            else:
                logger.error("Failed to create SOCKS proxy")
                return False
                
        except Exception as e:
            logger.error(f"Failed to create SOCKS proxy: {e}")
            return False
    
    def remove_socks_listener(self, port: int) -> bool:
        """Remove SOCKS proxy"""
        try:
            if port not in self.socks_proxies:
                logger.warning(f"No SOCKS proxy on port {port}")
                return False
            
            # Send command to remove listener
            cmd = f"listener_del --port {port}\n"
            if self.proxy.send_command(cmd):
                del self.socks_proxies[port]
                logger.info(f"SOCKS proxy on port {port} removed")
                return True
            else:
                logger.error("Failed to remove SOCKS proxy")
                return False
                
        except Exception as e:
            logger.error(f"Failed to remove SOCKS proxy: {e}")
            return False
    
    def list_socks_proxies(self) -> List[Dict]:
        """List active SOCKS proxies"""
        return [
            {
                'port': port,
                'agent_id': socks.agent_id,
                'active': socks.active,
                'connections': socks.connections,
                'bytes_transferred': socks.bytes_transferred
            }
            for port, socks in self.socks_proxies.items()
        ]
    
    def _is_port_available(self, port: int) -> bool:
        """Check if port is available"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(('0.0.0.0', port))
            sock.close()
            return True
        except:
            return False
    
    def _start_monitoring(self):
        """Start monitoring SOCKS proxies"""
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def _monitor_loop(self):
        """Monitor SOCKS proxy connections"""
        import time
        
        while self.monitoring:
            try:
                for port, socks in self.socks_proxies.items():
                    # Get connection count
                    connections = self._count_connections(port)
                    socks.connections = connections
                    
                    # Check if still active
                    if not self._is_port_listening(port):
                        socks.active = False
                
                time.sleep(5)  # Update every 5 seconds
                
            except Exception as e:
                logger.error(f"Monitor error: {e}")
    
    def _count_connections(self, port: int) -> int:
        """Count active connections to port"""
        try:
            result = subprocess.run(
                ['ss', '-tn', f'sport = :{port}'],
                capture_output=True,
                text=True
            )
            
            # Count established connections
            lines = result.stdout.strip().split('\n')
            return len([l for l in lines if 'ESTAB' in l])
            
        except:
            return 0
    
    def _is_port_listening(self, port: int) -> bool:
        """Check if port is listening"""
        try:
            result = subprocess.run(
                ['ss', '-ln', f'sport = :{port}'],
                capture_output=True,
                text=True
            )
            
            return f':{port}' in result.stdout
            
        except:
            return False
    
    def stop_all(self):
        """Stop all SOCKS proxies"""
        self.monitoring = False
        
        for port in list(self.socks_proxies.keys()):
            self.remove_socks_listener(port)
