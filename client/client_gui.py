import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import socket
import sys
import os
from datetime import datetime

# Add parent directory to path for imports (if needed)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

class ChatClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TCP Chat Client")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Client connection
        self.socket = None
        self.connected = False
        self.username = ""
        self.receive_thread = None
        
        # Color scheme
        self.bg_color = "#2C3E50"
        self.fg_color = "#ECF0F1"
        self.accent_color = "#3498DB"
        self.message_bg = "#34495E"
        self.button_color = "#27AE60"
        self.disconnect_color = "#E74C3C"
        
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
        style.map('TButton', background=[('active', self.accent_color)])
        
        # Connection Frame
        self.connection_frame = ttk.Frame(self.root)
        self.connection_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Server info
        ttk.Label(self.connection_frame, text="Server:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.host_entry = ttk.Entry(self.connection_frame, width=15)
        self.host_entry.insert(0, "127.0.0.1")
        self.host_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(self.connection_frame, text="Port:").grid(row=0, column=2, padx=5)
        self.port_entry = ttk.Entry(self.connection_frame, width=8)
        self.port_entry.insert(0, "5000")
        self.port_entry.grid(row=0, column=3, padx=5)
        
        ttk.Label(self.connection_frame, text="Username:").grid(row=0, column=4, padx=5)
        self.username_entry = ttk.Entry(self.connection_frame, width=15)
        self.username_entry.grid(row=0, column=5, padx=5)
        
        # Connect button
        self.connect_btn = tk.Button(
            self.connection_frame,
            text="Connect",
            bg=self.button_color,
            fg="white",
            font=('Arial', 10, 'bold'),
            command=self.connect,
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.connect_btn.grid(row=0, column=6, padx=5)
        
        # Status indicator
        self.status_label = ttk.Label(
            self.connection_frame,
            text="● Disconnected",
            foreground=self.disconnect_color,
            font=('Arial', 10, 'bold')
        )
        self.status_label.grid(row=0, column=7, padx=10)
        
        # Chat display area
        chat_frame = ttk.Frame(self.root)
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Chat text area with scrollbar
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg=self.message_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            state=tk.DISABLED,
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure text tags for different message types
        self.chat_display.tag_config('system', foreground='#F39C12', font=('Consolas', 10, 'italic'))
        self.chat_display.tag_config('self', foreground='#2ECC71', font=('Consolas', 10, 'bold'))
        self.chat_display.tag_config('other', foreground='#3498DB')
        self.chat_display.tag_config('timestamp', foreground='#95A5A6', font=('Consolas', 8))
        
        # Message input frame
        input_frame = ttk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Message entry
        self.message_entry = tk.Entry(
            input_frame,
            font=('Arial', 11),
            bg=self.message_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5), ipady=8)
        self.message_entry.bind('<Return>', lambda e: self.send_message())
        self.message_entry.config(state=tk.DISABLED)
        
        # Send button
        self.send_btn = tk.Button(
            input_frame,
            text="Send",
            bg=self.accent_color,
            fg="white",
            font=('Arial', 10, 'bold'),
            command=self.send_message,
            relief=tk.FLAT,
            cursor="hand2",
            width=10,
            state=tk.DISABLED
        )
        self.send_btn.pack(side=tk.RIGHT, ipady=5)
        
        # Commands info
        info_frame = ttk.Frame(self.root)
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 5))
        
        ttk.Label(
            info_frame,
            text="Commands: /list - Show users | /exit - Disconnect",
            font=('Arial', 8, 'italic'),
            foreground='#95A5A6'
        ).pack(side=tk.LEFT)
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def connect(self):
        """Connect to the server"""
        if self.connected:
            self.disconnect()
            return
            
        host = self.host_entry.get().strip()
        port = self.port_entry.get().strip()
        username = self.username_entry.get().strip()
        
        if not host or not port or not username:
            messagebox.showerror("Error", "Please fill in all fields")
            return
            
        try:
            port = int(port)
        except ValueError:
            messagebox.showerror("Error", "Port must be a number")
            return
            
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            
            # Wait for username prompt
            prompt = self.socket.recv(1024).decode()
            
            # Send username
            self.socket.sendall(username.encode())
            
            # Wait for response
            response = self.socket.recv(1024).decode()
            
            if "already taken" in response.lower():
                messagebox.showerror("Error", "Username already taken")
                self.socket.close()
                return
                
            self.connected = True
            self.username = username
            
            # Update UI
            self.update_connection_ui(True)
            self.display_message(response, 'system')
            
            # Start receiving thread
            self.receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            self.receive_thread.start()
            
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {e}")
            if self.socket:
                self.socket.close()
                
    def disconnect(self):
        """Disconnect from the server"""
        if self.connected:
            try:
                self.socket.sendall(b"/exit")
            except:
                pass
            self.connected = False
            
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
                
        self.update_connection_ui(False)
        self.display_message("Disconnected from server", 'system')
        
    def receive_messages(self):
        """Receive messages from server"""
        while self.connected:
            try:
                data = self.socket.recv(1024)
                if not data:
                    break
                    
                message = data.decode()
                self.display_message(message, 'other')
                
            except Exception as e:
                if self.connected:
                    self.display_message(f"Error receiving message: {e}", 'system')
                break
                
        self.connected = False
        self.root.after(0, lambda: self.update_connection_ui(False))
        
    def send_message(self):
        """Send a message to the server"""
        if not self.connected:
            return
            
        message = self.message_entry.get().strip()
        if not message:
            return
            
        try:
            self.socket.sendall(message.encode())
            
            # Display sent message (unless it's a command)
            if not message.startswith("/"):
                timestamp = datetime.now().strftime("%H:%M:%S")
                self.chat_display.config(state=tk.NORMAL)
                self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
                self.chat_display.insert(tk.END, f"You: {message}\n", 'self')
                self.chat_display.see(tk.END)
                self.chat_display.config(state=tk.DISABLED)
                
            self.message_entry.delete(0, tk.END)
            
        except Exception as e:
            self.display_message(f"Error sending message: {e}", 'system')
            
    def display_message(self, message, tag='other'):
        """Display a message in the chat window"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"[{timestamp}] ", 'timestamp')
        self.chat_display.insert(tk.END, f"{message}\n", tag)
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
        
    def update_connection_ui(self, connected):
        """Update UI based on connection status"""
        if connected:
            self.status_label.config(text="● Connected", foreground=self.button_color)
            self.connect_btn.config(text="Disconnect", bg=self.disconnect_color)
            self.host_entry.config(state=tk.DISABLED)
            self.port_entry.config(state=tk.DISABLED)
            self.username_entry.config(state=tk.DISABLED)
            self.message_entry.config(state=tk.NORMAL)
            self.send_btn.config(state=tk.NORMAL)
        else:
            self.status_label.config(text="● Disconnected", foreground=self.disconnect_color)
            self.connect_btn.config(text="Connect", bg=self.button_color)
            self.host_entry.config(state=tk.NORMAL)
            self.port_entry.config(state=tk.NORMAL)
            self.username_entry.config(state=tk.NORMAL)
            self.message_entry.config(state=tk.DISABLED)
            self.send_btn.config(state=tk.DISABLED)
            
    def on_closing(self):
        """Handle window closing"""
        if self.connected:
            self.disconnect()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatClientGUI(root)
    root.mainloop()
