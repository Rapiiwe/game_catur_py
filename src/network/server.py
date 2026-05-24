import socket
import threading
import queue
from src.network.protocol import encode, decode, msg_hello

DEFAULT_PORT = 55555


class GameServer:
    def __init__(self, port: int = DEFAULT_PORT):
        self.port       = port
        self.host_ip    = self._get_local_ip()
        self._sock      = None
        self._conn      = None
        self._thread    = None
        self._send_lock = threading.Lock()
        self.inbox: queue.Queue = queue.Queue()
        self.connected  = False
        self.error: str = ""

    @staticmethod
    def _get_local_ip() -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def start(self):
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._sock.bind(("", self.port))
            self._sock.listen(1)
            self._sock.settimeout(1.0)
        except OSError as e:
            self.error = f"Tidak bisa membuka port {self.port}: {e}"
            return
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()

    def _accept_loop(self):
        while not self.connected:
            try:
                conn, addr = self._sock.accept()
                self._conn = conn
                self._conn.settimeout(None)
                self.connected = True
                self.send(msg_hello("black"))
                recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
                recv_thread.start()
            except socket.timeout:
                continue
            except OSError:
                break

    def _recv_loop(self):
        buf = b""
        while True:
            try:
                data = self._conn.recv(4096)
                if not data:
                    self.inbox.put({"type": "DISCONNECT"})
                    break
                buf += data
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    for msg in decode(line + b"\n"):
                        self.inbox.put(msg)
            except OSError:
                self.inbox.put({"type": "DISCONNECT"})
                break

    def send(self, msg: dict):
        if self._conn is None:
            return
        try:
            with self._send_lock:
                self._conn.sendall(encode(msg))
        except OSError:
            pass

    def stop(self):
        try:
            if self._conn:
                self._conn.close()
            if self._sock:
                self._sock.close()
        except OSError:
            pass
