import socket
import threading
import queue
from src.network.protocol import encode, decode

DEFAULT_PORT    = 55555
CONNECT_TIMEOUT = 10.0


class GameClient:
    def __init__(self, host_ip: str, port: int = DEFAULT_PORT):
        self.host_ip    = host_ip
        self.port       = port
        self._sock      = None
        self._thread    = None
        self._send_lock = threading.Lock()
        self.inbox: queue.Queue = queue.Queue()
        self.connected  = False
        self.error: str = ""

    def connect(self):
        self._thread = threading.Thread(target=self._connect_loop, daemon=True)
        self._thread.start()

    def _connect_loop(self):
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._sock.settimeout(CONNECT_TIMEOUT)
            self._sock.connect((self.host_ip, self.port))
            self._sock.settimeout(None)
            self.connected = True
            self._recv_loop()
        except socket.timeout:
            self.error = f"Timeout: tidak bisa konek ke {self.host_ip}:{self.port}"
        except ConnectionRefusedError:
            self.error = f"Koneksi ditolak oleh {self.host_ip}:{self.port}"
        except OSError as e:
            self.error = f"Error koneksi: {e}"

    def _recv_loop(self):
        buf = b""
        while True:
            try:
                data = self._sock.recv(4096)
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
        if self._sock is None or not self.connected:
            return
        try:
            with self._send_lock:
                self._sock.sendall(encode(msg))
        except OSError:
            pass

    def stop(self):
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass
