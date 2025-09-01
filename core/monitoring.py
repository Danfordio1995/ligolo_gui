"""Enhanced monitoring and statistics"""

import psutil
import threading
import time
import logging
from collections import deque
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SystemMonitor:
    """System resource monitoring"""
    
    def __init__(self, update_interval: int = 5):
        self.update_interval = update_interval
        self.monitoring = False
        self.monitor_thread = None
        
        # Data storage (keep last 100 samples)
        self.cpu_history = deque(maxlen=100)
        self.memory_history = deque(maxlen=100)
        self.network_history = deque(maxlen=100)
        self.disk_history = deque(maxlen=100)
        
        self.last_network_io = None
        self.last_disk_io = None
        
    def start_monitoring(self):
        """Start monitoring system resources"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("System monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("System monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                timestamp = datetime.now()
                
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                self.cpu_history.append({
                    'timestamp': timestamp,
                    'value': cpu_percent
                })
                
                # Memory usage
                memory = psutil.virtual_memory()
                self.memory_history.append({
                    'timestamp': timestamp,
                    'percent': memory.percent,
                    'used': memory.used,
                    'available': memory.available
                })
                
                # Network I/O
                net_io = psutil.net_io_counters()
                if self.last_network_io:
                    bytes_sent = net_io.bytes_sent - self.last_network_io.bytes_sent
                    bytes_recv = net_io.bytes_recv - self.last_network_io.bytes_recv
                    
                    self.network_history.append({
                        'timestamp': timestamp,
                        'bytes_sent': bytes_sent,
                        'bytes_recv': bytes_recv,
                        'packets_sent': net_io.packets_sent - self.last_network_io.packets_sent,
                        'packets_recv': net_io.packets_recv - self.last_network_io.packets_recv
                    })
                self.last_network_io = net_io
                
                # Disk I/O
                disk_io = psutil.disk_io_counters()
                if self.last_disk_io:
                    self.disk_history.append({
                        'timestamp': timestamp,
                        'read_bytes': disk_io.read_bytes - self.last_disk_io.read_bytes,
                        'write_bytes': disk_io.write_bytes - self.last_disk_io.write_bytes
                    })
                self.last_disk_io = disk_io
                
                time.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(self.update_interval)
    
    def get_current_stats(self) -> Dict:
        """Get current system statistics"""
        try:
            cpu_info = {
                'percent': psutil.cpu_percent(interval=0.1),
                'count': psutil.cpu_count(),
                'freq': psutil.cpu_freq().current if psutil.cpu_freq() else 0
            }
            
            memory = psutil.virtual_memory()
            memory_info = {
                'total': memory.total,
                'available': memory.available,
                'percent': memory.percent,
                'used': memory.used
            }
            
            disk = psutil.disk_usage('/')
            disk_info = {
                'total': disk.total,
                'used': disk.used,
                'free': disk.free,
                'percent': disk.percent
            }
            
            # Network interfaces
            interfaces = []
            for iface, addrs in psutil.net_if_addrs().items():
                for addr in addrs:
                    if addr.family == 2:  # AF_INET
                        interfaces.append({
                            'name': iface,
                            'ip': addr.address,
                            'netmask': addr.netmask
                        })
            
            return {
                'cpu': cpu_info,
                'memory': memory_info,
                'disk': disk_info,
                'interfaces': interfaces,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get system stats: {e}")
            return {}
    
    def get_process_info(self, pid: int) -> Optional[Dict]:
        """Get information about specific process"""
        try:
            process = psutil.Process(pid)
            
            return {
                'pid': pid,
                'name': process.name(),
                'status': process.status(),
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'memory_info': process.memory_info()._asdict(),
                'connections': len(process.connections()),
                'threads': process.num_threads(),
                'create_time': datetime.fromtimestamp(process.create_time()).isoformat()
            }
            
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None
        except Exception as e:
            logger.error(f"Failed to get process info: {e}")
            return None

class TunnelMonitor:
    """Monitor tunnel performance and statistics"""
    
    def __init__(self, tunnel_manager):
        self.tunnel_manager = tunnel_manager
        self.tunnel_stats = {}
        self.monitoring = False
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start monitoring tunnels"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_tunnels, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
    
    def _monitor_tunnels(self):
        """Monitor tunnel statistics"""
        while self.monitoring:
            try:
                for tunnel in self.tunnel_manager.list_tunnels():
                    name = tunnel['name']
                    stats = self.tunnel_manager.get_tunnel_stats(name)
                    
                    if stats:
                        if name not in self.tunnel_stats:
                            self.tunnel_stats[name] = {
                                'history': deque(maxlen=100),
                                'total_sent': 0,
                                'total_received': 0
                            }
                        
                        # Calculate rates
                        prev = self.tunnel_stats[name].get('last_stats', stats)
                        sent_rate = (stats['bytes_sent'] - prev['bytes_sent']) / 5  # per second
                        recv_rate = (stats['bytes_received'] - prev['bytes_received']) / 5
                        
                        self.tunnel_stats[name]['history'].append({
                            'timestamp': datetime.now(),
                            'sent_rate': sent_rate,
                            'recv_rate': recv_rate,
                            'packets_sent': stats['packets_sent'],
                            'packets_received': stats['packets_received']
                        })
                        
                        self.tunnel_stats[name]['last_stats'] = stats
                        self.tunnel_stats[name]['total_sent'] = stats['bytes_sent']
                        self.tunnel_stats[name]['total_received'] = stats['bytes_received']
                
                time.sleep(5)
                
            except Exception as e:
                logger.error(f"Tunnel monitoring error: {e}")
                time.sleep(5)
    
    def get_tunnel_stats(self, tunnel_name: str) -> Optional[Dict]:
        """Get statistics for specific tunnel"""
        return self.tunnel_stats.get(tunnel_name)
    
    def get_all_stats(self) -> Dict:
        """Get all tunnel statistics"""
        return self.tunnel_stats
