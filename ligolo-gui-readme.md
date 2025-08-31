# Ligolo-NG GUI

A comprehensive graphical user interface for managing Ligolo-NG tunnels, pivoting, and port forwarding operations.

## Features

- 🚀 Easy tunnel creation and management
- 🔄 Pivoting configuration
- 🔌 Port forwarding management
- 📊 Real-time interface monitoring
- 📝 Session management and logging
- 🎯 Agent and proxy management
- 💾 Configuration save/load functionality
- 🔍 Network discovery tools integration

## Prerequisites

### System Requirements
- Linux distribution (tested on Kali Linux, Ubuntu, Debian, Parrot OS)
- Python 3.8 or higher
- ligolo-ng installed and in PATH
- Root/sudo privileges for network operations

### Installing Ligolo-NG

```bash
# Download latest release
wget https://github.com/nicocha30/ligolo-ng/releases/download/v0.6.2/ligolo-ng_agent_Linux_64bit.tar.gz
wget https://github.com/nicocha30/ligolo-ng/releases/download/v0.6.2/ligolo-ng_proxy_Linux_64bit.tar.gz

# Extract
tar -xzf ligolo-ng_agent_Linux_64bit.tar.gz
tar -xzf ligolo-ng_proxy_Linux_64bit.tar.gz

# Move to /usr/local/bin
sudo mv agent /usr/local/bin/ligolo-agent
sudo mv proxy /usr/local/bin/ligolo-proxy
sudo chmod +x /usr/local/bin/ligolo-*
```

## Installation

### Method 1: Clone from GitHub

```bash
# Clone the repository
git clone https://github.com/yourusername/ligolo-ng-gui.git
cd ligolo-ng-gui

# Install dependencies
pip3 install -r requirements.txt

# Make executable
chmod +x ligolo_gui.py

# Run the application
sudo python3 ligolo_gui.py
```

### Method 2: System-wide Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ligolo-ng-gui.git
cd ligolo-ng-gui

# Install dependencies system-wide
sudo pip3 install -r requirements.txt

# Copy to /opt
sudo cp -r . /opt/ligolo-ng-gui/

# Create symbolic link
sudo ln -s /opt/ligolo-ng-gui/ligolo_gui.py /usr/local/bin/ligolo-gui

# Run from anywhere
sudo ligolo-gui
```

## Project Structure

```
ligolo-ng-gui/
├── ligolo_gui.py           # Main application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── config/
│   ├── __init__.py
│   ├── settings.py        # Application settings
│   └── constants.py       # Constants and defaults
├── core/
│   ├── __init__.py
│   ├── ligolo_wrapper.py  # Ligolo-ng process wrapper
│   ├── tunnel_manager.py  # Tunnel management logic
│   ├── port_forward.py    # Port forwarding handler
│   └── network_utils.py   # Network utilities
├── gui/
│   ├── __init__.py
│   ├── main_window.py     # Main application window
│   ├── tabs/
│   │   ├── __init__.py
│   │   ├── proxy_tab.py   # Proxy management tab
│   │   ├── agent_tab.py   # Agent management tab
│   │   ├── tunnel_tab.py  # Tunnel configuration tab
│   │   ├── forward_tab.py # Port forwarding tab
│   │   └── monitor_tab.py # Monitoring tab
│   └── widgets/
│       ├── __init__.py
│       ├── console.py     # Console output widget
│       └── status_bar.py  # Status bar widget
├── utils/
│   ├── __init__.py
│   ├── logger.py          # Logging utilities
│   ├── validators.py      # Input validators
│   └── helpers.py         # Helper functions
└── data/
    ├── sessions/          # Saved sessions
    └── logs/              # Application logs
```

## Usage

### Starting the GUI

```bash
# Run with sudo (required for network operations)
sudo python3 ligolo_gui.py

# Or if installed system-wide
sudo ligolo-gui
```

### Basic Workflow

1. **Start Proxy**
   - Navigate to "Proxy" tab
   - Set listening address and port
   - Configure certificate if needed
   - Click "Start Proxy"

2. **Connect Agent**
   - Navigate to "Agent" tab
   - Enter proxy address
   - Configure connection settings
   - Click "Connect"

3. **Create Tunnel**
   - Navigate to "Tunnels" tab
   - Select connected agent
   - Configure tunnel interface
   - Click "Create Tunnel"

4. **Port Forwarding**
   - Navigate to "Port Forward" tab
   - Add forwarding rules
   - Apply configuration

5. **Monitor**
   - Use "Monitor" tab to view active connections
   - Check logs for debugging

## Configuration Files

### Session Configuration
Sessions are saved in JSON format in `data/sessions/`

### Application Settings
Edit `config/settings.py` to customize:
- Default ports
- Timeout values
- UI preferences
- Log levels

## Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   # Always run with sudo
   sudo python3 ligolo_gui.py
   ```

2. **Ligolo-ng Not Found**
   ```bash
   # Check if ligolo is in PATH
   which ligolo-proxy
   which ligolo-agent
   
   # If not, add to PATH or update config/settings.py
   ```

3. **Module Import Errors**
   ```bash
   # Reinstall dependencies
   pip3 install --upgrade -r requirements.txt
   ```

4. **Interface Creation Failed**
   ```bash
   # Check if running as root
   # Verify tun module is loaded
   sudo modprobe tun
   ```

## Security Considerations

- Always use TLS certificates in production
- Restrict proxy binding to specific interfaces
- Use strong authentication when exposed to network
- Regularly update ligolo-ng binaries
- Monitor logs for suspicious activity

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Acknowledgments

- [Ligolo-ng](https://github.com/nicocha30/ligolo-ng) by nicocha30
- Built for the pentesting community
- Special thanks to Kali Linux team

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues before creating new ones
- Provide detailed information about your environment

## Roadmap

- [ ] Add Metasploit integration
- [ ] Implement session persistence
- [ ] Add network diagram visualization
- [ ] Create Docker container
- [ ] Add automated exploitation chains
- [ ] Implement multi-proxy support
- [ ] Add VPN integration options