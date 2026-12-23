"""The wire-free link between the two CyberBrick boards: four-byte messages over their own Wi-Fi. No hardware imports."""
import socket

FRONT = "192.168.4.1"


def _sock(port, host="0.0.0.0"):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(socket.getaddrinfo(host, port)[0][-1])
    s.setblocking(False)
    return s


def pack(l, r, n):
    """Two speeds (-1 to 1) and a running number."""
    b = bytes([0xB0, int(round(l * 100)) + 100, int(round(r * 100)) + 100, n & 255])
    return b


def unpack(b):
    if len(b) != 4 or b[0] != 0xB0 or b[1] > 200 or b[2] > 200:
        return None
    return (b[1] - 100) / 100, (b[2] - 100) / 100, b[3]


class Link:
    def __init__(self, port, front=None):
        """front = the other board's address (on the back board), None on the front board."""
        self.s = _sock(port if front is None else 0)
        self.to = socket.getaddrinfo(front, port)[0][-1] if front else None
        self.front = front
        self.heard = None
        self.n = 0
        self.last = (0.0, 0.0)

    def _read(self):
        got = None
        for _ in range(8):
            try:
                b, a = self.s.recvfrom(16)
            except OSError:
                break
            got = (b, a)
        return got

    def _send(self, b):
        if self.to:
            try:
                self.s.sendto(b, self.to)
            except OSError:                  # Wi-Fi not up yet, or its buffer is full
                pass

    def lead(self, l, r, t):
        """Front board, every 20 ms: sends the back wheels' speeds, listens for the back board's hello."""
        g = self._read()
        if g and g[0] == b"back":
            self.to, self.heard = g[1], t
        self.n += 1
        self._send(pack(l, r, self.n))

    def follow(self, t):
        """Back board, every 20 ms: says hello, returns the two speeds, or zeros when the front board has gone quiet."""
        self.n += 1
        if self.n % 5 == 0:
            self._send(b"back")
        g = self._read()
        v = unpack(g[0]) if g else None
        if v:
            self.last, self.heard = v[:2], t
        return self.last

    def alive(self, t, ms):
        return self.heard is not None and t - self.heard <= ms / 1000
