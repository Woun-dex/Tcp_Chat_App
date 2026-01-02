import socket
import logging

class ChatServer:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(
            socket.AF_INET, socket.SOCK_STREAM
        )
        self.server_socket.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
        )

    def start(self):
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen()
        logging.info(f"Server listening on {self.host}:{self.port}")

        conn, addr = self.server_socket.accept()
        logging.info(f"Connection from {addr}")

        with conn:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                conn.sendall(b"ACK: " + data)
