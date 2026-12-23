---
from: python
status: draft
concept: "Sockets, connections and their errors"
from_way: "socket.socket for both, a requests.Session for reuse, and exceptions that map to errno."
native_way: "A 4-tuple with a state in the kernel, visible with ss, and one event on the wire behind each exception."
sensei_tip: "sock.recv(100) returns UP TO 100 bytes. Loop until you have them all, or use sock.makefile('rb').read(100)."
---

| Python | On the network |
| --- | --- |
| `ConnectionRefusedError` | SYN out, RST back |
| `TimeoutError` while connecting | SYN out, silence |
| `ConnectionResetError` | RST on an open connection |
| a socket outside `with` | CLOSE_WAIT that grows |
| `requests.Session()` | one connection reused, no TIME_WAIT per request |
