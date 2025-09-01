"""Session management and persistence"""

import json
import os
from datetime import datetime
from pathlib import Path
import logging
from cryptography.fernet import Fernet
import base64
import hashlib

logger = logging.getLogger(__name__)

class SessionManager:
    """Manage and persist sessions with encryption"""
    
    def __init__(self, sessions_dir: str = "data/sessions"):
        self.sessions_dir = sessions_dir
        Path(sessions_dir).mkdir(parents=True, exist_ok=True)
        self.current_session = None
        self.encryption_key = None
    
    def initialize_encryption(self, password: str = None):
        """Initialize encryption with password"""
        if password:
            # Derive key from password
            key = hashlib.sha256(password.encode()).digest()
            self.encryption_key = base64.urlsafe_b64encode(key)
        else:
            # Generate random key
            self.encryption_key = Fernet.generate_key()
        
        self.cipher = Fernet(self.encryption_key)
    
    def save_session(self, filepath: str, proxy, agents, tunnel_manager, forward_manager):
        """Save complete session state"""
        try:
            session = {
                'version': '2.0',
                'timestamp': datetime.now().isoformat(),
                'name': os.path.basename(filepath).replace('.session', ''),
                
                'proxy': {
                    'running': proxy.is_running,
                    'port': proxy.listening_port,
                    'tls_enabled': proxy.tls_enabled,
                    'bind_addr': getattr(proxy, 'bind_addr', '0.0.0.0'),
                    'cert_path': getattr(proxy, 'cert_path', ''),
                    'key_path': getattr(proxy, 'key_path', '')
                },
                
                'agents': [
                    {
                        'id': agent,
                        'connected': True,
                        'proxy_addr': getattr(agents[agent], 'proxy_addr', ''),
                        'ignore_cert': getattr(agents[agent], 'ignore_cert', False)
                    }
                    for agent in agents
                ],
                
                'tunnels': tunnel_manager.list_tunnels(),
                'forwards': forward_manager.list_forwards(),
                
                'metadata': {
                    'created_by': os.getenv('USER', 'unknown'),
                    'hostname': os.uname().nodename,
                    'auto_restore': True
                }
            }
            
            # Serialize to JSON
            session_data = json.dumps(session, indent=2)
            
            # Encrypt if key is available
            if self.cipher:
                session_data = self.cipher.encrypt(session_data.encode()).decode()
                session['encrypted'] = True
            
            # Save to file
            with open(filepath, 'w') as f:
                f.write(session_data)
            
            self.current_session = filepath
            logger.info(f"Session saved to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            return False
    
    def load_session(self, filepath: str, password: str = None):
        """Load session from file"""
        try:
            with open(filepath, 'r') as f:
                session_data = f.read()
            
            # Check if encrypted
            try:
                # Try to parse as JSON first
                session = json.loads(session_data)
            except json.JSONDecodeError:
                # Might be encrypted
                if password:
                    self.initialize_encryption(password)
                
                if self.cipher:
                    session_data = self.cipher.decrypt(session_data.encode()).decode()
                    session = json.loads(session_data)
                else:
                    raise ValueError("Session is encrypted but no password provided")
            
            self.current_session = filepath
            logger.info(f"Session loaded from {filepath}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            return None
    
    def auto_save(self, *args, **kwargs):
        """Auto-save current session"""
        if self.current_session:
            return self.save_session(self.current_session, *args, **kwargs)
        else:
            # Create auto-save file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(self.sessions_dir, f"autosave_{timestamp}.session")
            return self.save_session(filepath, *args, **kwargs)
    
    def list_sessions(self):
        """List available sessions"""
        sessions = []
        
        for file in Path(self.sessions_dir).glob("*.session"):
            try:
                # Get file info
                stat = file.stat()
                sessions.append({
                    'name': file.stem,
                    'path': str(file),
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            except Exception as e:
                logger.error(f"Error reading session file {file}: {e}")
        
        return sorted(sessions, key=lambda x: x['modified'], reverse=True)
    
    def delete_session(self, filepath: str):
        """Delete a session file"""
        try:
            os.remove(filepath)
            logger.info(f"Session deleted: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete session: {e}")
            return False
