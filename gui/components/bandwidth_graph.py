"""Bandwidth graph component"""

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
from collections import deque
from datetime import datetime
import numpy as np

class BandwidthGraph:
    """Real-time bandwidth visualization"""
    
    def __init__(self, parent, title="Bandwidth Usage"):
        self.parent = parent
        self.title = title
        
        # Data storage
        self.time_data = deque(maxlen=60)  # Last 60 samples
        self.upload_data = deque(maxlen=60)
        self.download_data = deque(maxlen=60)
        
        # Initialize with zeros
        for _ in range(60):
            self.time_data.append(0)
            self.upload_data.append(0)
            self.download_data.append(0)
        
        self._setup_ui()
        self.animation = None
    
    def _setup_ui(self):
        """Setup graph UI"""
        # Create frame
        self.frame = ttk.LabelFrame(self.parent, text=self.title, padding="5")
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(8, 4), dpi=80, facecolor='#f0f0f0')
        self.ax = self.figure.add_subplot(111)
        
        # Style the plot
        self.ax.set_xlabel('Time (seconds ago)')
        self.ax.set_ylabel('Speed (KB/s)')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_facecolor('#ffffff')
        
        # Create lines
        self.upload_line, = self.ax.plot([], [], 'r-', label='Upload', linewidth=2)
        self.download_line, = self.ax.plot([], [], 'b-', label='Download', linewidth=2)
        self.ax.legend(loc='upper right')
        
        # Set initial limits
        self.ax.set_xlim(60, 0)
        self.ax.set_ylim(0, 100)
        
        # Create canvas
        self.canvas = FigureCanvasTkAgg(self.figure, self.frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Stats frame
        stats_frame = ttk.Frame(self.frame)
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.upload_label = ttk.Label(stats_frame, text="Upload: 0 KB/s", foreground='red')
        self.upload_label.pack(side=tk.LEFT, padx=10)
        
        self.download_label = ttk.Label(stats_frame, text="Download: 0 KB/s", foreground='blue')
        self.download_label.pack(side=tk.LEFT, padx=10)
        
        self.total_label = ttk.Label(stats_frame, text="Total: 0 MB")
        self.total_label.pack(side=tk.LEFT, padx=10)
    
    def update_data(self, upload_speed: float, download_speed: float):
        """Update graph data"""
        # Convert to KB/s
        upload_kb = upload_speed / 1024
        download_kb = download_speed / 1024
        
        # Add new data
        self.upload_data.append(upload_kb)
        self.download_data.append(download_kb)
        
        # Update lines
        x_data = list(range(60, 0, -1))
        self.upload_line.set_data(x_data, list(self.upload_data))
        self.download_line.set_data(x_data, list(self.download_data))
        
        # Auto-scale Y axis
        max_val = max(max(self.upload_data), max(self.download_data))
        if max_val > 0:
            self.ax.set_ylim(0, max_val * 1.1)
        
        # Update labels
        self.upload_label.config(text=f"Upload: {upload_kb:.1f} KB/s")
        self.download_label.config(text=f"Download: {download_kb:.1f} KB/s")
        
        # Calculate total
        total_mb = (sum(self.upload_data) + sum(self.download_data)) / 1024
        self.total_label.config(text=f"Total: {total_mb:.2f} MB")
        
        # Redraw
        self.canvas.draw()
    
    def start_animation(self, update_func, interval=1000):
        """Start animated updates"""
        def animate(frame):
            data = update_func()
            if data:
                self.update_data(data.get('upload', 0), data.get('download', 0))
        
        self.animation = FuncAnimation(
            self.figure, animate, interval=interval, blit=False
        )
        self.canvas.draw()
    
    def stop_animation(self):
        """Stop animation"""
        if self.animation:
            self.animation.event_source.stop()
            self.animation = None
    
    def clear(self):
        """Clear graph data"""
        self.upload_data.clear()
        self.download_data.clear()
        for _ in range(60):
            self.upload_data.append(0)
            self.download_data.append(0)
        self.canvas.draw()
