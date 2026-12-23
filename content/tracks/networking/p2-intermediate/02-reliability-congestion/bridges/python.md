---
from: python
status: draft
concept: "Why a transfer is slow"
from_way: "You see a slow response.iter_content and look for the reason in your code."
native_way: "ss -ti shows the window, the round trip and the retransmissions of that very connection."
sensei_tip: "One sendall with the whole message beats ten small sends: each small one may wait for an ACK."
---

| Python | On the network |
| --- | --- |
| `sock.sendall(b"".join(parts))` | whole messages, no Nagle delay |
| `setsockopt(IPPROTO_TCP, TCP_NODELAY, 1)` | turn off Nagle |
| a full `queue.Queue(maxsize=…)` | a receive window that closes |
| `asyncio.Semaphore` | bytes allowed in flight |
