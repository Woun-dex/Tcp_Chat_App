import socket
import threading
from Server.users import UserManager
from Server.config import DEFAULT_HOST, DEFAULT_PORT, MAX_CONNECTIONS
from Server.logger import setup_logger

logger = setup_logger()

class ChatServer:
    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(
            socket.AF_INET, socket.SOCK_STREAM
        )
        self.server_socket.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
        )
        self.users = UserManager()
        self.running = False

    def start(self):
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(MAX_CONNECTIONS)
            self.running = True
            logger.info(f"Server listening on {self.host}:{self.port}")

            while self.running:
                try:
                    conn, addr = self.server_socket.accept()
                    logger.info(f"Connection from {addr}")
                    
                    # Handle each client in a separate thread
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(conn, addr),
                        daemon=True
                    )
                    client_thread.start()
                except Exception as e:
                    if self.running:
                        logger.error(f"Accept error: {e}")
        except Exception as e:
            logger.error(f"Server error: {e}")
        finally:
            self.stop()

    def _handle_client(self, conn, addr):
        username = None
        try:
            # Request username
            conn.sendall(b"Enter username: ")
            username_data = conn.recv(1024).decode().strip()
            
            if not username_data:
                conn.close()
                return
            
            if not self.users.add_user(username_data, conn):
                conn.sendall(b"Username already taken\n")
                conn.close()
                return
            
            username = username_data
            welcome_msg = f"Welcome {username}! Type /list to see users, /exit to quit\n"
            conn.sendall(welcome_msg.encode())
            
            # Notify others
            join_msg = f"{username} has joined the chat\n"
            self.users.broadcast(join_msg.encode(), exclude=username)
            
            # Message loop
            while self.running:
                data = conn.recv(1024)
                if not data:
                    break
                
                message = data.decode().strip()
                
                if message.startswith("/exit"):
                    break
                elif message.startswith("/list"):
                    users_list = ", ".join(self.users.get_usernames())
                    conn.sendall(f"Online users: {users_list}\n".encode())
                else:
                    # Broadcast message to all other users
                    broadcast_msg = f"{username}: {message}\n"
                    self.users.broadcast(broadcast_msg.encode(), exclude=username)
                    
        except Exception as e:
            logger.error(f"Client handler error {addr}: {e}")
        finally:
            if username:
                self.users.remove_user(username)
                leave_msg = f"{username} has left the chat\n"
                self.users.broadcast(leave_msg.encode())
                logger.info(f"{username} disconnected from {addr}")
            try:
                conn.close()
            except:
                pass

    def stop(self):
        """Stop the server"""
        self.running = False
        try:
            self.server_socket.close()
        except:
            pass
        logger.info("Server stopped")
