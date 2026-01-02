# server/users.py

import threading

class UserManager:
    def __init__(self):
        self._users = {}  # username -> socket
        self._lock = threading.Lock()

    def add_user(self, username: str, conn):
        with self._lock:
            if username in self._users:
                return False
            self._users[username] = conn
            return True

    def remove_user(self, username: str):
        with self._lock:
            self._users.pop(username, None)

    def get_usernames(self):
        with self._lock:
            return list(self._users.keys())

    def get_connection(self, username: str):
        with self._lock:
            return self._users.get(username)

    def broadcast(self, message: bytes, exclude: str | None = None):
        with self._lock:
            for user, conn in self._users.items():
                if user != exclude:
                    try:
                        conn.sendall(message)
                    except Exception:
                        pass
