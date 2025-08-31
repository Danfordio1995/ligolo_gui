#!/usr/bin/env python3
"""
Ligolo-NG GUI - Main Application Entry Point
A comprehensive GUI for managing Ligolo-NG tunnels and pivoting
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import LigoloGUI
from utils.logger import setup_logging
from config.settings import Settings
from utils.helpers import check_requirements, check_root

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Ligolo-NG GUI - Tunnel Management Interface',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    parser.add_argument(
        '-c', '--config',
        type=str,
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '-l', '--log-file',
        type=str,
        default='data/logs/ligolo_gui.log',
        help='Path to log file'
    )
    
    parser.add_argument(
        '--no-check',
        action='store_true',
        help='Skip requirement checks'
    )
    
    parser.add_argument(
        '--theme',
        choices=['light', 'dark'],
        default='dark',
        help='UI theme (default: dark)'
    )
    
    return parser.parse_args()

def create_directories():
    """Create necessary directories"""
    directories = [
        'data/logs',
        'data/sessions',
        'data/configs',
        'data/temp'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

def main():
    """Main application entry point"""
    # Parse arguments
    args = parse_arguments()
    
    # Create necessary directories
    create_directories()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(args.log_file, log_level)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 50)
    logger.info("Starting Ligolo-NG GUI")
    logger.info("=" * 50)
    
    # Check if running as root
    if not check_root():
        logger.warning("Not running as root. Some features may not work.")
        print("\n[!] Warning: Not running as root. Some features require root privileges.")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            logger.info("User chose to exit due to lack of root privileges")
            sys.exit(0)
    
    # Check requirements unless skipped
    if not args.no_check:
        logger.info("Checking system requirements...")
        missing = check_requirements()
        if missing:
            logger.error(f"Missing requirements: {', '.join(missing)}")
            print(f"\n[!] Missing requirements: {', '.join(missing)}")
            print("Please install missing components or use --no-check to skip")
            sys.exit(1)
    
    # Load settings
    settings = Settings()
    if args.config:
        settings.load_from_file(args.config)
    
    # Apply theme
    settings.theme = args.theme
    
    try:
        # Launch GUI
        logger.info("Launching GUI...")
        app = LigoloGUI(settings)
        app.run()
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        print("\n[*] Shutting down...")
        
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        print(f"\n[!] Fatal error: {e}")
        print("Check logs for details")
        sys.exit(1)
        
    finally:
        logger.info("Application shutdown complete")

if __name__ == "__main__":
    main()