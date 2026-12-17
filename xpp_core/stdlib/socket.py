"""
socket - Low-level Networking Interface for X++
"""

import socket as _sock
from . import XModule

AF_INET = _sock.AF_INET
SOCK_STREAM = _sock.SOCK_STREAM
SOCK_DGRAM = _sock.SOCK_DGRAM

def gethostname(): return _sock.gethostname()
def gethostbyname(hostname): return _sock.gethostbyname(hostname)

def create_connection(address, timeout=10):
    return _sock.create_connection(address, timeout=timeout)

def send_message(host, port, message):
    with _sock.socket(_sock.AF_INET, _sock.SOCK_STREAM) as s:
        s.connect((host, port))
        s.sendall(message.encode("utf-8"))
        data = s.recv(4096)
        return data.decode("utf-8", errors="replace")

class XSocket:
    def __init__(self, family=AF_INET, sock_type=SOCK_STREAM, proto=0):
        fam = getattr(_sock, family, family) if isinstance(family, str) else family
        st = getattr(_sock, sock_type, sock_type) if isinstance(sock_type, str) else sock_type
        self._sock = _sock.socket(fam, st, proto)
        self._meta = {"family": str(family), "type": str(sock_type), "proto": proto}

    def __getitem__(self, k):
        return self._meta[k]

    def __getattr__(self, name):
        return getattr(self._sock, name)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def socket_fn(family=AF_INET, sock_type=SOCK_STREAM, proto=0):
    return XSocket(family, sock_type, proto)

# --- v0.5.0 Level-Up: Port Checker, Port Scanner, UDP, Free Port & Local IP ---
def is_port_open(host, port, timeout=1.0):
    try:
        with _sock.create_connection((host, int(port)), timeout=timeout):
            return True
    except OSError:
        return False

def scan_ports(host, ports, timeout=0.5):
    return [int(p) for p in ports if is_port_open(host, int(p), timeout=timeout)]

def get_free_port():
    with _sock.socket(_sock.AF_INET, _sock.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]

def udp_send(host, port, message, timeout=5.0):
    with _sock.socket(_sock.AF_INET, _sock.SOCK_DGRAM) as s:
        s.settimeout(timeout)
        return s.sendto(str(message).encode("utf-8"), (host, int(port)))

def reverse_dns(ip):
    try:
        return _sock.gethostbyaddr(ip)[0]
    except OSError:
        return ip

def get_local_ip():
    try:
        return _sock.gethostbyname(_sock.gethostname())
    except OSError:
        return "127.0.0.1"

EXPORT = XModule(
    "socket",
    socket=socket_fn,
    AF_INET=AF_INET, SOCK_STREAM=SOCK_STREAM, SOCK_DGRAM=SOCK_DGRAM,
    gethostname=gethostname, gethostbyname=gethostbyname, get_local_ip=get_local_ip, reverse_dns=reverse_dns,
    create_connection=create_connection, send_message=send_message, udp_send=udp_send,
    is_port_open=is_port_open, scan_ports=scan_ports, get_free_port=get_free_port
)
