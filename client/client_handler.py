# Server/client_handler.py

from socket import socket
from Server.message import Message
from Server.commands import parse_command
from Server.users import UserManager
from Server.config import BUFFER_SIZE, ENCODING
from Server.logger import setup_logger

logger = setup_logger()

class ClientHandler:
    def __init__(self, conn: socket, address, users: UserManager):
        self.conn = conn
        self.address = address
        self.users = users
        self.username = None

    def handle(self):
        try:
            self._register_user()
            self._message_loop()
        except Exception as e:
            logger.error(f"Client error {self.address}: {e}")
        finally:
            self._cleanup()

    def _register_user(self):
        self.conn.sendall(b"Enter username: ")
        username = self.conn.recv(BUFFER_SIZE).decode(ENCODING).strip()

        if not self.users.add_user(username, self.conn):
            self.conn.sendall(b"Username already taken\n")
            raise Exception("Duplicate username")

        self.username = username
        logger.info(f"{username} connected from {self.address}")

    def _message_loop(self):
        while True:
            raw = self.conn.recv(BUFFER_SIZE)
            if not raw:
                break

            message = parse_command(raw.decode(ENCODING))
            message.sender = self.username

            if message.command == "exit":
                break

            elif message.command == "list":
                users = ", ".join(self.users.get_usernames())
                self.conn.sendall(users.encode(ENCODING))

            else:
                self.users.broadcast(
                    message.serialize(),
                    exclude=self.username
                )

    def _cleanup(self):
        if self.username:
            self.users.remove_user(self.username)
        self.conn.close()
        logger.info(f"{self.address} disconnected")
