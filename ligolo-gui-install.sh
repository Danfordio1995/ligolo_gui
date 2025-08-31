#!/bin/bash

# Ligolo-NG GUI Installation Script
# Supports: Kali Linux, Ubuntu, Debian, Parrot OS

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
LIGOLO_VERSION="v0.6.2"
INSTALL_DIR="/opt/ligolo-ng-gui"
BIN_DIR="/usr/local/bin"

# Functions
print_banner() {
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════╗"
    echo "║        Ligolo-NG GUI Installer          ║"
    echo "║     Network Pivoting Tool Interface     ║"
    echo "╚══════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_status() {
    echo -e "${GREEN}[+]${NC} $1"
}

print_error() {
    echo -e "${RED}[!]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[*]${NC} $1"
}

check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root"
        exit 1
    fi
}

detect_os() {
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        OS=$ID
        VER=$VERSION_ID
    else
        print_error "Cannot detect OS"
        exit 1
    fi
    
    print_status "Detected OS: $OS $VER"
}

install_dependencies() {
    print_status "Installing system dependencies..."
    
    case $OS in
        kali|debian|ubuntu|parrot)
            apt-get update
            apt-get install -y \
                python3 \
                python3-pip \
                python3-tk \
                git \
                wget \
                openssl \
                iproute2 \
                iptables \
                net-tools
            ;;
        fedora|centos|rhel)
            dnf install -y \
                python3 \
                python3-pip \
                python3-tkinter \
                git \
                wget \
                openssl \
                iproute \
                iptables \
                net-tools
            ;;
        arch|manjaro)
            pacman -Sy --noconfirm \
                python \
                python-pip \
                tk \
                git \
                wget \
                openssl \
                iproute2 \
                iptables \
                net-tools
            ;;
        *)
            print_error "Unsupported OS: $OS"
            exit 1
            ;;
    esac
    
    print_status "System dependencies installed"
}

install_python_deps() {
    print_status "Installing Python dependencies..."
    
    pip3 install --upgrade pip
    pip3 install -r requirements.txt
    
    print_status "Python dependencies installed"
}

download_ligolo() {
    print_status "Downloading Ligolo-NG binaries..."
    
    # Detect architecture
    ARCH=$(uname -m)
    case $ARCH in
        x86_64)
            ARCH_SUFFIX="64bit"
            ;;
        i386|i686)
            ARCH_SUFFIX="32bit"
            ;;
        aarch64)
            ARCH_SUFFIX="arm64"
            ;;
        armv7l)
            ARCH_SUFFIX="armv7"
            ;;
        *)
            print_error "Unsupported architecture: $ARCH"
            exit 1
            ;;
    esac
    
    # Download proxy
    PROXY_URL="https://github.com/nicocha30/ligolo-ng/releases/download/${LIGOLO_VERSION}/ligolo-ng_proxy_Linux_${ARCH_SUFFIX}.tar.gz"
    wget -q --show-progress -O /tmp/ligolo-proxy.tar.gz "$PROXY_URL"
    tar -xzf /tmp/ligolo-proxy.tar.gz -C /tmp
    mv /tmp/proxy "$BIN_DIR/ligolo-proxy"
    chmod +x "$BIN_DIR/ligolo-proxy"
    
    # Download agent
    AGENT_URL="https://github.com/nicocha30/ligolo-ng/releases/download/${LIGOLO_VERSION}/ligolo-ng_agent_Linux_${ARCH_SUFFIX}.tar.gz"
    wget -q --show-progress -O /tmp/ligolo-agent.tar.gz "$AGENT_URL"
    tar -xzf /tmp/ligolo-agent.tar.gz -C /tmp
    mv /tmp/agent "$BIN_DIR/ligolo-agent"
    chmod +x "$BIN_DIR/ligolo-agent"
    
    # Cleanup
    rm -f /tmp/ligolo-*.tar.gz
    
    print_status "Ligolo-NG binaries installed"
}

install_gui() {
    print_status "Installing Ligolo-NG GUI..."
    
    # Create installation directory
    mkdir -p "$INSTALL_DIR"
    
    # Copy files
    cp -r ./* "$INSTALL_DIR/"
    
    # Make main script executable
    chmod +x "$INSTALL_DIR/ligolo_gui.py"
    
    # Create symbolic link
    ln -sf "$INSTALL_DIR/ligolo_gui.py" "$BIN_DIR/ligolo-gui"
    
    print_status "Ligolo-NG GUI installed to $INSTALL_DIR"
}

create_desktop_entry() {
    print_status "Creating desktop entry..."
    
    cat > /usr/share/applications/ligolo-gui.desktop <<EOF
[Desktop Entry]
Name=Ligolo-NG GUI
Comment=Network Pivoting Tool Interface
Exec=pkexec /usr/local/bin/ligolo-gui
Icon=network-workgroup
Terminal=false
Type=Application
Categories=Network;Security;System;
Keywords=tunnel;pivot;network;proxy;
EOF
    
    print_status "Desktop entry created"
}

setup_permissions() {
    print_status "Setting up permissions..."
    
    # Create ligolo group
    groupadd -f ligolo
    
    # Set capabilities for network operations
    setcap cap_net_admin,cap_net_raw+eip "$BIN_DIR/ligolo-proxy" 2>/dev/null || true
    setcap cap_net_admin,cap_net_raw+eip "$BIN_DIR/ligolo-agent" 2>/dev/null || true
    
    print_status "Permissions configured"
}

enable_ip_forward() {
    print_status "Enabling IP forwarding..."
    
    # Enable IP forwarding
    echo 1 > /proc/sys/net/ipv4/ip_forward
    
    # Make it permanent
    if ! grep -q "net.ipv4.ip_forward=1" /etc/sysctl.conf; then
        echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
    fi
    
    sysctl -p > /dev/null 2>&1
    
    print_status "IP forwarding enabled"
}

create_systemd_service() {
    print_status "Creating systemd service (optional)..."
    
    cat > /etc/systemd/system/ligolo-proxy.service <<EOF
[Unit]
Description=Ligolo-NG Proxy Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=$BIN_DIR/ligolo-proxy -bind 0.0.0.0:11601
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    
    print_status "Systemd service created (ligolo-proxy.service)"
    print_warning "To enable auto-start: systemctl enable ligolo-proxy"
}

verify_installation() {
    print_status "Verifying installation..."
    
    # Check binaries
    if [[ ! -x "$BIN_DIR/ligolo-proxy" ]]; then
        print_error "ligolo-proxy not found or not executable"
        return 1
    fi
    
    if [[ ! -x "$BIN_DIR/ligolo-agent" ]]; then
        print_error "ligolo-agent not found or not executable"
        return 1
    fi
    
    if [[ ! -x "$BIN_DIR/ligolo-gui" ]]; then
        print_error "ligolo-gui not found or not executable"
        return 1
    fi
    
    # Check Python modules
    python3 -c "import tkinter" 2>/dev/null || {
        print_error "Python tkinter module not available"
        return 1
    }
    
    # Check TUN device
    if [[ ! -c /dev/net/tun ]]; then
        print_warning "TUN device not available. Loading module..."
        modprobe tun
    fi
    
    print_status "Installation verified successfully"
    return 0
}

cleanup() {
    print_status "Cleaning up temporary files..."
    rm -f /tmp/ligolo-*.tar.gz
    rm -f /tmp/agent /tmp/proxy
}

print_success() {
    echo -e "${GREEN}"
    echo "╔══════════════════════════════════════════╗"
    echo "║     Installation Completed Successfully!  ║"
    echo "╚══════════════════════════════════════════╝"
    echo -e "${NC}"
    echo
    echo "Usage:"
    echo "  GUI Interface:  sudo ligolo-gui"
    echo "  Proxy:         ligolo-proxy -h"
    echo "  Agent:         ligolo-agent -h"
    echo
    echo "Desktop Entry: Available in application menu"
    echo "Documentation: $INSTALL_DIR/README.md"
    echo
    print_warning "Remember to run the GUI with sudo for network operations"
}

uninstall() {
    print_warning "Uninstalling Ligolo-NG GUI..."
    
    # Stop service if running
    systemctl stop ligolo-proxy 2>/dev/null || true
    systemctl disable ligolo-proxy 2>/dev/null || true
    
    # Remove files
    rm -rf "$INSTALL_DIR"
    rm -f "$BIN_DIR/ligolo-gui"
    rm -f "$BIN_DIR/ligolo-proxy"
    rm -f "$BIN_DIR/ligolo-agent"
    rm -f /usr/share/applications/ligolo-gui.desktop
    rm -f /etc/systemd/system/ligolo-proxy.service
    
    # Remove group
    groupdel ligolo 2>/dev/null || true
    
    systemctl daemon-reload
    
    print_status "Ligolo-NG GUI uninstalled"
}

# Main installation flow
main() {
    print_banner
    check_root
    
    # Check for uninstall flag
    if [[ "$1" == "--uninstall" ]]; then
        uninstall
        exit 0
    fi
    
    # Installation
    detect_os
    install_dependencies
    
    # Check if we're in the git repo
    if [[ -f "requirements.txt" && -f "ligolo_gui.py" ]]; then
        install_python_deps
        download_ligolo
        install_gui
        create_desktop_entry
        setup_permissions
        enable_ip_forward
        create_systemd_service
        
        if verify_installation; then
            cleanup
            print_success
        else
            print_error "Installation verification failed"
            exit 1
        fi
    else
        print_error "Please run this script from the ligolo-ng-gui directory"
        exit 1
    fi
}

# Trap errors
trap 'print_error "Installation failed on line $LINENO"' ERR

# Run main function
main "$@"