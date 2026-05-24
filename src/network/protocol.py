import json

SEPARATOR   = b"\n"
BUFFER_SIZE = 4096


def encode(msg: dict) -> bytes:
    return (json.dumps(msg) + "\n").encode("utf-8")


def decode(data: bytes) -> list[dict]:
    messages = []
    for line in data.split(b"\n"):
        line = line.strip()
        if line:
            try:
                messages.append(json.loads(line.decode("utf-8")))
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass
    return messages


def msg_hello(your_color: str) -> dict:
    return {"type": "HELLO", "color": your_color}

def msg_move(from_pos: tuple, to_pos: tuple) -> dict:
    return {"type": "MOVE", "from": list(from_pos), "to": list(to_pos)}

def msg_promote(piece: str) -> dict:
    return {"type": "PROMOTE", "piece": piece}

def msg_resign() -> dict:
    return {"type": "RESIGN"}

def msg_ping() -> dict:
    return {"type": "PING"}

def msg_pong() -> dict:
    return {"type": "PONG"}
