from __future__ import annotations

import socket
import time

from .sysfs import read


def local_ip() -> str | None:
    """The machine's LAN IPv4 address, if any. A UDP "connect" selects the routing
    interface without sending any packets, so it works even without a network."""
    for host in ("1.1.1.1", "8.8.8.8"):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                s.connect((host, 80))
                ip = s.getsockname()[0]
                return ip if not ip.startswith("127.") else None
            finally:
                s.close()
        except OSError:
            pass
    return None


class Network:
    """Total download/upload rate over all interfaces except loopback, in bytes/s."""

    def __init__(self):
        self._prev = None

    def rates(self) -> tuple[float | None, float | None]:
        rx = tx = 0
        for line in (read("/proc/net/dev", "") or "").splitlines()[2:]:
            name, _, data = line.partition(":")
            if name.strip() == "lo" or not data:
                continue
            f = data.split()
            rx += int(f[0])
            tx += int(f[8])
        now, down, up = time.time(), None, None
        if self._prev:
            dt = now - self._prev[0]
            if dt > 0:
                down, up = (rx - self._prev[1]) / dt, (tx - self._prev[2]) / dt
        self._prev = (now, rx, tx)
        return down, up
