# server/message.py

from dataclasses import dataclass
import json
from typing import Dict

@dataclass
class Message:
    sender: str
    content: str
    command: str | None = None

    def serialize(self) -> bytes:
        payload = {
            "sender": self.sender,
            "content": self.content,
            "command": self.command
        }
        return json.dumps(payload).encode("utf-8")

    @staticmethod
    def deserialize(raw: bytes) -> "Message":
        data: Dict = json.loads(raw.decode("utf-8"))
        return Message(
            sender=data.get("sender", ""),
            content=data.get("content", ""),
            command=data.get("command")
        )
