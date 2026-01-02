import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from Server.server import ChatServer

class ServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TCP Chat Server Manager")
        self.root.geometry("900x700")
        self.root.minsize(700, 500)
        
        # Server instance
        self.server = None
        self.server_thread = None
        self.running = False
        
        # Color scheme
        self.bg_color = "#1E272E"
        self.fg_color = "#ECF0F1"
        self.accent_color = "#00A8FF"
        self.log_bg = "#2C3A47"
        self.start_color = "#27AE60"
        self.stop_color = "#E74C3C"
        self.warning_color = "#F39C12"
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        self.root.configure(bg=self.bg_color)
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background=self.bg_color)
        style.configure('TLabel', background=self.bg_color, foreground=self.fg_color, font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10, 'bold'), padding=6)
        
        # Title
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill=tk.X, padx=20, pady=15)
        
        title_label = ttk.Label(
            title_frame,
            text="TCP Chat Server",
            font=('Arial', 18, 'bold'),
            foreground=self.accent_color
        )
        title_label.pack(side=tk.LEFT)
        
        # Server status indicator
        self.status_indicator = tk.Canvas(title_frame, width=20, height=20, bg=self.bg_color, highlightthickness=0)
        self.status_indicator.pack(side=tk.RIGHT, padx=10)
        self.status_circle = self.status_indicator.create_oval(2, 2, 18, 18, fill=self.stop_color, outline="")
        
        self.status_text = ttk.Label(
            title_frame,
            text="Offline",
            font=('Arial', 12, 'bold'),
            foreground=self.stop_color
        )
        self.status_text.pack(side=tk.RIGHT)
        
        # Configuration Frame
        config_frame = ttk.LabelFrame(self.root, text=" Server Configuration ", padding=15)
        config_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Host configuration
        host_frame = ttk.Frame(config_frame)
        host_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(host_frame, text="Host Address:", width=15).pack(side=tk.LEFT, padx=5)
        self.host_entry = ttk.Entry(host_frame, width=20, font=('Arial', 10))
        self.host_entry.insert(0, "127.0.0.1")
        self.host_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(host_frame, text="Port:", width=8).pack(side=tk.LEFT, padx=5)
        self.port_entry = ttk.Entry(host_frame, width=10, font=('Arial', 10))
        self.port_entry.insert(0, "5000")
        self.port_entry.pack(side=tk.LEFT, padx=5)
        
        # Control buttons
        btn_frame = ttk.Frame(config_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.start_btn = tk.Button(
            btn_frame,
            text="▶ Start Server",
            bg=self.start_color,
            fg="white",
            font=('Arial', 11, 'bold'),
            command=self.start_server,
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2
        )
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(
            btn_frame,
            text="■ Stop Server",
            bg=self.stop_color,
            fg="white",
            font=('Arial', 11, 'bold'),
            command=self.stop_server,
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        self.clear_btn = tk.Button(
            btn_frame,
            text="Clear Logs",
            bg=self.warning_color,
            fg="white",
            font=('Arial', 11, 'bold'),
            command=self.clear_logs,
            relief=tk.FLAT,
            cursor="hand2",
            width=15,
            height=2
        )
        self.clear_btn.pack(side=tk.LEFT, padx=10)
        
        # Statistics Frame
        stats_frame = ttk.LabelFrame(self.root, text=" Server Statistics ", padding=10)
        stats_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        stats_grid = ttk.Frame(stats_frame)
        stats_grid.pack(fill=tk.X)
        
        # Connected clients
        ttk.Label(stats_grid, text="Connected Clients:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=10)
        self.clients_label = ttk.Label(stats_grid, text="0", font=('Arial', 10), foreground=self.accent_color)
        self.clients_label.grid(row=0, column=1, sticky=tk.W)
        
        # Total connections
        ttk.Label(stats_grid, text="Total Connections:", font=('Arial', 10, 'bold')).grid(row=0, column=2, sticky=tk.W, padx=30)
        self.total_connections_label = ttk.Label(stats_grid, text="0", font=('Arial', 10), foreground=self.accent_color)
        self.total_connections_label.grid(row=0, column=3, sticky=tk.W)
        
        # Messages sent
        ttk.Label(stats_grid, text="Messages Relayed:", font=('Arial', 10, 'bold')).grid(row=0, column=4, sticky=tk.W, padx=30)
        self.messages_label = ttk.Label(stats_grid, text="0", font=('Arial', 10), foreground=self.accent_color)
        self.messages_label.grid(row=0, column=5, sticky=tk.W)
        
        # Log display area
        log_frame = ttk.LabelFrame(self.root, text=" Server Logs ", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # Log text area with scrollbar
        self.log_display = scrolledtext.ScrolledText(
            log_frame,
            wrap=tk.WORD,
            font=('Consolas', 9),
            bg=self.log_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            state=tk.DISABLED,
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.log_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for different log types
        self.log_display.tag_config('info', foreground='#3498DB')
        self.log_display.tag_config('success', foreground='#2ECC71')
        self.log_display.tag_config('warning', foreground='#F39C12')
        self.log_display.tag_config('error', foreground='#E74C3C')
        self.log_display.tag_config('timestamp', foreground='#95A5A6', font=('Consolas', 8))
        
        # Footer
        footer_frame = ttk.Frame(self.root)
        footer_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        ttk.Label(
            footer_frame,
            text="TCP Chat Server v1.0 | Ready to accept connections",
            font=('Arial', 8, 'italic'),
            foreground='#95A5A6'
        ).pack(side=tk.LEFT)
        
        # Statistics
        self.total_connections = 0
        self.messages_relayed = 0
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Initial log
        self.log_message("Server application started", "info")
        
    def start_server(self):
        """Start the server"""
        if self.running:
            return
            
        host = self.host_entry.get().strip()
        port = self.port_entry.get().strip()
        
        if not host or not port:
            messagebox.showerror("Error", "Please enter host and port")
            return
            
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror("Error", "Port must be a number")
            return
            
        try:
            self.server = ChatServer(host, port)
            self.running = True
            
            # Start server in separate thread
            self.server_thread = threading.Thread(target=self.run_server, daemon=True)
            self.server_thread.start()
            
            # Update UI
            self.update_server_ui(True)
            self.log_message(f"Server starting on {host}:{port}", "success")
            
            # Start statistics updater
            self.update_statistics()
            
        except Exception as e:
            self.log_message(f"Failed to start server: {e}", "error")
            messagebox.showerror("Server Error", f"Failed to start server: {e}")
            self.running = False
            
    def run_server(self):
        """Run the server (in separate thread)"""
        try:
            self.server.start()
        except Exception as e:
            self.log_message(f"Server error: {e}", "error")
            self.running = False
            self.root.after(0, lambda: self.update_server_ui(False))
            
    def stop_server(self):
        """Stop the server"""
        if not self.running:
            return
            
        self.running = False
        
        if self.server:
            self.server.stop()
            
        self.update_server_ui(False)
        self.log_message("Server stopped", "warning")
        
    def update_statistics(self):
        """Update server statistics"""
        if self.running and self.server:
            # Get current connected clients
            connected = len(self.server.users.get_usernames())
            self.clients_label.config(text=str(connected))
            
            # Schedule next update
            self.root.after(1000, self.update_statistics)
            
    def clear_logs(self):
        """Clear the log display"""
        self.log_display.config(state=tk.NORMAL)
        self.log_display.delete(1.0, tk.END)
        self.log_display.config(state=tk.DISABLED)
        self.log_message("Logs cleared", "info")
        
    def log_message(self, message, level='info'):
        """Add a message to the log display"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log_display.config(state=tk.NORMAL)
        self.log_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        self.log_display.insert(tk.END, f"{message}\n", level)
        self.log_display.see(tk.END)
        self.log_display.config(state=tk.DISABLED)
        
    def update_server_ui(self, running):
        """Update UI based on server status"""
        if running:
            self.status_indicator.itemconfig(self.status_circle, fill=self.start_color)
            self.status_text.config(text="Online", foreground=self.start_color)
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.host_entry.config(state=tk.DISABLED)
            self.port_entry.config(state=tk.DISABLED)
        else:
            self.status_indicator.itemconfig(self.status_circle, fill=self.stop_color)
            self.status_text.config(text="Offline", foreground=self.stop_color)
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.host_entry.config(state=tk.NORMAL)
            self.port_entry.config(state=tk.NORMAL)
            
    def on_closing(self):
        """Handle window closing"""
        if self.running:
            if messagebox.askokcancel("Quit", "Server is running. Do you want to stop it and quit?"):
                self.stop_server()
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ServerGUI(root)
    root.mainloop()
