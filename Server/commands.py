
from Server.message import Message

def parse_command(raw_text: str) -> Message:
    if not raw_text.startswith("/"):
        return Message(sender="", content=raw_text)

    parts = raw_text.split(" ", 2)
    command = parts[0][1:]  # remove "/"
    content = parts[1] if len(parts) > 1 else ""

    return Message(
        sender="",
        content=content,
        command=command
    )
